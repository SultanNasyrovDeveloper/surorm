import pytest

from surorm.data_model import Json


def test_name():
    assert Json.name == 'any'


def test_validate_passes_through_scalars():
    assert Json.validate('hello') == 'hello'
    assert Json.validate(42) == 42
    assert Json.validate(3.14) == 3.14
    assert Json.validate(True) is True
    assert Json.validate(None) is None


def test_validate_passes_through_dict():
    assert Json.validate({'a': 1, 'b': [1, 2]}) == {'a': 1, 'b': [1, 2]}


def test_validate_passes_through_list():
    assert Json.validate([1, 'a', {'b': 2}]) == [1, 'a', {'b': 2}]


def test_validate_converts_tuple_to_list():
    assert Json.validate((1, 2)) == [1, 2]


def test_validate_rejects_non_json_scalar():
    with pytest.raises(ValueError):
        Json.validate(object())


def test_validate_rejects_non_json_nested_value():
    with pytest.raises(ValueError):
        Json.validate({'a': object()})


def test_to_surreal_dict():
    assert Json.to_surreal({'name': 'Alice'}) == '{ name: "Alice" }'


def test_to_surreal_list():
    assert Json.to_surreal([1, 2, 3]) == '[1, 2, 3]'


def test_to_surreal_scalar():
    assert Json.to_surreal('hello') == '"hello"'
    assert Json.to_surreal(42) == '42'
    assert Json.to_surreal(None) == 'null'


def test_to_surreal_nested():
    result = Json.to_surreal({'a': [1, {'b': 'c'}]})
    assert result == '{ a: [1, { b: "c" }] }'


def test_to_python_returns_raw_value():
    assert Json.to_python({'x': 1}) == {'x': 1}
    assert Json.to_python([1, 2]) == [1, 2]
    assert Json.to_python('x') == 'x'
