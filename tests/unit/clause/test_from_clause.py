from surorm.clause import FromClause


def test_from_table():
    assert FromClause('user').sql() == 'FROM user'


def test_from_only():
    assert FromClause('user', only=True).sql() == 'FROM ONLY user'


def test_from_only_false_by_default():
    assert FromClause('user').only is False
