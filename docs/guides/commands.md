# Commands

Define slash commands, subcommands and prefix commands.
{ .lead }

## Slash commands

```python
import hikari
import sosad


@sosad.slash_command(
    "repeat",
    "Repeat a message",
    option_descriptions={"text": "What to say", "times": "How many times"},
)
async def repeat(ctx: sosad.InteractionContext, text: str, times: int = 1) -> None:
    await ctx.respond("\n".join([text] * times))
```

Name the context parameter `ctx`.

| `slash_command` argument | Default | Meaning |
|---|---|---|
| `name`, `description` | required | Shown in Discord |
| `scopes` | `("global",)` | `"global"` and/or `hikari.Snowflake` guild IDs |
| `default_member_permissions` | `None` | A **single** `hikari.Permissions` flag. Combined flags make sync fail. |
| `is_guild_only` | `False` | Only usable in servers |
| `is_dm_only` | `False` | User-install command for DMs |
| `option_descriptions` | `None` | Parameter name → description |
| `nsfw` | `False` | Accepted but currently not sent to Discord |

## Option types

| Annotation | Discord option | Value your handler receives |
|---|---|---|
| `str` / `int` / `float` / `bool` | String / Integer / Number / Boolean | same type |
| `hikari.User` | User | member if resolved, otherwise user |
| `hikari.Member` | User | member if resolved, otherwise user |
| `hikari.GuildChannel` | Channel | resolved channel |
| `hikari.Role` | Role | resolved role |
| `hikari.Attachment` | Attachment | attachment ID |

A parameter is **required** when it has no default.

!!! warning
    Use the plain type. `str | None` or `Optional[str]` is not recognised and the
    option is silently left out. For an optional option write `text: str = ""`.

Choices, min/max values, lengths and autocomplete are not available in the native
decorator. (Choices are available through the
[compatibility layer](migration.md).)

## Subcommands

Declare the group with `command_group`, then each subcommand with `sub_command`:

```python
import sosad


@sosad.command_group("config", "Configuration")
async def config_group() -> None:
    pass  # never called


@sosad.sub_command("config", "view", "View the config")
async def config_view(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("...")


@sosad.sub_command("config", "set", "Set a value")
async def config_set(ctx: sosad.InteractionContext, key: str, value: str) -> None:
    await ctx.respond(f"{key} = {value}")
```

Only one level is supported (no subcommand groups inside a group).

## Prefix commands

Prefix commands receive only a `PrefixContext`; parse arguments from `ctx.args`.

```python
import sosad
from sosad.commands.prefix import PrefixContext, prefix_command


@prefix_command(name="echo")
async def echo(ctx: PrefixContext) -> None:
    await ctx.send(" ".join(ctx.args) or "(nothing)")
```

- Register names in lowercase: the typed command name is lowercased.
- Arguments are split shell-style, so `"two words"` is one argument.
- Only guild messages are handled; bot authors are ignored.
- The Message Content intent is required (see [Installation](installation.md#privileged-intents)).
- `send()` / `reply()` post in the same channel.

## Syncing

On each start the client overwrites the application's global commands with those
registered in code, so commands removed from code are removed from Discord. Pass
`sync_commands=False` to disable this.
