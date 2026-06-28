import decimal

import pytest

from surorm.data_model import Decimal, Float, Int


class TestInt:
    def test_is_int_subclass(self):
        assert isinstance(Int(5), int)

    def test_equality(self):
        assert Int(42) == 42

    def test_name(self):
        assert Int.name == 'int'

    def test_to_surreal(self):
        assert Int.to_surreal(42) == '42'

    def test_to_surreal_negative(self):
        assert Int.to_surreal(-10) == '-10'

    def test_sql(self):
        assert Int(7).sql() == '7'

    def test_to_python(self):
        result = Int.to_python('99')
        assert isinstance(result, Int)
        assert result == 99

    def test_coerces_float(self):
        assert Int(3.9) == 3

    def test_coerces_str(self):
        assert Int('10') == 10


class TestFloat:
    def test_is_float_subclass(self):
        assert isinstance(Float(1.5), float)

    def test_equality(self):
        assert Float(1.5) == 1.5

    def test_name(self):
        assert Float.name == 'float'

    def test_to_surreal(self):
        assert Float.to_surreal(1.5) == '1.5'

    def test_to_surreal_uses_repr(self):
        assert Float.to_surreal(0.1) == repr(0.1)

    def test_sql(self):
        assert Float(2.5).sql() == '2.5'

    def test_to_python(self):
        result = Float.to_python('3.14')
        assert isinstance(result, Float)
        assert result == pytest.approx(3.14)

    def test_coerces_int(self):
        assert Float(3) == 3.0


class TestDecimal:
    def test_is_decimal_subclass(self):
        assert isinstance(Decimal('1.23'), decimal.Decimal)

    def test_equality(self):
        assert Decimal('1.23') == decimal.Decimal('1.23')

    def test_name(self):
        assert Decimal.name == 'decimal'

    def test_to_surreal(self):
        assert Decimal.to_surreal('1.23') == '1.23dec'

    def test_sql(self):
        assert Decimal('9.99').sql() == '9.99dec'

    def test_to_python_strips_suffix(self):
        result = Decimal.to_python('1.23dec')
        assert isinstance(result, Decimal)
        assert result == decimal.Decimal('1.23')

    def test_to_python_without_suffix(self):
        result = Decimal.to_python('5.5')
        assert result == decimal.Decimal('5.5')
