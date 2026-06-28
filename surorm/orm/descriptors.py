from __future__ import annotations

from typing import Any


class FieldDescriptor:
    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name

    def __get__(self, instance: Any, owner: type) -> Any:
        if instance is None:
            from .column import Column

            return Column(self.name)
        return instance.__dict__.get(self.name)
