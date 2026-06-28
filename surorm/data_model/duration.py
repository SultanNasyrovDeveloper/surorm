import datetime as _datetime
import re as _re
from typing import Any

from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema

from ..base import DataType

_DURATION_UNITS = [
    ('w', 7 * 24 * 3600),
    ('d', 24 * 3600),
    ('h', 3600),
    ('m', 60),
    ('s', 1),
]
_DURATION_RE = _re.compile(r'(\d+)(ns|us|µs|ms|[wdhms]|y)')


class Duration(_datetime.timedelta, DataType):
    name = 'duration'

    def __new__(cls, value):
        value = cls.validate(value)
        return _datetime.timedelta.__new__(cls, value.days, value.seconds, value.microseconds)

    @classmethod
    def validate(cls, value) -> _datetime.timedelta:
        if isinstance(value, _datetime.timedelta):
            return value
        if isinstance(value, str):
            return cls._parse_duration_string(value)
        raise ValueError(f'Cannot convert {type(value).__name__} to Duration')

    @classmethod
    def _parse_duration_string(cls, s: str) -> _datetime.timedelta:
        total_seconds = 0
        total_microseconds = 0
        for match in _DURATION_RE.finditer(s):
            amount = int(match.group(1))
            unit = match.group(2)
            if unit == 'y':
                total_seconds += amount * 365 * 24 * 3600
            elif unit == 'w':
                total_seconds += amount * 7 * 24 * 3600
            elif unit == 'd':
                total_seconds += amount * 24 * 3600
            elif unit == 'h':
                total_seconds += amount * 3600
            elif unit == 'm':
                total_seconds += amount * 60
            elif unit == 's':
                total_seconds += amount
            elif unit == 'ms':
                total_microseconds += amount * 1000
            elif unit in ('us', 'µs'):
                total_microseconds += amount
            elif unit == 'ns':
                pass  # nanoseconds below timedelta precision
        return _datetime.timedelta(seconds=total_seconds, microseconds=total_microseconds)

    @classmethod
    def to_surreal(cls, value) -> str:
        total = int(value.total_seconds())
        parts = []
        for suffix, secs in _DURATION_UNITS:
            if total >= secs:
                count, total = divmod(total, secs)
                parts.append(f'{count}{suffix}')
        microseconds = value.microseconds % 1_000_000 if isinstance(value, _datetime.timedelta) else 0
        if microseconds:
            parts.append(f'{microseconds}us')
        return ''.join(parts) if parts else '0s'

    @classmethod
    def to_python(cls, raw) -> 'Duration':
        if isinstance(raw, _datetime.timedelta):
            return cls(raw)
        return cls(str(raw))

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: GetCoreSchemaHandler):
        return core_schema.no_info_plain_validator_function(
            lambda v: cls(v) if not isinstance(v, cls) else v,
        )
