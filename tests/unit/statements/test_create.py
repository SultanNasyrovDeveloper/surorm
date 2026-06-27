from surorm.statements import Create

from .models import User


def test_set_raw_values_no_model():
    assert Create('user').set(name='Alice', age=30).sql() == 'CREATE user SET name = "Alice", age = 30'


def test_set_with_model_serializes_types():
    assert Create(User).set(name='Alice', age=30).sql() == 'CREATE user SET name = "Alice", age = 30'


def test_set_with_model_ignores_unknown_fields():
    assert Create(User).set(name='Alice', unknown='x').sql() == 'CREATE user SET name = "Alice"'


def test_content_raw_values_no_model():
    assert (
        Create('user').content({'name': 'Alice', 'age': 30}).sql()
        == 'CREATE user CONTENT { name: "Alice", age: 30 }'
    )


def test_content_with_model_serializes_types():
    assert (
        Create(User).content({'name': 'Alice', 'age': 30}).sql()
        == 'CREATE user CONTENT {name: "Alice", age: 30}'
    )


def test_content_with_model_ignores_unknown_fields():
    assert (
        Create(User).content({'name': 'Alice', 'unknown': 'x'}).sql() == 'CREATE user CONTENT {name: "Alice"}'
    )


def test_only_flag():
    assert Create(User, only=True).set(name='Alice').sql() == 'CREATE ONLY user SET name = "Alice"'


def test_no_return_clause_by_default():
    assert 'RETURN' not in Create(User).set(name='Alice').sql()


def test_return_after_explicit():
    assert 'RETURN AFTER' in Create(User).set(name='Alice').return_('after').sql()


def test_return_before_explicit():
    assert 'RETURN BEFORE' in Create(User).set(name='Alice').return_('before').sql()


def test_return_none_explicit():
    assert 'RETURN NONE' in Create(User).set(name='Alice').return_('none').sql()


def test_return_diff_explicit():
    assert 'RETURN DIFF' in Create(User).set(name='Alice').return_('diff').sql()


def test_immutable_set_does_not_affect_base():
    base = Create(User)
    with_set = base.set(name='Alice')
    with_content = base.content({'name': 'Bob'})
    assert 'Alice' not in with_content.sql()
    assert 'Bob' not in with_set.sql()
