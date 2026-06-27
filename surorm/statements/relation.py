from __future__ import annotations

from dataclasses import dataclass, field

from ..base import Statement
from ..clause.return_ import ReturnClause, ReturnMode
from ..types import Expression
from ..utils import frozen_replace, render


@dataclass(frozen=True, init=False)
class Relate(Statement):
    _relation: str = field(default='')
    _from: tuple = field(default=())
    _to: tuple = field(default=())
    _return_clause: ReturnClause | None = field(default=None)

    def __init__(self, name: str):
        object.__setattr__(self, '_relation', name)
        object.__setattr__(self, '_from', ())
        object.__setattr__(self, '_to', ())
        object.__setattr__(self, '_return_clause', None)

    def __str__(self) -> str:
        return self.sql()

    def from_(self, *records: Expression) -> Relate:
        return frozen_replace(self, _from=records)

    def to(self, *records: Expression) -> Relate:
        return frozen_replace(self, _to=records)

    def return_(self, mode: ReturnMode) -> Relate:
        return frozen_replace(self, _return_clause=ReturnClause(mode))

    def sql(self) -> str:
        path = f'{self._render_records(self._from)}->{self._relation}->{self._render_records(self._to)}'
        parts = ['RELATE', path]
        if self._return_clause:
            parts.append(self._return_clause.sql())
        return ' '.join(parts)

    def _render_records(self, records: tuple) -> str:
        if len(records) == 1:
            return render(records[0])
        return f'[{",".join(map(render, records))}]'
