# Checks & Cooldowns

Limit who can run a command, and how often.
{ .lead }

## Checks

Checks are **factories**: call them, and pass the result to `@sosad.check`.

```python
import hikari
import sosad

OWNER_ID = hikari.Snowflake(123456789012345678)


@sosad.slash_command("admin", "Owner only")
@sosad.check(sosad.guild_only(), sosad.is_owner(OWNER_ID))
async def admin(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Welcome")


@sosad.slash_command("kick", "Kick members")
@sosad.check(sosad.requires_permissions(hikari.Permissions.KICK_MEMBERS))
async def kick(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Allowed")
```

| Check | Passes when |
|---|---|
| `is_owner(*user_ids)` | Author is in the list. **With no IDs it always fails.** |
| `guild_only()` / `in_guild()` | Used in a server |
| `dm_only()` | Used in a DM |
| `has_role(*role_ids)` | Member has any of the roles |
| `requires_permissions(*perms)` | Member has **all** the permissions |
| `has_permissions(perm)` | Member has the permission. **Only the first argument is checked.** |
| `bot_has_permissions(perm)` | Currently raises an error; do not use |

Administrators are not treated specially beyond the permissions Discord reports.

### Custom checks

```python
import sosad

PREMIUM = {123456789012345678}


async def premium(ctx: sosad.InteractionContext) -> sosad.CheckResult:
    if ctx.author.id in PREMIUM:
        return sosad.CheckResult.ok()
    return sosad.CheckResult.fail("Premium only")


@sosad.slash_command("vip", "Premium feature")
@sosad.check(premium)
async def vip(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Hello")
```

A failed check raises `sosad.CheckFailed`.

## Cooldowns

```python
import sosad


@sosad.slash_command("work", "Earn coins")
@sosad.cooldown(1, 60, sosad.BucketScope.USER, retry_after_message="Try again later")
async def work(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("+10")
```

`cooldown(rate, period_seconds, bucket, retry_after_message=None)` allows `rate`
uses per sliding window.

| Bucket | Shared by |
|---|---|
| `USER` | The user, everywhere |
| `MEMBER` | The user in one server |
| `CHANNEL` | Everyone in a channel |
| `GUILD` | Everyone in a server (per user in DMs) |
| `ROLE` | Not implemented; behaves as `USER` |

Exceeding it raises `sosad.RateLimited` with `retry_after` (seconds). The message
is used as written (no placeholders). State is in memory and resets on restart.
Cooldowns are keyed by command name, so same-named subcommands in different groups
share a bucket.
