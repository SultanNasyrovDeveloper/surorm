import datetime

import pytest

from surorm.data_model import Datetime

_UTC = datetime.timezone.utc
_DT = datetime.datetime(2024, 1, 15, 9, 30, 0, tzinfo=_UTC)


def test_is_datetime_subclass():
    assert isinstance(Datetime(_DT), datetime.datetime)


def test_name():
    assert Datetime.name == 'datetime'


def test_from_datetime_preserves_fields():
    dt = Datetime(_DT)
    assert (dt.year, dt.month, dt.day) == (2024, 1, 15)
    assert (dt.hour, dt.minute, dt.second) == (9, 30, 0)


def test_from_iso_string_with_z():
    dt = Datetime('2024-01-15T09:30:00Z')
    assert dt.year == 2024
    assert dt.tzinfo == _UTC


def test_from_iso_string_without_z():
    dt = Datetime('2024-01-15T09:30:00')
    assert dt.year == 2024


def test_validate_rejects_invalid_type():
    with pytest.raises((ValueError, TypeError)):
        Datetime(12345)


def test_to_surreal_format():
    assert Datetime.to_surreal(_DT) == 'd"2024-01-15T09:30:00Z"'


def test_to_surreal_naive_assumes_utc():
    naive = datetime.datetime(2024, 6, 1, 12, 0, 0)
    assert Datetime.to_surreal(naive) == 'd"2024-06-01T12:00:00Z"'


def test_to_surreal_converts_to_utc():
    tz_plus2 = datetime.timezone(datetime.timedelta(hours=2))
    dt = datetime.datetime(2024, 1, 15, 11, 30, 0, tzinfo=tz_plus2)
    assert Datetime.to_surreal(dt) == 'd"2024-01-15T09:30:00Z"'


def test_sql_delegates_to_to_surreal():
    assert Datetime(_DT).sql() == 'd"2024-01-15T09:30:00Z"'


def test_to_python_from_datetime():
    result = Datetime.to_python(_DT)
    assert isinstance(result, Datetime)
    assert result.year == 2024


def test_to_python_from_string():
    result = Datetime.to_python('2024-01-15T09:30:00Z')
    assert isinstance(result, Datetime)
    assert result.year == 2024
