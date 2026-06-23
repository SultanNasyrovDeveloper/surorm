from .base import ClauseElement


class LimitClause(ClauseElement):
    def __init__(self, value: int) -> None:
        self.value = value

    def sql(self) -> str:
        return f'LIMIT {self.value}'
