from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from ..base import Statement
from ..types import Expression
from ..utils import frozen_replace, render

type RemoveResource = Literal['namespace', 'database', 'user', 'access', 'event', 'field', 'index']
type RemoveFrom = Literal['namespace', 'database', 'table']


@dataclass(frozen=True, init=False)
class Remove(Statement):
    _resource: RemoveResource = field(default='')
    _name: Expression = field(default='')
    _if_exists: bool = field(default=False)
    _remove_from: RemoveFrom | None = field(default=None)
    _table_name: str | None = field(default=None)

    def __init__(self, resource: RemoveResource, name: Expression):
        object.__setattr__(self, '_resource', resource)
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_if_exists', False)
        object.__setattr__(self, '_remove_from', None)
        object.__setattr__(self, '_table_name', None)

    def if_exists(self, value: bool) -> Remove:
        return frozen_replace(self, _if_exists=value)

    def on(self, target: RemoveFrom, name: str | None = None) -> Remove:
        if target == 'table':
            assert name
        return frozen_replace(
            self,
            _remove_from=target,
            _table_name=name if target == 'table' else None,
        )

    def sql(self) -> str:
        parts = [f'REMOVE {self._resource.upper()}']
        if self._if_exists:
            parts.append('IF EXISTS')
        parts.append(render(self._name))
        if self._remove_from:
            parts.append(self._get_on_sql())
        return ' '.join(parts)

    def _get_on_sql(self) -> str:
        parts = [f'ON {self._remove_from.upper()}']
        if self._remove_from == 'table':
            parts.append(self._table_name)
        return ' '.join(parts)
