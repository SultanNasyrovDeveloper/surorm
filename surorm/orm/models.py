from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel
from pydantic._internal._model_construction import ModelMetaclass

from .descriptors import FieldDescriptor

_RELATION_REGISTRY: dict[type, dict[str, type | None]] = {}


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
            descriptor = FieldDescriptor()
            descriptor.name = field_name
            setattr(cls, field_name, descriptor)

        if any(getattr(b, '_is_relation_class', False) for b in bases):
            _RELATION_REGISTRY[cls] = {'in_': None, 'out': None}
            # TODO(traversal): resolve in_/out types from Record(Model) metadata

        return cls

    # TODO(traversal): implement __getattr__ to resolve User.likes → Traversal


class Table(BaseModel, metaclass=ModelMeta):
    __table__: ClassVar[str]


class Model(Table):
    pass


class Relation(Table):
    _is_relation_class: ClassVar[bool] = True
