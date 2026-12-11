"""Edge-case checks that need only the shared core. Full rule-level tests come in Phase 3/5.
All data below is SYNTHETIC, not official."""
import unittest
from datetime import date
from decimal import Decimal

from ration_engine.core.period import Month, age_in_years
from ration_engine.core.quantity import (
    exceeds_percent, is_on_step, kg_to_whole_quintals, percent_of, quintals_to_kg, round_up_to_step,
)


class TestEdgeCaseArithmetic(unittest.TestCase):
    def test_E1_member_turns_one_on_first_of_month(self):
        month = Month(2025, 3)
        self.assertEqual(age_in_years(date(2024, 3, 1), month.first_day), 1)    # counts (P-05)
        self.assertEqual(age_in_years(date(2024, 3, 2), month.first_day), 0)    # does not count

    def test_E2_35kg_split_in_half_kg_steps(self):
        rice, wheat = percent_of("35", "70"), percent_of("35", "30")
        self.assertEqual((rice, wheat), (Decimal("24.5"), Decimal("10.5")))
        self.assertTrue(is_on_step(rice) and is_on_step(wheat))
        self.assertEqual(percent_of("35", "30"), Decimal("10.5"))               # 30:70 district rice

    def test_E3_minimum_lift_not_on_grid(self):
        self.assertEqual(round_up_to_step(percent_of("3.5", "50")), Decimal("2.0"))

    def test_E4_carry_cap_value(self):
        self.assertEqual(percent_of("24.5", "50"), Decimal("12.250"))

    def test_E5_portability_exactly_20_percent_is_allowed(self):
        allocation = Decimal("1000")
        cap = percent_of(allocation, "20")
        self.assertFalse(exceeds_percent(cap, allocation, "20"))
        self.assertTrue(exceeds_percent(cap + Decimal("0.5"), allocation, "20"))

    def test_E6_variance_exactly_at_thresholds(self):
        receipts = Decimal("2000")
        self.assertFalse(exceeds_percent("10", receipts, "0.5"))
        self.assertTrue(exceeds_percent("10.5", receipts, "0.5"))
        self.assertFalse(exceeds_percent("40", receipts, "2"))
        self.assertTrue(exceeds_percent("40.5", receipts, "2"))

    def test_E7_every_share_floors_to_zero_quintals(self):
        district = quintals_to_kg(3)
        total_weight, shares = Decimal("10"), []
        for _ in range(10):
            shares.append(kg_to_whole_quintals(district * Decimal("1") / total_weight))
        self.assertEqual(sum(shares), 0)      # 30 kg each is 0 whole quintals; remainder logic is Phase 3


if __name__ == "__main__":
    unittest.main()
