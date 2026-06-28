from typing import Optional, get_args

from surorm.data_model import Int, Option, String


def test_option_string_is_optional():
    assert Option[String] is Optional[String]


def test_option_int_is_optional():
    assert Option[Int] is Optional[Int]


def test_option_allows_none():
    T = Option[String]
    args = get_args(T)
    assert type(None) in args


def test_option_includes_inner_type():
    args = get_args(Option[String])
    assert String in args
