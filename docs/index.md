# SoSad

**A Discord framework built on [Hikari](https://github.com/hikari-py/hikari).**

SoSad adds decorator-based slash commands, checks, cooldowns, middleware,
dependency injection, components and a partial `discord.py` compatibility layer
on top of Hikari. These pages describe version **0.4.5**.

```python
import hikari
import sosad


class Config(sosad.Settings):
    token: str


bot = sosad.Client(token=Config().token, intents=hikari.Intents.ALL_UNPRIVILEGED)


@sosad.slash_command("ping", "Pong!")
async def ping(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Pong!")


bot.run()
```

!!! warning "Read before using in production"
    Some features are incomplete or behave differently from what their names
    suggest. In the `discord.py` compatibility layer, **slash commands currently
    fail when invoked** and permission checks are **not enforced**. See [Known limitations](guides/limitations.md).

[Get started](guides/installation.md){ .md-button .md-button--primary }
[View on GitHub](https://github.com/Namnarak/SoSad){ .md-button }

## What is included

| Feature | What it does | Guide |
|---|---|---|
| Gateway client | `sosad.Client`, wraps `hikari.GatewayBot` | [Client](guides/client.md) |
| REST bot | `sosad.RestBot`, receives interactions over HTTP | [REST](guides/rest.md) |
| Slash commands | Options from type hints, one level of subcommands | [Commands](guides/commands.md) |
| Prefix commands | `!name` messages in guild channels | [Commands](guides/commands.md#prefix-commands) |
| Checks and cooldowns | Built-in and custom checks, in-memory cooldowns | [Checks](guides/checks.md) |
| Middleware | Runs around slash commands | [Middleware](guides/middleware.md) |
| Dependency injection | Resolves handler parameters by type | [DI](guides/di.md) |
| Components | Buttons, select menus, modals, paginator | [Components](guides/components.md) |
| Background tasks | Fixed-interval tasks | [Tasks](guides/tasks.md) |
| Plugins | Python files with a `setup(client)` function | [Plugins](guides/plugins.md) |
| `discord.py` compatibility | A subset of the `discord.py` API | [Migration](guides/migration.md) |

## How it fits together

```text
Your commands, plugins, components
              │
SoSad: router → middleware → checks → cooldown → DI → handler
              │
Hikari: gateway connection, REST API, rate limiting
```

Rate limiting for normal gateway and REST bot calls is done by Hikari.
