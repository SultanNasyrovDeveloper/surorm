from surorm.data_model import Boolean, Int
from surorm.operators.comparison import Equals, Greater, Less
from surorm.operators.logical import And, Not, Or


def test_and_two_conditions():
    condition = And(Greater('age', Int(18)), Equals('active', Boolean(True)))
    assert condition.sql() == 'age > 18 AND active = true'


def test_and_three_conditions():
    condition = And(Greater('age', Int(18)), Less('age', Int(65)), Equals('active', Boolean(True)))
    assert condition.sql() == 'age > 18 AND age < 65 AND active = true'


def test_or_two_conditions():
    condition = Or(Less('age', Int(5)), Greater('age', Int(18)))
    assert condition.sql() == 'age < 5 OR age > 18'


def test_or_three_conditions():
    condition = Or(Equals('a', Int(1)), Equals('b', Int(2)), Equals('c', Int(3)))
    assert condition.sql() == 'a = 1 OR b = 2 OR c = 3'


def test_not():
    assert Not(Equals('active', Boolean(True))).sql() == 'NOT active = true'
