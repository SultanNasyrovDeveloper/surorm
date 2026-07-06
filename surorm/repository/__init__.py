from typing import Any

from ..base import Renderable
from ..core.result import Result
from ..data_model import RecordID
from ..operators.base import Operator
from ..operators.comparison import Equals
from ..orm.models import Relation
from ..orm.session import Session
from ..statements.base import Statement
from ..statements.create import Create
from ..statements.delete import Delete
from ..statements.relation import Relate
from ..statements.select import Select
from ..statements.update import Update


class Repository[Model]:
    model_class: type[Model] | None = None

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        for base in getattr(cls, '__orig_bases__', []):
            args = getattr(base, '__args__', None)
            if args:
                cls.model_class = args[0]
                break

    def __init__(self, session: Session) -> None:
        self._session = session

    def _model(self) -> type[Model]:
        assert self.model_class
        if self.model_class is None:
            raise TypeError(
                'Repository subclass must be parameterized: class UserRepo(Repository[User]): ...'
            )
        return self.model_class

    async def execute(self, stmt: Statement, variables: dict | None = None) -> Result:
        return await self._session.execute(stmt, variables)

    async def execute_many(self, *stmts: Statement, variables: dict | None = None) -> list[Result]:
        return await self._session.execute_many(*stmts, variables=variables)

    async def create(self, data: dict) -> Model | None:
        query = Create(self._model()).content(data).return_('after')
        result = await self.execute(query)
        return result.first()

    async def relate(
        self, from_: Any, relation_class: type[Relation], to_: Any, **fields: Any
    ) -> dict | None:
        stmt = Relate(relation_class.__table__).from_(from_.id).to(to_.id)
        if fields:
            stmt = stmt.set(**fields)
        stmt = stmt.return_('after')
        result = await self.execute(stmt)
        return result.first()

    async def get(self, id_: int | str | Renderable) -> Model | None:
        model_class = self._model()
        stmt = Select(all_=True).from_(model_class).where(model_class.id == RecordID(model_class, str(id_)))
        result = await self.execute(stmt)
        return result.first()

    async def list_(
        self, *where_clauses: Operator, limit: int = 10, start: int = 0, **filters: Any
    ) -> list[Model]:
        model_class = self._model()
        stmt = Select('*').from_(model_class)
        stmt.where(*where_clauses)
        for field, value in filters.items():
            col = getattr(model_class, field)
            data_type = model_class.get_data_type(field)
            if not isinstance(value, data_type):
                value = data_type.to_python(value)
            stmt = stmt.where(Equals(col, value))
        stmt = stmt.limit(limit).start(start)
        result = await self.execute(stmt)
        return result.all()

    async def save(self, instance: Model) -> Model:
        model_class = self._model()
        if instance.id is None:
            data = instance.model_dump(exclude=type(instance).__snapshot_exclude__)
            stmt = Create(model_class).content(data)
            result = await self.execute(stmt)
            saved = result.first()
            if saved:
                instance.id = saved.id
            instance.reset_snapshot()
            return instance
        else:
            changed = instance.changed_fields()
            if changed:
                stmt = Update(model_class).set(**changed).where(model_class.id == instance.id)
                await self.execute(stmt)
            instance.reset_snapshot()
            return instance

    async def update(self, instance: Model, **fields) -> Model:
        model_class = self._model()
        stmt = Update(model_class).set(**fields).where(model_class.id == instance.id)
        await self.execute(stmt)
        for k, v in fields.items():
            setattr(instance, k, v)
        instance.reset_snapshot()
        return instance

    async def delete(self, model: Model) -> None:
        model_class = self._model()
        stmt = Delete(model_class).where(model_class.id == model.id)
        await self.execute(stmt)
