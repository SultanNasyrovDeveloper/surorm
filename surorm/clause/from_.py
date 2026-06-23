from .base import ClauseElement


class FromClause(ClauseElement):
    def __init__(self, table: str, only: bool = False) -> None:
        self.table = table
        self.only = only

    def sql(self) -> str:
        return f'FROM {"ONLY " if self.only else ""}{self.table}'
