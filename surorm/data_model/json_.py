from typing import Any

from ..base import DataType

_JSON_SCALARS = (bool, int, float, str)


class Json(DataType):
    """Marker for arbitrary JSON-serializable values.

    Unlike Object/Array, a Json field holds whatever raw Python value it was
    given at runtime (dict, list, str, int, float, bool, or None) — never a
    Json instance. SurrealDB has no distinct json type; values are stored
    natively as their corresponding object/array/scalar representation.
    """

    name = 'any'

    @classmethod
    def validate(cls, value: Any) -> Any:
        if value is None or isinstance(value, _JSON_SCALARS):
            return value
        if isinstance(value, dict):
            return {k: cls.validate(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [cls.validate(v) for v in value]
        raise ValueError(f'Expected JSON-serializable value, got {type(value).__name__}')

    @classmethod
    def to_surreal(cls, value: Any) -> str:
        from ..utils import render_value

        return render_value(value)

    @classmethod
    def to_python(cls, raw: Any) -> Any:
        return cls.validate(raw)
