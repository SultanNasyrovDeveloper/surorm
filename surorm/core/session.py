from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from surrealdb import AsyncWsSurrealConnection
from surrealdb.errors import parse_query_error

from ..statements.base import Statement
from .result import Result


class Session:
    def __init__(self, connection: AsyncWsSurrealConnection) -> None:
        self._connection = connection

    async def execute(self, stmt: Statement, variables: dict | None = None) -> Result:
        sql = stmt.sql()
        raw = await self._connection.query(sql, vars=variables)
        model = getattr(stmt, '_model', None)
        return Result(raw, model=model)

    async def execute_many(self, *stmts: Statement, variables: dict | None = None) -> list[Result]:
        if not stmts:
            return []
        sql = '; '.join(stmt.sql() for stmt in stmts)
        response = await self._connection.query_raw(sql, params=variables)
        self._connection.check_response_for_error(response, 'query')
        self._connection.check_response_for_result(response, 'query')
        statement_results = response['result']
        results = []
        for stmt, entry in zip(stmts, statement_results):
            if entry.get('status') == 'ERR':
                raise parse_query_error(entry)
            model = getattr(stmt, '_model', None)
            results.append(Result(entry['result'], model=model))
        return results

    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator['Session', None]:
        id_ = await self._connection.begin()
        try:
            yield self
            await self._connection.commit(id_)
        except Exception:
            await self._connection.cancel(id_)
            raise
