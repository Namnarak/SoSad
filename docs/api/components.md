# Components API

## `sosad.View`

```text
View()
view.button(*, custom_id=None, label=None, style=hikari.ButtonStyle.SECONDARY,
            emoji=None, disabled=False, url=None)           # -> ButtonBuilder
view.select(*, custom_id=None, placeholder=None,
            min_values=1, max_values=1)                     # -> SelectBuilder
```

`ButtonBuilder`: `set_custom_id`, `set_label`, `set_style`, `set_emoji`,
`set_disabled`, `set_url`, `set_row`, `on_click(handler)`.

`SelectBuilder`: `set_custom_id`, `set_placeholder`, `set_min_values`,
`set_max_values`, `add_option(label, value, *, description=None)`,
`set_disabled`, `set_row`, `on_select(handler)`. Text selects only.

## Decorators (`sosad.components`)

```text
button(custom_id, *, label=None, style=..., emoji=None, disabled=False, row=None)
select(custom_id, *, select_type=..., placeholder=None, min_values=1,
       max_values=1, options=None, disabled=False, row=None)
modal(custom_id, *, title="Modal", components=None)
```

Only `custom_id` and the handler are used; the other arguments are stored as
metadata and do not draw anything.

## `sosad.Modal`

```text
Modal(*, title="Modal", custom_id=None, on_submit=None)
modal.text_input(custom_id, *, label="", style=..., placeholder=None,
                 default=None, required=True, min_length=None, max_length=None)
modal.on_submit(handler)
```

## `sosad.PersistentView`

`PersistentView(timeout=180.0)`: `button`, `select`, `on_click(id)`,
`on_select(id)`, `set_handler`, `is_expired()`, `await on_timeout()`, class methods
`cleanup_expired()` and `get_view(view_id)`.

## `sosad.Paginator`

```text
Paginator(pages, *, timeout=180.0, renderer=None, show_first_last=True,
          show_stop=False, auto_wire=True, page_range_size=None)
```

`current_page`, `current_page_data`, `total`, `can_prev`, `can_next`,
`next_page()`, `previous_page()`, `first_page()`, `last_page()`, `go_to_page(i)`
(zero-based).

## Storage (`sosad.components`)

`ViewStorage`, `InMemoryViewStorage`, `FileViewStorage(directory="views_data")`,
`set_view_storage`, `get_view_storage`.
