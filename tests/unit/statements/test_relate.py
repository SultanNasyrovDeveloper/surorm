from surorm.data_model.record import Record
from surorm.statements import Relate


def test_relate_single_in_out():
    assert (
        Relate('likes').from_(Record('user', 'alice')).to(Record('post', '1')).sql()
        == 'RELATE user:alice->likes->post:1'
    )


def test_relate_multiple_sources():
    assert (
        Relate('likes').from_(Record('user', 'alice'), Record('user', 'bob')).to(Record('post', '1')).sql()
        == 'RELATE [user:alice,user:bob]->likes->post:1'
    )


def test_relate_multiple_targets():
    assert (
        Relate('likes').from_(Record('user', 'alice')).to(Record('post', '1'), Record('post', '2')).sql()
        == 'RELATE user:alice->likes->[post:1,post:2]'
    )


def test_no_return_clause_by_default():
    assert 'RETURN' not in Relate('likes').from_(Record('user', 'alice')).to(Record('post', '1')).sql()


def test_return_after_explicit():
    assert (
        'RETURN AFTER'
        in Relate('likes').from_(Record('user', 'alice')).to(Record('post', '1')).return_('after').sql()
    )


def test_immutable_from_does_not_affect_base():
    base = Relate('likes')
    with_from = base.from_(Record('user', 'alice'))
    with_from_other = base.from_(Record('user', 'bob'))
    assert 'alice' not in with_from_other.sql()
    assert 'bob' not in with_from.sql()
