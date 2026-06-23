from .base import TwoOperandOperator


class In(TwoOperandOperator):
    operation = 'IN'


class NotIn(TwoOperandOperator):
    operation = 'NOT IN'


class Contains(TwoOperandOperator):
    operation = 'CONTAINS'


class ContainsNot(TwoOperandOperator):
    operation = 'CONTAINSNOT'


class ContainsAll(TwoOperandOperator):
    operation = 'CONTAINSALL'


class ContainsAny(TwoOperandOperator):
    operation = 'CONTAINSANY'


class ContainsNone(TwoOperandOperator):
    operation = 'CONTAINSNONE'
