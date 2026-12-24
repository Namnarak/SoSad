# Migration from discord.py

Move a discord.py bot over, and know which parts are not supported.
{ .lead }

SoSad offers a **partial** `discord.py` compatibility layer. It is not a drop-in
replacement.

!!! danger "Requires 0.4.6 or newer"
    In 0.4.5, compat slash commands fail when invoked and permission decorators
    are ignored (including on `!` commands).

## Checks and cooldowns

These are enforced on slash, hybrid and `!` commands:

| Check | Notes |
|---|---|
| `has_permissions` | Channel permissions |
| `has_guild_permissions` | Server-wide permissions |
| `bot_has_permissions` | The bot's channel permissions |
| `has_any_role` | Role IDs or names |
| `is_owner` | `owner_id` / `owner_ids`, otherwise the application owner or team |
| `guild_only` | |
| `cooldown`, `dynamic_cooldown` | In memory. `BucketType.role` is treated as per server |
| `cog_check`, `interaction_check`, `bot.add_check` | Cog, tree and global predicates |

A failed check raises `sosad.CheckFailed` (cooldowns raise `sosad.RateLimited`),
not the `discord.py` exception classes. Slash commands reply with an ephemeral
message; `!` commands only log it. If a check cannot be evaluated, the command is
refused. For `!` commands, permissions are fetched over REST on each use.

```python
import discord                 # provided by the sosad package
from discord.ext import commands

bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())


@bot.command(name="ping")
async def ping(ctx):
    await ctx.send("Pong!")


bot.run("TOKEN")
```

`import sosad.compat as discord` also works. Uninstall `discord.py` first.

## Key differences

| Code | Behaviour in SoSad |
|---|---|
| `@bot.command()` | Registers a **slash** command, not a `!` command |
| `@bot.prefix_command()` | Registers a `!` command; only `ctx` is passed |
| `@commands.command()` in a cog | `!` command; only `ctx` is passed, no arguments |
| `@commands.hybrid_command()` in a cog | Slash command only (no `!` version) |
| `@bot.hybrid_command()` | Does not exist |
| `@commands.group()` | Only the parent is registered |
| `@commands.hybrid_group()` | Slash command with subcommands |
| `command.error`, `before_invoke`, `after_invoke` | Stored, never called |
| `aliases=`, converters, `Range` limits | Not applied |

## Events

```python
@bot.event()          # `@bot.event` also works
async def on_ready(event):
    print("Ready")
```

Only `on_ready`, `on_message` and `on_interaction` are recognised. `on_ready`
receives the Hikari `StartedEvent`; `on_message` receives a `hikari.Message`. For
anything else pass the Hikari type: `@bot.event(hikari.MemberCreateEvent)`.
`Bot` subclasses may define `setup_hook`, `on_ready`, `on_message` and
`on_interaction` methods (gateway mode).

## Cogs and extensions

```python
from discord import app_commands
from discord.ext import commands


class Greetings(commands.Cog):
    @app_commands.command(name="hello", description="Say hello")
    async def hello(self, interaction):
        await interaction.response.send_message("Hello")


async def setup(bot):
    await bot.add_cog(Greetings())
```

`app_commands.checks` supports `has_permissions`, `bot_has_permissions`, `has_role`,
`has_any_role` and `cooldown(rate, per)` (per user; no custom `key`). A failed check
raises `sosad.CheckFailed` or `sosad.RateLimited`, not the discord.py exception classes.

Load with `await bot.load_extension("cogs.greetings")`. `Cog.listener` methods are
not connected.

## App commands

- `describe`, `choices` and `guild_only` take effect only when placed **below** the
  command decorator.
- `rename` and autocomplete are accepted but not applied.
- Commands added with `guild=` are not registered.

## Views and modals

`discord.ui.View` with `@discord.ui.button` works with the `(self, interaction,
button)` signature. Decorated selects are called with `(self, interaction)` only;
read `interaction.values`. `Modal.on_submit` is called, but `TextInput.value` is
**not filled** with what the user typed; read `interaction.components`.

## Other objects

| API | Notes |
|---|---|
| `Embed`, `add_field`, `set_author/footer/image/thumbnail` | Work. `remove_field`, `clear_fields`, `set_field_at` do not change what is sent |
| `Colour` / `Color` | Works |
| `File` | Is `hikari.File` |
| `Intents.default()` | Hikari's unprivileged intents |
| `Object`, `utils.get`, `find`, `utcnow`, `format_dt`, `snowflake_time`, `escape_*` | Work |
| `ext.tasks.loop` | `seconds`/`minutes`/`hours`/`count`; `time=` is ignored. Define inside a class and call `.start()` |
| `Webhook.send` | Sends plain content; sending embeds fails |
| Voice | Connect only; `play()` raises `NotImplementedError` |
