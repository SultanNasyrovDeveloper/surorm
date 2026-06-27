from typing import Any

from .models import Model


class Serializer:
    model: type[Model]

    def serialize(self, data: dict, mode: str = 'content') -> str:
        serialized: dict[str, str] = {}
        for field_name, value in data.items():
            serialized_value = self.serialize_field(field_name, value)
            if serialized_value is not None:
                serialized[field_name] = serialized_value
        if mode == 'set':
            return ', '.join(f'{k} = {v}' for k, v in serialized.items())
        return '{' + ', '.join(f'{k}: {v}' for k, v in serialized.items()) + '}'

    def serialize_field(self, name: str, value: Any) -> str | None:
        surreal_type = self.model.__surreal_fields__.get(name)
        if surreal_type is None:
            return None
        return surreal_type(value).sql()
