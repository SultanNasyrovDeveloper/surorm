from ..base import Renderable
from ..operators import Add, And, Equals, Greater, GreaterOrEqual, Less, LessOrEqual, NotEquals, Or


class Column(Renderable):
    def __init__(self, name: str) -> None:
        self.name = name

    def __eq__(self, other: Renderable) -> Equals:
        return Equals(self, other)

    def __ne__(self, other: Renderable) -> NotEquals:
        return NotEquals(self, other)

    def __gt__(self, other: Renderable) -> Greater:
        return Greater(self, other)

    def __ge__(self, other: Renderable) -> GreaterOrEqual:
        return GreaterOrEqual(self, other)

    def __lt__(self, other: Renderable) -> Less:
        return Less(self, other)

    def __le__(self, other) -> LessOrEqual:
        return LessOrEqual(self, other)

    def __and__(self, other: Renderable) -> And:
        return And(self, other)

    def __or__(self, other: Renderable) -> Or:
        return Or(self, other)

    def __add__(self, other: Renderable) -> Add:
        return Add(self, other)

    def __radd__(self, other: Renderable) -> Add:
        return Add(other, self)

    def sql(self) -> str:
        return self.name
