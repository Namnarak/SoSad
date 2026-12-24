# Plugins

A plugin is a Python file. Decorators register commands when it is imported; an
optional `setup(client)` function receives the client.

```python
# plugins/greetings.py
import sosad


@sosad.slash_command("hello", "Say hello")
async def hello(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Hello from a plugin")


def setup(client) -> None:  # may also be async
    pass


def on_unload(client) -> None:  # optional
    pass
```

## Loading

- `./plugins/*.py` (relative to the working directory) is loaded automatically.
  Disable with `auto_discover_plugins=False`.
- `bot.load_plugins("extra_dir", "one_file.py")` before `run()`.
- Files starting with `_` are skipped. A plugin that fails to import is logged and
  skipped.

`sosad.PluginManager(client)` offers `load`, `unload`, `reload`, `load_all` and
`loaded`. Unloading calls `on_unload` but does **not** remove the commands,
listeners or tasks the file registered.

Class-based plugins with decorated methods are not supported in the native API. For
cog-style classes use the [compatibility layer](migration.md#cogs-and-extensions).

!!! failure
    Loading plugins together with `@sosad.task` currently crashes on startup. See
    [Known limitations](limitations.md).
