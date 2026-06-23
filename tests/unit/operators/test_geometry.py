from surorm.operators.geometry import (
    AllInside,
    AnyInside,
    Inside,
    Intersects,
    NoneInside,
    NotInside,
    Outside,
)


def test_inside():
    assert Inside('location', 'europe').sql() == 'location INSIDE europe'


def test_not_inside():
    assert NotInside('location', 'europe').sql() == 'location NOTINSIDE europe'


def test_all_inside():
    assert AllInside('locations', 'europe').sql() == 'locations ALLINSIDE europe'


def test_any_inside():
    assert AnyInside('locations', 'europe').sql() == 'locations ANYINSIDE europe'


def test_none_inside():
    assert NoneInside('locations', 'europe').sql() == 'locations NONEINSIDE europe'


def test_outside():
    assert Outside('location', 'europe').sql() == 'location OUTSIDE europe'


def test_intersects():
    assert Intersects('region', 'europe').sql() == 'region INTERSECTS europe'
