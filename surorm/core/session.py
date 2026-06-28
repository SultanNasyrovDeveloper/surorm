from __future__ import annotations

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, AsyncGenerator

from surrealdb import AsyncWsSurrealConnection

from ..base import Statement
from .result import Result

if TYPE_CHECKING:
    pass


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
        await self._connection.begin()
        try:
            yield self
            await self._connection.commit()
        except Exception:
            await self._connection.cancel()
            raise
