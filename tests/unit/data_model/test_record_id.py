from surorm.data_model import RecordID


def test_is_str_subclass():
    assert isinstance(RecordID('user', 'alice'), str)


def test_name():
    assert RecordID.name == 'record'


def test_string_value():
    assert str(RecordID('user', 'alice')) == 'user:alice'


def test_equality_with_plain_str():
    assert RecordID('user', 'alice') == 'user:alice'


def test_table_property():
    assert RecordID('user', 'alice').table == 'user'


def test_id_property():
    assert RecordID('user', 'alice').id_ == 'alice'


def test_id_with_colon_in_value():
    rid = RecordID('temperature', 'London:2024')
    assert rid.table == 'temperature'
    assert rid.id_ == 'London:2024'


def test_parse_simple():
    rid = RecordID.parse('user:alice')
    assert rid.table == 'user'
    assert rid.id_ == 'alice'


def test_parse_splits_on_first_colon_only():
    rid = RecordID.parse('ns:some:complex:id')
    assert rid.table == 'ns'
    assert rid.id_ == 'some:complex:id'


def test_to_surreal_returns_string_form():
    assert RecordID.to_surreal(RecordID('user', 'alice')) == 'user:alice'


def test_sql_delegates_to_to_surreal():
    assert RecordID('post', '42').sql() == 'post:42'


def test_to_python_from_record_id_passthrough():
    rid = RecordID('user', 'alice')
    assert RecordID.to_python(rid) is rid


def test_to_python_from_string():
    result = RecordID.to_python('post:xyz')
    assert isinstance(result, RecordID)
    assert result.table == 'post'
    assert result.id_ == 'xyz'


def test_to_python_from_dict_tb_key():
    result = RecordID.to_python({'tb': 'user', 'id': 'alice'})
    assert result.table == 'user'
    assert result.id_ == 'alice'


def test_to_python_from_dict_table_key():
    result = RecordID.to_python({'table': 'post', 'id': '42'})
    assert result.table == 'post'


def test_to_python_from_sdk_object():
    class FakeSDKRecord:
        table = 'user'
        id = 'bob'

    result = RecordID.to_python(FakeSDKRecord())
    assert isinstance(result, RecordID)
    assert result.table == 'user'
    assert result.id_ == 'bob'


def test_to_python_parse_fallback():
    class Stringable:
        def __str__(self):
            return 'order:99'

    result = RecordID.to_python(Stringable())
    assert result.table == 'order'
    assert result.id_ == '99'
