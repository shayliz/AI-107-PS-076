"""CONTRACT: Transaction Processing and Reconciliation. Owner and implementer: SOUMYA.

This is the ONLY module that calls the other two (C-02). It must call their interfaces and never
duplicate their logic.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Mapping, Protocol, runtime_checkable

from ..core.enums import Commodity, VarianceOutcome
from ..core.period import Month
from ..models import (
    AuthResult, CommissionResult, Command, RationCard, SaleDecision, Transaction,
)


@runtime_checkable
class AuthService(Protocol):
    """BR-04. Tracks per-visit failures and manual-override use per card per quarter."""
    def authenticate(self, txn: Transaction, card: RationCard) -> AuthResult: ...
    def override_count(self, card_id: str, quarter: tuple[int, int]) -> int: ...


@runtime_checkable
class SalesService(Protocol):
    """BR-05 (visits, minimum lift, 0.5 kg steps) plus the full sale pipeline:
    card status -> auth -> entitlement -> partial lifting -> portability -> stock -> record."""
    def process_sale(self, txn: Transaction) -> SaleDecision: ...
    def visits_in_month(self, card_id: str, month: Month) -> int: ...
    def lifted_in_month(self, card_id: str, month: Month) -> Mapping[Commodity, Decimal]: ...


@runtime_checkable
class PortabilityService(Protocol):
    """BR-07. Base of the cap comes from AllocationService.monthly_allocation (P-12)."""
    def headroom(self, shop_id: str, commodity: Commodity, month: Month, allocation: Decimal) -> Decimal:
        """20% of allocation minus portability quantity already served."""
    def net_shift(self, month: Month) -> Mapping[tuple[str, Commodity], Decimal]:
        """+served at serving shop, -served at home shop, applied to month+1 (D-07)."""


@runtime_checkable
class CommissionService(Protocol):
    """BR-10."""
    def compute(self, shop_id: str, month: Month,
                sales_by_commodity: Mapping[Commodity, Decimal],
                variance_outcome: VarianceOutcome, open_days: int) -> CommissionResult: ...


@runtime_checkable
class ReportService(Protocol):
    """The four required reports. Each returns text lines in sorted, deterministic order.
    Exact layouts are OPEN (Q-21)."""
    def entitlement_statement(self, month: Month) -> list[str]: ...
    def shop_stock_register(self, month: Month) -> list[str]: ...
    def district_allocation_summary(self, month: Month) -> list[str]: ...
    def dealer_commission_statement(self, month: Month) -> list[str]: ...


@runtime_checkable
class CommandDispatcher(Protocol):
    def dispatch(self, command: Command) -> None:
        """Execute one command in file order; raise CommandError with the line number on failure."""
