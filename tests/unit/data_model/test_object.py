import pytest

from surorm.data_model import Object


def test_is_dict_subclass():
    assert isinstance(Object({'a': 1}), dict)


def test_name():
    assert Object.name == 'object'


def test_stores_dict_contents():
    obj = Object({'key': 'val'})
    assert obj['key'] == 'val'


def test_empty_dict():
    obj = Object({})
    assert dict(obj) == {}


def test_validate_rejects_non_dict():
    with pytest.raises(ValueError):
        Object.validate('not a dict')


def test_to_surreal_simple():
    result = Object.to_surreal({'name': 'Alice'})
    assert result == '{ name: "Alice" }'


def test_to_surreal_numeric_value():
    result = Object.to_surreal({'age': 30})
    assert result == '{ age: 30 }'


def test_to_surreal_multiple_keys():
    result = Object.to_surreal({'a': 1, 'b': 2})
    assert 'a: 1' in result
    assert 'b: 2' in result


def test_to_python_returns_object_instance():
    result = Object.to_python({'x': 1})
    assert isinstance(result, Object)
    assert result['x'] == 1
