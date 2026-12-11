"""Sale transactions and commands (owner: Soumya)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Optional

from ..core.enums import AuthMethod, Commodity
from ..core.errors import ValidationError
from ._validate import require_decimal, require_id


@dataclass(frozen=True)
class BiometricAttempt:
    member_id: str
    success: bool


@dataclass(frozen=True)
class SaleItem:
    commodity: Commodity
    quantity: Decimal          # kg (litres for kerosene), must be > 0

    def __post_init__(self) -> None:
        require_decimal(self.quantity, "quantity")
        if self.quantity <= 0:
            raise ValidationError(f"Sale quantity must be positive, got {self.quantity}")


@dataclass(frozen=True)
class Transaction:
    """One VISIT = one transaction (provisional P-08).

    biometric_attempts are the attempts in order. If fallback_method is set (OTP / NOMINEE /
    MANUAL_OVERRIDE), it was supplied by a command (BR-04)."""
    txn_id: str
    txn_date: date
    card_id: str
    shop_id: str
    items: tuple[SaleItem, ...]
    biometric_attempts: tuple[BiometricAttempt, ...] = ()
    fallback_method: Optional[AuthMethod] = None

    def __post_init__(self) -> None:
        require_id(self.txn_id, "txn_id")
        require_id(self.card_id, "card_id")
        require_id(self.shop_id, "shop_id")
        if not self.items:
            raise ValidationError(f"Transaction {self.txn_id} has no items")
        if self.fallback_method is AuthMethod.BIOMETRIC:
            raise ValidationError(f"Transaction {self.txn_id}: BIOMETRIC is not a fallback method")


@dataclass(frozen=True)
class Command:
    """One parsed command-file line (syntax is OPEN, Q-21). `name` e.g. REVERIFY_CARD, OTP, NOMINEE."""
    line_no: int
    name: str
    args: tuple[str, ...] = field(default_factory=tuple)
