from surorm.operators.null import IsNone, IsNotNone, IsNotNull, IsNull


def test_is_none():
    assert IsNone('email').sql() == 'email IS NONE'


def test_is_not_none():
    assert IsNotNone('email').sql() == 'email IS NOT NONE'


def test_is_null():
    assert IsNull('email').sql() == 'email IS NULL'


def test_is_not_null():
    assert IsNotNull('email').sql() == 'email IS NOT NULL'
