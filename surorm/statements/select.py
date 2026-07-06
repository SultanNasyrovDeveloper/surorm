from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

from ..clause.fetch import FetchClause
from ..clause.from_ import FromClause
from ..clause.group import GroupByClause
from ..clause.limit import LimitClause
from ..clause.order_by import OrderByClause
from ..clause.start import StartClause
from ..clause.where import WhereClause
from ..utils import frozen_replace, render
from .base import Statement

if TYPE_CHECKING:
    from ..orm.models import Table


@dataclass(frozen=True, init=False)
class Select(Statement):
    _columns: tuple = field(default=())
    _from_clause: FromClause | None = field(default=None)
    _where_clause: WhereClause | None = field(default=None)
    _order_by_clause: OrderByClause | None = field(default=None)
    _limit_clause: LimitClause | None = field(default=None)
    _start_clause: StartClause | None = field(default=None)
    _fetch_clause: FetchClause | None = field(default=None)
    _group_by_clause: GroupByClause | None = field(default=None)
    _model: type | None = field(default=None)

    def __init__(self, *columns, all_: bool = False):
        cols = ('*', *columns) if all_ else columns
        object.__setattr__(self, '_columns', cols)
        object.__setattr__(self, '_from_clause', None)
        object.__setattr__(self, '_group_by_clause', None)
        object.__setattr__(self, '_where_clause', None)
        object.__setattr__(self, '_order_by_clause', None)
        object.__setattr__(self, '_limit_clause', None)
        object.__setattr__(self, '_start_clause', None)
        object.__setattr__(self, '_fetch_clause', None)
        object.__setattr__(self, '_model', None)

    def __str__(self) -> str:
        return self.sql()

    def from_(self, table: type[Table] | str, only: bool = False) -> Select:
        model = table if (isinstance(table, type) and hasattr(table, '__table__')) else None
        name = table.__table__ if model else str(table)
        return frozen_replace(self, _from_clause=FromClause(name, only), _model=model)

    def where(self, *conditions) -> Select:
        existing = self._where_clause.conditions if self._where_clause else ()
        return frozen_replace(self, _where_clause=WhereClause(*(existing + conditions)))

    def limit(self, value: int) -> Select:
        return frozen_replace(self, _limit_clause=LimitClause(value))

    def start(self, value: int) -> Select:
        return frozen_replace(self, _start_clause=StartClause(value))

    def fetch(self, *columns) -> Select:
        return frozen_replace(self, _fetch_clause=FetchClause(*columns))

    def group_by(self, *columns, all_: bool = False) -> Select:
        total_columns = set(columns)
        is_all = False
        if self._group_by_clause:
            columns |= self._group_by_clause.columns
            is_all = any([all_, self._group_by_clause.all_])
        return frozen_replace(self, _group_by_clause=GroupByClause(*total_columns, all_=is_all))

    def order_by(self, *columns, direction: Literal['ASC', 'DESC'] = 'ASC') -> Select:
        return frozen_replace(self, _order_by_clause=OrderByClause(*columns, direction=direction))

    def sql(self) -> str:
        parts = ['SELECT', ', '.join(self._render_column(c) for c in self._columns)]
        if self._from_clause:
            parts.append(self._from_clause.sql())
        if self._where_clause:
            parts.append(self._where_clause.sql())
        if self._group_by_clause:
            parts.append(self._group_by_clause.sql())
        if self._order_by_clause:
            parts.append(self._order_by_clause.sql())
        if self._limit_clause:
            parts.append(self._limit_clause.sql())
        if self._start_clause:
            parts.append(self._start_clause.sql())
        if self._fetch_clause:
            parts.append(self._fetch_clause.sql())
        return ' '.join(parts)

    def _render_column(self, column) -> str:
        from ..orm.computed import ComputedColumn
        from .alias import Alias

        if isinstance(column, str) and column == '*':
            rendered = ['*']
            if self._model is not None:
                for descriptor in self._model.__computed_fields__.values():
                    if descriptor.computed_in == 'orm':
                        expr = descriptor._resolve(self._model)
                        rendered.append(Alias(descriptor.name, expr).sql())
            return ', '.join(rendered)
        if isinstance(column, ComputedColumn):
            return column.as_select_sql()
        return render(column)
