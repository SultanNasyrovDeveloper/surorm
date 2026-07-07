from ..base import Renderable
from .base import ClauseElement


class GroupByClause(ClauseElement):
    def __init__(self, *columns: Renderable, all_: bool = False):
        self.columns = columns
        self.all_ = all_

    def sql(self) -> str:
        if self.all_:
            return 'GROUP ALL'
        assert self.columns
        columns = ', '.join(column.sql() for column in self.columns)
        return f'GROUP BY {columns}'
