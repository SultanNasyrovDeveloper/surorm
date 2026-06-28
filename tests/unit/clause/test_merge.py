from surorm.clause import MergeClause
from surorm.data_model import Int


def test_merge_raw_values():
    assert MergeClause({'age': 31}).sql() == 'MERGE { age: 31 }'


def test_merge_renderable_values():
    assert MergeClause({'age': Int(31)}).sql() == 'MERGE { age: 31 }'


def test_merge_string_target_uses_render_value():
    assert MergeClause({'age': 31}, target='user').sql() == 'MERGE { age: 31 }'
