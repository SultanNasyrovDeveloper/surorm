from __future__ import annotations

from typing import Any, Callable, Literal

from pydantic import Field as BaseField
from pydantic.fields import FieldInfo

from .computed import ComputedMeta


def Field(  # noqa: N802
    *args: Any,
    computed: Callable[[type], Any] | None = None,
    computed_in: Literal['orm', 'surreal'] | None = 'orm',
    **kwargs: Any,
) -> FieldInfo:
    assert computed_in
    field_info = BaseField(*args, **kwargs)
    if computed is not None:
        field_info.metadata = [*field_info.metadata, ComputedMeta(computed, computed_in)]
    return field_info
