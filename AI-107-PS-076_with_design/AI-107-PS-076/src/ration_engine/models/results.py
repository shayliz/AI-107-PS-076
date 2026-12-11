"""Result objects returned across module boundaries. Modules exchange these, never internals."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Optional

from ..core.enums import (
    AuthMethod, CardStatus, Commodity, RejectionReason, VarianceOutcome,
)
from ..core.period import Month
from .transaction import SaleItem


@dataclass(frozen=True)
class EntitlementLine:
    commodity: Commodity
    entitled: Decimal              # this month's new entitlement
    carry_in: Decimal              # carried from last month (BR-06), lapses after this month
    unit_price: Decimal            # price at the effective rate (BR-02)

    @property
    def available(self) -> Decimal:
        return self.entitled + self.carry_in


@dataclass(frozen=True)
class CardEntitlement:
    """One row group of the per-card entitlement statement."""
    card_id: str
    month: Month
    status: CardStatus
    counting_members: int
    lines: tuple[EntitlementLine, ...]


@dataclass(frozen=True)
class CarryForwardBucket:
    card_id: str
    from_month: Month
    commodity: Commodity           # RICE or WHEAT only (BR-06)
    quantity: Decimal
    expires_after: Month           # = from_month + 1: lapses if not lifted by then


@dataclass(frozen=True)
class StatusChange:
    card_id: str
    on: date
    old: CardStatus
    new: CardStatus
    reason: str                    # e.g. 'NO_LIFTING_3M', 'ZERO_MEMBERS', 'REVERIFIED'


@dataclass(frozen=True)
class ShopAllocation:
    shop_id: str
    month: Month
    commodity: Commodity
    quantity: Decimal              # kg (litres for kerosene) after all BR-07/08 adjustments


@dataclass(frozen=True)
class AllocationResult:
    district_id: str
    month: Month
    commodity: Commodity
    allocations: tuple[ShopAllocation, ...]
    unallocated: Decimal = Decimal("0")    # anything capacity could not place (P-14)


@dataclass(frozen=True)
class ReconciliationResult:
    shop_id: str
    month: Month
    commodity: Commodity
    opening: Decimal
    receipts: Decimal
    sales: Decimal
    approved_shortages: Decimal
    closing_book: Decimal          # opening + receipts - sales - approved_shortages (BR-09)
    physical_count: Optional[Decimal]
    unexplained_variance: Decimal  # absolute, provisional P-16
    outcome: VarianceOutcome


@dataclass(frozen=True)
class AuthResult:
    authenticated: bool
    method: Optional[AuthMethod]
    reason: Optional[RejectionReason] = None
    detail: str = ""


@dataclass(frozen=True)
class SaleDecision:
    txn_id: str
    accepted: bool
    lifted: tuple[SaleItem, ...] = ()
    reason: Optional[RejectionReason] = None
    detail: str = ""
    is_portability: bool = False


@dataclass(frozen=True)
class CommissionResult:
    shop_id: str
    month: Month
    amount_by_head: dict[str, Decimal] = field(default_factory=dict)   # foodgrain / sugar / kerosene
    total: Decimal = Decimal("0.00")
    paid: bool = True
    withheld_reason: str = ""      # e.g. 'VARIANCE_ABOVE_0.5%', 'OPEN_DAYS_BELOW_25'
