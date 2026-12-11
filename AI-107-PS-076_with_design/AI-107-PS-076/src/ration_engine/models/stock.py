"""Stock movements entered by command/input files (owner: Sneha)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ..core.enums import Commodity
from ..core.period import Month
from ._validate import require_decimal, require_id


@dataclass(frozen=True)
class StockReceipt:
    shop_id: str
    receipt_date: date
    commodity: Commodity
    quantity: Decimal          # kg (litres for kerosene)

    def __post_init__(self) -> None:
        require_id(self.shop_id, "shop_id")
        require_decimal(self.quantity, "quantity", minimum=Decimal("0"))


@dataclass(frozen=True)
class ApprovedShortage:
    """Shortage approved by the department; reduces closing stock (BR-09)."""
    shop_id: str
    month: Month
    commodity: Commodity
    quantity: Decimal

    def __post_init__(self) -> None:
        require_decimal(self.quantity, "quantity", minimum=Decimal("0"))


@dataclass(frozen=True)
class PhysicalCount:
    """Month-end physical stock count, used to derive unexplained variance (provisional P-16)."""
    shop_id: str
    month: Month
    commodity: Commodity
    quantity: Decimal

    def __post_init__(self) -> None:
        require_decimal(self.quantity, "quantity", minimum=Decimal("0"))
