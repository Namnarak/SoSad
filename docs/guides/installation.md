# Installation

Install the package and check that it imports.
{ .lead }

## Requirements

- Python **3.12 or newer**
- A bot token from the [Discord Developer Portal](https://discord.com/developers/applications)

## Install

=== "pip"

    ```bash
    pip install sosad
    ```

=== "uv"

    ```bash
    uv add sosad
    ```

=== "From source"

    ```bash
    git clone https://github.com/Namnarak/SoSad.git
    cd SoSad
    uv sync --extra dev
    ```

Installed dependencies: `hikari`, `pydantic`, `pydantic-settings`, `mkdocs` and
`mkdocs-material`.

## Verify

```bash
python -c "import sosad; print(sosad.__version__)"
```

!!! warning "Do not install next to discord.py"
    The `sosad` package also installs a top-level `discord` package (the
    compatibility shim). Installing `discord.py` in the same environment makes the
    two overwrite each other's files. Use one or the other.

## Privileged intents

`hikari.Intents.ALL_UNPRIVILEGED` does **not** include message content. Prefix
commands and reading `message.content` need the *Message Content Intent* enabled
in the Developer Portal and requested in code:

```python
import hikari

intents = hikari.Intents.ALL_UNPRIVILEGED | hikari.Intents.MESSAGE_CONTENT
```
