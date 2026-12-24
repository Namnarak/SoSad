"""Helpers for handler parameter annotations."""

from __future__ import annotations

import types
from typing import Any, Union, get_args, get_origin


def unwrap_optional(annotation: Any) -> tuple[Any, bool]:
    """Return ``(X, True)`` for ``X | None``, else ``(annotation, False)``."""
    if get_origin(annotation) in (Union, types.UnionType):
        args = get_args(annotation)
        rest = [arg for arg in args if arg is not type(None)]
        if len(rest) == 1 and len(rest) < len(args):
            return rest[0], True
    return annotation, False


__all__ = ["unwrap_optional"]
