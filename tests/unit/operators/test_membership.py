from surorm.data_model import Array, String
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
    assert In('status', Array(String('active'), String('pending'))).sql() == 'status IN ["active","pending"]'


def test_not_in():
    assert NotIn('status', Array(String('banned'))).sql() == 'status NOT IN ["banned"]'


def test_contains():
    assert Contains('tags', String('python')).sql() == 'tags CONTAINS "python"'


def test_contains_not():
    assert ContainsNot('tags', String('spam')).sql() == 'tags CONTAINSNOT "spam"'


def test_contains_all():
    assert (
        ContainsAll('tags', Array(String('python'), String('orm'))).sql()
        == 'tags CONTAINSALL ["python","orm"]'
    )


def test_contains_any():
    assert (
        ContainsAny('tags', Array(String('python'), String('js'))).sql() == 'tags CONTAINSANY ["python","js"]'
    )


def test_contains_none():
    assert (
        ContainsNone('tags', Array(String('spam'), String('ads'))).sql() == 'tags CONTAINSNONE ["spam","ads"]'
    )
