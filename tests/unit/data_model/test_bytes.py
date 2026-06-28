from surorm.data_model import Bytes


def test_is_bytes_subclass():
    assert isinstance(Bytes(b'hello'), bytes)


def test_name():
    assert Bytes.name == 'bytes'


def test_from_bytes():
    assert Bytes(b'Hello') == b'Hello'


def test_from_hex_string():
    assert Bytes('48656c6c6f') == b'Hello'


def test_to_surreal_hex_encoded_uppercase():
    assert Bytes.to_surreal(b'Hello') == 'b"48656C6C6F"'


def test_to_surreal_empty():
    assert Bytes.to_surreal(b'') == 'b""'


def test_to_surreal_binary_data():
    assert Bytes.to_surreal(b'\x00\xff') == 'b"00FF"'


def test_sql_delegates_to_to_surreal():
    assert Bytes(b'Hello').sql() == 'b"48656C6C6F"'


def test_to_python_from_bytes():
    result = Bytes.to_python(b'Hello')
    assert isinstance(result, Bytes)
    assert result == b'Hello'


def test_to_python_passthrough_bytes_instance():
    result = Bytes.to_python(b'\xde\xad\xbe\xef')
    assert result == b'\xde\xad\xbe\xef'
