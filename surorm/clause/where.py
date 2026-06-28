from .base import ClauseElement


class WhereClause(ClauseElement):
    def __init__(self, *conditions) -> None:
        self.conditions = conditions

    def sql(self) -> str:
        from ..utils import render

        return 'WHERE ' + ' AND '.join(render(c) for c in self.conditions)
