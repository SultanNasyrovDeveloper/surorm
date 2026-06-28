from ..base import DataType, Renderable
from ..utils import render


class CastExpression(Renderable):
    def __init__(self, type_: type[DataType], expr) -> None:
        self._type = type_
        self._expr = expr

    def sql(self) -> str:
        return f'<{self._type.name}>{render(self._expr)}'


class TraversalField(Renderable):
    def __init__(self, traversal: 'Traversal', name: str) -> None:
        self._traversal = traversal
        self._name = name

    def sql(self) -> str:
        return f'{self._traversal.sql()}.{self._name}'


class Traversal(Renderable):
    def __init__(self, source, relation, target) -> None:
        self._source = source
        self._relation = relation
        self._target = target

    def sql(self) -> str:
        return f'->{self._relation.__table__}->{self._target.__table__}'

    def __getattr__(self, name: str) -> TraversalField:
        if name.startswith('_'):
            raise AttributeError(name)
        return TraversalField(self, name)
