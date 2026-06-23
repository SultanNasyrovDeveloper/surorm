from .base import PostfixOperator


class IsNone(PostfixOperator):
    operation = 'IS NONE'


class IsNotNone(PostfixOperator):
    operation = 'IS NOT NONE'


class IsNull(PostfixOperator):
    operation = 'IS NULL'


class IsNotNull(PostfixOperator):
    operation = 'IS NOT NULL'
