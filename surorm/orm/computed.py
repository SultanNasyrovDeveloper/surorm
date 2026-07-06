from __future__ import annotations

from typing import Any, Callable, Literal

from ..statements.alias import Alias
from ..utils import render
from .column import Column

ComputedKind = Literal['orm', 'surreal']


class ComputedMeta:
    """Marker attached to FieldInfo.metadata to record computed-field config.

    Cannot be smuggled onto FieldInfo directly (FieldInfo has __slots__), and
    json_schema_extra breaks model_json_schema() for non-JSON values like a
    lambda — so this lives in the `metadata` list instead.
    """

    __slots__ = ('computed', 'computed_in')

    def __init__(self, computed: Callable[[type], Any], computed_in: ComputedKind) -> None:
        self.computed = computed
        self.computed_in = computed_in


def find_computed_meta(field_info: Any) -> ComputedMeta | None:
    for item in field_info.metadata:
        if isinstance(item, ComputedMeta):
            return item
    return None


# Non-empty only while ModelMeta.__new__ is synchronously resolving a class's
# computed fields (single-threaded, class-body execution). Used both for cycle
# detection and for enforcing that surreal-computed fields cannot reference
# orm-computed siblings (which have no backing column).
_RESOLUTION_STACK: list['ComputedFieldDescriptor'] = []


class ComputedColumn(Column):
    """Class-level reference to an orm-computed field.

    Subclasses Column to get all comparison/logical/+ operator overloads for
    free. Renders context-sensitively:
    - `.sql()` (used by WHERE/ORDER BY/nesting inside another expression, i.e.
      anywhere render() or a bare f-string is used) renders the BARE
      underlying expression, never the alias.
    - `.as_select_sql()` is used only by Select.sql() for top-level SELECT
      columns, and renders `<expr> AS name`.
    """

    def __init__(self, name: str, expr: Any) -> None:
        super().__init__(name)
        self.expr = expr

    def sql(self) -> str:
        return render(self.expr)

    def as_select_sql(self) -> str:
        return Alias(self.name, self.expr).sql()


class ComputedFieldDescriptor:
    """Class attribute installed by ModelMeta in place of FieldDescriptor for
    any field carrying ComputedMeta."""

    def __init__(self, name: str, computed: Callable[[type], Any], computed_in: ComputedKind) -> None:
        self.name = name
        self.computed = computed
        self.computed_in = computed_in
        self._resolved: Any = None
        self._resolving = False

    def _resolve(self, owner: type) -> Any:
        if self._resolved is not None:
            return self._resolved
        if self._resolving:
            chain = ' -> '.join(d.name for d in _RESOLUTION_STACK) + f' -> {self.name}'
            raise ValueError(f"Circular reference among computed fields on '{owner.__name__}': {chain}")
        self._resolving = True
        _RESOLUTION_STACK.append(self)
        try:
            expr = self.computed(owner)
        finally:
            _RESOLUTION_STACK.pop()
            self._resolving = False
        self._resolved = expr
        return expr

    def __get__(self, instance: Any, owner: type) -> Any:
        if instance is None:
            if _RESOLUTION_STACK:
                current = _RESOLUTION_STACK[-1]
                if current.computed_in == 'surreal' and self.computed_in == 'orm':
                    raise ValueError(
                        f"surreal-computed field '{current.name}' cannot reference "
                        f"orm-computed field '{self.name}' (orm-computed fields have "
                        f'no backing column in SurrealDB).'
                    )
            if self.computed_in == 'surreal':
                return Column(self.name)
            expr = self._resolve(owner)
            return ComputedColumn(self.name, expr)
        return instance.__dict__.get(self.name)

    def __set__(self, instance: Any, value: Any) -> None:
        # Defense-in-depth only — Model.__setattr__ is the guaranteed
        # enforcement point since pydantic's own __setattr__ does not
        # reliably consult this descriptor's __set__.
        raise AttributeError(f"'{self.name}' is a computed field and cannot be assigned")
