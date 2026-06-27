from __future__ import annotations

from typing import Any, ClassVar

from pydantic import BaseModel
from pydantic._internal._model_construction import ModelMetaclass

from ..base import DataType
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

        surreal_fields: dict[str, type[DataType]] = {}
        for field_name, field_info in cls.model_fields.items():
            extra = getattr(field_info, 'json_schema_extra', None) or {}
            surreal_type = extra.get('surreal_type')
            if isinstance(surreal_type, type) and issubclass(surreal_type, DataType):
                surreal_fields[field_name] = surreal_type
        cls.__surreal_fields__ = surreal_fields

        if any(getattr(b, '_is_relation_class', False) for b in bases):
            _RELATION_REGISTRY[cls] = {'in_': None, 'out': None}
            # TODO(traversal): resolve in_/out types from Record(Model) metadata

        return cls

    # TODO(traversal): implement __getattr__ to resolve User.likes → Traversal


class Table(BaseModel, metaclass=ModelMeta):
    __table__: ClassVar[str]
    __surreal_fields__: ClassVar[dict[str, type[DataType]]]


class Model(Table):
    pass


class Relation(Table):
    _is_relation_class: ClassVar[bool] = True
