from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from surrealdb import AsyncWsSurrealConnection

from ..statements.base import Statement
from .result import Result


class Session:
    def __init__(self, connection: AsyncWsSurrealConnection) -> None:
        self._connection = connection

    async def execute(self, stmt: Statement, vars: dict | None = None) -> Result:
        sql = stmt.sql()
        raw = await self._connection.query(sql, vars) if vars else await self._connection.query(sql)
        model = getattr(stmt, '_model', None)
        return Result(raw, model=model)

    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator['Session', None]:
        id_ = await self._connection.begin()
        try:
            yield self
            await self._connection.commit(id_)
        except Exception:
            await self._connection.cancel(id_)
            raise
