from surorm.clause import SetClause
from surorm.data_model import Int, String


def test_set_raw_values():
    assert SetClause({'name': 'Alice', 'age': 30}).sql() == 'SET name = "Alice", age = 30'


def test_set_renderable_values():
    assert SetClause({'name': String('Alice'), 'age': Int(30)}).sql() == 'SET name = "Alice", age = 30'


def test_set_string_target_uses_render_value():
    assert SetClause({'name': 'Alice'}, target='user').sql() == 'SET name = "Alice"'
