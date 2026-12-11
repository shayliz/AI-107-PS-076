"""Tiny validation helpers shared by the models."""
from __future__ import annotations

from decimal import Decimal

from ..core.errors import InvalidQuantityError, ValidationError


def require_id(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label} must be a non-empty string, got {value!r}")
    return value.strip()


def require_decimal(value: object, label: str, *, minimum: Decimal | None = None) -> Decimal:
    """Models never convert: they demand an already-built Decimal (use core.quantity.D first)."""
    if not isinstance(value, Decimal):
        raise InvalidQuantityError(f"{label} must be a Decimal, got {type(value).__name__}: {value!r}")
    if minimum is not None and value < minimum:
        raise ValidationError(f"{label} must be >= {minimum}, got {value}")
    return value
