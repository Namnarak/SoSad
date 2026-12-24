<!-- CYTECH_README_REFRESH:START -->
<div align="center">

<a href="https://github.com/Namnarak/SoSad"><img width="100%" alt="SoSad banner" src="https://capsule-render.vercel.app/api?type=waving&color=0:160E2D,100:7C3AED&height=210&section=header&text=SoSad&fontSize=43&fontColor=ffffff&fontAlignY=36&desc=Drop%20in.%20Scale%20up.&descAlignY=59&descSize=16"></a>

<p><img src="https://raw.githubusercontent.com/Namnarak/SoSad/main/assets/images/favicon.png" alt="SoSad logo" width="136" /></p>

<img alt="PROJECT: Discord Framework" src="https://img.shields.io/badge/PROJECT-Discord%20Framework-7C3AED?style=flat-square&labelColor=160E2D"> <img alt="STACK: Python · Hikari" src="https://img.shields.io/badge/STACK-Python%20%C2%B7%20Hikari-7C3AED?style=flat-square&labelColor=160E2D">

<p><strong>Drop in. Scale up.</strong></p>

<a href="https://github.com/Namnarak/SoSad/releases">Releases</a> · <a href="https://github.com/Namnarak/SoSad/issues">Issues</a> · <a href="https://github.com/Namnarak/SoSad">Source</a>

</div>
<!-- CYTECH_README_REFRESH:END -->

---

**Drop in. Scale up.**

