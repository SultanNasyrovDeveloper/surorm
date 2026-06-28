from ..base import DataType


class String(str, DataType):
    name = 'string'

    def __new__(cls, value):
        value = cls.validate(value)
        return str.__new__(cls, value)

    @classmethod
    def validate(cls, value) -> str:
        return str(value)

    @classmethod
    def to_surreal(cls, value) -> str:
        escaped = str(value).replace('\\', '\\\\').replace('"', '\\"')
        return f'"{escaped}"'

    @classmethod
    def to_python(cls, raw) -> 'String':
        return cls(raw)
