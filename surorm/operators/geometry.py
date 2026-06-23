from .base import TwoOperandOperator


class Inside(TwoOperandOperator):
    operation = 'INSIDE'


class NotInside(TwoOperandOperator):
    operation = 'NOTINSIDE'


class AllInside(TwoOperandOperator):
    operation = 'ALLINSIDE'


class AnyInside(TwoOperandOperator):
    operation = 'ANYINSIDE'


class NoneInside(TwoOperandOperator):
    operation = 'NONEINSIDE'


class Outside(TwoOperandOperator):
    operation = 'OUTSIDE'


class Intersects(TwoOperandOperator):
    operation = 'INTERSECTS'
