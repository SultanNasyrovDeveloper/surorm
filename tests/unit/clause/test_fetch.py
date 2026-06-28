from surorm.clause import FetchClause
from surorm.orm.column import Column


def test_fetch_single_field():
    assert FetchClause(Column('friend')).sql() == 'FETCH friend'


def test_fetch_multiple_fields():
    assert FetchClause(Column('friend'), Column('posts')).sql() == 'FETCH friend, posts'
