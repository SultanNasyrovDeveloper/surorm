from surorm.data_model import Float, Int
from surorm.operators.math import Add, Divide, Modulo, Multiply, Power, Subtract


def test_add():
    assert Add('balance', Int(100)).sql() == 'balance + 100'


def test_subtract():
    assert Subtract('balance', Int(100)).sql() == 'balance - 100'


def test_multiply():
    assert Multiply('price', Float(1.2)).sql() == 'price * 1.2'


def test_divide():
    assert Divide('total', Int(3)).sql() == 'total / 3'


def test_power():
    assert Power('base', Int(2)).sql() == 'base ** 2'


def test_modulo():
    assert Modulo('count', Int(2)).sql() == 'count % 2'


def test_operator_add_chaining():
    operation = Add('a', Int(1)) + Add('b', Int(2))
    assert isinstance(operation, Add)
    assert operation.sql() == 'a + 1 + b + 2'


def test_operator_radd_with_literal():
    operation = 5 + Add('a', Int(1))
    assert isinstance(operation, Add)
    assert operation.sql() == '5 + a + 1'
