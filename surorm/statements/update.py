from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from ..clause.content import ContentClause
from ..clause.merge import MergeClause
from ..clause.return_ import ReturnClause, ReturnMode
from ..clause.set import SetClause
from ..clause.where import WhereClause
from ..utils import frozen_replace
from .base import Statement

if TYPE_CHECKING:
    from ..orm.models import Table


@dataclass(frozen=True, init=False)
class Update(Statement):
    _target: str | type[Table] = field(default=None)
    _only: bool = field(default=False)
    _set_clause: SetClause | None = field(default=None)
    _content_clause: ContentClause | None = field(default=None)
    _merge_clause: MergeClause | None = field(default=None)
    _where_clause: WhereClause | None = field(default=None)
    _return_clause: ReturnClause | None = field(default=None)

    def __init__(self, target: str | type[Table], only: bool = False):
        object.__setattr__(self, '_target', target)
        object.__setattr__(self, '_only', only)
        object.__setattr__(self, '_set_clause', None)
        object.__setattr__(self, '_content_clause', None)
        object.__setattr__(self, '_merge_clause', None)
        object.__setattr__(self, '_where_clause', None)
        object.__setattr__(self, '_return_clause', None)

    def __str__(self) -> str:
        return self.sql()

    def set(self, **field_values: Any) -> Update:
        return frozen_replace(
            self,
            _set_clause=SetClause(field_values, target=self._target),
            _content_clause=None,
            _merge_clause=None,
        )

    def content(self, data: dict) -> Update:
        return frozen_replace(
            self,
            _content_clause=ContentClause(data, target=self._target),
            _set_clause=None,
            _merge_clause=None,
        )

    def merge(self, data: dict) -> Update:
        return frozen_replace(
            self,
            _merge_clause=MergeClause(data, target=self._target),
            _set_clause=None,
            _content_clause=None,
        )

    def where(self, *conditions) -> Update:
        existing = self._where_clause.conditions if self._where_clause else ()
        return frozen_replace(self, _where_clause=WhereClause(*(existing + conditions)))

    def return_(self, mode: ReturnMode) -> Update:
        return frozen_replace(self, _return_clause=ReturnClause(mode))

    def sql(self) -> str:
        parts = ['UPDATE']
        if self._only:
            parts.append('ONLY')
        table_name = self._target if isinstance(self._target, str) else self._target.__table__
        parts.append(table_name)
        if self._set_clause:
            parts.append(self._set_clause.sql())
        elif self._content_clause:
            parts.append(self._content_clause.sql())
        elif self._merge_clause:
            parts.append(self._merge_clause.sql())
        if self._where_clause:
            parts.append(self._where_clause.sql())
        if self._return_clause:
            parts.append(self._return_clause.sql())
        return ' '.join(parts)
