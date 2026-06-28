from surorm.clause import WhereClause
from surorm.data_model import Boolean, Int, String
from surorm.operators.comparison import Equals, Greater


def test_where_single_condition():
    assert WhereClause(Greater('age', Int(18))).sql() == 'WHERE age > 18'


def test_where_multiple_conditions_joined_with_and():
    assert (
        WhereClause(Greater('age', Int(18)), Equals('active', Boolean(True))).sql()
        == 'WHERE age > 18 AND active = true'
    )


def test_where_preserves_condition_order():
    assert (
        WhereClause(Equals('a', Int(1)), Equals('b', Int(2)), Equals('c', Int(3))).sql()
        == 'WHERE a = 1 AND b = 2 AND c = 3'
    )


def test_where_string_condition():
    assert WhereClause(Equals('name', String('Alice'))).sql() == 'WHERE name = "Alice"'
