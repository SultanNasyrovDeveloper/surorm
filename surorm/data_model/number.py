import decimal as _decimal

from ..base import DataType


class Int(int, DataType):
    name = 'int'

    def __new__(cls, value):
        value = cls.validate(value)
        return int.__new__(cls, value)

    @classmethod
    def validate(cls, value) -> int:
        return int(value)

    @classmethod
    def to_surreal(cls, value) -> str:
        return str(int(value))

    @classmethod
    def to_python(cls, raw) -> 'Int':
        return cls(raw)


class Float(float, DataType):
    name = 'float'

    def __new__(cls, value):
        value = cls.validate(value)
        return float.__new__(cls, value)

    @classmethod
    def validate(cls, value) -> float:
        return float(value)

    @classmethod
    def to_surreal(cls, value) -> str:
        return repr(float(value))

    @classmethod
    def to_python(cls, raw) -> 'Float':
        return cls(raw)


class Decimal(_decimal.Decimal, DataType):
    name = 'decimal'

    def __new__(cls, value):
        value = cls.validate(value)
        return _decimal.Decimal.__new__(cls, value)

    @classmethod
    def validate(cls, value) -> _decimal.Decimal:
        return _decimal.Decimal(str(value))

    @classmethod
    def to_surreal(cls, value) -> str:
        return f'{_decimal.Decimal(str(value))}dec'

    @classmethod
    def to_python(cls, raw) -> 'Decimal':
        raw_str = str(raw).rstrip('dec').rstrip('DEC')
        return cls(raw_str)
