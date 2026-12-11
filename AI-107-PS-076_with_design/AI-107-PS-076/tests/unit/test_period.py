import unittest
from datetime import date

from ration_engine.core.errors import ValidationError
from ration_engine.core.period import Month, age_in_years


class TestMonth(unittest.TestCase):
    def test_parse_and_str(self):
        self.assertEqual(str(Month.parse("2025-03")), "2025-03")
        with self.assertRaises(ValidationError):
            Month.parse("2025/03")
        with self.assertRaises(ValidationError):
            Month(2025, 13)

    def test_plus_crosses_year(self):
        self.assertEqual(Month(2025, 11).plus(3), Month(2026, 2))
        self.assertEqual(Month(2025, 1).plus(-1), Month(2024, 12))

    def test_ordering_and_bounds(self):
        self.assertLess(Month(2025, 3), Month(2025, 4))
        self.assertEqual(Month(2024, 2).last_day, date(2024, 2, 29))
        self.assertEqual(Month(2025, 2).last_day, date(2025, 2, 28))

    def test_quarter_is_calendar(self):
        self.assertEqual(Month(2025, 3).quarter, (2025, 1))
        self.assertEqual(Month(2025, 4).quarter, (2025, 2))


class TestAge(unittest.TestCase):
    def test_first_birthday_on_first_of_month(self):  # edge case E1
        self.assertEqual(age_in_years(date(2024, 3, 1), date(2025, 3, 1)), 1)
        self.assertEqual(age_in_years(date(2024, 3, 2), date(2025, 3, 1)), 0)

    def test_leap_day_birthday(self):
        self.assertEqual(age_in_years(date(2024, 2, 29), date(2025, 2, 28)), 0)
        self.assertEqual(age_in_years(date(2024, 2, 29), date(2025, 3, 1)), 1)


if __name__ == "__main__":
    unittest.main()
