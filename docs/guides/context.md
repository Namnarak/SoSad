# Context

The object your handler receives, and how to reply with it.
{ .lead }

## `InteractionContext`

Passed to slash commands **and to button and select handlers**.

| Member | Description |
|---|---|
| `interaction` | The raw Hikari interaction |
| `client`, `app` | SoSad client and shared state |
| `author`, `guild_id`, `channel_id` | From the interaction |
| `voice_state` | Cached voice state (gateway only) |
| `options` | `{name: CommandInteractionOption}` |
| `get_option(name, default)` | Raw option value |
| `get_str(name)`, `get_int(name)`, `get_user(name)` | Typed helpers |
| `respond(content=None, *, ephemeral=False, embed=None)` | Returns a `ResponseBuilder` |
| `await defer(ephemeral=False)` | "Bot is thinking…" |
| `await edit_response(**kwargs)` | Edit the initial response |

### Responding

```python
import hikari
import sosad


@sosad.slash_command("demo", "Responses")
async def demo(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Hello", ephemeral=True)
```

An interaction accepts one initial response, within 3 seconds. For slow work,
defer and then **edit**:

```python
import sosad


@sosad.slash_command("slow", "Slow work")
async def slow(ctx: sosad.InteractionContext) -> None:
    await ctx.defer()
    await ctx.edit_response(content="Done")
```

Follow-up messages and deleting use Hikari directly:

```python
await ctx.interaction.execute("Another message")   # follow-up
await ctx.interaction.delete_initial_response()
```

## `ResponseBuilder`

Immutable: every method returns a new builder. It is sent when awaited (or with
`.send()`).

```python
import hikari
import sosad


@sosad.slash_command("card", "Embed example")
async def card(ctx: sosad.InteractionContext) -> None:
    embed = hikari.Embed(title="Title", description="Body")
    await ctx.respond().content("Look:").embed(embed).ephemeral()
```

Methods: `content`, `embed`, `embeds`, `file`, `files`, `components`, `modal`,
`ephemeral`, `flag`, `send`, `defer`.

## `ComponentContext`

Passed to **modal** handlers. It has `interaction`, `client`, `app`, `author`,
`guild_id`, `channel_id`, `custom_id`, `values` (empty for modals),
`component_type` and `respond()` (no arguments; returns a builder).

## `PrefixContext`

`message`, `client`, `command_name`, `args`, `author`, `guild_id`,
`channel_id`, `content`, `await send(content, embed=, embeds=)`,
`await reply(content)`.
