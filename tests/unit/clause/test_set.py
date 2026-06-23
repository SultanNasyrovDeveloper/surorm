from typing import Annotated

from surorm.clause import SetClause
from surorm.data_model import Number, String
from surorm.orm.field import Field
from surorm.orm.models import Model


class User(Model):
    __table_name__ = 'user'
    name: Annotated[str, Field(String)]
    age: Annotated[int, Field(Number)]


def test_set_raw_values():
    assert SetClause({'name': 'Alice', 'age': 30}).sql() == 'SET name = "Alice", age = 30'


def test_set_renderable_values():
    assert SetClause({'name': String('Alice'), 'age': Number(30)}).sql() == 'SET name = "Alice", age = 30'


def test_set_string_target_uses_render_value():
    assert SetClause({'name': 'Alice'}, target='user').sql() == 'SET name = "Alice"'


def test_set_with_model():
    assert SetClause({'name': 'Alice', 'age': 30}, target=User).sql() == 'SET name = "Alice", age = 30'


def test_set_with_model_ignores_unknown_fields():
    assert SetClause({'name': 'Alice', 'unknown': 'x'}, target=User).sql() == 'SET name = "Alice"'
