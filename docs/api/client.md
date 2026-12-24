# Client API

## `sosad.Client`

```text
Client(*, token, intents, logs="INFO", banner=None,
       auto_discover_plugins=True, sync_commands=True, **hikari_kwargs)
```

Properties: `app`, `container`, `error_pipeline`, `registry`, `scheduler`,
`is_rest`, `bot`, `rest`, `prefix`, `prefix_registry`, `guild_id`,
`shard_count`, `shard_ids` (always `[0]`), `is_shard_aware`.

Methods: `run()`, `await close()`, `use(*middlewares)`,
`on_error(error_type, handler=None)`, `listen(event_type)`,
`load_plugins(*paths)`.

## `sosad.RestBot`

```text
RestBot(*, token, public_key=None, server="hikari", logs="INFO",
        banner="so sad", auto_discover_plugins=True, sync_commands=True,
        **hikari_kwargs)
```

Methods: `run(*, host=None, port=None, path=None, ssl_context=None, backlog=128,
shutdown_timeout=60.0, socket=None, reuse_address=None, reuse_port=None,
check_for_updates=True)`, plus `use`, `on_error`, `load_plugins`, `close`.

## `sosad.RESTClient`

```text
RESTClient(token, *, session=None, base_url="https://discord.com/api/v10")
```

Use as `async with`. Methods are listed in [REST](../guides/rest.md#sosadrestclient).
