from ..base import Renderable
from ..orm.models import Model
from ..orm.serializer import Serializer
from ..utils import render_value
from .base import ClauseElement


class SetClause(ClauseElement):
    def __init__(self, fields: dict, target: type[Model] | str | Renderable | None = None) -> None:
        self.fields = fields
        self.target = target

    def sql(self) -> str:
        if isinstance(self.target, type) and issubclass(self.target, Model):
            serializer_cls = type('_S', (Serializer,), {'model': self.target})
            return f'SET {serializer_cls().serialize(self.fields, mode="set")}'
        pairs = ', '.join(f'{k} = {render_value(v)}' for k, v in self.fields.items())
        return f'SET {pairs}'
