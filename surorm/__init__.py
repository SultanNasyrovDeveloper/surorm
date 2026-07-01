from .core import Result, Session, SurrealConfig, SurrealConnectionTester
from .data_model import RecordID, RecordLink
from .orm import CastExpression, EmbeddedModel, Field, Model, Relation
from .repository import Repository


def Record(model_class):
    """Type annotation marker for record links. Used as Annotated[User, Record(User)]."""
    return RecordLink[model_class]


def cast(type_, expr) -> CastExpression:
    return CastExpression(type_, expr)


__all__ = [
    'EmbeddedModel',
    'Field',
    'Model',
    'Record',
    'RecordID',
    'RecordLink',
    'Relation',
    'Repository',
    'Result',
    'Session',
    'SurrealConfig',
    'SurrealConnectionTester',
    'cast',
]
