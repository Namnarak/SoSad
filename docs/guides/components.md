# Components

Add buttons, select menus, modals and pages to messages.
{ .lead }

## Buttons and selects with a view

```python
import hikari
import sosad


@sosad.slash_command("menu", "Buttons and a select")
async def menu(ctx: sosad.InteractionContext) -> None:
    async def clicked(c: sosad.InteractionContext) -> None:
        await c.respond("Clicked", ephemeral=True)

    async def picked(c: sosad.InteractionContext) -> None:
        await c.respond(f"Picked {c.interaction.values[0]}", ephemeral=True)

    view = sosad.View()
    view.button(custom_id="go", label="Go", style=hikari.ButtonStyle.SUCCESS).on_click(clicked)
    view.button(label="Docs", style=hikari.ButtonStyle.LINK, url="https://docs.hikari-py.dev")
    choice = view.select(custom_id="pick", placeholder="Pick one")
    choice.add_option("Option A", "a").add_option("Option B", "b")
    choice.on_select(picked)

    await ctx.respond("Choose:").components(view)
```

!!! important "Handler context"
    Button and select handlers receive an **`InteractionContext`**. Read the id and
    values from `ctx.interaction.custom_id` and `ctx.interaction.values`.

Up to 5 buttons per row; each select takes its own row. Handlers are registered
when the message is sent and are keyed by `custom_id`, so two messages with the
same `custom_id` share the latest handler.

## Fixed handlers

For messages that must keep working after a restart, register handlers at import
time with a fixed `custom_id`:

```python
import sosad


@sosad.components.button("close_ticket")
async def close_ticket(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Closed", ephemeral=True)


@sosad.components.select("color")
async def color(ctx: sosad.InteractionContext) -> None:
    await ctx.respond(ctx.interaction.values[0])


@sosad.slash_command("ticket", "Open a ticket")
async def ticket(ctx: sosad.InteractionContext) -> None:
    view = sosad.View()
    view.button(custom_id="close_ticket", label="Close")
    await ctx.respond("Ticket open").components(view)
```

## Modals

```python
import hikari
import sosad


async def submitted(ctx: sosad.ComponentContext) -> None:
    values = {
        item.custom_id: item.value
        for row in ctx.interaction.components
        for item in row.components
    }
    await ctx.respond().content(f"Thanks: {values['message']}").ephemeral()


@sosad.slash_command("feedback", "Send feedback")
async def feedback(ctx: sosad.InteractionContext) -> None:
    modal = sosad.Modal(title="Feedback", on_submit=submitted)
    modal.text_input("message", label="Message", style=hikari.TextInputStyle.PARAGRAPH)
    await ctx.respond().modal(modal)
```

`text_input` accepts `label`, `style`, `placeholder`, `default`, `required`,
`min_length` and `max_length`. `@sosad.components.modal("fixed_id")` registers a
handler for a modal created with `custom_id="fixed_id"`.

## `PersistentView`

A view with a timeout (default 180 s) whose component IDs are namespaced per
instance.

```python
import sosad
from sosad.components import PersistentView


@sosad.slash_command("confirm", "Ask for confirmation")
async def confirm(ctx: sosad.InteractionContext) -> None:
    view = PersistentView(timeout=60)
    view.button(custom_id="yes", label="Yes")

    @view.on_click("yes")
    async def yes(c: sosad.InteractionContext) -> None:
        await c.respond("Confirmed")

    await ctx.respond("Sure?").components(view)
```

!!! warning "Not restored after restart"
    `FileViewStorage` saves the layout to disk, but nothing loads it back or
    reattaches handlers. After a restart these buttons do nothing. Also, the
    timeout does not remove handlers that were already registered.

## Paginator

```python
import sosad


@sosad.slash_command("pages", "Paginated text")
async def pages(ctx: sosad.InteractionContext) -> None:
    pager = sosad.Paginator(["Page one", "Page two", "Page three"], timeout=60)
    await ctx.respond(pager.current_page).components(pager)
```

Pages may be strings or `hikari.Embed` objects; `renderer=` converts other data.
Options: `show_first_last=True`, `show_stop=False`. Navigation is wired
automatically. **Each click currently sends a new message** instead of editing the
original.
