from surorm.data_model import Null


def test_name():
    assert Null.name == 'null'


def test_sql_returns_null():
    assert Null().sql() == 'null'


def test_to_surreal_returns_null():
    assert Null.to_surreal(None) == 'null'


def test_to_python_returns_none():
    assert Null.to_python('anything') is None


def test_to_python_returns_none_for_none():
    assert Null.to_python(None) is None
