# REST Mode and REST Client

Receive interactions over HTTP, or call the Discord API directly.
{ .lead }

Two different classes, with similar names:

| Class | Purpose |
|---|---|
| `sosad.RestBot` | A bot that receives interactions over HTTP |
| `sosad.RESTClient` | A small client for calling the Discord API |

## `sosad.RestBot`

```python
import sosad

bot = sosad.RestBot(token="TOKEN", public_key="PUBLIC_KEY")


@sosad.slash_command("ping", "Pong!")
async def ping(ctx: sosad.InteractionContext) -> None:
    await ctx.respond("Pong!")


bot.run(host="0.0.0.0", port=8080)
```

Set the *Interactions Endpoint URL* in the Developer Portal to your public HTTPS
address.

| Argument | Default | Meaning |
|---|---|---|
| `server` | `"hikari"` | `"hikari"` uses `hikari.RESTBot` (path `/`); `"custom"` uses aiohttp (path `/interactions`) |
| `sync_commands` | `True` | Sync **global** commands on start |

`run()` also accepts `path`, `ssl_context`, `backlog`, `shutdown_timeout`,
`socket`, `reuse_address` and `reuse_port`. It is a long-running server: there is
no request handler for serverless platforms such as AWS Lambda or Cloudflare
Workers. Events, prefix commands and the gateway cache are unavailable.

## `sosad.RESTClient`

```python
import asyncio

import sosad


async def main() -> None:
    async with sosad.RESTClient(token="TOKEN") as api:
        response = await api.create_message("CHANNEL_ID", content="Hello")
        if not response.ok:
            print(response.status, response.error)


asyncio.run(main())
```

Every method returns a `RESTResponse` (`status`, `headers`, `data`, `error`,
`ok`, `rate_limited`). IDs are strings.

| Area | Methods |
|---|---|
| Channels | `get_channel`, `modify_channel`, `delete_channel` |
| Messages | `get_messages`, `create_message`, `edit_message`, `delete_message`, `bulk_delete_messages` |
| Guilds and webhooks | `get_guild`, `create_webhook` |
| Global commands | `get_global_commands`, `create_global_command`, `edit_global_command`, `delete_global_command`, `bulk_overwrite_global_commands` |
| Guild commands | `get_guild_commands`, `bulk_overwrite_guild_commands` |
| Interactions | `create_interaction_response`, `edit_interaction_response`, `create_followup_message` |

It tracks rate limit headers and waits before using an exhausted route. A `429`
response is **not retried**: it waits, then returns the error to you.
