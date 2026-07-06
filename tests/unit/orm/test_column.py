from surorm.data_model import String
from surorm.operators import Add, And, Equals, Greater, GreaterOrEqual, Less, LessOrEqual, NotEquals, Or
from surorm.orm.column import Column


def test_column_renders_field_name():
    assert Column('name').sql() == 'name'


def test_column_eq(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col == val
    assert isinstance(operation, Equals)
    assert operation.left_operand is col
    assert operation.right_operand is val


def test_column_ne(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col != val
    assert isinstance(operation, NotEquals)
    assert operation.left_operand is col
    assert operation.right_operand is val


def test_column_gt(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col > val
    assert isinstance(operation, Greater)
    assert operation.left_operand is col
    assert operation.right_operand is val


def test_column_gte(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col >= val
    assert isinstance(operation, GreaterOrEqual)
    assert operation.left_operand is col
    assert operation.right_operand is val


def test_column_lt(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col < val
    assert isinstance(operation, Less)
    assert operation.left_operand is col
    assert operation.right_operand is val


def test_column_lte(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col <= val
    assert isinstance(operation, LessOrEqual)
    assert operation.left_operand is col
    assert operation.right_operand is val


def test_column_and(faker):
    col_a = Column(faker.word())
    col_b = Column(faker.word())
    operation = col_a & col_b
    assert isinstance(operation, And)
    assert operation.operands[0] is col_a
    assert operation.operands[1] is col_b


def test_column_or(faker):
    col = Column(faker.word())
    val = String(faker.first_name())
    operation = col | val
    assert isinstance(operation, Or)
    assert operation.operands[0] is col
    assert operation.operands[1] is val


def test_column_add(faker):
    col_a = Column(faker.word())
    col_b = Column(faker.word())
    operation = col_a + col_b
    assert isinstance(operation, Add)
    assert operation.left_operand is col_a
    assert operation.right_operand is col_b


def test_column_add_with_string_literal(faker):
    col = Column(faker.word())
    operation = col + ' '
    assert isinstance(operation, Add)
    assert operation.sql() == f'{col.name} + " "'


def test_column_radd_with_string_literal(faker):
    col = Column(faker.word())
    operation = ' ' + col
    assert isinstance(operation, Add)
    # left operand of TwoOperandOperator renders via render() (bare), not render_value()
    assert operation.sql() == f'  + {col.name}'


def test_column_add_chains_via_operator(faker):
    col_a = Column(faker.word())
    col_b = Column(faker.word())
    col_c = Column(faker.word())
    operation = (col_a + col_b) + col_c
    assert isinstance(operation, Add)
    assert operation.sql() == f'{col_a.name} + {col_b.name} + {col_c.name}'
