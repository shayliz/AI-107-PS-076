"""CONTRACT: Fair Price Shop and Inventory Management. Owner and implementer: SNEHA.

Called by: Soumya's orchestrator and sales service. Calls: nothing outside core/models.
Entitlement totals, sales totals and portability shifts are PASSED IN; never fetched from Shreya/Soumya.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Mapping, Optional, Protocol, runtime_checkable

from ..core.enums import Commodity
from ..core.period import Month
from ..models import (
    AllocationResult, ApprovedShortage, PhysicalCount, ReconciliationResult, Shop,
    StockReceipt,
)


@runtime_checkable
class ShopRegistry(Protocol):
    def get_shop(self, shop_id: str) -> Shop: ...
    def shops_in_district(self, district_id: str) -> list[Shop]:
        """Sorted by shop_id."""


@runtime_checkable
class InventoryService(Protocol):
    """BR-05 (stock side), BR-09 (opening/receipts)."""
    def record_receipt(self, receipt: StockReceipt) -> None: ...
    def stock_on_hand(self, shop_id: str, commodity: Commodity) -> Decimal: ...
    def deduct(self, shop_id: str, commodity: Commodity, quantity: Decimal) -> None:
        """Raise RuleViolationError('BR-05', ...) if stock is insufficient."""
    def opening_stock(self, shop_id: str, commodity: Commodity, month: Month) -> Decimal: ...
    def receipts_in_month(self, shop_id: str, commodity: Commodity, month: Month) -> Decimal: ...


@runtime_checkable
class AllocationService(Protocol):
    """BR-08 and the receiving end of BR-07."""
    def allocate(self, month: Month, district_id: str, commodity: Commodity, district_units: int,
                 entitlement_by_shop: Mapping[str, Decimal],
                 closing_stock_by_shop: Mapping[str, Decimal],
                 portability_shift_by_shop: Mapping[str, Decimal]) -> AllocationResult:
        """Proportional split, floor to whole quintals, remainder to highest-entitlement shop, capacity
        cap with redistribution, minus closing stock, then the portability shift last (P-13)."""
    def monthly_allocation(self, shop_id: str, commodity: Commodity, month: Month) -> Decimal:
        """Final allocation. Soumya uses this as the base of the 20% cap (P-12)."""


@runtime_checkable
class ReconciliationService(Protocol):
    """BR-09. Strictly-greater-than thresholds, base = receipts (D-09)."""
    def reconcile(self, shop_id: str, month: Month, commodity: Commodity,
                  sales: Decimal, approved_shortages: list[ApprovedShortage],
                  physical_count: Optional[PhysicalCount]) -> ReconciliationResult: ...


@runtime_checkable
class ShopClosureService(Protocol):
    """BR-12 closure exemption and BR-09 temporary mapping."""
    def closure_exemption_active(self, shop_id: str, on: date) -> bool:
        """True from the 8th consecutive closed scheduled day (D-12, P-19)."""
    def exemption_serving_shops(self, shop_id: str) -> tuple[str, ...]:
        """The two nearest same-district shops (P-19)."""
    def apply_shop_suspension(self, shop_id: str, month: Month) -> None:
        """Mark suspended and map its cards to the nearest shop for the following month (P-17)."""
    def temporary_shop_for(self, home_shop_id: str, on: date) -> Optional[str]:
        """Temporary serving shop if the home shop is suspended, else None."""
    def open_days(self, shop_id: str, month: Month) -> int:
        """Open days for the BR-10 test of 'at least 25' (P-18)."""
