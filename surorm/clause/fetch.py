from ..base import Renderable
from .base import ClauseElement


class FetchClause(ClauseElement):
    def __init__(self, *fields: Renderable) -> None:
        self.fields = fields

    def sql(self) -> str:
        return 'FETCH ' + ', '.join(f.sql() for f in self.fields)
