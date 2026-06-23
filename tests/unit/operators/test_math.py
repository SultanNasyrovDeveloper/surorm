from surorm.data_model import Number
from surorm.operators.math import Add, Divide, Modulo, Multiply, Power, Subtract


def test_add():
    assert Add('balance', Number(100)).sql() == 'balance + 100'


def test_subtract():
    assert Subtract('balance', Number(100)).sql() == 'balance - 100'


def test_multiply():
    assert Multiply('price', Number(1.2)).sql() == 'price * 1.2'


def test_divide():
    assert Divide('total', Number(3)).sql() == 'total / 3'


def test_power():
    assert Power('base', Number(2)).sql() == 'base ** 2'


def test_modulo():
    assert Modulo('count', Number(2)).sql() == 'count % 2'
