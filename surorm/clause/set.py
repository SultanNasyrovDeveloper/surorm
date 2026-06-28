from ..utils import render_value
from .base import ClauseElement


class SetClause(ClauseElement):
    def __init__(self, fields: dict, target=None) -> None:
        self.fields = fields
        self.target = target

    def sql(self) -> str:
        pairs = ', '.join(f'{k} = {render_value(v)}' for k, v in self.fields.items())
        return f'SET {pairs}'
