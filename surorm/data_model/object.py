from ..base import DataType


class Object(DataType):
    name = 'object'

    def __init__(self, value: dict, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._value = value

    def sql(self) -> str:
        from ..utils import render_value

        items = ', '.join(f'{k}: {render_value(v)}' for k, v in self._value.items())
        return f'{{ {items} }}'
