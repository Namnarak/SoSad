# Quick Start

## Write the bot

Create `.env`:

```text
TOKEN=your-discord-bot-token
```

Create `bot.py`:

```python
import hikari
import sosad


class Config(sosad.Settings):
    token: str


bot = sosad.Client(token=Config().token, intents=hikari.Intents.ALL_UNPRIVILEGED)


@sosad.slash_command("greet", "Greet someone")
async def greet(ctx: sosad.InteractionContext, user: hikari.User) -> None:
    await ctx.respond(f"Hello {user.mention}!")


if __name__ == "__main__":
    bot.run()
```

Run it:

```bash
python bot.py
```

Commands are synced to Discord every time the bot starts. Global commands can take
a while to appear. To see changes immediately while developing, also sync them to
one test server:

```python
GUILD_ID = 123456789012345678
bot.guild_id = GUILD_ID

@sosad.slash_command("dev", "Test command", scopes=[hikari.Snowflake(GUILD_ID)])
async def dev(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Guild command")
```

Only commands whose `scopes` contain that guild ID are synced to the guild.

## Scaffold a project

```bash
sosad new mybot                       # gateway template
sosad new mybot --template rest       # also: components, minimal
```

`sosad init` is the same command. The default template creates `bot.py`, `.env`,
`.gitignore`, `pyproject.toml` and `plugins/`.

!!! failure "The scaffold does not start as generated"
    The `gateway` and `rest` templates combine a `plugins/` directory with a
    `@sosad.task`, which raises `RuntimeError: There is no current event loop` on
    startup. Delete the `@sosad.task` function (or the `plugins/` directory) from
    the generated project. The `components` template's paginator code is also
    broken. See [Known limitations](limitations.md).

## Next

[Commands](commands.md) · [Context](context.md) · [Components](components.md)
