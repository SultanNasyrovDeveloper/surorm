from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

from ..base import DataType, Renderable
from .record_id import RecordID


def _make_record_link_subclass(target_model):
    """Return a parameterized RecordLink subclass for target_model."""

    def _get_pydantic_core_schema(cls, source_type, handler: GetCoreSchemaHandler):
        record_id_schema = handler.generate_schema(RecordID)
        try:
            model_schema = handler.generate_schema(target_model)
        except Exception:
            model_schema = core_schema.any_schema()
        return core_schema.union_schema([record_id_schema, model_schema])

    sub = type(
        f'RecordLink[{getattr(target_model, "__name__", str(target_model))}]',
        (RecordLink,),
        {
            '_target': target_model,
            '__get_pydantic_core_schema__': classmethod(_get_pydantic_core_schema),
        },
    )
    return sub


class RecordLink(DataType):
    """Field type for a relation to another model. Holds RecordID at rest, full model after FETCH."""

    name = 'record'
    _target = None

    def __class_getitem__(cls, target_model):
        return _make_record_link_subclass(target_model)

    def sql(self) -> str:
        return type(self).to_surreal(self)

    @classmethod
    def to_surreal(cls, value) -> str:
        if isinstance(value, RecordID):
            return str(value)
        if isinstance(value, Renderable):
            return value.sql()
        return str(value)

    @classmethod
    def to_python(cls, raw):
        if isinstance(raw, RecordID):
            return raw
        if isinstance(raw, str):
            return RecordID.parse(raw)
        return raw

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
        return core_schema.no_info_plain_validator_function(
            lambda v: RecordID.to_python(v) if not isinstance(v, (RecordID, Renderable)) else v,
        )
