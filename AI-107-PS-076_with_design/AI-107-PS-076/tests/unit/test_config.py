import dataclasses
import unittest
from decimal import Decimal

from ration_engine.core.config import RuleParameters


class TestRuleParameters(unittest.TestCase):
    def test_defaults_match_assignment_email(self):
        p = RuleParameters()
        self.assertEqual((p.max_visits_per_month, p.biometric_failures_before_fallback), (3, 3))
        self.assertEqual(p.manual_overrides_per_card_per_quarter, 2)
        self.assertEqual((p.no_lifting_months, p.no_lifting_months_aay), (3, 6))
        self.assertEqual(p.portability_cap_percent, Decimal("20"))
        self.assertEqual(p.carry_forward_cap_percent, Decimal("50"))
        self.assertEqual(p.commission_suspension_variance_percent, Decimal("0.5"))
        self.assertEqual(p.shop_suspension_variance_percent, Decimal("2"))
        self.assertEqual(p.commission_per_quintal_foodgrain, Decimal("90"))
        self.assertEqual(p.commission_per_quintal_sugar, Decimal("50"))
        self.assertEqual(p.commission_per_litre_kerosene, Decimal("1.50"))
        self.assertEqual(p.min_open_days_for_commission, 25)
        self.assertEqual((p.closure_days_threshold, p.closure_fallback_shop_count), (7, 2))

    def test_no_floats_and_immutable(self):
        p = RuleParameters()
        for f in dataclasses.fields(p):
            self.assertNotIsInstance(getattr(p, f.name), float, f.name)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            p.max_visits_per_month = 4


if __name__ == "__main__":
    unittest.main()
