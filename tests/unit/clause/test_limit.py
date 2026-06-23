from surorm.clause import LimitClause


def test_limit():
    assert LimitClause(10).sql() == 'LIMIT 10'


def test_limit_stores_value():
    assert LimitClause(50).value == 50
