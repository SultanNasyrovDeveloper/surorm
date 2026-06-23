from surorm.clause import ReturnClause
from surorm.data_model import Column


def test_return_none():
    assert ReturnClause('none').sql() == 'RETURN NONE'


def test_return_before():
    assert ReturnClause('before').sql() == 'RETURN BEFORE'


def test_return_after():
    assert ReturnClause('after').sql() == 'RETURN AFTER'


def test_return_diff():
    assert ReturnClause('diff').sql() == 'RETURN DIFF'


def test_return_specific_fields():
    assert ReturnClause((Column('name'), Column('age'))).sql() == 'RETURN name, age'
