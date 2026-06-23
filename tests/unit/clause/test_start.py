from surorm.clause import StartClause


def test_start():
    assert StartClause(40).sql() == 'START AT 40'


def test_start_stores_value():
    assert StartClause(100).value == 100
