from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ..base import DataType
from ..orm.utils import get_table_name
from ..types import Expression, TableType
from ..utils import frozen_replace, render
from .base import Statement

if TYPE_CHECKING:
    from ..orm.models import Table


@dataclass(frozen=True, init=False)
class DefineNamespace(Statement):
    _name: Expression = field(default='')
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, name: Expression):
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def overwrite(self, value: bool) -> DefineNamespace:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineNamespace:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineNamespace:
        return frozen_replace(self, _comment=text)

    def sql(self) -> str:
        parts = ['DEFINE NAMESPACE']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(render(self._name))
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)


@dataclass(frozen=True, init=False)
class DefineDatabase(Statement):
    _name: Expression = field(default='')
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, name: Expression):
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def overwrite(self, value: bool) -> DefineDatabase:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineDatabase:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineDatabase:
        return frozen_replace(self, _comment=text)

    def sql(self) -> str:
        parts = ['DEFINE DATABASE']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(render(self._name))
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)


@dataclass(frozen=True, init=False)
class DefineTable(Statement):
    _table: str | type[Table] = field(default='')
    _schemafull: bool = field(default=False)
    _type: TableType = field(default='normal')
    _relation_from: Expression | None = field(default=None)
    _relation_to: Expression | None = field(default=None)
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, table: str | type[Table]):
        object.__setattr__(self, '_table', table)
        object.__setattr__(self, '_schemafull', False)
        object.__setattr__(self, '_type', 'normal')
        object.__setattr__(self, '_relation_from', None)
        object.__setattr__(self, '_relation_to', None)
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def schemafull(self, value: bool) -> DefineTable:
        return frozen_replace(self, _schemafull=value)

    def overwrite(self, value: bool) -> DefineTable:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineTable:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineTable:
        return frozen_replace(self, _comment=text)

    def type(
        self, table_type: TableType, from_: Expression | None = None, to: Expression | None = None
    ) -> DefineTable:
        if table_type == 'relation':
            assert from_ and to
            return frozen_replace(self, _type=table_type, _relation_from=from_, _relation_to=to)
        assert not from_ and not to
        return frozen_replace(self, _type=table_type)

    def sql(self) -> str:
        parts = ['DEFINE TABLE']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(get_table_name(self._table))
        parts.append('SCHEMAFULL' if self._schemafull else 'SCHEMALESS')
        parts.append(f'TYPE {self._type.upper()}')
        if self._type == 'relation':
            parts.append(f'FROM {self._relation_from} TO {self._relation_to}')
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)


@dataclass(frozen=True, init=False)
class DefineField(Statement):
    _name: Expression = field(default='')
    _type: type[DataType] | Expression = field(default=None)
    _table: str | type[Table] | None = field(default=None)
    _is_flexible: bool = field(default=False)
    _value: Expression | None = field(default=None)
    _default: Expression | None = field(default=None)
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, name: Expression, type_: type[DataType] | Expression):
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_type', type_)
        object.__setattr__(self, '_table', None)
        object.__setattr__(self, '_is_flexible', False)
        object.__setattr__(self, '_value', None)
        object.__setattr__(self, '_default', None)
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def on(self, table: str | type[Table]) -> DefineField:
        return frozen_replace(self, _table=table)

    def type(self, type_: type[DataType] | Expression, is_flexible: bool = False) -> DefineField:
        return frozen_replace(self, _type=type_, _is_flexible=is_flexible)

    def value(self, expression: Expression) -> DefineField:
        return frozen_replace(self, _value=expression)

    def default(self, expression: Expression) -> DefineField:
        return frozen_replace(self, _default=expression)

    def overwrite(self, value: bool) -> DefineField:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineField:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineField:
        return frozen_replace(self, _comment=text)

    def sql(self) -> str:
        assert self._table, 'You must call .on(table) before building this query.'
        type_name = self._type.name if isinstance(self._type, type) else render(self._type)
        parts = ['DEFINE FIELD']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(render(self._name))
        parts.append(f'ON TABLE {get_table_name(self._table)}')
        if self._is_flexible:
            parts.append('FLEXIBLE')
        parts.append(f'TYPE {type_name}')
        if self._value is not None:
            parts.append(f'VALUE {render(self._value)}')
        if self._default is not None:
            parts.append(f'DEFAULT {render(self._default)}')
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)


