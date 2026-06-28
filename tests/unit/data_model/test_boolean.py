from surorm.data_model import Boolean


def test_is_int_subclass():
    assert isinstance(Boolean(True), int)


def test_truthy():
    assert bool(Boolean(True)) is True


def test_falsy():
    assert bool(Boolean(False)) is False


def test_name():
    assert Boolean.name == 'bool'


def test_to_surreal_true():
    assert Boolean.to_surreal(True) == 'true'


def test_to_surreal_false():
    assert Boolean.to_surreal(False) == 'false'


def test_sql_true():
    assert Boolean(True).sql() == 'true'


def test_sql_false():
    assert Boolean(False).sql() == 'false'


def test_to_python_from_str_true():
    result = Boolean.to_python('true')
    assert bool(result) is True


def test_to_python_from_str_false():
    result = Boolean.to_python('false')
    assert bool(result) is False


def test_to_python_from_int():
    assert bool(Boolean.to_python(1)) is True
    assert bool(Boolean.to_python(0)) is False


def test_to_python_case_insensitive():
    assert bool(Boolean.to_python('True')) is True
    assert bool(Boolean.to_python('FALSE')) is False
