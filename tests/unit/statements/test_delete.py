from surorm.statements import Delete

from .models import User


def test_delete_table():
    assert Delete(User).sql() == 'DELETE user'


def test_delete_only():
    assert Delete(User, only=True).sql() == 'DELETE ONLY user'


def test_delete_where_single():
    assert Delete(User).where(User.age > 18).sql() == 'DELETE user WHERE age > 18'


def test_delete_where_two_conditions_ordered():
    q = Delete(User).where(User.age > 18).where(User.name == 'Alice')
    assert q.sql() == 'DELETE user WHERE age > 18 AND name = "Alice"'


def test_no_return_clause_by_default():
    assert 'RETURN' not in Delete(User).sql()


def test_return_before_explicit():
    assert 'RETURN BEFORE' in Delete(User).return_('before').sql()


def test_return_after_explicit():
    assert 'RETURN AFTER' in Delete(User).return_('after').sql()


def test_return_none_explicit():
    assert 'RETURN NONE' in Delete(User).return_('none').sql()


def test_immutable_where_does_not_affect_base():
    base = Delete(User)
    with_where = base.where(User.age > 18)
    assert 'WHERE' not in base.sql()
    assert 'WHERE age > 18' in with_where.sql()
