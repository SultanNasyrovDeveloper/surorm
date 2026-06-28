from ..base import DataType


class Object(dict, DataType):
    name = 'object'

    def __new__(cls, value=None):
        return dict.__new__(cls)

    def __init__(self, value=None):
        super().__init__(value or {})

    @classmethod
    def validate(cls, value) -> dict:
        if isinstance(value, dict):
            return value
        raise ValueError(f'Expected dict, got {type(value).__name__}')

    @classmethod
    def to_surreal(cls, value) -> str:
        from ..utils import render_value

        items = ', '.join(f'{k}: {render_value(v)}' for k, v in value.items())
        return f'{{ {items} }}'

    @classmethod
    def to_python(cls, raw) -> 'Object':
        return cls(raw)