[![PyPI](https://img.shields.io/pypi/v/sosad?color=%237c3aed)](https://pypi.org/project/sosad/)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green)](https://github.com/Namnarak/SoSad/blob/main/LICENSE)
![Discord API](https://img.shields.io/badge/discord--api-v10-5865F2)

A Discord bot framework built on [Hikari](https://github.com/hikari-py/hikari).
SoSad adds decorator-based slash commands, checks, cooldowns, middleware,
dependency injection, components and a partial `discord.py` compatibility layer.

```bash
pip install sosad
```

Requires Python 3.12+.

> **Upgrade from 0.4.5 or earlier.** Those releases did not enforce permission
> decorators in the `discord.py` compatibility layer. 0.4.6 fixes this and other
> [serious bugs](https://sosad.cytechteam.dev/guides/limitations/).

## Quick start

```python
import hikari
import sosad


class Config(sosad.Settings):
    token: str


bot = sosad.Client(token=Config().token, intents=hikari.Intents.ALL_UNPRIVILEGED)


@sosad.slash_command("greet", "Greet someone")
async def greet(ctx: sosad.InteractionContext, user: hikari.User) -> None:
    await ctx.respond(f"Hello {user.mention}!")


bot.run()
```

Put `TOKEN=your-bot-token` in a `.env` file.

## Checks and cooldowns

```python
import hikari
import sosad


@sosad.slash_command("work", "Earn coins")
@sosad.check(sosad.guild_only(), sosad.requires_permissions(hikari.Permissions.MANAGE_GUILD))
@sosad.cooldown(1, 60, sosad.BucketScope.USER)
async def work(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("+10")
```

## Components

```python
import sosad


@sosad.slash_command("confirm", "Ask for confirmation")
async def confirm(ctx: sosad.InteractionContext) -> None:
    async def yes(c: sosad.InteractionContext) -> None:
        await c.respond("Confirmed", ephemeral=True)

    view = sosad.View()
    view.button(custom_id="yes", label="Yes").on_click(yes)
    await ctx.respond("Sure?").components(view)
```

## Features

| Feature | What it does |
|---|---|
| Gateway and REST bots | `sosad.Client` and `sosad.RestBot` |
| Slash and prefix commands | Options from type hints, one level of subcommands |
| Checks and cooldowns | Built-in and custom checks, in-memory cooldowns |
| Middleware and DI | Around slash commands |
| Components | Buttons, selects, modals, paginator |
| Background tasks | Fixed-interval tasks |
| Plugins | Python files in `plugins/`, loaded automatically |
| CLI | `sosad new mybot` |
| `discord.py` compatibility | A subset of the API, not a full drop-in |

Rate limiting for gateway and REST bot calls is handled by Hikari.

## Docker

```bash
docker run --rm -e TOKEN -v "$PWD:/app" ghcr.io/namnarak/sosad:latest
```

This runs `bot.py` from the current directory, with `TOKEN` taken from your
shell. Other dependencies of your bot need your own image based on this one.

## Commands

A parameter without a default is required. Use plain types: `str | None` is not
recognised, so write `text: str = ""` for an optional option.

```python
import sosad


@sosad.command_group("config", "Configuration")
async def config_group() -> None:
    pass  # never called


@sosad.sub_command("config", "set", "Set a value")
async def config_set(ctx: sosad.InteractionContext, key: str, value: str) -> None:
    await ctx.respond(f"{key} = {value}")
```

Prefix commands read their arguments from `ctx.args` and need the Message
Content intent:

```python
from sosad.commands.prefix import PrefixContext, prefix_command


@prefix_command(name="echo")
async def echo(ctx: PrefixContext) -> None:
    await ctx.send(" ".join(ctx.args) or "(nothing)")
```

## Responding

```python
import hikari
import sosad


@sosad.slash_command("report", "Slow work")
async def report(ctx: sosad.InteractionContext) -> None:
    await ctx.defer(ephemeral=True)
    await ctx.edit_response(embed=hikari.Embed(title="Done"))
```

## Modals and pages

```python
import hikari
import sosad


async def submitted(ctx: sosad.ComponentContext) -> None:
    await ctx.respond().content("Thanks").ephemeral()


@sosad.slash_command("feedback", "Send feedback")
async def feedback(ctx: sosad.InteractionContext) -> None:
    modal = sosad.Modal(title="Feedback", on_submit=submitted)
    modal.text_input("message", label="Message", style=hikari.TextInputStyle.PARAGRAPH)
    await ctx.respond().modal(modal)


@sosad.slash_command("pages", "Paginated text")
async def pages(ctx: sosad.InteractionContext) -> None:
    pager = sosad.Paginator(["Page one", "Page two"], timeout=60)
    await ctx.respond(pager.current_page).components(pager)
```

## Dependency injection and middleware

```python
import hikari
import sosad


class Database:
    async def count_users(self) -> int:
        return 0


async def audit(ctx, next_fn, scope) -> None:
    print(ctx.interaction.command_name)
    await next_fn(ctx, scope)


bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)
bot.container.value(Database, Database())
bot.use(audit)


@sosad.slash_command("users", "Count users")
async def users(ctx: sosad.InteractionContext, db: Database) -> None:
    await ctx.respond(str(await db.count_users()))
```

## Errors, events and tasks

```python
import hikari
import sosad


@sosad.listen(hikari.StartedEvent)
async def ready(event: hikari.StartedEvent) -> None:
    print("Ready")


@sosad.task(interval=300)  # seconds
async def cleanup() -> None:
    print("cleaning")
```

Register error handlers on the client. The arguments are `(error, ctx)`:

```python
import hikari
import sosad

bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)


@bot.on_error(sosad.RateLimited)
async def cooled(error: sosad.RateLimited, ctx: sosad.InteractionContext) -> None:
    await ctx.respond(f"Wait {error.retry_after:.0f}s", ephemeral=True)
```

## Plugins

A plugin is a file in `plugins/`. Its decorators register on import, and
`setup(client)` is optional.

```python
# plugins/greetings.py
import sosad


@sosad.slash_command("hello", "Say hello")
async def hello(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Hello")


def setup(client) -> None:
    pass
```

## CLI

```bash
sosad new mybot                  # gateway template
sosad new mybot --template rest  # also: components, minimal
```

The `components` template's paginator code is currently broken.

## REST mode

```python
import sosad

bot = sosad.RestBot(token="TOKEN", public_key="PUBLIC_KEY")


@sosad.slash_command("ping", "Pong!")
async def ping(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Pong!")


bot.run(host="0.0.0.0", port=8080)
```

This is a long-running HTTP server, not a serverless request handler.

## discord.py compatibility

```python
from discord.ext import commands

import discord

bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())


@bot.command(name="ban")
@commands.has_permissions(ban_members=True)
async def ban(ctx):
    await ctx.send("Allowed")


bot.run("TOKEN")
```

`@bot.command()` registers a **slash** command. Use `@bot.prefix_command()` for a
`!` command. Event decorators need parentheses: `@bot.event()`.

## Limitations

- Persistent views are not restored after a restart.
- No autocomplete in native slash commands.
- The paginator sends a new message on each click.
- Middleware cannot catch handler errors; use `on_error`.
- Native `has_permissions` checks only its first argument; use `requires_permissions`.

Full list: [Known limitations](https://sosad.cytechteam.dev/guides/limitations/).

## Documentation

- [Installation](https://sosad.cytechteam.dev/guides/installation/)
- [Quick start](https://sosad.cytechteam.dev/guides/quickstart/)
- [Commands](https://sosad.cytechteam.dev/guides/commands/)
- [Components](https://sosad.cytechteam.dev/guides/components/)
- [Migration from discord.py](https://sosad.cytechteam.dev/guides/migration/)

The `sosad` package installs its own top-level `discord` package for
compatibility, so do not install it in the same environment as `discord.py`.

## License

[MIT](https://github.com/Namnarak/SoSad/blob/main/LICENSE)

---

<!-- CYTECH_STAR_HISTORY:START -->

## Star History

<a href="https://github.com/Namnarak/SoSad/stargazers">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Namnarak/SoSad/refs/heads/main/assets/star-history-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Namnarak/SoSad/refs/heads/main/assets/star-history-light.svg" />
    <img alt="Star history for Namnarak/SoSad" src="https://raw.githubusercontent.com/Namnarak/SoSad/refs/heads/main/assets/star-history-light.svg" width="1100" />
  </picture>
</a>

<sub>Updated automatically from GitHub's dated stargazers. Only currently starred accounts are included.</sub>

<!-- CYTECH_STAR_HISTORY:END -->
