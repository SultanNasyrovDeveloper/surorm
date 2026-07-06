from surorm.data_model import String
from surorm.data_model.option import Option
from surorm.orm.field import Field
from surorm.orm.models import Model
from surorm.statements import Select

from .models import User


class Contact(Model):
    __table__ = 'contact'
    first_name: String
    last_name: String
    full_name: Option[String] = Field(
        computed=lambda cls: cls.first_name + ' ' + cls.last_name, computed_in='orm'
    )
    slug: Option[String] = Field(computed=lambda cls: cls.first_name, computed_in='surreal')


def test_basic_columns_from_table():
    assert Select(User.name, User.age).from_(User).sql() == 'SELECT name, age FROM user'


def test_from_only():
    assert Select(User.name).from_(User, only=True).sql() == 'SELECT name FROM ONLY user'


def test_wildcard_string():
    assert Select('*').from_(User).sql() == 'SELECT * FROM user'


def test_where_single_condition():
    assert Select(User.name).from_(User).where(User.age > 18).sql() == 'SELECT name FROM user WHERE age > 18'


def test_where_two_calls_accumulate_in_order():
    q = Select(User.name).from_(User).where(User.age > 18).where(User.name == 'Alice')
    assert q.sql() == 'SELECT name FROM user WHERE age > 18 AND name = "Alice"'


def test_where_order_is_preserved():
    q1 = Select(User.name).from_(User).where(User.age > 18).where(User.name == 'Alice')
    q2 = Select(User.name).from_(User).where(User.name == 'Alice').where(User.age > 18)
    assert q1.sql() != q2.sql()


def test_limit():
    assert Select(User.name).from_(User).limit(10).sql() == 'SELECT name FROM user LIMIT 10'


def test_start():
    assert Select(User.name).from_(User).start(5).sql() == 'SELECT name FROM user START AT 5'


def test_fetch():
    assert Select(User.name).from_(User).fetch(User.name).sql() == 'SELECT name FROM user FETCH name'


def test_order_by_asc_default():
    assert (
        Select(User.name).from_(User).order_by(User.name).sql() == 'SELECT name FROM user ORDER BY name ASC'
    )


def test_order_by_desc():
    assert (
        Select(User.name).from_(User).order_by(User.name, direction='DESC').sql()
        == 'SELECT name FROM user ORDER BY name DESC'
    )


def test_limit_and_start_together():
    assert (
        Select(User.name).from_(User).limit(10).start(20).sql()
        == 'SELECT name FROM user LIMIT 10 START AT 20'
    )


def test_immutable_limit_does_not_affect_base():
    base = Select(User.name).from_(User)
    with_limit = base.limit(10)
    assert 'LIMIT' not in base.sql()
    assert 'LIMIT 10' in with_limit.sql()


def test_immutable_where_does_not_affect_base():
    base = Select(User.name).from_(User)
    with_where = base.where(User.age > 18)
    assert 'WHERE' not in base.sql()
    assert 'WHERE age > 18' in with_where.sql()


# --- computed fields ---


def test_select_star_auto_expands_orm_computed_fields():
    assert (
        Select('*').from_(Contact).sql() == 'SELECT *, first_name + " " + last_name as full_name FROM contact'
    )


def test_select_all_true_auto_expands_orm_computed_fields():
    assert (
        Select(all_=True).from_(Contact).sql()
        == 'SELECT *, first_name + " " + last_name as full_name FROM contact'
    )


def test_select_star_does_not_expand_surreal_computed_fields():
    assert 'slug' not in Select('*').from_(Contact).sql()


def test_select_star_with_extra_columns_combines_correctly():
    assert (
        Select('*', Contact.last_name).from_(Contact).sql()
        == 'SELECT *, first_name + " " + last_name as full_name, last_name FROM contact'
    )


def test_select_explicit_computed_column_gets_aliased():
    assert (
        Select(Contact.full_name).from_(Contact).sql()
        == 'SELECT first_name + " " + last_name as full_name FROM contact'
    )


def test_select_surreal_computed_column_renders_as_plain_column():
    assert Select(Contact.slug).from_(Contact).sql() == 'SELECT slug FROM contact'


def test_select_wildcard_without_from_does_not_crash():
    assert Select('*').sql() == 'SELECT *'
