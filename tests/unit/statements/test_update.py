from surorm.statements import Update

from .models import User


def test_set_raw_values_no_model():
    assert Update('user').set(name='Alice', age=30).sql() == 'UPDATE user SET name = "Alice", age = 30'


def test_set_with_model_serializes_types():
    assert Update(User).set(name='Alice', age=30).sql() == 'UPDATE user SET name = "Alice", age = 30'


def test_set_with_model_ignores_unknown_fields():
    assert Update(User).set(name='Alice', unknown='x').sql() == 'UPDATE user SET name = "Alice"'


def test_content_with_model():
    assert (
        Update(User).content({'name': 'Alice', 'age': 30}).sql()
        == 'UPDATE user CONTENT {name: "Alice", age: 30}'
    )


def test_merge_raw_values():
    assert Update(User).merge({'name': 'Alice'}).sql() == 'UPDATE user MERGE {name: "Alice"}'


def test_only_flag():
    assert Update(User, only=True).set(name='Alice').sql() == 'UPDATE ONLY user SET name = "Alice"'


def test_where_filters_results():
    assert (
        Update(User).set(name='Alice').where(User.age > 18).sql()
        == 'UPDATE user SET name = "Alice" WHERE age > 18'
    )


def test_where_two_conditions_ordered():
    q = Update(User).set(name='Alice').where(User.age > 18).where(User.name == 'Bob')
    assert q.sql() == 'UPDATE user SET name = "Alice" WHERE age > 18 AND name = "Bob"'


def test_no_return_clause_by_default():
    assert 'RETURN' not in Update(User).set(name='Alice').sql()


def test_return_before_explicit():
    assert 'RETURN BEFORE' in Update(User).set(name='Alice').return_('before').sql()


def test_return_after_explicit():
    assert 'RETURN AFTER' in Update(User).set(name='Alice').return_('after').sql()


def test_immutable_set_does_not_affect_base():
    base = Update(User)
    with_set = base.set(name='Alice')
    with_content = base.content({'name': 'Bob'})
    assert 'Alice' not in with_content.sql()
    assert 'Bob' not in with_set.sql()
