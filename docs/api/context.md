# Contexts and responses

What handlers receive, and how a reply is built.
{ .lead }

## `sosad.InteractionContext`

Passed to slash commands, and to button and select handlers. It is read-only.

### Properties

| Name | Type | Value |
|---|---|---|
| `interaction` | Hikari interaction | The raw interaction |
| `client` | `Client` or `RestBot` | The bot that received it |
| `author` | `hikari.User` | Who triggered it |
| `guild_id` | `Snowflake` or `None` | `None` in direct messages |
| `channel_id` | `Snowflake` | Channel of the interaction |
| `voice_state` | `VoiceState` or `None` | The author's cached voice state (gateway) |
| `options` | `dict` | Command options by name |

### Methods

| Method | Returns | What it does |
|---|---|---|
| `respond(content=None, *, ephemeral=False, embed=None)` | `ResponseBuilder` | Start the first reply. `await` it to send |
| `await defer(*, ephemeral=False)` | `None` | Acknowledge now, reply later |
| `await edit_response(**kwargs)` | `hikari.Message` | Edit the first reply |
| `get_option(name, default=...)` | value | Raises `KeyError` if missing and no default |
| `get_str(name)` | `str` | Raises `TypeError` for another type |
| `get_int(name)` | `int` | Raises `TypeError` for another type |
| `get_user(name)` | `hikari.User` | The resolved user for a user option |

Reply within three seconds, or call `defer()` first. After `defer()`, use
`edit_response()`.

## `sosad.ResponseBuilder`

Each method returns a new builder. `await` the builder, or call `send()`.

| Method | What it adds |
|---|---|
| `content(text)` | Message text |
| `embed(embed)`, `embeds(*embeds)` | Embeds |
| `file(file)`, `files(*files)` | Attachments |
| `components(*views)` | Views, paginators or Hikari rows |
| `modal(modal)` | Open a modal instead of sending a message |
| `ephemeral()` | Visible only to the author |
| `flag(flag)` | Any `hikari.MessageFlag` |

```python
import hikari
import sosad


@sosad.slash_command("report", "Show a report")
async def report(ctx: sosad.InteractionContext) -> None:
    await ctx.respond().embed(hikari.Embed(title="Report")).ephemeral()
```

## `sosad.ComponentContext`

Properties: `author`, `guild_id`, `channel_id`, `custom_id`, `values`,
`component_type`. Method: `respond()`.

Button and select handlers currently receive `InteractionContext`. Read
`ctx.interaction.custom_id` and `ctx.interaction.values` there.
