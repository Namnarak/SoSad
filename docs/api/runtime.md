# Tasks, DI and errors

The parts that run around your commands.
{ .lead }

## Tasks

```text
task(interval, *, delay=0.0, once=False, autostart=True, name=None)
loop(interval, *, delay=0.0, name=None)
```

Times are in seconds. The default name is the function name.

`client.scheduler` methods: `start(name)`, `stop(name)`, `start_all()`,
`stop_all()`, `get_running(name)`. Properties: `registered_count`,
`running_count`.

## Dependency injection

`client.container` supplies command parameters by type.

| Method | Lifetime |
|---|---|
| `value(cls, instance)`, `register(cls, instance)` | The instance you pass |
| `singleton(cls)` | Created once, on first use |
| `factory(cls)` | Created each time |
| `has(cls)` | Returns whether `cls` is registered |

```python
import hikari
import sosad


class Clock:
    def now(self) -> str:
        return "12:00"


bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)
bot.container.singleton(Clock)


@sosad.slash_command("time", "Show the time")
async def show_time(ctx: sosad.InteractionContext, clock: Clock) -> None:
    await ctx.respond(clock.now())
```

## Errors

| Exception | Raised when | Extra attributes |
|---|---|---|
| `SoSadError` | Base class | |
| `CommandError` | A command fails | `ctx` |
| `CheckFailed` | A check fails | `ctx` |
| `RateLimited` | A cooldown blocks the call | `retry_after`, `ctx` |
| `CommandNotFound` | No handler matches | |
| `SyncError` | Command sync fails | |

Register a handler with `client.on_error(error_type, handler)`. The handler is
`async (error, ctx)`. The first matching handler wins, in registration order.

Without a handler, the user gets an ephemeral message. It shows the text for
`CheckFailed` and `RateLimited`, and a generic message for anything else.
