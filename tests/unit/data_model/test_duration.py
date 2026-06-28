import datetime

import pytest

from surorm.data_model import Duration


def test_is_timedelta_subclass():
    assert isinstance(Duration(datetime.timedelta(hours=1)), datetime.timedelta)


def test_name():
    assert Duration.name == 'duration'


def test_from_timedelta():
    td = datetime.timedelta(hours=1, minutes=30)
    assert Duration(td).total_seconds() == 5400


def test_from_string_hours_minutes():
    assert Duration('1h30m') == datetime.timedelta(hours=1, minutes=30)


def test_from_string_days():
    assert Duration('2d') == datetime.timedelta(days=2)


def test_from_string_weeks():
    assert Duration('1w') == datetime.timedelta(weeks=1)


def test_from_string_seconds():
    assert Duration('90s') == datetime.timedelta(seconds=90)


def test_from_string_milliseconds():
    assert Duration('500ms') == datetime.timedelta(milliseconds=500)


def test_from_string_microseconds():
    assert Duration('1us') == datetime.timedelta(microseconds=1)


def test_from_string_combined():
    assert Duration('1d2h30m') == datetime.timedelta(days=1, hours=2, minutes=30)


def test_validate_rejects_invalid_type():
    with pytest.raises(ValueError):
        Duration(42)


def test_to_surreal_hours_minutes():
    assert Duration.to_surreal(datetime.timedelta(hours=1, minutes=30)) == '1h30m'


def test_to_surreal_days():
    assert Duration.to_surreal(datetime.timedelta(days=2)) == '2d'


def test_to_surreal_weeks():
    assert Duration.to_surreal(datetime.timedelta(weeks=2)) == '2w'


def test_to_surreal_zero():
    assert Duration.to_surreal(datetime.timedelta(0)) == '0s'


def test_to_surreal_with_microseconds():
    assert Duration.to_surreal(datetime.timedelta(microseconds=500000)) == '500000us'


def test_to_surreal_hours_and_seconds():
    assert Duration.to_surreal(datetime.timedelta(hours=1, seconds=30)) == '1h30s'


def test_sql_delegates_to_to_surreal():
    assert Duration(datetime.timedelta(hours=1)).sql() == '1h'


def test_to_python_from_timedelta():
    td = datetime.timedelta(minutes=5)
    result = Duration.to_python(td)
    assert isinstance(result, Duration)
    assert result == td


def test_to_python_from_string():
    result = Duration.to_python('2h')
    assert isinstance(result, Duration)
    assert result == datetime.timedelta(hours=2)
