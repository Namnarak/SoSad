# Client

`sosad.Client` connects over the gateway and owns commands, plugins and tasks.
{ .lead }

## `sosad.Client`

```python
sosad.Client(
    token=...,                      # str, required
    intents=...,                    # hikari.Intents, required
    logs="INFO",                    # log level
    banner=None,                    # banner package passed to hikari
    auto_discover_plugins=True,     # load ./plugins/*.py
    sync_commands=True,             # sync slash commands on start
    # any other keyword is passed to hikari.GatewayBot
)
```

| Member | Description |
|---|---|
| `run()` | Load plugins, start tasks and connect. Blocks. |
| `await close()` | Close the connection. |
| `use(*middlewares)` | Add [middleware](middleware.md). Call before `run()`. |
| `on_error(ErrorType, handler)` | Register an [error handler](errors.md). Also works as a decorator. |
| `listen(EventType)` | Decorator for a [Hikari event](events.md). The event type is required. |
| `load_plugins(*paths)` | Queue plugin files or directories for `run()`. |
| `prefix` | Prefix for text commands. Default `"!"`. |
| `guild_id` | If set, guild-scoped commands are also synced to this server. |
| `container` | [DI container](di.md). |
| `app` | Shared state: `set(type, value)`, `get(type)`, `has`, `remove`, `clear`. |
| `scheduler` | [Task scheduler](tasks.md). |
| `bot` | The `hikari.GatewayBot`. Raises `RuntimeError` before `run()`. |
| `rest` | `bot.rest`. Same restriction. |

## Example

```python
import hikari
import sosad

bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)
bot.prefix = "?"


@bot.listen(hikari.StartedEvent)
async def ready(event: hikari.StartedEvent) -> None:
    print(bot.bot.get_me())


@bot.on_error(sosad.CheckFailed)
async def on_check_failed(error: Exception, ctx: sosad.InteractionContext) -> None:
    await ctx.respond(str(error), ephemeral=True)


bot.run()
```

`run()` takes no arguments, so sharding options cannot currently be passed through
`Client`. Signal handling and shutdown are done by Hikari.

For the HTTP bot see [REST mode](rest.md).
