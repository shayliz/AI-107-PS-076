"""Rates, entitlement rules, district data (owner: Shreya; DistrictAllocation: Sneha)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ..core.enums import CardType, Commodity, EntitlementBasis, EntitlementItem
from ..core.errors import ValidationError
from ..core.period import Month
from ._validate import require_decimal, require_id


@dataclass(frozen=True)
class DistrictConfig:
    """Per-district rice:wheat split (BR-01). 70 = rice-eating (70:30); 30 = otherwise (30:70).
    Stored as a percentage so either a flag or explicit percentages in the input can be mapped (Q-21)."""
    district_id: str
    rice_share_percent: Decimal

    def __post_init__(self) -> None:
        require_id(self.district_id, "district_id")
        pct = require_decimal(self.rice_share_percent, "rice_share_percent")
        if not (Decimal("0") <= pct <= Decimal("100")):
            raise ValidationError(f"rice_share_percent must be within 0..100, got {pct}")

    @property
    def wheat_share_percent(self) -> Decimal:
        return Decimal("100") - self.rice_share_percent


@dataclass(frozen=True)
class CommodityRate:
    """Price per kg (per litre for kerosene) with an effective date (BR-02). APL rice price is supplied."""
    card_type: CardType
    commodity: Commodity
    price_per_unit: Decimal
    effective_from: date

    def __post_init__(self) -> None:
        require_decimal(self.price_per_unit, "price_per_unit", minimum=Decimal("0"))


@dataclass(frozen=True)
class EntitlementRule:
    """e.g. AAY, FOODGRAIN, PER_CARD, 35 ; PHH, FOODGRAIN, PER_MEMBER, 5 (BR-01). Effective-dated."""
    card_type: CardType
    item: EntitlementItem
    basis: EntitlementBasis
    quantity: Decimal
    effective_from: date

    def __post_init__(self) -> None:
        require_decimal(self.quantity, "quantity", minimum=Decimal("0"))


@dataclass(frozen=True)
class DistrictAllocation:
    """Monthly state allocation to a district, in WHOLE units: quintals for rice/wheat/sugar/dal,
    litres for kerosene (P-14)."""
    district_id: str
    month: Month
    commodity: Commodity
    units: int

    def __post_init__(self) -> None:
        require_id(self.district_id, "district_id")
        if not isinstance(self.units, int) or isinstance(self.units, bool) or self.units < 0:
            raise ValidationError(f"units must be a non-negative int, got {self.units!r}")
