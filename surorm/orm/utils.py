from functools import singledispatch
from typing import Any

from ..base import Renderable
from ..utils import render


@singledispatch
def get_table_name(table: Any) -> str:
    raise TypeError(f'Unsupported type: {type(table)}')


@get_table_name.register(type)
def _(table: type) -> str:
    if hasattr(table, '__table__'):
        return table.__table__
    raise TypeError(f'Expected a Model class, got {table}')


@get_table_name.register(Renderable)
def _(table: Renderable) -> str:
    return render(table)


@get_table_name.register(int)
@get_table_name.register(float)
@get_table_name.register(str)
def _(table: int | float | str) -> str:
    return render(table)
