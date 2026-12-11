"""Fair-price shop and calendar (owner: Sneha)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Mapping

from ..core.enums import Commodity, ShopStatus
from ..core.errors import ValidationError
from ..core.period import Month
from ._validate import require_decimal, require_id


@dataclass
class Shop:
    shop_id: str
    district_id: str
    dealer_name: str
    capacity: Mapping[Commodity, Decimal]       # storage capacity per commodity (kg / litres)
    status: ShopStatus = ShopStatus.ACTIVE

    def __post_init__(self) -> None:
        require_id(self.shop_id, "shop_id")
        require_id(self.district_id, "district_id")
        require_id(self.dealer_name, "dealer_name")
        for commodity, cap in self.capacity.items():
            require_decimal(cap, f"capacity[{commodity.value}]", minimum=Decimal("0"))


@dataclass(frozen=True)
class ShopCalendar:
    """Scheduled opening days, closed days and door-step delivery days for one shop-month (BR-10, BR-12).
    How door-step days enter 'open days' is provisional (P-18)."""
    shop_id: str
    month: Month
    scheduled_open_dates: frozenset[date]
    closed_dates: frozenset[date] = field(default_factory=frozenset)
    doorstep_delivery_dates: frozenset[date] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        require_id(self.shop_id, "shop_id")
        for label, dates in (("scheduled", self.scheduled_open_dates), ("closed", self.closed_dates),
                             ("door-step", self.doorstep_delivery_dates)):
            bad = [d for d in dates if not self.month.contains(d)]
            if bad:
                raise ValidationError(f"Shop {self.shop_id}: {label} dates outside {self.month}: {sorted(bad)[:3]}")


@dataclass(frozen=True)
class ShopDistance:
    """Input table used to find 'nearest' shops (BR-09, BR-12). Source of distances is OPEN (Q-19)."""
    from_shop_id: str
    to_shop_id: str
    distance_km: Decimal

    def __post_init__(self) -> None:
        require_decimal(self.distance_km, "distance_km", minimum=Decimal("0"))
