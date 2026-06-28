from ..base import DataType


class Range(DataType):
    name = 'range'

    def __init__(
        self,
        start=None,
        end=None,
        end_inclusive: bool = False,
        start_exclusive: bool = False,
    ):
        self._start = start
        self._end = end
        self._end_inclusive = end_inclusive
        self._start_exclusive = start_exclusive

    def sql(self) -> str:
        return type(self).to_surreal(self)

    @classmethod
    def to_surreal(cls, value) -> str:
        from ..utils import render_value

        start_part = render_value(value._start) if value._start is not None else ''
        end_part = render_value(value._end) if value._end is not None else ''
        op = '..=' if value._end_inclusive else '..'
        excl = '>' if value._start_exclusive else ''
        return f'{start_part}{excl}{op}{end_part}'

    @classmethod
    def to_python(cls, raw) -> 'Range':
        return raw
