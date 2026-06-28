from __future__ import annotations

from typing import Any

from ..base import Renderable
from ..operators.base import Operator
from ..operators.comparison import Equals
from ..statements.create import Create
from ..statements.delete import Delete
from ..statements.select import Select
from ..statements.update import Update
from .session import Session


class Repository[Model]:
    _model_class: type[Model] | None = None

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        for base in getattr(cls, '__orig_bases__', []):
            args = getattr(base, '__args__', None)
            if args:
                cls._model_class = args[0]
                break

    def __init__(self, session: Session) -> None:
        self._session = session

    def _model(self) -> type[Model]:
        if self._model_class is None:
            raise TypeError(
                'Repository subclass must be parameterized: class UserRepo(Repository[User]): ...'
            )
        return self._model_class

    async def get(self, id_: int | str | Renderable) -> Model | None:
        T = self._model()
        stmt = Select(all_=True).from_(T).where(T.id == id_)
        result = await self._session.execute(stmt)
        return result.first()

    async def list_(self, *where_clauses: Operator, **filters: Any) -> list[Model]:
        T = self._model()
        stmt = Select('*').from_(T)
        stmt.where(*where_clauses)
        for field, value in filters.items():
            col = getattr(T, field)
            stmt = stmt.where(Equals(col, value))
        result = await self._session.execute(stmt)
        return result.all()

    async def save(self, model: Model) -> Model:
        M = self._model()
        if model.id is None:
            data = model.model_dump(exclude={'id'})
            stmt = Create(M).content(data)
            result = await self._session.execute(stmt)
            saved = result.first()
            if saved:
                model.id = saved.id
            model.reset_snapshot()
            return model
        else:
            changed = model.changed_fields()
            if changed:
                stmt = Update(M).set(**changed).where(M.id == model.id)
                await self._session.execute(stmt)
            model.reset_snapshot()
            return model

    async def update(self, model: Model, **fields) -> Model:
        T = self._model()
        stmt = Update(T).set(**fields).where(T.id == model.id)
        await self._session.execute(stmt)
        for k, v in fields.items():
            setattr(model, k, v)
        model.reset_snapshot()
        return model

    async def delete(self, model: Model) -> None:
        M = self._model()
        stmt = Delete(M).where(M.id == model.id)
        await self._session.execute(stmt)
