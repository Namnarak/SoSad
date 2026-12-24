# Known Limitations

What does not work yet, and what to do instead.
{ .lead }

Behaviour found by reading the source; items marked ✔ were also reproduced by
running it.

## Fixed in the next release

- `str | None` options were dropped
- Combined `default_member_permissions` broke sync, and `nsfw` was not sent
- `has_permissions` and `bot_has_permissions` did not check as described
- The paginator sent a new message on each click, and the scaffold's copy crashed
- Bare `@bot.event` registered nothing
- Middleware could not see handler errors

## Fixed in 0.4.7

- `AllowedMentions.none()` raised `TypeError`
- `moderation` and `auto_moderation*` intents had no effect
- `tasks.loop(time=...)` ignored the time and looped without sleeping
- Handlers for unwired `on_*` events were silent; they now log a warning

## Fixed in 0.4.6

Upgrade with `pip install -U sosad`.

| Issue in 0.4.5 | Workaround on 0.4.5 |
|---|---|
| All compat slash commands raise `AttributeError` when invoked | Use `sosad.slash_command` |
| Compat permission and owner decorators are not enforced, including on `!` commands | Check inside the handler |
| Plugins + `@sosad.task` crashes on startup (also hits `sosad new`) | Use only one of the two |
| DI fails with `from __future__ import annotations` | Remove the import |

## Compat layer

| Issue | Workaround |
|---|---|
| Only `on_ready`, `on_message` and `on_interaction` are wired | Use `@sosad.listen` |
| `allowed_mentions` is ignored on slash command replies, which mention nobody | — |
| Many `discord.py` APIs are missing, including Components V2 | — |

## Commands and checks

| Issue | Workaround |
|---|---|
| No autocomplete (an empty list is returned) | — |

## Components and pipeline

| Issue | Workaround |
|---|---|
| ✔ Button/select handlers receive `InteractionContext`, not `ComponentContext` | Use `ctx.interaction` |
| Persistent views are not restored after restart | Use fixed handlers |
