from __future__ import annotations

from typing import TYPE_CHECKING

from ..base import Function
from ..orm.utils import get_table_name

if TYPE_CHECKING:
    from ..orm.models import Table


class Thing(Function):
    name = 'type::thing'

    def __init__(self, type_: str | type[Table], id_: str, **kwargs):
        table_name = (
            get_table_name(type_) if isinstance(type_, type) and hasattr(type_, '__table__') else str(type_)
        )
        super().__init__(*[table_name, id_], **kwargs)
        self.type_ = table_name
        self._id = id_

    def sql(self) -> str:
        return f'{self.name}("{self.type_}", "{self._id}")'
