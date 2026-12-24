"""Runtime enforcement of discord.py-style command checks.

Every path that invokes a compat command calls :func:`run_checks` first.  The
rule throughout is fail closed: a check that is unknown, or whose data cannot be
resolved, denies the command.
"""

from __future__ import annotations

import inspect
import logging
from typing import Any

import hikari

from sosad.commands.prefix import PrefixContext
from sosad.cooldowns.buckets import CooldownConfig
from sosad.cooldowns.storage import InMemoryCooldownStorage
from sosad.errors.base import CheckFailed, RateLimited

logger = logging.getLogger("sosad.compat.checks")

# discord.py permission names that differ from hikari's.
_PERMISSION_ALIASES = {
    "read_messages": "VIEW_CHANNEL",
    "manage_permissions": "MANAGE_ROLES",
    "manage_emojis": "MANAGE_GUILD_EXPRESSIONS",
    "manage_emojis_and_stickers": "MANAGE_GUILD_EXPRESSIONS",
    "manage_expressions": "MANAGE_GUILD_EXPRESSIONS",
    "external_emojis": "USE_EXTERNAL_EMOJIS",
    "external_stickers": "USE_EXTERNAL_STICKERS",
}

_THREAD_TYPES = (
    hikari.ChannelType.GUILD_NEWS_THREAD,
    hikari.ChannelType.GUILD_PUBLIC_THREAD,
    hikari.ChannelType.GUILD_PRIVATE_THREAD,
)


async def _maybe_await(value: Any) -> Any:
    if inspect.isawaitable(value):
        return await value
    return value


def _deny(reason: str) -> CheckFailed:
    return CheckFailed(reason)


async def _compute_permissions(
    native: Any, user_id: Any, *, channel: bool
) -> hikari.Permissions:
    """Compute a member's permissions from REST data."""
    rest = native.client.rest
    guild = await rest.fetch_guild(native.guild_id)
    if guild.owner_id == user_id:
        return hikari.Permissions.all_permissions()
    member = await rest.fetch_member(native.guild_id, user_id)
    roles = {role.id: role for role in await rest.fetch_roles(native.guild_id)}
    perms = roles[native.guild_id].permissions  # @everyone
    for role_id in member.role_ids:
        if role_id in roles:
            perms |= roles[role_id].permissions
    if perms & hikari.Permissions.ADMINISTRATOR:
        return hikari.Permissions.all_permissions()
    if not channel:
        return perms

    target = await rest.fetch_channel(native.channel_id)
    if target.type in _THREAD_TYPES:
        target = await rest.fetch_channel(target.parent_id)
    overwrites = target.permission_overwrites

    everyone = overwrites.get(native.guild_id)
    if everyone is not None:
        perms = (perms & ~everyone.deny) | everyone.allow
    allow = deny = hikari.Permissions.NONE
    for role_id in member.role_ids:
        overwrite = overwrites.get(role_id)
        if overwrite is not None:
            allow |= overwrite.allow
            deny |= overwrite.deny
    perms = (perms & ~deny) | allow
    own = overwrites.get(user_id)
    if own is not None:
        perms = (perms & ~own.deny) | own.allow
    return perms


async def _author_permissions(native: Any, *, channel: bool) -> hikari.Permissions:
    if channel and not isinstance(native, PrefixContext):
        member = native.interaction.member
        if member is None:
            raise _deny("Could not resolve member.")
        return member.permissions
    return await _compute_permissions(native, native.author.id, channel=channel)


async def _bot_permissions(native: Any) -> hikari.Permissions:
    if not isinstance(native, PrefixContext):
        perms = native.interaction.app_permissions
        if perms is None:
            raise _deny("Could not resolve my permissions.")
        return perms
    me = await native.client.rest.fetch_my_user()
    return await _compute_permissions(native, me.id, channel=True)


def _require(actual: hikari.Permissions, wanted: dict[str, bool], message: str) -> None:
    is_admin = bool(actual & hikari.Permissions.ADMINISTRATOR)
    for name, value in wanted.items():
        key = _PERMISSION_ALIASES.get(name, name.upper())
        flag = hikari.Permissions.__members__.get(key)
        if flag is None:
            raise _deny(f"Unknown permission: {name}")
        if (is_admin or (actual & flag) == flag) != value:
            raise _deny(message)


async def _is_owner(bot: Any, native: Any) -> bool:
    user_id = int(native.author.id)
    owner_ids = set(getattr(bot, "owner_ids", None) or ())
    if getattr(bot, "owner_id", None):
        owner_ids.add(bot.owner_id)
    if not owner_ids:
        application = await native.client.rest.fetch_application()
        if application.team is not None:
            owner_ids = set(application.team.members)
        else:
            owner_ids = {application.owner.id}
        bot.owner_ids = owner_ids
    return user_id in {int(owner) for owner in owner_ids}


