import uuid as _uuid

from ..base import DataType


class UUID(str, DataType):
    name = 'uuid'

    def __new__(cls, value):
        value = cls.validate(value)
        return str.__new__(cls, value)

    @classmethod
    def validate(cls, value) -> str:
        return str(_uuid.UUID(str(value)))

    @classmethod
    def to_surreal(cls, value) -> str:
        return f'u"{value}"'

    @classmethod
    def to_python(cls, raw) -> 'UUID':
        s = str(raw).strip('u"')
        return cls(s)
