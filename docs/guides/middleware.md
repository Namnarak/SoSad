# Middleware

Run code before and after every slash command.
{ .lead }

Middleware wraps **slash command** execution. Components, modals, prefix commands
and events do not pass through it.

```python
import time

import hikari
import sosad


async def timing(ctx, next_fn, scope) -> None:
    start = time.monotonic()
    await next_fn(ctx, scope)
    print(ctx.interaction.command_name, time.monotonic() - start)


bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)
bot.use(timing)
```

Call `next_fn(ctx, scope)` to continue; return without calling it to stop the
command (respond first, or Discord shows "interaction failed"). Middleware runs in
registration order on the way in and reverse order on the way out. Add it before
`run()`.

!!! warning "Middleware does not see handler errors"
    Exceptions from checks, cooldowns and handlers are caught by the
    [error pipeline](errors.md) *inside* the middleware chain. A `try/except`
    around `next_fn` will not catch them.

## Built-in

- **Logging** is added automatically to every client. Do not add it again.
- **Metrics** is opt-in:

```python
import hikari
import sosad
from sosad.middleware import get_metrics, request_metrics, reset_metrics

bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)
bot.use(request_metrics)

data = get_metrics()
# {"total_requests": int, "total_errors": int,
#  "command_timings": {name: [seconds, ...]}}   # last 100 per command
```

Because of the behaviour above, `total_errors` does not count handler errors.

## Providing values to handlers

```python
class RequestId(str):
    pass


async def request_id(ctx, next_fn, scope) -> None:
    scope.set(RequestId, RequestId(ctx.interaction.id))
    await next_fn(ctx, scope)
```

A handler parameter annotated `rid: RequestId` then receives that value. See
[Dependency injection](di.md).
