from __future__ import annotations

from typing import Any


class Result:
    def __init__(self, raw_data: Any, model: type | None = None) -> None:
        self._raw = raw_data
        self._model = model

    def _records(self) -> list[dict]:
        if not self._raw:
            return []
        if isinstance(self._raw, list) and self._raw:
            first = self._raw[0]
            if isinstance(first, dict) and 'result' in first:
                return first['result'] or []
            return self._raw
        return []

    def all(self) -> list:
        records = self._records()
        if self._model and records:
            return [self._model.model_validate(r) for r in records]
        return records

    def first(self):
        items = self.all()
        return items[0] if items else None

    def dicts(self) -> list[dict]:
        return self._records()
