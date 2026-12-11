"""Rule parameters in ONE place (dev rule 9: no magic numbers inside business logic).

Prices, entitlement quantities and district splits are NOT here: they are effective-dated
data loaded from files (BR-01, BR-02). These are the structural constants from the assignment.
Each field notes its source. PROVISIONAL values are tied to an open question.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class RuleParameters:
    # BR-05 partial lifting
    max_visits_per_month: int = 3
    min_lift_percent_of_remaining_rice: Decimal = Decimal("50")
    lifting_step_kg: Decimal = Decimal("0.5")
    # BR-04 authentication
    biometric_failures_before_fallback: int = 3
    manual_overrides_per_card_per_quarter: int = 2
    # BR-06 carry-forward
    carry_forward_cap_percent: Decimal = Decimal("50")
    # BR-07 portability
    portability_cap_percent: Decimal = Decimal("20")
    # BR-11 no-lifting suspension
    no_lifting_months: int = 3
    no_lifting_months_aay: int = 6
    # BR-09 reconciliation (strictly greater than, base = receipts)
    commission_suspension_variance_percent: Decimal = Decimal("0.5")
    shop_suspension_variance_percent: Decimal = Decimal("2")
    # BR-10 commission
    commission_per_quintal_foodgrain: Decimal = Decimal("90")
    commission_per_quintal_sugar: Decimal = Decimal("50")
    commission_per_litre_kerosene: Decimal = Decimal("1.50")
    min_open_days_for_commission: int = 25
    # BR-12 shop closure ("more than 7" consecutive scheduled days)
    closure_days_threshold: int = 7
    closure_fallback_shop_count: int = 2
    # BR-01 APL surplus purchase cap (kg)
    apl_max_rice_kg: Decimal = Decimal("10")
