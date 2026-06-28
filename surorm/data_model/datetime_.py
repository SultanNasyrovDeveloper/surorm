import datetime as _datetime
from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

from ..base import DataType

_DATETIME_FORMAT = '%Y-%m-%dT%H:%M:%SZ'


class Datetime(_datetime.datetime, DataType):
    name = 'datetime'

    def __new__(cls, value):
        value = cls.validate(value)
        return _datetime.datetime.__new__(
            cls,
            value.year,
            value.month,
            value.day,
            value.hour,
            value.minute,
            value.second,
            value.microsecond,
            value.tzinfo,
        )

    @classmethod
    def validate(cls, value) -> _datetime.datetime:
        if isinstance(value, _datetime.datetime):
            return value
        if isinstance(value, str):
            value = value.rstrip('Z')
            return _datetime.datetime.fromisoformat(value).replace(tzinfo=_datetime.timezone.utc)
        raise ValueError(f'Cannot convert {type(value).__name__} to Datetime')

    @classmethod
    def to_surreal(cls, value) -> str:
        dt = _datetime.datetime(
            value.year,
            value.month,
            value.day,
            value.hour,
            value.minute,
            value.second,
            value.microsecond,
            value.tzinfo,
        )
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=_datetime.timezone.utc)
        utc = dt.astimezone(_datetime.timezone.utc)
        return f'd"{utc.strftime(_DATETIME_FORMAT)}"'

    @classmethod
    def to_python(cls, raw) -> 'Datetime':
        if isinstance(raw, _datetime.datetime):
            return cls(raw)
        return cls(str(raw))

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
        return core_schema.no_info_plain_validator_function(
            lambda v: cls(v) if not isinstance(v, cls) else v,
            serialization=core_schema.plain_serializer_function_ser_schema(str),
        )
