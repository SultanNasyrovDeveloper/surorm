import dataclasses

from .base import Renderable
from .types import Expression


def frozen_replace(obj, **changes):
    """Like dataclasses.replace() but works with classes that have a custom __init__.
    Constructs the new instance via object.__new__ to bypass __init__ entirely.
    """
    new = object.__new__(type(obj))
    for f in dataclasses.fields(obj):
        value = changes.get(f.name, getattr(obj, f.name))
        object.__setattr__(new, f.name, value)
    return new


def render(value: Expression) -> str:
    if isinstance(value, Renderable):
        return value.sql()
    return str(value)


def render_value(value: object) -> str:
    from .data_model import Boolean, Float, Int, Null, String

    if isinstance(value, Renderable):
        return value.sql()
    if value is None:
        return Null.to_surreal(None)
    if isinstance(value, bool):  # must precede int — bool is a subclass of int
        return Boolean.to_surreal(value)
    if isinstance(value, int):
        return Int.to_surreal(value)
    if isinstance(value, float):
        return Float.to_surreal(value)
    if isinstance(value, str):
        return String.to_surreal(value)
    if isinstance(value, (list, tuple)):
        return f'[{", ".join(render_value(v) for v in value)}]'
    if isinstance(value, dict):
        items = ', '.join(f'{k}: {render_value(v)}' for k, v in value.items())
        return f'{{ {items} }}'
    return str(value)
