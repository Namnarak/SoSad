# Commands API

```text
slash_command(name, description, *, scopes=("global",),
              default_member_permissions=None, is_dm_only=False,
              is_guild_only=False, nsfw=False, option_descriptions=None)

command_group(name, description, *, scopes=("global",),
              default_member_permissions=None)

sub_command(group, name, description, *, parent_scopes=None,
            option_descriptions=None)

sosad.commands.prefix.prefix_command(name=None)

check(*checks)
cooldown(rate, period, bucket=BucketScope.USER, *, retry_after_message=None)
listen(event_type)
task(interval, *, delay=0.0, once=False, autostart=True, name=None)
loop(interval, *, delay=0.0, name=None)
inject()
```

`slash_command`, `sub_command` and `command_group` replace the function with a
metadata object. `parent_scopes` and a group's
`default_member_permissions` are not currently used during sync.