async def _has_any_role(native: Any, wanted: tuple[int | str, ...]) -> bool:
    if isinstance(native, PrefixContext):
        member = await native.client.rest.fetch_member(native.guild_id, native.author.id)
    else:
        member = native.interaction.member
    if member is None:
        return False
    held = {int(role_id) for role_id in member.role_ids}
    if any(isinstance(item, int) and item in held for item in wanted):
        return True
    names = {item for item in wanted if isinstance(item, str)}
    if not names:
        return False
    roles = await native.client.rest.fetch_roles(native.guild_id)
    return any(role.name in names and int(role.id) in held for role in roles)


async def _run_declared(check: Any, bot: Any, native: Any) -> None:
    name, value = check.name, check.value
    if name == "is_owner":
        if not await _is_owner(bot, native):
            raise _deny("You are not the bot owner.")
        return
    if name not in (
        "guild_only",
        "has_permissions",
        "has_guild_permissions",
        "bot_has_permissions",
        "has_any_role",
    ):
        raise _deny(f"Unsupported check: {name}")
    if native.guild_id is None:
        raise _deny("This command can only be used in a server.")
    if name == "has_permissions":
        actual = await _author_permissions(native, channel=True)
        _require(actual, value or {}, "You don't have the required permissions.")
    elif name == "has_guild_permissions":
        actual = await _author_permissions(native, channel=False)
        _require(actual, value or {}, "You don't have the required permissions.")
    elif name == "bot_has_permissions":
        actual = await _bot_permissions(native)
        _require(actual, value or {}, "I don't have the required permissions.")
    elif name == "has_any_role" and not await _has_any_role(native, value):
        raise _deny("You don't have the required role.")


def _bucket_key(bucket: Any, native: Any) -> str:
    kind = getattr(bucket, "value", "default")
    guild = native.guild_id
    if kind == "user":
        return f"user:{native.author.id}"
    if kind == "member":
        return f"member:{guild}:{native.author.id}"
    if kind == "channel":
        return f"channel:{native.channel_id}"
    if kind in ("guild", "role"):
        # ``role`` is approximated by the whole guild, the stricter choice.
        return f"guild:{guild}" if guild else f"user:{native.author.id}"
    return "default"


async def run_checks(
    bot: Any,
    context: Any,
    *,
    commands: tuple[Any, ...] = (),
    callbacks: tuple[Any, ...] = (),
    cog: Any = None,
    interaction: Any = None,
) -> None:
    """Raise ``CheckFailed`` or ``RateLimited`` unless the command may run.

    Checks are read at invocation time so that decorators placed above the
    command decorator are honoured too.
    """
    native = context._ctx

    try:
        for predicate in getattr(bot, "_checks", ()):
            if not await _maybe_await(predicate(context)):
                raise _deny("A global check failed.")
        cog_check = getattr(cog, "cog_check", None)
        if cog_check is not None and not await _maybe_await(cog_check(context)):
            raise _deny("A check failed.")
        if interaction is not None:
            for owner in (cog, getattr(bot, "tree", None)):
                hook = getattr(owner, "interaction_check", None)
                if hook is not None and not await _maybe_await(hook(interaction)):
                    raise _deny("A check failed.")

        declared: list[Any] = []
        for target in (*commands, *callbacks):
            for attr in ("checks", "__sosad_compat_checks__"):
                for check in getattr(target, attr, ()):
                    if hasattr(check, "name") and check not in declared:
                        declared.append(check)
            if getattr(target, "_sosad_guild_only", False) and native.guild_id is None:
                raise _deny("This command can only be used in a server.")

        for check in declared:
            if check.name != "cooldown":
                await _run_declared(check, bot, native)

        await _run_cooldowns(bot, context, commands, callbacks, declared, interaction)
    except (CheckFailed, RateLimited):
        raise
    except Exception as exc:
        logger.exception("A permission check could not be evaluated")
        raise _deny("Could not verify permissions.") from exc


async def _run_cooldowns(
    bot: Any,
    context: Any,
    commands: tuple[Any, ...],
    callbacks: tuple[Any, ...],
    declared: list[Any],
    interaction: Any,
) -> None:
    native = context._ctx
    limits = [check.value for check in declared if check.name == "cooldown"]
    for target in (*commands, *callbacks):
        dynamic = getattr(target, "__sosad_compat_dynamic_cooldown__", None) or getattr(
            target, "dynamic_cooldown", None
        )
        if dynamic is not None:
            factory, bucket = dynamic
            result = await _maybe_await(
                factory(interaction if interaction is not None else context)
            )
            if result is not None:
                limits.append((result.rate, result.per, bucket))
            break
    if not limits:
        return

    storage = getattr(bot, "_cooldown_storage", None)
    if storage is None:
        storage = bot._cooldown_storage = InMemoryCooldownStorage()
    identity = commands[0] if commands else callbacks[0]
    name = getattr(identity, "qualified_name", None) or identity.__qualname__
    for index, (rate, per, bucket) in enumerate(limits):
        result = await storage.acquire(
            f"{name}:{index}:{_bucket_key(bucket, native)}",
            CooldownConfig(rate=rate, period=per),
        )
        if not result.allowed:
            raise RateLimited(retry_after=result.retry_after)
