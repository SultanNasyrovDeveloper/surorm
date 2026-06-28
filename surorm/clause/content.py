from ..utils import render_value
from .base import ClauseElement


class ContentClause(ClauseElement):
    def __init__(self, data: dict, target=None) -> None:
        self.data = data
        self.target = target

    def sql(self) -> str:
        pairs = ', '.join(f'{k}: {render_value(v)}' for k, v in self.data.items())
        return f'CONTENT {{ {pairs} }}'
