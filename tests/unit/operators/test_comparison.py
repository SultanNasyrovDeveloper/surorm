from surorm.data_model import Number, String
from surorm.operators.comparison import (
    AllEqual,
    AnyEqual,
    Equals,
    Greater,
    GreaterOrEqual,
    Less,
    LessOrEqual,
    Like,
    NotEquals,
    NotLike,
)


def test_equals_string():
    assert Equals('name', String('Alice')).sql() == "name = 'Alice'"


def test_equals_number():
    assert Equals('age', Number(18)).sql() == 'age = 18'


def test_not_equals():
    assert NotEquals('age', Number(21)).sql() == 'age != 21'


def test_greater():
    assert Greater('age', Number(18)).sql() == 'age > 18'


def test_greater_or_equal():
    assert GreaterOrEqual('age', Number(18)).sql() == 'age >= 18'


def test_less():
    assert Less('age', Number(100)).sql() == 'age < 100'


def test_less_or_equal():
    assert LessOrEqual('age', Number(65)).sql() == 'age <= 65'


def test_like():
    assert Like('name', String('ali%')).sql() == "name ~ 'ali%'"


def test_not_like():
    assert NotLike('name', String('ali%')).sql() == "name !~ 'ali%'"


def test_all_equal():
    assert AllEqual('tags', String('python')).sql() == "tags *= 'python'"


def test_any_equal():
    assert AnyEqual('tags', String('python')).sql() == "tags ?= 'python'"
