from .data_model import RecordLink
from .orm.field import Field
from .orm.models import EmbeddedModel, Model, Relation
from .orm.repository import Repository
from .orm.session import Result, Session
from .orm.traversal import CastExpression


def cast(type_, expr) -> CastExpression:
    return CastExpression(type_, expr)


__all__ = [
    'EmbeddedModel',
    'Field',
    'Model',
    'RecordLink',
    'Relation',
    'Repository',
    'Result',
    'Session',
    'cast',
]
