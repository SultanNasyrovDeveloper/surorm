from typing import Literal

from ..base import Renderable
from .base import ClauseElement

type SortDirection = Literal['ASC', 'DESC']


class OrderByClause(ClauseElement):
    def __init__(self, *fields: Renderable, direction: SortDirection = 'ASC') -> None:
        self.fields = fields
        self.direction = direction

    def sql(self) -> str:
        return 'ORDER BY ' + ', '.join(f'{f.sql()} {self.direction}' for f in self.fields)
