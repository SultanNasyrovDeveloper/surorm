from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ..clause.return_ import ReturnClause, ReturnMode
from ..clause.where import WhereClause
from ..orm.utils import get_table_name
from ..types import Expression
from ..utils import frozen_replace
from .base import Statement

if TYPE_CHECKING:
    from ..orm.models import Table


@dataclass(frozen=True, init=False)
class Delete(Statement):
    _target: Expression | type[Table] = field(default=None)
    _only: bool = field(default=False)
    _where_clause: WhereClause | None = field(default=None)
    _return_clause: ReturnClause | None = field(default=None)

    def __init__(self, target: Expression | type[Table], only: bool = False):
        object.__setattr__(self, '_target', target)
        object.__setattr__(self, '_only', only)
        object.__setattr__(self, '_where_clause', None)
        object.__setattr__(self, '_return_clause', None)

    def __str__(self) -> str:
        return self.sql()

    def where(self, *conditions) -> Delete:
        existing = self._where_clause.conditions if self._where_clause else ()
        return frozen_replace(self, _where_clause=WhereClause(*(existing + conditions)))

    def return_(self, mode: ReturnMode) -> Delete:
        return frozen_replace(self, _return_clause=ReturnClause(mode))

    def sql(self) -> str:
        parts = ['DELETE']
        if self._only:
            parts.append('ONLY')
        parts.append(get_table_name(self._target))
        if self._where_clause:
            parts.append(self._where_clause.sql())
        if self._return_clause:
            parts.append(self._return_clause.sql())
        return ' '.join(parts)
