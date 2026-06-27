from collections.abc import Sequence

from ..base import Operator
from ..types import Expression
from ..utils import render, render_value


class TwoOperandOperator(Operator):
    operation: Expression | None = None
    left_operand: Expression
    right_operand: Expression

    def __init__(self, left: Expression, right: Expression, operation: Expression | None = None, **kwargs):
        super().__init__(**kwargs)
        self.operation = operation or self.operation
        self.left_operand = left
        self.right_operand = right

    def sql(self) -> str:
        assert self.operation, 'Could not determine operation for this operator. Nothing provided.'
        return f'{render(self.left_operand)} {render(self.operation)} {render_value(self.right_operand)}'


class MultiOperandOperator(Operator):
    operation: Expression | None = None
    operands: Sequence[Expression] = []

    def __init__(self, *operands: Expression, operation: Expression | None = None, **kwargs):
        super().__init__(**kwargs)
        self.operation = operation or self.operation
        self.operands = operands

    def sql(self) -> str:
        prepared = list(map(render, self.operands))
        return f' {self.operation} '.join(prepared)


class PrefixUnaryOperator(Operator):
    operation: str
    operand: Expression

    def __init__(self, operand: Expression, **kwargs):
        super().__init__(**kwargs)
        self.operand = operand

    def sql(self) -> str:
        return f'{self.operation} {render(self.operand)}'


class PostfixOperator(Operator):
    operation: str
    operand: Expression

    def __init__(self, operand: Expression, **kwargs):
        super().__init__(**kwargs)
        self.operand = operand

    def sql(self) -> str:
        return f'{render(self.operand)} {self.operation}'
