import pytest

from surorm.data_model import UUID

_VALID = '01924b3c-f1a2-7e3d-a001-2f4b8c9d0e1f'


def test_is_str_subclass():
    assert isinstance(UUID(_VALID), str)


def test_name():
    assert UUID.name == 'uuid'


def test_stores_normalized_string():
    assert UUID(_VALID) == _VALID


def test_validate_normalizes_uppercase():
    assert UUID(_VALID.upper()) == _VALID


def test_validate_rejects_invalid_uuid():
    with pytest.raises(ValueError):
        UUID('not-a-uuid')


def test_to_surreal_wraps_with_u_prefix():
    assert UUID.to_surreal(_VALID) == f'u"{_VALID}"'


def test_sql_delegates_to_to_surreal():
    assert UUID(_VALID).sql() == f'u"{_VALID}"'


def test_to_python_from_raw_string():
    result = UUID.to_python(_VALID)
    assert isinstance(result, UUID)
    assert result == _VALID


def test_to_python_from_surreal_formatted():
    result = UUID.to_python(f'u"{_VALID}"')
    assert isinstance(result, UUID)
    assert result == _VALID
