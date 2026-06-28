from ..base import DataType


class Bytes(bytes, DataType):
    name = 'bytes'

    def __new__(cls, value):
        value = cls.validate(value)
        return bytes.__new__(cls, value)

    @classmethod
    def validate(cls, value) -> bytes:
        if isinstance(value, bytes):
            return value
        if isinstance(value, str):
            return bytes.fromhex(value)
        return bytes(value)

    @classmethod
    def to_surreal(cls, value) -> str:
        return f'b"{bytes(value).hex().upper()}"'

    @classmethod
    def to_python(cls, raw) -> 'Bytes':
        if isinstance(raw, bytes):
            return cls(raw)
        if isinstance(raw, str):
            return cls(bytes.fromhex(raw))
        return cls(raw)
