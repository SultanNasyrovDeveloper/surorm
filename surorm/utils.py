from .base import Renderable
from .types import Expression


def render(value: Expression) -> str:
    return str(value)


def render_value(value: object) -> str:
    if isinstance(value, Renderable):
        return value.sql()
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        escaped = value.replace('\\', '\\\\').replace('"', '\\"')
        return f'"{escaped}"'
    if isinstance(value, (list, tuple)):
        return f'[{", ".join(render_value(v) for v in value)}]'
    if isinstance(value, dict):
        items = ', '.join(f'{k}: {render_value(v)}' for k, v in value.items())
        return f'{{ {items} }}'
    return str(value)
