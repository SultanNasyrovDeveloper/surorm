from __future__ import annotations

import types
from typing import Any, ClassVar, Optional, Union, get_args, get_origin, get_type_hints

from pydantic import BaseModel, ConfigDict, PrivateAttr
from pydantic._internal._model_construction import ModelMetaclass

from ..base import Renderable
from ..data_model import RecordID
from .column import Column
from .computed import ComputedFieldDescriptor, find_computed_meta
from .descriptors import FieldDescriptor

_RELATION_REGISTRY: list[type] = []
_SNAPSHOT_EXCLUDE = {
    'id',
}
_UNION_ORIGINS = (Union, types.UnionType)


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
        needs_rebuild = False
        for field_name, field_info in cls.model_fields.items():
            if field_name in own_annotations or not isinstance(field_info.default, Column):
                continue
            for base in cls.__mro__[1:]:
                raw = base.__dict__.get(field_name)
                if isinstance(raw, (FieldDescriptor, ComputedFieldDescriptor)):
                    field_info.default = raw.default
                    field_info.default_factory = raw.default_factory
                    needs_rebuild = True
                    break
        if needs_rebuild:
            cls.model_rebuild(force=True)

        is_computed_capable = getattr(cls, '__is_computed_capable__', False)

        computed_fields: dict[str, ComputedFieldDescriptor] = {}
        if is_computed_capable:
            for base in bases:
                computed_fields.update(getattr(base, '__computed_fields__', {}))

        newly_declared: list[ComputedFieldDescriptor] = []

        for field_name in own_annotations:
            if field_name not in cls.model_fields:
                continue
            field_info = cls.model_fields[field_name]
            meta = find_computed_meta(field_info)

            if meta is not None:
                if not is_computed_capable:
                    raise TypeError(
                        f'Computed fields are only supported on Model (table-backed) classes, '
                        f"not EmbeddedModel: '{cls_name}.{field_name}'"
                    )
                annotation = field_info.annotation
                if not (get_origin(annotation) in _UNION_ORIGINS and type(None) in get_args(annotation)):
                    raise TypeError(
                        f"Computed field '{cls_name}.{field_name}' must be annotated as Option[T] "
                        f'(e.g. Option[String]); got {annotation!r} which does not permit None.'
                    )
                descriptor = ComputedFieldDescriptor(field_name, meta.computed, meta.computed_in)
                computed_fields[field_name] = descriptor
                newly_declared.append(descriptor)
            else:
                descriptor = FieldDescriptor()
                descriptor.name = field_name

            # Installing the descriptor below overwrites this class's raw
            # attribute for field_name. If a subclass never redeclares this
            # field, pydantic re-derives its inherited default by reading
            # that raw attribute — which would then evaluate the descriptor's
            # class-level __get__ (a Column) instead of the real default.
            # Stash the real default on the descriptor so __new__ can restore
            # it for any subclass that hits this.
            descriptor.default = field_info.default
            descriptor.default_factory = field_info.default_factory

            setattr(cls, field_name, descriptor)

        # Resolved after every descriptor for this class body is installed, so
        # a computed field's lambda can reference a sibling computed field
        # declared either before or after it in the class body. This is also
        # where circular-reference and orm/surreal chaining-direction errors
        # surface — at class-definition time.
        for descriptor in newly_declared:
            descriptor._resolve(cls)

        if is_computed_capable:
            cls.__computed_fields__ = computed_fields
            cls.__snapshot_exclude__ = _SNAPSHOT_EXCLUDE | set(computed_fields)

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

    __is_computed_capable__: ClassVar[bool] = False

    def sql(self) -> str:
        from ..utils import render_value

        items = ', '.join(f'{k}: {render_value(v)}' for k, v in self.model_dump().items())
        return f'{{ {items} }}'


# Register EmbeddedModel as a Renderable so render_value() calls .sql() on it.
Renderable.register(EmbeddedModel)


class Model(BaseModel, metaclass=ModelMeta):
    __table__: ClassVar[str]
    __surreal_fields__: ClassVar[dict]
    __computed_fields__: ClassVar[dict]
    __snapshot_exclude__: ClassVar[set]
    __is_computed_capable__: ClassVar[bool] = True

    model_config = ConfigDict(validate_assignment=True)

    id: Optional[RecordID] = None

    _original: dict = PrivateAttr(default_factory=dict)

    @classmethod
    def get_data_type(cls, field_name: str) -> type:
        annotation = cls.model_fields[field_name].annotation
        if get_origin(annotation) in _UNION_ORIGINS:
            args = [a for a in get_args(annotation) if a is not type(None)]
            annotation = args[0]
        return annotation

    def __setattr__(self, name: str, value: Any) -> None:
        if name in type(self).__computed_fields__:
            raise AttributeError(f"'{name}' is a computed field and cannot be assigned")
        super().__setattr__(name, value)

    def model_post_init(self, __context: Any) -> None:
        self._original = self.model_dump(exclude=type(self).__snapshot_exclude__)

    def changed_fields(self) -> dict:
        current = self.model_dump(exclude=type(self).__snapshot_exclude__)
        return {k: v for k, v in current.items() if v != self._original.get(k)}

    def is_dirty(self) -> bool:
        return bool(self.changed_fields())

    def reset_snapshot(self) -> None:
        self._original = self.model_dump(exclude=type(self).__snapshot_exclude__)


class Relation(Model):
    _is_relation_class: ClassVar[bool] = True


# Backwards compatibility alias — used by statements and orm/utils
Table = Model
