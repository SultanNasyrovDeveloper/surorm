from abc import ABCMeta, abstractmethod
from typing import Self


class Renderable(metaclass=ABCMeta):
    @abstractmethod
    def sql(self) -> str:
        pass

    def __str__(self) -> str:
        return self.sql()

    def print(self) -> str:
        return self.sql()


class DataType(Renderable, metaclass=ABCMeta):
    name: str

    @classmethod
    @abstractmethod
    def to_surreal(cls, value: Self) -> str:
        """Convert a Python value to a SurrealQL literal string."""

    @classmethod
    @abstractmethod
    def to_python(cls, raw: str) -> object:
        """Convert a raw SurrealDB response value to a Python type."""

    @classmethod
    def validate(cls, value):
        """Validate and coerce. Raises ValueError on failure. Default: identity."""
        return value

    def sql(self) -> str:
        return type(self).to_surreal(self)

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema

        return core_schema.no_info_plain_validator_function(cls.to_python)


class Operator(Renderable, metaclass=ABCMeta):
    def __and__(self, other: 'Operator') -> 'Operator':
        from surorm.operators.logical import And

        return And(self, other)

    def __or__(self, other: 'Operator') -> 'Operator':
        from surorm.operators.logical import Or

        return Or(self, other)

    def __invert__(self) -> 'Operator':
        from surorm.operators.logical import Not

        return Not(self)

    def __add__(self, other: 'Operator') -> 'Operator':
        from surorm.operators.math import Add

        return Add(self, other)

    def __radd__(self, other: 'Operator') -> 'Operator':
        from surorm.operators.math import Add

        return Add(other, self)


class Function(Renderable, metaclass=ABCMeta):
    name: str
    arguments: list[str]

    def __init__(self, *arguments: str, **kwargs):
        super().__init__(**kwargs)
        self.arguments = list(arguments)

    def sql(self) -> str:
        return f'{self.name}({", ".join(map(str, self.arguments))})'
