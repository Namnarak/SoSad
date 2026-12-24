# Migration from discord.py

SoSad offers a **partial** `discord.py` compatibility layer. It is not a drop-in
replacement.

!!! failure "Slash commands do not work in this release"
    Every slash command registered through the compatibility layer
    (`@bot.command`, hybrid commands, `app_commands`, `bot.tree.command`) syncs to
    Discord but raises `AttributeError: 'str' object has no attribute '__name__'`
    when invoked, so its callback never runs. `!` prefix commands are not
    affected. Use the native [`sosad.slash_command`](commands.md) until this is
    fixed. The sections below describe how registration behaves.

!!! danger "Permission decorators are not enforced"
    `commands.has_permissions`, `has_guild_permissions`, `bot_has_permissions`,
    `has_any_role`, `is_owner`, `guild_only` (from `commands`), `cooldown` and
    `dynamic_cooldown` are accepted but **do nothing**. Anyone can run the command.
    Check permissions inside the handler, or use native
    [checks](checks.md), before deploying.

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
@bot.event()          # the parentheses are required
async def on_ready(event):
    print("Ready")
```

!!! warning
    Bare `@bot.event` (without parentheses) silently registers nothing.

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
