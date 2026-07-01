from __future__ import annotations

from typing import TYPE_CHECKING

from ..base import Renderable
from ..utils import render_value
from .base import ClauseElement

if TYPE_CHECKING:
    from ..orm.models import Model


class PatchClause(ClauseElement):
    def __init__(self, operations: list[dict], target: type[Model] | str | Renderable | None = None) -> None:
        self.operations = operations
        self.target = target

    def sql(self) -> str:
        rendered = ', '.join(render_value(op) for op in self.operations)
        return f'PATCH [{rendered}]'
