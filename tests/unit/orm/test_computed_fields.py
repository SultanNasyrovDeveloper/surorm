import pytest

from surorm.data_model import Int, String
from surorm.data_model.option import Option
from surorm.orm.column import Column
from surorm.orm.computed import ComputedColumn
from surorm.orm.field import Field
from surorm.orm.models import EmbeddedModel, Model


class User(Model):
    __table__ = 'user'
    first_name: String
    last_name: String
    age: Int
    full_name: Option[String] = Field(
        computed=lambda cls: cls.first_name + ' ' + cls.last_name, computed_in='orm'
    )
    display_name: Option[String] = Field(computed=lambda cls: cls.full_name + '!', computed_in='orm')
    slug: Option[String] = Field(computed=lambda cls: cls.first_name, computed_in='surreal')


# --- class-level access ---


def test_orm_computed_class_access_returns_computed_column():
    assert isinstance(User.full_name, ComputedColumn)


def test_orm_computed_bare_sql_renders_expr_without_alias():
    assert User.full_name.sql() == 'first_name + " " + last_name'


def test_orm_computed_chained_reference_renders_full_bare_expr():
    assert User.display_name.sql() == 'first_name + " " + last_name + "!"'


def test_surreal_computed_class_access_returns_plain_column():
    assert type(User.slug) is Column
    assert User.slug.sql() == 'slug'


# --- context-sensitive rendering ---


def test_orm_computed_used_in_where_renders_bare():
    from surorm.clause.where import WhereClause

    condition = User.full_name == 'Bob Smith'
    clause = WhereClause(condition)
    assert clause.sql() == 'WHERE first_name + " " + last_name = "Bob Smith"'


def test_orm_computed_used_in_order_by_renders_bare():
    from surorm.clause.order_by import OrderByClause

    clause = OrderByClause(User.full_name)
    assert clause.sql() == 'ORDER BY first_name + " " + last_name ASC'


# --- declaration-order independence ---


def test_forward_reference_within_class_body_works():
    class Forward(Model):
        __table__ = 'forward'
        first: Option[String] = Field(computed=lambda cls: cls.second, computed_in='orm')
        second: String

    assert Forward.first.sql() == 'second'


def test_backward_reference_within_class_body_works():
    class Backward(Model):
        __table__ = 'backward'
        first: String
        second: Option[String] = Field(computed=lambda cls: cls.first, computed_in='orm')

    assert Backward.second.sql() == 'first'


# --- chaining validation ---


def test_surreal_referencing_orm_raises_at_class_definition():
    with pytest.raises(ValueError, match='cannot reference'):

        class Bad(Model):
            __table__ = 'bad'
            first: String
            full_name: Option[String] = Field(computed=lambda cls: cls.first, computed_in='orm')
            slug: Option[String] = Field(computed=lambda cls: cls.full_name, computed_in='surreal')


def test_self_referencing_computed_field_raises():
    with pytest.raises(ValueError, match='Circular reference'):

        class Loop(Model):
            __table__ = 'loop'
            x: Option[String] = Field(computed=lambda cls: cls.x, computed_in='orm')


def test_mutual_cycle_raises():
    with pytest.raises(ValueError, match='Circular reference'):

        class Cycle(Model):
            __table__ = 'cycle'
            a: Option[String] = Field(computed=lambda cls: cls.b, computed_in='orm')
            b: Option[String] = Field(computed=lambda cls: cls.a, computed_in='orm')


# --- Field()/annotation validation ---


def test_computed_field_non_option_annotation_raises():
    with pytest.raises(TypeError, match='Option'):

        class BadAnnotation(Model):
            __table__ = 'bad_annotation'
            first: String
            full_name: String = Field(computed=lambda cls: cls.first, computed_in='orm')


def test_computed_field_not_allowed_on_embedded_model():
    with pytest.raises(TypeError, match='EmbeddedModel'):

        class BadEmbedded(EmbeddedModel):
            first: String
            full_name: Option[String] = Field(computed=lambda cls: cls.first, computed_in='orm')


# --- read-only enforcement ---


def test_orm_computed_field_readonly_assignment_raises():
    user = User(first_name='John', last_name='Doe', age=30)
    with pytest.raises(AttributeError):
        user.full_name = 'x'


def test_surreal_computed_field_readonly_assignment_raises():
    user = User(first_name='John', last_name='Doe', age=30)
    with pytest.raises(AttributeError):
        user.slug = 'x'


def test_plain_field_assignment_still_works():
    user = User(first_name='John', last_name='Doe', age=30)
    user.first_name = 'Jane'
    assert user.first_name == 'Jane'


# --- dirty tracking / snapshot exclusion ---


def test_computed_fields_excluded_from_changed_fields():
    user = User(first_name='John', last_name='Doe', age=30)
    user.age = 31
    changed = user.changed_fields()
    assert changed == {'age': 31}
    assert 'full_name' not in changed
    assert 'display_name' not in changed
    assert 'slug' not in changed


def test_is_dirty_false_on_construction():
    user = User(first_name='John', last_name='Doe', age=30)
    assert not user.is_dirty()


def test_snapshot_exclude_contains_computed_fields_and_id():
    assert User.__snapshot_exclude__ == {'id', 'full_name', 'display_name', 'slug'}


# --- inheritance ---


def test_inherited_computed_fields_merge_across_subclasses():
    class AdminUser(User):
        role: String
        greeting: Option[String] = Field(computed=lambda cls: cls.full_name + '!!', computed_in='orm')

    assert set(AdminUser.__computed_fields__) == {'full_name', 'display_name', 'slug', 'greeting'}
    assert AdminUser.greeting.sql() == 'first_name + " " + last_name + "!!"'
