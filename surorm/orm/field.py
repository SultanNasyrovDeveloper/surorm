from __future__ import annotations

from typing import Any, Callable, Literal

from pydantic import Field as BaseField
from pydantic.fields import FieldInfo

from .computed import ComputedMeta

_VALID_COMPUTED_IN = ('orm', 'surreal')


def Field(  # noqa: N802
    *args: Any,
    computed: Callable[[type], Any] | None = None,
    computed_in: Literal['orm', 'surreal'] | None = 'orm',
    **kwargs: Any,
) -> FieldInfo:
    if computed is not None:
        if computed_in not in _VALID_COMPUTED_IN:
            raise ValueError(
                "Field(computed=...) requires computed_in='orm' or computed_in='surreal', "
                f'got {computed_in!r}'
            )
        kwargs.setdefault('default', None)
    elif computed_in is not None:
        raise ValueError('Field(computed_in=...) requires computed=... to also be provided')

    field_info = BaseField(*args, **kwargs)
    if computed is not None:
        field_info.metadata = [*field_info.metadata, ComputedMeta(computed, computed_in)]
    return field_info
