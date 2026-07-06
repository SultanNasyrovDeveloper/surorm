from surorm.data_model import Int, String
from surorm.statements import DefineField, DefineIndex, DefineTable

from .models import User

# --- DefineTable ---


def test_define_table_schemaless_by_default():
    assert DefineTable(User).sql() == 'DEFINE TABLE user SCHEMALESS TYPE NORMAL'


def test_define_table_schemafull():
    assert DefineTable(User).schemafull(True).sql() == 'DEFINE TABLE user SCHEMAFULL TYPE NORMAL'


def test_define_table_overwrite():
    assert DefineTable(User).overwrite(True).sql() == 'DEFINE TABLE OVERWRITE user SCHEMALESS TYPE NORMAL'


def test_define_table_if_not_exists():
    assert (
        DefineTable(User).if_not_exists(True).sql()
        == 'DEFINE TABLE IF NOT EXISTS user SCHEMALESS TYPE NORMAL'
    )


def test_define_table_relation_type():
    assert (
        DefineTable(User).type('relation', from_='user', to='post').sql()
        == 'DEFINE TABLE user SCHEMALESS TYPE RELATION FROM user TO post'
    )


def test_define_table_string_name():
    assert DefineTable('product').schemafull(True).sql() == 'DEFINE TABLE product SCHEMAFULL TYPE NORMAL'


# --- DefineField ---


def test_define_field_string_type():
    assert DefineField(User.name, String).on(User).sql() == 'DEFINE FIELD name ON TABLE user TYPE string'


def test_define_field_int_type():
    assert DefineField(User.age, Int).on(User).sql() == 'DEFINE FIELD age ON TABLE user TYPE int'


def test_define_field_overwrite():
    assert (
        DefineField(User.name, String).on(User).overwrite(True).sql()
        == 'DEFINE FIELD OVERWRITE name ON TABLE user TYPE string'
    )


def test_define_field_if_not_exists():
    assert (
        DefineField(User.name, String).on(User).if_not_exists(True).sql()
        == 'DEFINE FIELD IF NOT EXISTS name ON TABLE user TYPE string'
    )


def test_define_field_with_default():
    assert (
        DefineField(User.name, String).on(User).default(String('Alice')).sql()
        == 'DEFINE FIELD name ON TABLE user TYPE string DEFAULT "Alice"'
    )


def test_define_field_with_value():
    assert (
        DefineField(User.name, String).on(User).value(String('Alice')).sql()
        == 'DEFINE FIELD name ON TABLE user TYPE string VALUE "Alice"'
    )


def test_define_field_with_value_expression():
    assert (
        DefineField(User.name, String).on(User).value(User.age).sql()
        == 'DEFINE FIELD name ON TABLE user TYPE string VALUE age'
    )


def test_define_field_value_and_default_together_ordering():
    assert (
        DefineField(User.name, String).on(User).value(User.age).default(String('Alice')).sql()
        == 'DEFINE FIELD name ON TABLE user TYPE string VALUE age DEFAULT "Alice"'
    )


def test_define_field_flexible():
    assert (
        DefineField(User.name, String).on(User).type(String, is_flexible=True).sql()
        == 'DEFINE FIELD name ON TABLE user FLEXIBLE TYPE string'
    )


def test_define_field_requires_table():
    import pytest

    with pytest.raises(AssertionError):
        DefineField(User.name, String).sql()


# --- DefineIndex ---


def test_define_index_basic():
    assert (
        DefineIndex('user_name').on('user').columns('name').sql()
        == 'DEFINE INDEX user_name ON TABLE user COLUMNS name'
    )


def test_define_index_multi_column():
    assert (
        DefineIndex('user_name_age').on('user').columns('name', 'age').sql()
        == 'DEFINE INDEX user_name_age ON TABLE user COLUMNS name, age'
    )


def test_define_index_overwrite():
    assert (
        DefineIndex('user_name').on('user').columns('name').overwrite(True).sql()
        == 'DEFINE INDEX OVERWRITE user_name ON TABLE user COLUMNS name'
    )


def test_define_index_if_not_exists():
    assert (
        DefineIndex('user_name').on('user').columns('name').if_not_exists(True).sql()
        == 'DEFINE INDEX IF NOT EXISTS user_name ON TABLE user COLUMNS name'
    )


def test_define_index_search():
    assert (
        DefineIndex('user_name_search').on('user').columns('name').search('ascii', 'bm25').sql()
        == 'DEFINE INDEX user_name_search ON TABLE user COLUMNS name SEARCH ANALYZER ascii bm25'
    )


def test_define_index_search_highlighted():
    assert (
        DefineIndex('user_name_search')
        .on('user')
        .columns('name')
        .search('ascii', 'bm25', is_highlighted=True)
        .sql()
        == 'DEFINE INDEX user_name_search ON TABLE user COLUMNS name SEARCH ANALYZER ascii bm25 HIGHLIGHTS'
    )
