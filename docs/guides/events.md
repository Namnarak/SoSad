# Events

React to Discord events through Hikari.
{ .lead }

Events are Hikari events. Use the module decorator (gateway only):

```python
import hikari
import sosad


@sosad.listen(hikari.MemberCreateEvent)
async def on_join(event: hikari.MemberCreateEvent) -> None:
    print(f"{event.user} joined {event.guild_id}")
```

or the client method:

```python
import hikari
import sosad

bot = sosad.Client(token="TOKEN", intents=hikari.Intents.ALL_UNPRIVILEGED)


@bot.listen(hikari.StartedEvent)
async def ready(event: hikari.StartedEvent) -> None:
    print("Ready")
```

Both require the event type. Register before `run()`. Member events need the
privileged Server Members intent.

Exceptions in `sosad.listen` handlers are logged by SoSad. There is no custom
event type or priority system.

For `@bot.event` see [Migration](migration.md#events).
