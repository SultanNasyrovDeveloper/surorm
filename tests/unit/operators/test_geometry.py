from surorm.data_model.column import Column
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
    assert Inside(Column('location'), Column('europe')).sql() == 'location INSIDE europe'


def test_not_inside():
    assert NotInside(Column('location'), Column('europe')).sql() == 'location NOTINSIDE europe'


def test_all_inside():
    assert AllInside(Column('locations'), Column('europe')).sql() == 'locations ALLINSIDE europe'


def test_any_inside():
    assert AnyInside(Column('locations'), Column('europe')).sql() == 'locations ANYINSIDE europe'


def test_none_inside():
    assert NoneInside(Column('locations'), Column('europe')).sql() == 'locations NONEINSIDE europe'


def test_outside():
    assert Outside(Column('location'), Column('europe')).sql() == 'location OUTSIDE europe'


def test_intersects():
    assert Intersects(Column('region'), Column('europe')).sql() == 'region INTERSECTS europe'
