from surorm.data_model import Array, Int, String


def test_is_list_subclass():
    assert isinstance(Array([1, 2]), list)


def test_name():
    assert Array.name == 'array'


def test_to_surreal_fallback_uses_render_value():
    assert Array.to_surreal([1, 2, 3]) == '[1, 2, 3]'


def test_to_surreal_empty():
    assert Array.to_surreal([]) == '[]'


def test_to_python_returns_array_instance():
    assert isinstance(Array.to_python([1, 2]), Array)


def test_parameterized_string_to_surreal():
    assert Array[String].to_surreal(['a', 'b']) == '["a", "b"]'


def test_parameterized_int_to_surreal():
    assert Array[Int].to_surreal([1, 2, 3]) == '[1, 2, 3]'


def test_parameterized_empty_to_surreal():
    assert Array[String].to_surreal([]) == '[]'


def test_parameterized_single_element():
    assert Array[String].to_surreal(['only']) == '["only"]'


def test_parameterized_to_python_converts_items():
    result = Array[String].to_python(['x', 'y'])
    assert all(isinstance(v, String) for v in result)


def test_parameterized_schema_name():
    assert Array[String]._schema_name == 'array<string>'


def test_parameterized_is_array_subclass():
    assert isinstance(Array[Int]([1, 2]), Array)
