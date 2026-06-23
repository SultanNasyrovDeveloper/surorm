from .base import ClauseElement


class StartClause(ClauseElement):
    def __init__(self, value: int) -> None:
        self.value = value

    def sql(self) -> str:
        return f'START AT {self.value}'
