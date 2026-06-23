from ..base import Operator
from .base import ClauseElement


class WhereClause(ClauseElement):
    def __init__(self, *conditions: Operator) -> None:
        self.conditions = conditions

    def sql(self) -> str:
        return 'WHERE ' + ' AND '.join(c.sql() for c in self.conditions)
