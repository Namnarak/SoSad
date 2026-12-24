# Dependency Injection

Slash command parameters whose annotation is not an [option type](commands.md#option-types)
are resolved from `bot.container`.

!!! warning
    Injection fails in any module that uses `from __future__ import annotations`:
    the command raises `AttributeError` when invoked. Remove that import from
    command modules that use DI.

```python
import hikari
import sosad


class Database:
    async def count_users(self) -> int:
        return 0


bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)
bot.container.value(Database, Database())


@sosad.slash_command("users", "Count users")
async def users(ctx: sosad.InteractionContext, db: Database) -> None:
    await ctx.respond(str(await db.count_users()))
```

`db: Database = sosad.inject()` behaves the same; `inject()` takes no arguments
and only marks the default.

## Registering

| Call | Lifetime |
|---|---|
| `container.value(Type, instance)` | The given instance (`register` is an alias) |
| `container.singleton(Class)` | Created once, on first use |
| `container.factory(Class)` | New instance on every resolve |

`singleton` and `factory` also work as class decorators. Both take a **class**, not
a factory function. Constructor parameters with annotations are resolved
recursively. An unregistered class is instantiated directly if possible.

```python
from sosad import Container

container = Container()


@container.singleton
class Settings:
    pass


@container.factory
class Session:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
```

If a type cannot be resolved, the parameter is omitted (logged at debug level) and
the call fails with `TypeError` unless it has a default.

## Per-request scope

Each interaction gets a `ScopeManager` with `set(type, instance)`,
`resolve(type)`, `has(type)` and `cleanup()`. Scoped values are keyed by **type**
and take priority over the container. Set them from
[middleware](middleware.md#providing-values-to-handlers).
