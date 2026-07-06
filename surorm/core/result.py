from typing import Any

from pydantic import BaseModel

SurrealQueryReturn = Any | list[Any] | dict[str, Any]


class Result:
    def __init__(self, raw_data: SurrealQueryReturn, model: type[BaseModel] | None = None) -> None:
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
        if isinstance(self._raw, dict):
            return [self._raw]
        return []

    def all(self, as_: type[BaseModel] | None = None) -> list:
        model = as_ or self._model
        records = self._records()
        if model and records:
            return [model.model_validate(r) for r in records]
        return records

    def first(self, as_: type[BaseModel] | None = None):
        items = self.all(as_)
        # TODO: Do not validate everything in order to get first
        return items[0] if items else None

    def raw(self) -> SurrealQueryReturn:
        return self._raw

    def dicts(self) -> list[dict]:
        return self._records()
