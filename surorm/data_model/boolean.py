from ..base import DataType


class Boolean(int, DataType):
    # Extends int (bool's base) because Python 3.12+ disallows bool as a base with ABCMeta.
    # bool(Boolean(1)) is True; isinstance(Boolean(True), int) is True.
    name = 'bool'

    def __new__(cls, value):
        value = cls.validate(value)
        return int.__new__(cls, int(bool(value)))

    @classmethod
    def validate(cls, value) -> bool:
        return bool(value)

    @classmethod
    def to_surreal(cls, value) -> str:
        return 'true' if value else 'false'

    @classmethod
    def to_python(cls, raw) -> 'Boolean':
        if isinstance(raw, str):
            return cls(raw.lower() == 'true')
        return cls(raw)
