import unittest

from ration_engine import interfaces
from ration_engine.interfaces import MonthEndStep, Services
import dataclasses


class TestInterfaces(unittest.TestCase):
    def test_protocol_conformance_checks_method_names(self):
        class FakeReconciler:
            def reconcile(self, *a, **k): ...

        class NotAReconciler:
            pass

        self.assertTrue(isinstance(FakeReconciler(), interfaces.ReconciliationService))
        self.assertFalse(isinstance(NotAReconciler(), interfaces.ReconciliationService))

    def test_month_end_order_confirmed_dependencies(self):
        S = MonthEndStep
        self.assertLess(S.RECONCILE_STOCK, S.DEALER_COMMISSION)     # confirmed by BR-09/BR-10
        self.assertLess(S.RECONCILE_STOCK, S.ALLOCATE_NEXT_MONTH)   # closing stock reduces allocation (BR-08)
        self.assertLess(S.PORTABILITY_SHIFT, S.ALLOCATE_NEXT_MONTH) # shift applied in allocation (BR-07)
        self.assertLess(S.NO_LIFTING_SUSPENSION, S.CARRY_FORWARD)   # PROVISIONAL (Q-20)
        self.assertEqual([int(s) for s in S], list(range(10)))

    def test_services_bundle_lists_all_contracts(self):
        names = {f.name for f in dataclasses.fields(Services)}
        self.assertEqual(len(names), 16)
        self.assertTrue({"entitlements", "allocation", "sales", "commission", "reports"} <= names)


if __name__ == "__main__":
    unittest.main()
