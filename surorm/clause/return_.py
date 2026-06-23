from typing import Literal

from ..base import Renderable
from .base import ClauseElement

type ReturnMode = Literal['none', 'before', 'after', 'diff']


class ReturnClause(ClauseElement):
    def __init__(self, mode: ReturnMode | tuple[Renderable, ...]) -> None:
        self.mode = mode

    def sql(self) -> str:
        if isinstance(self.mode, tuple):
            return 'RETURN ' + ', '.join(f.sql() for f in self.mode)
        return f'RETURN {self.mode.upper()}'
