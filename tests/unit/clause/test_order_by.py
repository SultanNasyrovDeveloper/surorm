from surorm.clause import OrderByClause
from surorm.orm.column import Column


def test_order_by_single_field_default_asc():
    assert OrderByClause(Column('name')).sql() == 'ORDER BY name ASC'


def test_order_by_single_field_desc():
    assert OrderByClause(Column('name'), direction='DESC').sql() == 'ORDER BY name DESC'


def test_order_by_multiple_fields():
    assert OrderByClause(Column('name'), Column('age')).sql() == 'ORDER BY name ASC, age ASC'


def test_order_by_multiple_fields_desc():
    assert (
        OrderByClause(Column('name'), Column('age'), direction='DESC').sql() == 'ORDER BY name DESC, age DESC'
    )
