from __future__ import annotations

from typing import Any, ClassVar, Optional, Union, get_args, get_origin, get_type_hints

from pydantic import BaseModel, ConfigDict, PrivateAttr
from pydantic._internal._model_construction import ModelMetaclass

from ..base import Renderable
from ..data_model import RecordID

_RELATION_REGISTRY: list[type] = []
_SNAPSHOT_EXCLUDE = {
    'id',
}


class ModelMeta(ModelMetaclass):
    def __new__(
        mcs,
        cls_name: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any],
        **kwargs: Any,
    ) -> type:
        cls = super().__new__(mcs, cls_name, bases, namespace, **kwargs)

        own_annotations = namespace.get('__annotations__', {})
        for field_name in own_annotations:
            if field_name not in cls.model_fields:
                continue
            from .descriptors import FieldDescriptor

            descriptor = FieldDescriptor()
            descriptor.name = field_name
            setattr(cls, field_name, descriptor)

        cls.__surreal_fields__ = {
            name: annotation for name, annotation in own_annotations.items() if name in cls.model_fields
        }

        if any(getattr(b, '_is_relation_class', False) for b in bases):
            _RELATION_REGISTRY.append(cls)

        return cls

    def __getattr__(cls, name: str):
        for R in _RELATION_REGISTRY:
            if getattr(R, '__table__', None) != name:
                continue
            try:
                hints = get_type_hints(R)
            except Exception:
                continue
            in_args = get_args(hints.get('in_', None))
            if not in_args or in_args[0] is not cls:
                continue
            out_args = get_args(hints.get('out', None))
            if not out_args:
                continue
            target = out_args[0]
            from .traversal import Traversal

            return Traversal(source=cls, relation=R, target=target)
        raise AttributeError(f"type object '{cls.__name__}' has no attribute '{name}'")


class EmbeddedModel(BaseModel, metaclass=ModelMeta):
    """Typed nested document stored inline. No table, no id, no dirty tracking."""

    def sql(self) -> str:
        from ..utils import render_value

        items = ', '.join(f'{k}: {render_value(v)}' for k, v in self.model_dump().items())
        return f'{{ {items} }}'


# Register EmbeddedModel as a Renderable so render_value() calls .sql() on it.
Renderable.register(EmbeddedModel)


class Model(BaseModel, metaclass=ModelMeta):
    __table__: ClassVar[str]
    __surreal_fields__: ClassVar[dict]

    model_config = ConfigDict(validate_assignment=True)

    id: Optional[RecordID] = None

    _original: dict = PrivateAttr(default_factory=dict)

    @classmethod
    def get_data_type(cls, field_name: str) -> type:
        annotation = cls.model_fields[field_name].annotation
        if get_origin(annotation) is Union:
            args = [a for a in get_args(annotation) if a is not type(None)]
            annotation = args[0]
        return annotation

    def model_post_init(self, __context: Any) -> None:
        self._original = self.model_dump(exclude=_SNAPSHOT_EXCLUDE)

    def changed_fields(self) -> dict:
        current = self.model_dump(exclude=_SNAPSHOT_EXCLUDE)
        return {k: v for k, v in current.items() if v != self._original.get(k)}

    def is_dirty(self) -> bool:
        return bool(self.changed_fields())

    def reset_snapshot(self) -> None:
        self._original = self.model_dump(exclude=_SNAPSHOT_EXCLUDE)


class Relation(Model):
    _is_relation_class: ClassVar[bool] = True


# Backwards compatibility alias — used by statements and orm/utils
Table = Model
