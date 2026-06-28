from surorm.data_model import String


def test_is_str_subclass():
    assert isinstance(String('hello'), str)


def test_equality_with_plain_str():
    assert String('hello') == 'hello'


def test_name():
    assert String.name == 'string'


def test_to_surreal_basic():
    assert String.to_surreal('Alice') == '"Alice"'


def test_to_surreal_escapes_double_quotes():
    assert String.to_surreal('say "hi"') == '"say \\"hi\\""'


def test_to_surreal_escapes_backslash():
    assert String.to_surreal('C:\\path') == '"C:\\\\path"'


def test_sql_delegates_to_to_surreal():
    assert String('Alice').sql() == '"Alice"'


def test_to_python_returns_string_instance():
    result = String.to_python('Alice')
    assert isinstance(result, String)
    assert result == 'Alice'


def test_validate_coerces_non_str():
    assert String(42) == '42'


def test_empty_string():
    assert String('').sql() == '""'
