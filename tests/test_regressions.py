"""Regressions that only show up when going through the real pipeline."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import hikari
import pytest

import sosad
import sosad.compat as discord
from sosad.commands.prefix import get_prefix_registry, handle_prefix_message
from sosad.commands.registration import get_registry
from sosad.compat.ext import commands
from sosad.tasks.registry import get_task_registry

GUILD = hikari.Snowflake(1)
USER = hikari.Snowflake(2)


@pytest.fixture(autouse=True)
def clean_registries():
    def clear() -> None:
        get_registry().clear()
        get_prefix_registry()._commands.clear()
        get_task_registry().clear()

    clear()
    yield
    clear()


async def invoke(bot: Any, name: str, *, permissions: Any = hikari.Permissions.NONE) -> list:
    client = bot._client if isinstance(bot, discord.Bot) else bot
    client._init_registry_and_router()
    errors: list[Exception] = []

    async def capture(error: Exception, ctx: Any) -> None:
        errors.append(error)

    client.error_pipeline._handlers.clear()
    client.on_error(Exception, capture)
    interaction = MagicMock(spec=hikari.CommandInteraction)
    interaction.command_name = name
    interaction.options = []
    interaction.resolved = None
    interaction.guild_id = GUILD
    interaction.user = MagicMock(id=USER)
    interaction.member = MagicMock(permissions=permissions, role_ids=[])
    await client._router._handle_raw_interaction(interaction)
    return errors


async def test_compat_slash_command_runs() -> None:
    ran: list[bool] = []
    bot = discord.Bot()

    @bot.command(name="ping")
    async def ping(ctx: Any) -> None:
        ran.append(True)

    assert await invoke(bot, "ping") == []
    assert ran


async def test_di_with_postponed_annotations() -> None:
    class Database:
        pass

    seen: list[Any] = []

    async def users(ctx: Any, db: Database) -> None:
        seen.append(db)

    # What ``from __future__ import annotations`` produces.
    users.__annotations__ = {"db": "Database"}
    users.__globals__["Database"] = Database
    try:
        sosad.slash_command("users", "d")(users)
        client = sosad.Client(token="x", intents=hikari.Intents.NONE)
        assert await invoke(client, "users") == []
    finally:
        del users.__globals__["Database"]
    assert isinstance(seen[0], Database)


@pytest.mark.parametrize("above", [True, False])
async def test_compat_permissions_are_enforced(above: bool) -> None:
    ran: list[bool] = []
    bot = discord.Bot()
    check = commands.has_permissions(ban_members=True)
    register = bot.command(name="ban")

    async def ban(ctx: Any) -> None:
        ran.append(True)

    check(register(ban)) if above else register(check(ban))

    errors = await invoke(bot, "ban")
    assert isinstance(errors[0], sosad.CheckFailed)
    assert not ran

    assert await invoke(bot, "ban", permissions=hikari.Permissions.BAN_MEMBERS) == []
    assert ran


async def test_stacked_checks_above_a_command_are_all_kept() -> None:
    @commands.guild_only()
    @commands.is_owner()
    @commands.hybrid_command(name="x")
    async def x(self: Any, ctx: Any) -> None:
        pass

    assert [check.name for check in x.checks] == ["is_owner", "guild_only"]


async def test_compat_cog_checks_cooldown_and_owner() -> None:
    ran: list[str] = []

    class Admin(commands.Cog):
        @commands.hybrid_command(name="secret")
        @commands.is_owner()
        async def secret(self, ctx: Any) -> None:
            ran.append("secret")

        @commands.hybrid_command(name="slow")
        @commands.cooldown(1, 60, commands.BucketType.user)
        async def slow(self, ctx: Any) -> None:
            ran.append("slow")

    bot = discord.Bot(owner_id=999)
    bot.add_cog(Admin())

    assert isinstance((await invoke(bot, "secret"))[0], sosad.CheckFailed)
    assert await invoke(bot, "slow") == []
    assert isinstance((await invoke(bot, "slow"))[0], sosad.RateLimited)
    assert ran == ["slow"]


async def test_compat_prefix_command_is_checked() -> None:
    ran: list[bool] = []

    class Admin(commands.Cog):
        @commands.command(name="nuke")
        @commands.is_owner()
        async def nuke(self, ctx: Any) -> None:
            ran.append(True)

    bot = discord.Bot(owner_id=999)
    bot.add_cog(Admin())
    message = MagicMock()
    message.content = "!nuke"
    message.guild_id = GUILD
    message.author = MagicMock(id=USER, is_bot=False, is_system=False)

    await handle_prefix_message(message, bot._client)
    assert not ran

    message.author.id = hikari.Snowflake(999)
    await handle_prefix_message(message, bot._client)
    assert ran


def test_run_with_plugin_and_task(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ran: list[bool] = []
    (tmp_path / "plugins").mkdir()
    (tmp_path / "plugins" / "p.py").write_text("def setup(client): pass\n")
    monkeypatch.chdir(tmp_path)

    @sosad.task(interval=60)
    async def tick() -> None:
        ran.append(True)

    class FakeBot:
        def __init__(self, **kwargs: Any) -> None:
            self.listeners: list[tuple[type, Any]] = []
            self.get_me = MagicMock()

        def listen(self, event_type: type) -> Any:
            return lambda func: self.listeners.append((event_type, func)) or func

        def run(self) -> None:
            async def main() -> None:
                for event_type, func in self.listeners:
                    if event_type is hikari.StartedEvent:
                        await func(MagicMock())
                await asyncio.sleep(0.05)

            asyncio.run(main())

    monkeypatch.setattr(hikari, "GatewayBot", FakeBot)
    monkeypatch.setattr(sosad.Client, "_sync_all_commands", AsyncMock())
    sosad.Client(token="x", intents=hikari.Intents.NONE).run()
    assert ran


def test_allowed_mentions_none_is_a_constructor() -> None:
    mentions = discord.AllowedMentions.none()
    assert not any(mentions.to_hikari().values())


async def test_prefix_send_translates_allowed_mentions() -> None:
    from sosad.commands.prefix import PrefixContext

    native = MagicMock(spec=PrefixContext)
    native.send = AsyncMock()
    context = discord.ext.commands.Context(native)
    await context.send("hi", allowed_mentions=discord.AllowedMentions.none())
    sent = native.send.await_args.kwargs
    assert sent["mentions_everyone"] is False
    assert "allowed_mentions" not in sent


def test_moderation_intents_change_the_value() -> None:
    intents = discord.Intents.none()
    intents.moderation = True
    intents.auto_moderation = True
    wanted = (
        hikari.Intents.GUILD_MODERATION
        | hikari.Intents.AUTO_MODERATION_CONFIGURATION
        | hikari.Intents.AUTO_MODERATION_EXECUTION
    )
    assert intents.to_hikari() == wanted


async def test_loop_with_time_waits_instead_of_spinning() -> None:
    from datetime import UTC, datetime, timedelta

    from sosad.compat.ext import tasks

    ran: list[bool] = []

    class Job:
        @tasks.loop(time=(datetime.now(UTC) + timedelta(hours=1)).time())
        async def work(self) -> None:
            ran.append(True)

    job = Job()
    job.work.start()
    await asyncio.sleep(0.05)
    job.work.cancel()
    assert ran == []


def test_unwired_event_warns(caplog: pytest.LogCaptureFixture) -> None:
    bot = discord.Bot()

    @bot.event()
    async def on_member_join(member: Any) -> None:
        pass

    assert "on_member_join is never called" in caplog.text


async def test_optional_option_is_registered_and_defaults_to_none() -> None:
    seen: list[Any] = []

    @sosad.slash_command("note", "Note")
    async def note(ctx: Any, text: str | None) -> None:
        seen.append(text)

    assert [(o.name, o.required) for o in note.options] == [("text", False)]
    assert await invoke(make_client(), "note") == []
    assert seen == [None]


def test_permissions_and_nsfw_reach_the_payload() -> None:
    wanted = hikari.Permissions.BAN_MEMBERS | hikari.Permissions.KICK_MEMBERS

    @sosad.slash_command("mod", "Mod", default_member_permissions=wanted, nsfw=True)
    async def mod(ctx: Any) -> None:
        pass

    (payload,) = get_registry().build_hikari_commands("global")
    assert payload["default_member_permissions"] == str(int(wanted))
    assert payload["nsfw"] is True


async def test_has_permissions_requires_all_of_them() -> None:
    ban, kick = hikari.Permissions.BAN_MEMBERS, hikari.Permissions.KICK_MEMBERS
    ctx = MagicMock(guild_id=GUILD)
    ctx.interaction.member.permissions = ban
    assert not (await sosad.has_permissions(ban, kick)(ctx)).passed
    ctx.interaction.app_permissions = ban | kick
    assert (await sosad.bot_has_permissions(ban, kick)(ctx)).passed
    ctx.interaction.app_permissions = ban
    assert not (await sosad.bot_has_permissions(ban, kick)(ctx)).passed


async def test_paginator_edits_the_message() -> None:
    pager = sosad.Paginator(["a", "b"])
    interaction = MagicMock(spec=hikari.ComponentInteraction)
    interaction.create_initial_response = AsyncMock()
    ctx = sosad.InteractionContext(interaction=interaction, client=None, app=None)
    await pager._on_next(ctx)
    sent = interaction.create_initial_response.await_args
    assert sent.args[0] == hikari.ResponseType.MESSAGE_UPDATE


def test_bare_event_decorator(monkeypatch: pytest.MonkeyPatch) -> None:
    bot = discord.Bot()
    wired: list[Any] = []
    monkeypatch.setattr(bot._client, "listen", lambda event: wired.append)

    @bot.event
    async def on_message(message: Any) -> None:
        pass

    assert on_message is not None and len(wired) == 1


async def test_middleware_sees_handler_errors() -> None:
    seen: list[type] = []

    async def watch(ctx: Any, next_fn: Any, scope: Any) -> None:
        try:
            await next_fn(ctx, scope)
        except ValueError as exc:
            seen.append(type(exc))
            raise

    @sosad.slash_command("boom", "Boom")
    async def boom(ctx: Any) -> None:
        raise ValueError("no")

    client = make_client()
    client.use(watch)
    errors = await invoke(client, "boom")
    assert seen == [ValueError]
    assert [type(e) for e in errors] == [ValueError]


def make_client() -> sosad.Client:
    return sosad.Client(token="x", intents=hikari.Intents.NONE)


@pytest.mark.parametrize("above", [True, False])
async def test_app_commands_checks_are_enforced(above: bool) -> None:
    from discord import app_commands

    ran: list[bool] = []
    bot = discord.Bot()
    check = app_commands.checks.has_permissions(administrator=True)
    register = bot.tree.command(name="admin")

    async def admin(interaction: Any) -> None:
        ran.append(True)

    check(register(admin)) if above else register(check(admin))

    assert isinstance((await invoke(bot, "admin"))[0], sosad.CheckFailed)
    assert not ran
    assert await invoke(bot, "admin", permissions=hikari.Permissions.ADMINISTRATOR) == []
    assert ran


async def test_app_commands_cooldown_is_enforced() -> None:
    bot = discord.Bot()

    @bot.tree.command(name="slow")
    @discord.app_commands.checks.cooldown(1, 60)
    async def slow(interaction: Any) -> None:
        pass

    assert await invoke(bot, "slow") == []
    assert isinstance((await invoke(bot, "slow"))[0], sosad.RateLimited)
