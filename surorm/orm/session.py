from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..base import Statement


class Result:
    def __init__(self, raw_data: Any, model=None) -> None:
        self._raw = raw_data
        self._model = model

    def _records(self) -> list[dict]:
        if not self._raw:
            return []
        if isinstance(self._raw, list) and self._raw:
            first = self._raw[0]
            if isinstance(first, dict) and 'result' in first:
                return first['result'] or []
            return self._raw
        return []

    def all(self) -> list:
        records = self._records()
        if self._model and records:
            return [self._model.model_validate(r) for r in records]
        return records

    def first(self):
        items = self.all()
        return items[0] if items else None

    def dicts(self) -> list[dict]:
        return self._records()


class Session:
    def __init__(self, connection) -> None:
        self._connection = connection

    async def execute(self, stmt: 'Statement') -> Result:
        sql = stmt.sql()
        raw = await self._connection.query(sql)
        model = getattr(stmt, '_model', None)
        return Result(raw, model=model)

    async def raw_query(self, sql, variables: dict | None = None) -> Result:
        if hasattr(sql, 'sql'):
            sql = sql.sql()
        if variables:
            raw = await self._connection.query(sql, variables)
        else:
            raw = await self._connection.query(sql)
        return Result(raw)
