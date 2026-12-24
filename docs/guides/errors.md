# Error Handling

Handle failed checks, cooldowns and exceptions.
{ .lead }

Errors from slash command checks, cooldowns and handlers go to the error pipeline.

```python
import hikari
import sosad

bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)


@bot.on_error(sosad.RateLimited)
async def cooled(error: sosad.RateLimited, ctx: sosad.InteractionContext) -> None:
    await ctx.respond(f"Wait {error.retry_after:.0f}s", ephemeral=True)


@bot.on_error(Exception)
async def fallback(error: Exception, ctx: sosad.InteractionContext) -> None:
    print(repr(error))
    await ctx.respond("Something went wrong", ephemeral=True)
```

Note the argument order: `(error, ctx)`. The **first registered** matching handler
wins, so register specific types before `Exception`.

Without a matching handler the default replies ephemerally with the message for
`CheckFailed` / `RateLimited`, or "An unexpected error occurred." **without logging
the exception**. Register an `Exception` handler to see errors. If you already
responded or deferred, use `ctx.edit_response()` or
`ctx.interaction.execute()` instead of `respond()`.

| Exception | Raised when |
|---|---|
| `SoSadError` | Base class |
| `CommandError` | Base for command errors (`.ctx`) |
| `CheckFailed` | A check failed |
| `RateLimited` | Cooldown exceeded (`.retry_after`) |
| `CommandNotFound`, `SyncError` | Defined, not currently raised by the framework |

Component, modal and prefix handler errors are only logged.
