from surorm.data_model import Range


def test_name():
    assert Range.name == 'range'


def test_basic_exclusive_end():
    assert Range(start=0, end=10).sql() == '0..10'


def test_inclusive_end():
    assert Range(start=0, end=10, end_inclusive=True).sql() == '0..=10'


def test_exclusive_start_inclusive_end():
    assert Range(start=0, end=10, start_exclusive=True, end_inclusive=True).sql() == '0>..=10'


def test_exclusive_start_exclusive_end():
    assert Range(start=0, end=10, start_exclusive=True).sql() == '0>..10'


def test_unbounded_above():
    assert Range(start=5).sql() == '5..'


def test_unbounded_below():
    assert Range(end=10).sql() == '..10'


def test_fully_unbounded():
    assert Range().sql() == '..'


def test_to_surreal_matches_sql():
    r = Range(start=1, end=5)
    assert Range.to_surreal(r) == r.sql()


def test_to_python_passthrough():
    r = Range(start=0, end=10)
    assert Range.to_python(r) is r
