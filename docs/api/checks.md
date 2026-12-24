# Checks and cooldowns

Decorators that decide whether a command runs.
{ .lead }

## `@sosad.check(*checks)`

Every check must pass. A failed check raises `CheckFailed`.

| Factory | Passes when |
|---|---|
| `guild_only()`, `in_guild()` | Used in a server |
| `dm_only()` | Used in a direct message |
| `requires_permissions(*perms)` | The member has all listed permissions |
| `has_permissions(*perms)` | The member has all listed permissions |
| `has_role(*role_ids)` | The member has any listed role |
| `is_owner(*user_ids)` | The author is listed. With no IDs it always fails |
| `bot_has_permissions(*perms)` | The bot has all listed permissions in the channel |

### Custom checks

A check is an async function that returns a `CheckResult`.

```python
import sosad
from sosad.checks.base import CheckResult


def weekdays_only():
    async def predicate(ctx: sosad.InteractionContext) -> CheckResult:
        if ctx.interaction.created_at.weekday() < 5:
            return CheckResult.ok()
        return CheckResult.fail("Weekdays only")

    return predicate


@sosad.slash_command("work", "Start work")
@sosad.check(weekdays_only())
async def work(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Started")
```

## `@sosad.cooldown`

```text
cooldown(rate, period, bucket=BucketScope.USER, *, retry_after_message=None)
```

| Argument | Meaning |
|---|---|
| `rate` | Uses allowed in the window |
| `period` | Window length in seconds |
| `bucket` | What shares the limit |
| `retry_after_message` | Text used instead of the default |

`BucketScope` values: `USER`, `GUILD`, `CHANNEL`, `MEMBER` (user and server),
`ROLE`. A blocked call raises `RateLimited`, with `retry_after` in seconds.
Cooldowns are kept in memory and reset on restart.
