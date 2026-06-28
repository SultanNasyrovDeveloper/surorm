from surorm.data_model import Set, String, SurrealSet


def test_is_set_subclass():
    assert isinstance(SurrealSet({1, 2}), set)


def test_name():
    assert SurrealSet.name == 'set'


def test_set_alias():
    assert Set is SurrealSet


def test_to_surreal_empty():
    assert SurrealSet.to_surreal(set()) == '{,}'


def test_to_surreal_single_element():
    result = SurrealSet.to_surreal({'only'})
    assert result == '{"only",}' or result.startswith('{') and result.endswith(',}')


def test_to_surreal_multi_element_contains_all_items():
    result = SurrealSet.to_surreal({'a', 'b'})
    assert result.startswith('{') and result.endswith('}')
    assert '"a"' in result
    assert '"b"' in result


def test_to_python_returns_surreal_set():
    assert isinstance(SurrealSet.to_python({1, 2}), SurrealSet)


def test_parameterized_empty_to_surreal():
    assert Set[String].to_surreal(set()) == '{,}'


def test_parameterized_single_element_trailing_comma():
    result = Set[String].to_surreal({'python'})
    assert result == '{"python",}'


def test_parameterized_multi_element_contains_all():
    result = Set[String].to_surreal({'python', 'surrealdb'})
    assert '"python"' in result
    assert '"surrealdb"' in result
    assert result.startswith('{')
    assert result.endswith('}')
    assert not result.endswith(',}')


def test_parameterized_to_python_converts_items():
    result = Set[String].to_python({'x', 'y'})
    assert all(isinstance(v, String) for v in result)


def test_parameterized_schema_name():
    assert Set[String]._schema_name == 'set<string>'


def test_parameterized_is_surreal_set_subclass():
    assert isinstance(Set[String]({'a'}), SurrealSet)
