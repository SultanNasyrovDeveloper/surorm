from .base import MultiOperandOperator, PrefixUnaryOperator


class And(MultiOperandOperator):
    operation = 'AND'


class Or(MultiOperandOperator):
    operation = 'OR'


class Not(PrefixUnaryOperator):
    operation = 'NOT'
