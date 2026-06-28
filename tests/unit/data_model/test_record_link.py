from surorm.data_model import RecordID, RecordLink


class _FakeModel:
    __name__ = 'FakeModel'


def test_name():
    assert RecordLink.name == 'record'


def test_class_getitem_creates_subclass():
    Linked = RecordLink[_FakeModel]
    assert issubclass(Linked, RecordLink)


def test_parameterized_stores_target():
    Linked = RecordLink[_FakeModel]
    assert Linked._target is _FakeModel


def test_to_surreal_from_record_id():
    rid = RecordID('user', 'alice')
    assert RecordLink.to_surreal(rid) == 'user:alice'


def test_to_surreal_from_plain_string():
    assert RecordLink.to_surreal('user:bob') == 'user:bob'


def test_to_python_from_record_id_passthrough():
    rid = RecordID('user', 'alice')
    assert RecordLink.to_python(rid) is rid


def test_to_python_from_string_returns_record_id():
    result = RecordLink.to_python('post:42')
    assert isinstance(result, RecordID)
    assert result.table == 'post'
    assert result.id_ == '42'


def test_to_python_non_string_passthrough():
    obj = object()
    assert RecordLink.to_python(obj) is obj
