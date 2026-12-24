"""Command tree, resolution, and diff logic."""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

import hikari

from sosad.commands.models import (
    CommandGroupMeta,
    SlashCommandMeta,
    SubCommandMeta,
)

logger = logging.getLogger("sosad.commands")


class CommandRegistry:
    """In-memory command tree. Supports resolution and sync building.

    Usage::

        registry = CommandRegistry()
        registry.add(slash_meta)
        handler = registry.resolve(interaction)
    """

    def __init__(self) -> None:
        self._commands: dict[str, SlashCommandMeta] = {}
        self._groups: dict[str, CommandGroupMeta] = {}
        self._group_subs: dict[str, dict[str, SubCommandMeta]] = {}

    def add(self, meta: SlashCommandMeta | CommandGroupMeta | SubCommandMeta) -> None:
        """Add command metadata to the registry."""
        if isinstance(meta, SlashCommandMeta):
            self._commands[meta.name] = meta
            logger.debug("Registered slash command: %s", meta.name)
        elif isinstance(meta, CommandGroupMeta):
            self._groups[meta.name] = meta
            logger.debug("Registered command group: %s", meta.name)
        elif isinstance(meta, SubCommandMeta):
            if meta.group not in self._group_subs:
                self._group_subs[meta.group] = {}
            self._group_subs[meta.group][meta.name] = meta
            logger.debug("Registered subcommand: %s %s", meta.group, meta.name)

    def remove(self, name: str) -> bool:
        """Remove a top-level command by name. Returns True if found."""
        if name in self._commands:
            del self._commands[name]
            return True
        if name in self._groups:
            del self._groups[name]
            self._group_subs.pop(name, None)
            return True
        return False

    def resolve(
        self,
        interaction: hikari.CommandInteraction,
    ) -> SlashCommandMeta | SubCommandMeta | None:
        """Given an interaction, find the correct handler."""
        command_name = interaction.command_name
        options = interaction.options or []

        for opt in options:
            if opt.type == hikari.OptionType.SUB_COMMAND:
                sub_name = opt.name
                group_subs = self._group_subs.get(command_name, {})
                if sub_name in group_subs:
                    return group_subs[sub_name]

        if command_name in self._commands:
            return self._commands[command_name]

        return None

    def build_hikari_commands(self, scope: hikari.Snowflake | str = "global") -> list[Any]:
        """Convert internal metadata to Hikari command dicts for API sync."""
        builders: list[dict[str, Any]] = []

        for meta in self._commands.values():
            if scope not in meta.scopes:
                continue
            cmd: dict[str, Any] = {
                "name": meta.name,
                "type": meta.command_type,
            }
            if meta.command_type == hikari.CommandType.SLASH:
                cmd["description"] = meta.description
            if meta.default_member_permissions is not None:
                cmd["default_member_permissions"] = str(int(meta.default_member_permissions))
            if meta.nsfw:
                cmd["nsfw"] = True
            if meta.is_dm_only:
                cmd["integration_types"] = [hikari.ApplicationIntegrationType.USER_INSTALL]
                cmd["contexts"] = [
                    hikari.ApplicationContextType.BOT_DM,
                    hikari.ApplicationContextType.PRIVATE_CHANNEL,
                ]
            elif meta.is_guild_only:
                cmd["contexts"] = [hikari.ApplicationContextType.GUILD]
            options: list[dict[str, Any]] = []
            for opt in meta.options:
                opt_data: dict[str, Any] = {
                    "type": opt.type.value,
                    "name": opt.name,
                    "description": opt.description,
                    "required": opt.required,
                }
                if opt.choices:
                    opt_data["choices"] = [
                        {"name": c[0], "value": c[1]} for c in opt.choices
                    ]
                if opt.autocomplete:
                    opt_data["autocomplete"] = True
                options.append(opt_data)
            if options and meta.command_type == hikari.CommandType.SLASH:
                cmd["options"] = options
            builders.append(cmd)

        for group_name, group_meta in self._groups.items():
            if scope not in group_meta.scopes:
                continue
            cmd = {
                "name": group_name,
                "description": group_meta.description,
                "type": hikari.CommandType.SLASH,
            }
            if group_meta.default_member_permissions is not None:
                cmd["default_member_permissions"] = str(
                    int(group_meta.default_member_permissions)
                )
            subs = self._group_subs.get(group_name, {})
            sub_options: list[dict[str, Any]] = []
            for sub_name, sub_meta in subs.items():
                sub_data = {
                    "type": hikari.OptionType.SUB_COMMAND.value,
                    "name": sub_name,
                    "description": sub_meta.description,
                    "options": [],
                }
                for opt in sub_meta.options:
                    opt_data = {
                        "type": opt.type.value,
                        "name": opt.name,
                        "description": opt.description,
                        "required": opt.required,
                    }
                    if opt.choices:
                        opt_data["choices"] = [
                            {"name": c[0], "value": c[1]} for c in opt.choices
                        ]
                    if opt.autocomplete:
                        opt_data["autocomplete"] = True
                    sub_data["options"].append(opt_data)
                sub_options.append(sub_data)
            if sub_options:
                cmd["options"] = sub_options
            builders.append(cmd)

        return builders

    def compute_hash(self) -> str:
        """Compute a hash of all registered commands for sync diffing."""
        data: list[dict[str, Any]] = []
        for meta in self._commands.values():
            data.append({
                "name": meta.name,
                "description": meta.description,
                "options": [
                    {"name": o.name, "description": o.description, "type": o.type.value}
                    for o in meta.options
                ],
            })
        for name, meta in self._groups.items():
            data.append({
                "name": name,
                "description": meta.description,
                "subcommands": [
                    {"name": s.name, "description": s.description}
                    for s in meta.subcommands
                ],
            })
        return hashlib.sha256(
            json.dumps(data, sort_keys=True).encode()
        ).hexdigest()[:16]

    def clear(self) -> None:
        """Clear all registered commands."""
        self._commands.clear()
        self._groups.clear()
        self._group_subs.clear()

    @property
    def command_count(self) -> int:
        """Number of registered commands (including subcommands)."""
        count = len(self._commands) + len(self._groups)
        for subs in self._group_subs.values():
            count += len(subs)
        return count

    @property
    def command_names(self) -> list[str]:
        """List of all registered command names."""
        names = list(self._commands.keys())
        names.extend(self._groups.keys())
        return names


__all__ = ["CommandRegistry"]
