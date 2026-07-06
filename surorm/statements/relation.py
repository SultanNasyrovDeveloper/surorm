from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..clause.content import ContentClause
from ..clause.return_ import ReturnClause, ReturnMode
from ..clause.set import SetClause
from ..types import Expression
from ..utils import frozen_replace, render
from .base import Statement


@dataclass(frozen=True, init=False)
class Relate(Statement):
    _relation: str = field(default='')
    _from: tuple = field(default=())
    _to: tuple = field(default=())
    _set_clause: SetClause | None = field(default=None)
    _content_clause: ContentClause | None = field(default=None)
    _return_clause: ReturnClause | None = field(default=None)

    def __init__(self, name: str):
        object.__setattr__(self, '_relation', name)
        object.__setattr__(self, '_from', ())
        object.__setattr__(self, '_to', ())
        object.__setattr__(self, '_set_clause', None)
        object.__setattr__(self, '_content_clause', None)
        object.__setattr__(self, '_return_clause', None)

    def __str__(self) -> str:
        return self.sql()

    def from_(self, *records: Expression) -> Relate:
        return frozen_replace(self, _from=records)

    def to(self, *records: Expression) -> Relate:
        return frozen_replace(self, _to=records)

    def set(self, **field_values: Any) -> Relate:
        return frozen_replace(self, _set_clause=SetClause(field_values), _content_clause=None)

    def content(self, data: dict) -> Relate:
        return frozen_replace(self, _content_clause=ContentClause(data), _set_clause=None)

    def return_(self, mode: ReturnMode) -> Relate:
        return frozen_replace(self, _return_clause=ReturnClause(mode))

    def sql(self) -> str:
        path = f'{self._render_records(self._from)}->{self._relation}->{self._render_records(self._to)}'
        parts = ['RELATE', path]
        if self._set_clause:
            parts.append(self._set_clause.sql())
        elif self._content_clause:
            parts.append(self._content_clause.sql())
        if self._return_clause:
            parts.append(self._return_clause.sql())
        return ' '.join(parts)

    def _render_records(self, records: tuple) -> str:
        if len(records) == 1:
            return render(records[0])
        return f'[{",".join(map(render, records))}]'
