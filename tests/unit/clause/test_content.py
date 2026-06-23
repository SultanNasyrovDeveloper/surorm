from typing import Annotated

from surorm.clause import ContentClause
from surorm.data_model import Number, String
from surorm.orm.field import Field
from surorm.orm.models import Model


class User(Model):
    __table_name__ = 'user'
    name: Annotated[str, Field(String)]
    age: Annotated[int, Field(Number)]


def test_content_raw_values():
    assert ContentClause({'name': 'Alice', 'age': 30}).sql() == 'CONTENT { name: "Alice", age: 30 }'


def test_content_renderable_values():
    assert (
        ContentClause({'name': String('Alice'), 'age': Number(30)}).sql()
        == 'CONTENT { name: "Alice", age: 30 }'
    )


def test_content_string_target_uses_render_value():
    assert ContentClause({'name': 'Alice'}, target='user').sql() == 'CONTENT { name: "Alice" }'


def test_content_with_model():
    assert (
        ContentClause({'name': 'Alice', 'age': 30}, target=User).sql() == 'CONTENT {name: "Alice", age: 30}'
    )


def test_content_with_model_ignores_unknown_fields():
    assert ContentClause({'name': 'Alice', 'unknown': 'x'}, target=User).sql() == 'CONTENT {name: "Alice"}'
