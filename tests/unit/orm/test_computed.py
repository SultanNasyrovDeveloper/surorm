import pytest

from surorm.orm.column import Column
from surorm.orm.computed import ComputedColumn, ComputedFieldDescriptor, ComputedMeta, find_computed_meta


class Dummy:
    """Plain stand-in for a Model class, used to test ComputedFieldDescriptor
    in isolation before ModelMeta wiring exists."""


def _install(owner: type, name: str, descriptor: ComputedFieldDescriptor) -> None:
    setattr(owner, name, descriptor)


def test_find_computed_meta_returns_marker_when_present():
    meta = ComputedMeta(computed=lambda cls: None, computed_in='orm')

    class FakeFieldInfo:
        metadata = [meta]

    assert find_computed_meta(FakeFieldInfo()) is meta


def test_find_computed_meta_returns_none_when_absent():
    class FakeFieldInfo:
        metadata = []

    assert find_computed_meta(FakeFieldInfo()) is None


def test_orm_computed_descriptor_class_access_returns_computed_column():
    class Owner(Dummy):
        first_name = Column('first_name')

    descriptor = ComputedFieldDescriptor('full_name', lambda cls: cls.first_name, 'orm')
    _install(Owner, 'full_name', descriptor)

    result = Owner.full_name
    assert isinstance(result, ComputedColumn)
    assert result.name == 'full_name'
    assert result.sql() == 'first_name'
    assert result.as_select_sql() == 'first_name as full_name'


def test_surreal_computed_descriptor_class_access_returns_plain_column():
    class Owner(Dummy):
        first_name = Column('first_name')

    descriptor = ComputedFieldDescriptor('slug', lambda cls: cls.first_name, 'surreal')
    _install(Owner, 'slug', descriptor)

    result = Owner.slug
    assert type(result) is Column
    assert result.sql() == 'slug'


def test_descriptor_instance_access_returns_stored_value():
    descriptor = ComputedFieldDescriptor('slug', lambda cls: None, 'surreal')

    class Owner(Dummy):
        slug = descriptor

    instance = Owner()
    instance.__dict__['slug'] = 'hello'
    assert descriptor.__get__(instance, Owner) == 'hello'


def test_descriptor_set_raises():
    descriptor = ComputedFieldDescriptor('slug', lambda cls: None, 'surreal')

    class Owner(Dummy):
        slug = descriptor

    with pytest.raises(AttributeError):
        descriptor.__set__(Owner(), 'x')


def test_resolution_is_memoized():
    calls = []

    def builder(cls):
        calls.append(1)
        return cls.first_name

    class Owner(Dummy):
        first_name = Column('first_name')

    descriptor = ComputedFieldDescriptor('full_name', builder, 'orm')
    _install(Owner, 'full_name', descriptor)

    Owner.full_name
    Owner.full_name
    assert len(calls) == 1


def test_self_referencing_computed_field_raises():
    class Owner(Dummy):
        pass

    descriptor = ComputedFieldDescriptor('loop', lambda cls: cls.loop, 'orm')
    _install(Owner, 'loop', descriptor)

    with pytest.raises(ValueError, match='Circular reference'):
        Owner.loop


def test_mutual_cycle_raises():
    class Owner(Dummy):
        pass

    a = ComputedFieldDescriptor('a', lambda cls: cls.b, 'orm')
    b = ComputedFieldDescriptor('b', lambda cls: cls.a, 'orm')
    _install(Owner, 'a', a)
    _install(Owner, 'b', b)

    with pytest.raises(ValueError, match='Circular reference'):
        Owner.a


def test_surreal_referencing_orm_raises():
    class Owner(Dummy):
        pass

    full_name = ComputedFieldDescriptor('full_name', lambda cls: 'x', 'orm')
    slug = ComputedFieldDescriptor('slug', lambda cls: cls.full_name, 'surreal')
    _install(Owner, 'full_name', full_name)
    _install(Owner, 'slug', slug)

    # ModelMeta's eager validation pass calls _resolve() directly on every
    # newly-declared computed descriptor (regardless of kind) so that
    # forbidden references are caught at class-definition time even though
    # surreal-kind __get__ never calls _resolve() on its own.
    with pytest.raises(ValueError, match='cannot reference'):
        slug._resolve(Owner)


def test_orm_referencing_surreal_is_allowed():
    class Owner(Dummy):
        pass

    slug = ComputedFieldDescriptor('slug', lambda cls: 'x', 'surreal')
    display = ComputedFieldDescriptor('display', lambda cls: cls.slug, 'orm')
    _install(Owner, 'slug', slug)
    _install(Owner, 'display', display)

    result = Owner.display
    assert isinstance(result, ComputedColumn)
    assert result.sql() == 'slug'
