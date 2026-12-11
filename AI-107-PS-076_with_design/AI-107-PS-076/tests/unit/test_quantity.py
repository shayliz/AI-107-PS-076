import unittest
from decimal import Decimal

from ration_engine.core.errors import InvalidQuantityError
from ration_engine.core.quantity import (
    D, exceeds_percent, is_on_step, kg_to_whole_quintals, money, percent_of,
    quintals_to_kg, round_down_to_step, round_up_to_step,
)


class TestDecimalFactory(unittest.TestCase):
    def test_accepts_str_int_decimal(self):
        self.assertEqual(D("24.5"), Decimal("24.5"))
        self.assertEqual(D(35), Decimal("35"))
        self.assertEqual(D(Decimal("1.5")), Decimal("1.5"))

    def test_rejects_float_bool_and_junk(self):
        for bad in (0.1, True, None, "abc", "NaN", "Infinity", [1]):
            with self.assertRaises(InvalidQuantityError, msg=repr(bad)):
                D(bad)

    def test_money_rounds_half_up(self):
        self.assertEqual(money("0.125"), Decimal("0.13"))
        self.assertEqual(money("13.5"), Decimal("13.50"))


class TestSteps(unittest.TestCase):
    def test_round_up_and_down(self):
        self.assertEqual(round_up_to_step("1.75"), Decimal("2.0"))
        self.assertEqual(round_up_to_step("2.0"), Decimal("2.0"))
        self.assertEqual(round_down_to_step("1.75"), Decimal("1.5"))

    def test_is_on_step(self):
        self.assertTrue(is_on_step("24.5"))
        self.assertFalse(is_on_step("24.3"))


class TestPercent(unittest.TestCase):
    def test_exact_boundary_is_not_exceeded(self):
        # 0.5% of 1000 kg = 5 kg, 2% = 20 kg
        self.assertFalse(exceeds_percent("5", "1000", "0.5"))
        self.assertTrue(exceeds_percent("5.01", "1000", "0.5"))
        self.assertFalse(exceeds_percent("20", "1000", "2"))
        self.assertTrue(exceeds_percent("20.01", "1000", "2"))

    def test_zero_base(self):
        self.assertFalse(exceeds_percent("0", "0", "0.5"))
        self.assertTrue(exceeds_percent("0.5", "0", "0.5"))

    def test_percent_of_is_exact(self):
        self.assertEqual(percent_of("35", "70"), Decimal("24.5"))
        self.assertEqual(percent_of("35", "30"), Decimal("10.5"))


class TestQuintals(unittest.TestCase):
    def test_conversion(self):
        self.assertEqual(quintals_to_kg(3), Decimal("300"))
        self.assertEqual(kg_to_whole_quintals("299.99"), 2)
        self.assertEqual(kg_to_whole_quintals("300"), 3)
        with self.assertRaises(InvalidQuantityError):
            quintals_to_kg(1.5)


if __name__ == "__main__":
    unittest.main()
