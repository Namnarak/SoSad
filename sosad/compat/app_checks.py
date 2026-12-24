"""``discord.app_commands.checks`` on top of the compat check pipeline.

Imports are deferred because ``ext.commands`` imports ``app_commands``.
"""

from __future__ import annotations

from typing import Any


def has_permissions(**permissions: bool) -> Any:
    from sosad.compat.ext import commands

    return commands.has_permissions(**permissions)


def bot_has_permissions(**permissions: bool) -> Any:
    from sosad.compat.ext import commands

    return commands.bot_has_permissions(**permissions)


def has_any_role(*items: int | str) -> Any:
    from sosad.compat.ext import commands

    return commands.has_any_role(*items)


def has_role(item: int | str, /) -> Any:
    return has_any_role(item)


def cooldown(rate: int, per: float) -> Any:
    """Per-user cooldown. A custom ``key`` is not supported."""
    from sosad.compat.ext import commands

    return commands.cooldown(rate, per, commands.BucketType.user)


__all__ = ["bot_has_permissions", "cooldown", "has_any_role", "has_permissions", "has_role"]
