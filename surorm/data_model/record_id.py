from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

from ..base import DataType
from ..orm.utils import get_table_name


class RecordID(str, DataType):
    name = 'record'
    _table: str
    _id: str

    def __new__(cls, table: str, id_: str):
        table_name = get_table_name(table)
        instance = str.__new__(cls, f'{table_name}:{id_}')
        object.__setattr__(instance, '_table', table_name)
        object.__setattr__(instance, '_id', id_)
        return instance

    @property
    def table(self) -> str:
        return self._table

    @property
    def id_(self) -> str:
        return self._id

    @classmethod
    def parse(cls, raw: str) -> 'RecordID':
        table, id_ = raw.split(':', 1)
        return cls(table, id_)

    @classmethod
    def to_surreal(cls, value) -> str:
        return str(value)

    @classmethod
    def to_python(cls, raw) -> 'RecordID':
        if isinstance(raw, RecordID):
            return raw
        if isinstance(raw, str):
            return cls.parse(raw)
        if isinstance(raw, dict):
            tb = raw.get('tb', raw.get('table', ''))
            id_ = raw.get('id', '')
            if isinstance(id_, dict):
                id_ = str(id_)
            return cls(tb, str(id_))
        # SurrealDB SDK RecordID object
        if hasattr(raw, 'table') and hasattr(raw, 'id'):
            return cls(str(raw.table), str(raw.id))
        return cls.parse(str(raw))

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
        return core_schema.no_info_plain_validator_function(
            lambda v: cls.to_python(v) if not isinstance(v, cls) else v,
            serialization=core_schema.plain_serializer_function_ser_schema(str),
        )
