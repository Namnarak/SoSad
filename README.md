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

Some features have limits (for example, persistent views are not restored after a
restart). Read [Known limitations](https://sosad.cytechteam.dev/guides/limitations/).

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
