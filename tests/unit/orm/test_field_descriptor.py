import pytest
from pydantic import ValidationError

from surorm.data_model.column import Column
from surorm.orm.models import Model


class User(Model):
    __table__ = 'user'

    name: str
    age: int


def test_class_access_returns_column():
    assert isinstance(User.name, Column)
    assert User.name.sql() == 'name'


def test_class_access_operators():
    from surorm.operators import Greater

    result = User.age > 18
    assert isinstance(result, Greater)
    assert result.sql() == 'age > 18'


def test_instance_access_returns_raw_value():
    alice = User(name='Alice', age=30)
    assert alice.name == 'Alice'
    assert alice.age == 30


def test_pydantic_validation_still_works():
    with pytest.raises(ValidationError):
        User(name='Alice', age='not_an_int')


def test_model_fields_still_populated():
    assert 'name' in User.model_fields
    assert 'age' in User.model_fields


def test_model_validate_works():
    bob = User.model_validate({'name': 'Bob', 'age': 25})
    assert bob.name == 'Bob'
    assert bob.age == 25


def test_classvar_not_wrapped():
    assert User.__table__ == 'user'


def test_inherited_fields_accessible_as_column():
    class AdminUser(User):
        role: str

    assert isinstance(AdminUser.name, Column)
    assert isinstance(AdminUser.role, Column)
    assert AdminUser.name.sql() == 'name'
    assert AdminUser.role.sql() == 'role'
