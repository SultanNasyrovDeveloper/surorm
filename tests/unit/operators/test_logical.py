from surorm.data_model import Boolean, Number
from surorm.operators.comparison import Equals, Greater, Less
from surorm.operators.logical import And, Not, Or


def test_and_two_conditions():
    condition = And(Greater('age', Number(18)), Equals('active', Boolean(True)))
    assert condition.sql() == 'age > 18 AND active = true'


def test_and_three_conditions():
    condition = And(Greater('age', Number(18)), Less('age', Number(65)), Equals('active', Boolean(True)))
    assert condition.sql() == 'age > 18 AND age < 65 AND active = true'


def test_or_two_conditions():
    condition = Or(Less('age', Number(5)), Greater('age', Number(18)))
    assert condition.sql() == 'age < 5 OR age > 18'


def test_or_three_conditions():
    condition = Or(Equals('a', Number(1)), Equals('b', Number(2)), Equals('c', Number(3)))
    assert condition.sql() == 'a = 1 OR b = 2 OR c = 3'


def test_not():
    assert Not(Equals('active', Boolean(True))).sql() == 'NOT active = true'