@dataclass(frozen=True, init=False)
class DefineIndex(Statement):
    _name: Expression = field(default='')
    _table: str | None = field(default=None)
    _columns: tuple = field(default=())
    _is_unique: bool = field(default=False)
    _is_search: bool = field(default=False)
    _search_analyzer: str | None = field(default=None)
    _ranking_algorithm: str | None = field(default=None)
    _is_highlighted: bool = field(default=False)
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, name: Expression):
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_table', None)
        object.__setattr__(self, '_columns', ())
        object.__setattr__(self, '_is_unique', False)
        object.__setattr__(self, '_is_search', False)
        object.__setattr__(self, '_search_analyzer', None)
        object.__setattr__(self, '_ranking_algorithm', None)
        object.__setattr__(self, '_is_highlighted', False)
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def on(self, table: str) -> DefineIndex:
        return frozen_replace(self, _table=table)

    def columns(self, *columns: str) -> DefineIndex:
        return frozen_replace(self, _columns=columns)

    def unique(self, value: bool = True) -> DefineIndex:
        return frozen_replace(self, _is_unique=value)

    def search(self, analyzer: str, ranking: str, is_highlighted: bool = False) -> DefineIndex:
        return frozen_replace(
            self,
            _is_search=True,
            _search_analyzer=analyzer,
            _ranking_algorithm=ranking,
            _is_highlighted=is_highlighted,
        )

    def overwrite(self, value: bool) -> DefineIndex:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineIndex:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineIndex:
        return frozen_replace(self, _comment=text)

    def sql(self) -> str:
        parts = ['DEFINE INDEX']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(render(self._name))
        parts.append(f'ON TABLE {self._table}')
        parts.append(f'COLUMNS {", ".join(self._columns)}')
        if self._is_unique:
            parts.append('UNIQUE')
        if self._is_search:
            parts.append(self._get_search_sql())
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)

    def _get_search_sql(self) -> str:
        parts = [f'SEARCH ANALYZER {self._search_analyzer} {self._ranking_algorithm}']
        if self._is_highlighted:
            parts.append('HIGHLIGHTS')
        return ' '.join(parts)


@dataclass(frozen=True, init=False)
class DefineAnalyzer(Statement):
    _name: Expression = field(default='')
    _tokenizers: tuple = field(default=())
    _filters: tuple = field(default=())
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, name: Expression):
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_tokenizers', ())
        object.__setattr__(self, '_filters', ())
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def tokenizers(self, *values: str) -> DefineAnalyzer:
        return frozen_replace(self, _tokenizers=values)

    def filters(self, *values: Expression) -> DefineAnalyzer:
        return frozen_replace(self, _filters=values)

    def overwrite(self, value: bool) -> DefineAnalyzer:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineAnalyzer:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineAnalyzer:
        return frozen_replace(self, _comment=text)

    def sql(self) -> str:
        parts = ['DEFINE ANALYZER']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(render(self._name))
        if self._tokenizers:
            parts.append(f'TOKENIZERS {", ".join(map(render, self._tokenizers))}')
        if self._filters:
            parts.append(f'FILTERS {", ".join(map(render, self._filters))}')
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)


@dataclass(frozen=True, init=False)
class DefineFunction(Statement):
    _name: Expression = field(default='')
    _body: Expression | None = field(default=None)
    _args: tuple = field(default=())
    _overwrite: bool = field(default=False)
    _if_not_exists: bool = field(default=False)
    _comment: str | None = field(default=None)

    def __init__(self, name: Expression):
        object.__setattr__(self, '_name', name)
        object.__setattr__(self, '_body', None)
        object.__setattr__(self, '_args', ())
        object.__setattr__(self, '_overwrite', False)
        object.__setattr__(self, '_if_not_exists', False)
        object.__setattr__(self, '_comment', None)

    def body(self, code: Expression) -> DefineFunction:
        return frozen_replace(self, _body=code)

    def args(self, *arguments: Expression) -> DefineFunction:
        return frozen_replace(self, _args=arguments)

    def overwrite(self, value: bool) -> DefineFunction:
        return frozen_replace(self, _overwrite=value)

    def if_not_exists(self, value: bool) -> DefineFunction:
        return frozen_replace(self, _if_not_exists=value)

    def comment(self, text: str) -> DefineFunction:
        return frozen_replace(self, _comment=text)

    def sql(self) -> str:
        parts = ['DEFINE FUNCTION']
        if self._overwrite:
            parts.append('OVERWRITE')
        if self._if_not_exists:
            parts.append('IF NOT EXISTS')
        parts.append(render(self._name))
        parts.append(f'({", ".join(map(render, self._args))})')
        parts.append(f'{{ {render(self._body)}; }}')
        if self._comment:
            parts.append(f'COMMENT {self._comment}')
        return ' '.join(parts)
