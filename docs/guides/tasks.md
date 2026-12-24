# Background Tasks

```python
import sosad


@sosad.task(interval=300, delay=10, name="cleanup")
async def cleanup() -> None:
    print("cleaning")
```

| Argument | Default | Meaning |
|---|---|---|
| `interval` | required | **Seconds** between the end of one run and the next |
| `delay` | `0` | Seconds before the first run |
| `once` | `False` | Run a single time |
| `autostart` | `True` | Start with the bot |
| `name` | function name | Used to start/stop the task |

`sosad.loop(interval, delay=, name=)` is an alias for a repeating task. Handlers
take no arguments. There is no cron or time-of-day scheduling in the native API.

## Controlling tasks

```python
bot.scheduler.start("cleanup")
bot.scheduler.stop("cleanup")
bot.scheduler.stop_all()
```

An exception is logged and the task continues at the next interval. To react to
errors, set `cleanup.error_handler` to an async function with no arguments.

!!! failure "Crash when combined with plugins"
    If any plugin file is loaded **and** any autostart task exists, `run()` raises
    `RuntimeError: There is no current event loop`. See
    [Known limitations](limitations.md).
