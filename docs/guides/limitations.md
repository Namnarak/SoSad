# Known Limitations

What does not work yet, and what to do instead.
{ .lead }

Behaviour found by reading the source; items marked ✔ were also reproduced by
running it.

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

## Permissions

| Issue | Workaround |
|---|---|
| Native `has_permissions` checks only its first argument | Use `requires_permissions` |

## Scaffold

| Issue | Workaround |
|---|---|
| The `components` template paginator uses attributes that do not exist | Use the [Paginator example](components.md#paginator) |

## Commands and checks

| Issue | Workaround |
|---|---|
| ✔ `X \| None` options are silently dropped | Use a plain type with a default |
| ✔ Combined `default_member_permissions` makes sync fail | Pass one flag |
| `nsfw=True` is not sent to Discord | Set it another way |
| `bot_has_permissions` reads an attribute Hikari members do not have | Write a custom check |
| No autocomplete (an empty list is returned) | — |

## Components and pipeline

| Issue | Workaround |
|---|---|
| ✔ Button/select handlers receive `InteractionContext`, not `ComponentContext` | Use `ctx.interaction` |
| ✔ Middleware cannot catch handler errors | Use `on_error` |
| ✔ Bare `@bot.event` registers nothing | Write `@bot.event()` |
| Persistent views are not restored after restart | Use fixed handlers |
| Paginator sends a new message on each click | — |
