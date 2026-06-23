from abc import ABCMeta

from ..base import Renderable
from ..operators import And, Or


class ClauseElement(Renderable, metaclass=ABCMeta):
    def __and__(self, other: Renderable) -> And:
        return And(self, other)

    def __or__(self, other: Renderable) -> Or:
        return Or(self, other)
