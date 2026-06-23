from surorm.data_model import Column, String
from surorm.operators import And, Equals, Greater, GreaterOrEqual, Less, LessOrEqual, NotEquals, Or


def test_column_renders_field_name():
    assert Column('name').sql() == 'name'


def test_column_eq(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right == left
    assert isinstance(operation, Equals)
    assert operation.left_operand == left
    assert operation.right_operand == right


def test_column_ne(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right != left
    assert isinstance(operation, NotEquals)
    assert operation.left_operand == left
    assert operation.right_operand == right


def test_column_gt(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right > left
    assert isinstance(operation, Greater)
    assert operation.left_operand == left
    assert operation.right_operand == right


def test_column_gte(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right >= left
    assert isinstance(operation, GreaterOrEqual)
    assert operation.left_operand == left
    assert operation.right_operand == right


def test_column_lt(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right < left
    assert isinstance(operation, Less)
    assert operation.left_operand == left
    assert operation.right_operand == right


def test_column_lte(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right <= left
    assert isinstance(operation, LessOrEqual)
    assert operation.left_operand == left
    assert operation.right_operand == right


def test_column_and(faker):
    right = Column(faker.word())
    left = Column(faker.word())
    operation = right & left
    assert isinstance(operation, And)
    assert operation.operands[0] == left
    assert operation.operands[1] == right


def test_column_or(faker):
    right = Column(faker.word())
    left = String(faker.first_name())
    operation = right | left
    assert isinstance(operation, Or)
    assert operation.operands[0] == left
    assert operation.operands[1] == right
