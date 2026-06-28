from surorm.operators.membership import (
    Contains,
    ContainsAll,
    ContainsAny,
    ContainsNone,
    ContainsNot,
    In,
    NotIn,
)


def test_in():
    assert In('status', ['active', 'pending']).sql() == 'status IN ["active", "pending"]'


def test_not_in():
    assert NotIn('status', ['banned']).sql() == 'status NOT IN ["banned"]'


def test_contains():
    assert Contains('tags', 'python').sql() == 'tags CONTAINS "python"'


def test_contains_not():
    assert ContainsNot('tags', 'spam').sql() == 'tags CONTAINSNOT "spam"'


def test_contains_all():
    assert ContainsAll('tags', ['python', 'orm']).sql() == 'tags CONTAINSALL ["python", "orm"]'


def test_contains_any():
    assert ContainsAny('tags', ['python', 'js']).sql() == 'tags CONTAINSANY ["python", "js"]'


def test_contains_none():
    assert ContainsNone('tags', ['spam', 'ads']).sql() == 'tags CONTAINSNONE ["spam", "ads"]'
