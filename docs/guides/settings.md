# Settings

Read configuration from the environment and `.env`.
{ .lead }

`sosad.Settings` is a `pydantic-settings` `BaseSettings` that reads `.env` in the
working directory.

```python
import sosad


class Config(sosad.Settings):
    token: str
    prefix: str = "!"
    debug: bool = False


config = Config()
```

```text
TOKEN=your-token
PREFIX=?
DEBUG=true
```

Names are case-insensitive, unknown keys are ignored, and real environment
variables override `.env`. A missing required field raises a validation error.

To share one instance with commands:

```python
bot.container.value(Config, config)
```
