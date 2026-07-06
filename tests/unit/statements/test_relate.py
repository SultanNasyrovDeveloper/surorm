from surorm.data_model import RecordID
from surorm.statements import Relate


def test_relate_single_in_out():
    assert (
        Relate('likes').from_(RecordID('user', 'alice')).to(RecordID('post', '1')).sql()
        == 'RELATE user:alice->likes->post:1'
    )


def test_relate_multiple_sources():
    assert (
        Relate('likes')
        .from_(RecordID('user', 'alice'), RecordID('user', 'bob'))
        .to(RecordID('post', '1'))
        .sql()
        == 'RELATE [user:alice,user:bob]->likes->post:1'
    )


def test_relate_multiple_targets():
    assert (
        Relate('likes')
        .from_(RecordID('user', 'alice'))
        .to(RecordID('post', '1'), RecordID('post', '2'))
        .sql()
        == 'RELATE user:alice->likes->[post:1,post:2]'
    )


def test_no_return_clause_by_default():
    assert 'RETURN' not in Relate('likes').from_(RecordID('user', 'alice')).to(RecordID('post', '1')).sql()


def test_return_after_explicit():
    assert (
        'RETURN AFTER'
        in Relate('likes').from_(RecordID('user', 'alice')).to(RecordID('post', '1')).return_('after').sql()
    )


def test_immutable_from_does_not_affect_base():
    base = Relate('likes')
    with_from = base.from_(RecordID('user', 'alice'))
    with_from_other = base.from_(RecordID('user', 'bob'))
    assert 'alice' not in with_from_other.sql()
    assert 'bob' not in with_from.sql()


def test_relate_with_set():
    assert (
        Relate('likes').from_(RecordID('user', 'alice')).to(RecordID('post', '1')).set(rating=5).sql()
        == 'RELATE user:alice->likes->post:1 SET rating = 5'
    )


def test_relate_with_content():
    assert (
        Relate('likes')
        .from_(RecordID('user', 'alice'))
        .to(RecordID('post', '1'))
        .content({'rating': 5})
        .sql()
        == 'RELATE user:alice->likes->post:1 CONTENT { rating: 5 }'
    )


def test_relate_set_and_content_are_mutually_exclusive():
    stmt = Relate('likes').from_(RecordID('user', 'alice')).to(RecordID('post', '1'))
    set_then_content = stmt.set(rating=5).content({'rating': 1}).sql()
    assert set_then_content == 'RELATE user:alice->likes->post:1 CONTENT { rating: 1 }'
    content_then_set = stmt.content({'rating': 1}).set(rating=5).sql()
    assert content_then_set == 'RELATE user:alice->likes->post:1 SET rating = 5'
