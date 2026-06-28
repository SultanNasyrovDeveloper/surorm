import pytest

from surorm.data_model import File, String


def test_is_string_subclass():
    assert isinstance(File('s3://bucket/path'), String)


def test_name():
    assert File.name == 'file'


def test_accepts_double_slash_protocol():
    assert File('s3://bucket/key') == 's3://bucket/key'


def test_accepts_single_slash_protocol():
    assert File('bucket:/path/to/file') == 'bucket:/path/to/file'


def test_validate_rejects_plain_path():
    with pytest.raises(ValueError):
        File('/no/protocol')


def test_validate_rejects_no_slash():
    with pytest.raises(ValueError):
        File('justword')


def test_to_surreal_wraps_with_f_prefix():
    assert File.to_surreal('s3://bucket/key') == 'f"s3://bucket/key"'


def test_to_surreal_escapes_double_quotes():
    assert File.to_surreal('bucket:/path/with"quote') == 'f"bucket:/path/with\\"quote"'


def test_sql_delegates_to_to_surreal():
    assert File('s3://bucket/key').sql() == 'f"s3://bucket/key"'


def test_to_python_from_plain_ref():
    result = File.to_python('s3://bucket/file.txt')
    assert isinstance(result, File)
    assert result == 's3://bucket/file.txt'


def test_to_python_strips_f_wrapper():
    result = File.to_python('f"s3://bucket/file.txt"')
    assert result == 's3://bucket/file.txt'
