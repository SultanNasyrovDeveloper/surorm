from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

from ..base import DataType


def _is_pydantic_type(t) -> bool:
    """True if pydantic can build a core schema for t natively or via __get_pydantic_core_schema__."""
    return hasattr(t, '__get_pydantic_core_schema__') or (
        isinstance(t, type) and issubclass(t, (str, int, float, bool, bytes, dict, list, set))
    )


def _make_array_subclass(item_type):
    """Return a parameterized Array subclass for item_type."""

    def _to_surreal(cls, value) -> str:
        if hasattr(item_type, 'to_surreal'):
            return f'[{", ".join(item_type.to_surreal(v) for v in value)}]'
        from ..utils import render_value

        return f'[{", ".join(render_value(v) for v in value)}]'

    def _to_python(cls, raw):
        if hasattr(item_type, 'to_python'):
            return cls(item_type.to_python(v) for v in raw)
        return cls(raw)

    def _get_pydantic_core_schema(cls, source_type, handler: GetCoreSchemaHandler):
        item_schema = handler(item_type) if _is_pydantic_type(item_type) else core_schema.any_schema()
        return core_schema.no_info_wrap_validator_function(
            lambda v, nxt: cls(nxt(v)),
            core_schema.list_schema(items_schema=item_schema),
        )

    schema_name = getattr(item_type, 'name', None)
    sub = type(
        f'Array[{getattr(item_type, "__name__", str(item_type))}]',
        (Array,),
        {
            '_item_type': item_type,
            '_schema_name': f'array<{schema_name}>' if schema_name else 'array',
            'to_surreal': classmethod(_to_surreal),
            'to_python': classmethod(_to_python),
            '__get_pydantic_core_schema__': classmethod(_get_pydantic_core_schema),
        },
    )
    return sub


class Array(list, DataType):
    name = 'array'
    _item_type = None
    _schema_name = 'array'

    def __class_getitem__(cls, item_type):
        return _make_array_subclass(item_type)

    @classmethod
    def to_surreal(cls, value) -> str:
        from ..utils import render_value

        return f'[{", ".join(render_value(v) for v in value)}]'

    @classmethod
    def to_python(cls, raw):
        return cls(raw)

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
        return core_schema.no_info_wrap_validator_function(
            lambda v, nxt: cls(nxt(v)),
            core_schema.list_schema(),
        )
