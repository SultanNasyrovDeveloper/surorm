from typing import Annotated

from surorm.clause import MergeClause
from surorm.data_model import Number, String
from surorm.orm.field import Field
from surorm.orm.models import Model


class User(Model):
    __table_name__ = 'user'
    name: Annotated[str, Field(String)]
    age: Annotated[int, Field(Number)]


def test_merge_raw_values():
    assert MergeClause({'age': 31}).sql() == 'MERGE { age: 31 }'


def test_merge_renderable_values():
    assert MergeClause({'age': Number(31)}).sql() == 'MERGE { age: 31 }'


def test_merge_string_target_uses_render_value():
    assert MergeClause({'age': 31}, target='user').sql() == 'MERGE { age: 31 }'


def test_merge_with_model():
    assert MergeClause({'age': 31}, target=User).sql() == 'MERGE {age: 31}'


def test_merge_with_model_ignores_unknown_fields():
    assert MergeClause({'age': 31, 'unknown': 'x'}, target=User).sql() == 'MERGE {age: 31}'
