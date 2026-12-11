"""Enumerations shared by all modules. Values are plain strings so they read well in CSV files."""
from enum import Enum


class CardType(str, Enum):
    AAY = "AAY"
    PHH = "PHH"
    NPHH = "NPHH"
    APL = "APL"


class CardStatus(str, Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    CANCELLED = "CANCELLED"


class MemberStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DECEASED = "DECEASED"
    MIGRATED = "MIGRATED"


class Commodity(str, Enum):
    RICE = "RICE"
    WHEAT = "WHEAT"
    SUGAR = "SUGAR"
    KEROSENE = "KEROSENE"
    DAL = "DAL"

    @property
    def is_foodgrain(self) -> bool:
        return self in (Commodity.RICE, Commodity.WHEAT)

    @property
    def stock_unit(self) -> str:
        """Internal unit (C-03): kilograms, except kerosene in litres."""
        return "litre" if self is Commodity.KEROSENE else "kg"

    @property
    def allocation_unit(self) -> str:
        """District allocation unit (P-14): quintals, except kerosene in whole litres."""
        return "litre" if self is Commodity.KEROSENE else "quintal"


class EntitlementItem(str, Enum):
    """What an entitlement rule grants. FOODGRAIN is split into rice/wheat per district (BR-01)."""
    FOODGRAIN = "FOODGRAIN"
    RICE = "RICE"
    SUGAR = "SUGAR"
    KEROSENE = "KEROSENE"
    DAL = "DAL"


class EntitlementBasis(str, Enum):
    PER_CARD = "PER_CARD"
    PER_MEMBER = "PER_MEMBER"


class AuthMethod(str, Enum):
    BIOMETRIC = "BIOMETRIC"
    OTP = "OTP"
    NOMINEE = "NOMINEE"
    MANUAL_OVERRIDE = "MANUAL_OVERRIDE"


class ShopStatus(str, Enum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"  # BR-09: variance above 2% of receipts


class VarianceOutcome(str, Enum):
    OK = "OK"
    COMMISSION_SUSPENDED = "COMMISSION_SUSPENDED"  # variance > 0.5% of receipts
    SHOP_SUSPENDED = "SHOP_SUSPENDED"              # variance > 2% of receipts


class RejectionReason(str, Enum):
    """Why a sale was refused. Each maps to one business rule."""
    CARD_NOT_ACTIVE = "CARD_NOT_ACTIVE"                  # BR-03 / BR-11
    AUTH_FAILED = "AUTH_FAILED"                          # BR-04
    OVERRIDE_QUOTA_EXHAUSTED = "OVERRIDE_QUOTA_EXHAUSTED"  # BR-04
    VISIT_LIMIT_REACHED = "VISIT_LIMIT_REACHED"          # BR-05
    BELOW_MINIMUM_LIFT = "BELOW_MINIMUM_LIFT"            # BR-05
    BAD_QUANTITY_STEP = "BAD_QUANTITY_STEP"              # BR-05 (0.5 kg steps)
    EXCEEDS_ENTITLEMENT = "EXCEEDS_ENTITLEMENT"          # BR-01 / BR-06
    PORTABILITY_CAP_EXCEEDED = "PORTABILITY_CAP_EXCEEDED"  # BR-07
    INSUFFICIENT_STOCK = "INSUFFICIENT_STOCK"            # BR-05
    SHOP_SUSPENDED = "SHOP_SUSPENDED"                    # BR-09
