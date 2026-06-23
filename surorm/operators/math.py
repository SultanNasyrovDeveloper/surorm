from .base import TwoOperandOperator


class Add(TwoOperandOperator):
    operation = '+'


class Subtract(TwoOperandOperator):
    operation = '-'


class Multiply(TwoOperandOperator):
    operation = '*'


class Divide(TwoOperandOperator):
    operation = '/'


class Power(TwoOperandOperator):
    operation = '**'


class Modulo(TwoOperandOperator):
    operation = '%'
