from ..base import Renderable
from ..orm.models import Model
from ..orm.serializer import Serializer
from ..utils import render_value
from .base import ClauseElement


class ContentClause(ClauseElement):
    def __init__(self, data: dict, target: type[Model] | str | Renderable | None = None) -> None:
        self.data = data
        self.target = target

    def sql(self) -> str:
        if isinstance(self.target, type) and issubclass(self.target, Model):
            serializer_cls = type('_S', (Serializer,), {'model': self.target})
            return f'CONTENT {serializer_cls().serialize(self.data, mode="content")}'
        pairs = ', '.join(f'{k}: {render_value(v)}' for k, v in self.data.items())
        return f'CONTENT {{ {pairs} }}'
