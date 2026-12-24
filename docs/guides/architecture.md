# Architecture

How a slash command travels from Discord to your function.
{ .lead }

## Slash command lifecycle

1. Hikari receives the interaction (gateway event or HTTP request).
2. `CommandRouter` finds the command in the registry. Unknown names are logged.
3. A new `InteractionContext` and `ScopeManager` are created.
4. Middleware runs: logging first, then yours in registration order.
5. Checks run, then the cooldown.
6. Options and dependencies are bound, and the handler runs.
7. Exceptions from steps 5–6 pass through middleware, then reach the error pipeline.

Buttons, selects and modals are looked up by `custom_id` and called directly, with
no middleware, checks, DI or error pipeline.

## Modules

| Module | Contents |
|---|---|
| `sosad.core` | `Client`, `RESTClient` (the bot), `Settings`, `App` |
| `sosad.commands` | Decorators, registry, router, executor, prefix, sync |
| `sosad.context` | `InteractionContext`, `ResponseBuilder` |
| `sosad.components` | Views, modals, paginator, storage |
| `sosad.checks`, `sosad.permissions`, `sosad.cooldowns` | Preconditions |
| `sosad.middleware`, `sosad.di`, `sosad.errors` | Pipeline |
| `sosad.events`, `sosad.tasks`, `sosad.plugins` | Runtime services |
| `sosad.api` | Low-level REST client |
| `sosad.compat` | `discord.py` compatibility |
| `sosad.cli` | `sosad new` / `sosad init` |

Commands, prefix commands, listeners, components and tasks are stored in
**process-wide registries**. Running two clients in one process shares them.
