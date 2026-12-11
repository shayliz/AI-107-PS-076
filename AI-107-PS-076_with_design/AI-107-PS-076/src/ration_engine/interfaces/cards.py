"""CONTRACT: Card Management and Entitlement Engine. Owner and implementer: SHREYA.

Called by: Soumya's orchestrator and sales service. Calls: nothing outside core/models.
Lifted quantities are PASSED IN by the caller; this module never reads the transaction ledger.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Iterable, Mapping, Protocol, runtime_checkable

from ..core.enums import CardStatus, Commodity
from ..core.period import Month
from ..models import (
    CardEntitlement, CarryForwardBucket, Member, RationCard, StatusChange,
)


@runtime_checkable
class CardRegistry(Protocol):
    def get_card(self, card_id: str) -> RationCard:
        """Raise UnknownEntityError if missing."""
    def all_card_ids(self) -> list[str]:
        """Sorted, for deterministic output."""


@runtime_checkable
class MemberService(Protocol):
    """BR-03."""
    def countable_members(self, card: RationCard, month: Month) -> list[Member]:
        """Members counting in `month`: not under 1 year for PHH (E1, P-05), added before the month
        (or on its 1st), and not DECEASED/MIGRATED from the month after the event."""


@runtime_checkable
class EntitlementService(Protocol):
    """BR-01, BR-02."""
    def monthly_entitlement(self, card_id: str, month: Month) -> CardEntitlement:
        """Entitlement statement for one card, including carry_in and effective prices."""
    def remaining_entitlement(self, card_id: str, month: Month,
                              lifted: Mapping[Commodity, Decimal]) -> Mapping[Commodity, Decimal]:
        """available - lifted, per commodity. Carry bucket counts first (P-10). Never negative."""
    def entitlement_totals_by_home_shop(self, month: Month, commodity: Commodity,
                                        card_ids: Iterable[str]) -> Mapping[str, Decimal]:
        """BR-08 weights: sum of NEW entitlement (no carry-forward, P-15) of the given cards, by home shop."""


@runtime_checkable
class CarryForwardService(Protocol):
    """BR-06. Only AAY/PHH foodgrain; cap 50% of one month's entitlement; lapses after one month."""
    def compute_carry_forward(self, card_id: str, month: Month,
                              lifted: Mapping[Commodity, Decimal],
                              card_suspended: bool) -> list[CarryForwardBucket]:
        """Buckets created at the end of `month`. Empty for suspended cards (CR-05)."""
    def carry_in(self, card_id: str, month: Month) -> Mapping[Commodity, Decimal]:
        """Bucket quantities usable in `month` (created in month-1)."""


@runtime_checkable
class SuspensionService(Protocol):
    """BR-11 (and the 0-member rule of BR-03)."""
    def status_on(self, card_id: str, on: date) -> CardStatus: ...
    def start_of_month_checks(self, month: Month) -> list[StatusChange]:
        """0-counting-member check (P-06)."""
    def record_month_outcome(self, month: Month,
                             lifted_anything: Mapping[str, bool]) -> list[StatusChange]:
        """Month-end: update no-lifting counters (3 months; AAY 6) and suspend where due."""
    def reverify(self, card_id: str, on: date) -> StatusChange:
        """Re-verification command. Card must be able to lift on `on` itself (E8, D-13)."""
    def month_end_active_cards(self, month: Month) -> frozenset[str]:
        """Snapshot used for BR-08 weights, taken BEFORE next month's day-1 re-verifications (P-15)."""
