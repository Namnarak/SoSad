---
hide:
  - navigation
  - toc
---

# SoSad documentation

A Discord bot framework for Python, built on [Hikari](https://github.com/hikari-py/hikari). These pages describe version **0.4.6**.
{ .lead }

```bash
pip install -U sosad
```

[Get started](guides/quickstart.md){ .md-button .md-button--primary }
[API reference](api/client.md){ .md-button }

!!! warning "Upgrade from 0.4.5 or earlier"
    0.4.6 fixes serious bugs, including permission checks that were not enforced.
    See [Known limitations](guides/limitations.md#fixed-in-046).

## Browse

<div class="grid cards" markdown>

-   **Getting started**

    ---

    [Installation](guides/installation.md) · [Quick start](guides/quickstart.md) · [Migration](guides/migration.md)

-   **Commands**

    ---

    [Slash and prefix](guides/commands.md) · [Context](guides/context.md) · [Checks](guides/checks.md)

-   **Interaction**

    ---

    [Components](guides/components.md) · [Events](guides/events.md) · [Errors](guides/errors.md)

-   **Structure**

    ---

    [Plugins](guides/plugins.md) · [Dependency injection](guides/di.md) · [Middleware](guides/middleware.md)

-   **Running**

    ---

    [Client](guides/client.md) · [REST mode](guides/rest.md) · [Tasks](guides/tasks.md) · [Settings](guides/settings.md)

-   **Reference**

    ---

    [API](api/client.md) · [Architecture](guides/architecture.md) · [Limitations](guides/limitations.md)

</div>

## A complete bot

```python
import hikari
import sosad


class Config(sosad.Settings):
    token: str


bot = sosad.Client(token=Config().token, intents=hikari.Intents.ALL_UNPRIVILEGED)


@sosad.slash_command("ping", "Pong!")
async def ping(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Pong!")


bot.run()
```
