from surorm.clause import ContentClause
from surorm.data_model import Int, String


def test_content_raw_values():
    assert ContentClause({'name': 'Alice', 'age': 30}).sql() == 'CONTENT { name: "Alice", age: 30 }'


def test_content_renderable_values():
    assert (
        ContentClause({'name': String('Alice'), 'age': Int(30)}).sql() == 'CONTENT { name: "Alice", age: 30 }'
    )


def test_content_string_target_uses_render_value():
    assert ContentClause({'name': 'Alice'}, target='user').sql() == 'CONTENT { name: "Alice" }'
