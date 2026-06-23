from .base import TwoOperandOperator


class Equals(TwoOperandOperator):
    operation = '='


class NotEquals(TwoOperandOperator):
    operation = '!='


class Greater(TwoOperandOperator):
    operation = '>'


class GreaterOrEqual(TwoOperandOperator):
    operation = '>='


class Less(TwoOperandOperator):
    operation = '<'


class LessOrEqual(TwoOperandOperator):
    operation = '<='


class Like(TwoOperandOperator):
    operation = '~'


class NotLike(TwoOperandOperator):
    operation = '!~'


class AllEqual(TwoOperandOperator):
    operation = '*='


class AnyEqual(TwoOperandOperator):
    operation = '?='
