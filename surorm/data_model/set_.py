from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

from ..base import DataType
from .array import _is_pydantic_type


def _make_set_subclass(item_type):
    """Return a parameterized SurrealSet subclass for item_type."""

    def _to_surreal(cls, value) -> str:
        items = list(value)
        if not items:
            return '{,}'
        if len(items) == 1:
            rendered = item_type.to_surreal(items[0]) if hasattr(item_type, 'to_surreal') else str(items[0])
            return f'{{{rendered},}}'
        rendered_items = [
            item_type.to_surreal(v) if hasattr(item_type, 'to_surreal') else str(v) for v in items
        ]
        return '{' + ', '.join(rendered_items) + '}'

    def _to_python(cls, raw):
        if hasattr(item_type, 'to_python'):
            return cls(item_type.to_python(v) for v in raw)
        return cls(raw)

    def _get_pydantic_core_schema(cls, source_type, handler: GetCoreSchemaHandler):
        item_schema = handler(item_type) if _is_pydantic_type(item_type) else core_schema.any_schema()
        return core_schema.no_info_wrap_validator_function(
            lambda v, nxt: cls(nxt(v)),
            core_schema.set_schema(items_schema=item_schema),
        )

    schema_name = getattr(item_type, 'name', None)
    sub = type(
        f'Set[{getattr(item_type, "__name__", str(item_type))}]',
        (SurrealSet,),
        {
            '_item_type': item_type,
            '_schema_name': f'set<{schema_name}>' if schema_name else 'set',
            'to_surreal': classmethod(_to_surreal),
            'to_python': classmethod(_to_python),
            '__get_pydantic_core_schema__': classmethod(_get_pydantic_core_schema),
        },
    )
    return sub


class SurrealSet(set, DataType):
    name = 'set'
    _item_type = None
    _schema_name = 'set'

    def __class_getitem__(cls, item_type):
        return _make_set_subclass(item_type)

    @classmethod
    def to_surreal(cls, value) -> str:
        from ..utils import render_value

        items = list(value)
        if not items:
            return '{,}'
        if len(items) == 1:
            return f'{{{render_value(items[0])},}}'
        return '{' + ', '.join(render_value(v) for v in items) + '}'

    @classmethod
    def to_python(cls, raw):
        return cls(raw)

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
        return core_schema.no_info_wrap_validator_function(
            lambda v, nxt: cls(nxt(v)),
            core_schema.set_schema(),
        )


Set = SurrealSet
