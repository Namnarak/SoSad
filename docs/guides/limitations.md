# Known Limitations (0.4.5)

Behaviour found by reading the source; items marked ✔ were also reproduced by
running it.

## Broken

| Issue | Workaround |
|---|---|
| ✔ All compat-layer slash commands raise `AttributeError` when invoked | Use `sosad.slash_command` |
| ✔ DI fails in modules using `from __future__ import annotations` | Remove the import |

## Security

| Issue | Workaround |
|---|---|
| ✔ Compat permission and owner decorators are not enforced | Use native checks or check inside the handler |
| `has_permissions` checks only its first argument | Use `requires_permissions` |

## Startup

| Issue | Workaround |
|---|---|
| ✔ Plugins + `@sosad.task` → `RuntimeError: There is no current event loop` | Use only one of the two, or start your own `asyncio` task from a `StartedEvent` listener |
| ✔ `sosad new` default template hits the crash above | Remove its `@sosad.task` |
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
