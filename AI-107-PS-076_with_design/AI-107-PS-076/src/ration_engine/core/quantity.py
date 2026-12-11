"""Decimal helpers. The ONLY place where numeric rounding policy lives (rounding policy: ROUND_HALF_UP, provisional P-18).

Rules:
  * Quantities and money are Decimal, built from str/int/Decimal. float is rejected.
  * Percent comparisons use cross-multiplication, so 'exactly 0.5%' is exact (E6).
"""
from __future__ import annotations

from decimal import (
    Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP,
)
from typing import Union

from .errors import InvalidQuantityError

Number = Union[str, int, Decimal]

ZERO = Decimal("0")
HUNDRED = Decimal("100")
KG_PER_QUINTAL = Decimal("100")
LIFTING_STEP = Decimal("0.5")      # BR-05: quantities move in 0.5 kg steps
MONEY_QUANTUM = Decimal("0.01")    # money is kept to 2 decimal places


def D(value: Number) -> Decimal:
    """Convert to Decimal safely. Floats and bools are rejected to prevent binary-float errors."""
    if isinstance(value, (bool, float)) or not isinstance(value, (str, int, Decimal)):
        raise InvalidQuantityError(
            f"Quantities must be given as str, int or Decimal, not {type(value).__name__}: {value!r}"
        )
    try:
        result = value if isinstance(value, Decimal) else Decimal(value.strip() if isinstance(value, str) else value)
    except InvalidOperation:
        raise InvalidQuantityError(f"Not a valid number: {value!r}") from None
    if not result.is_finite():
        raise InvalidQuantityError(f"Number must be finite: {value!r}")
    return result


def money(value: Number) -> Decimal:
    """Round to 2 dp, ROUND_HALF_UP (provisional policy P-18)."""
    return D(value).quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)


def percent_of(value: Number, percent: Number) -> Decimal:
    """percent% of value, exact (division by 100 always terminates in Decimal)."""
    return D(value) * D(percent) / HUNDRED


def exceeds_percent(part: Number, base: Number, percent: Number) -> bool:
    """True iff part is STRICTLY greater than percent% of base (BR-09 'above', D-09).

    Computed as part*100 > percent*base, with no division, so the boundary is exact.
    If base is 0, any part > 0 exceeds (provisional P-16).
    """
    return D(part) * HUNDRED > D(percent) * D(base)


def round_up_to_step(quantity: Number, step: Number = LIFTING_STEP) -> Decimal:
    """Smallest multiple of `step` that is >= quantity. Used for the minimum lift (P-09, E3)."""
    q, s = D(quantity), D(step)
    return (q / s).to_integral_value(rounding=ROUND_CEILING) * s


def round_down_to_step(quantity: Number, step: Number = LIFTING_STEP) -> Decimal:
    q, s = D(quantity), D(step)
    return (q / s).to_integral_value(rounding=ROUND_FLOOR) * s


def is_on_step(quantity: Number, step: Number = LIFTING_STEP) -> bool:
    return D(quantity) % D(step) == 0


def quintals_to_kg(quintals: int) -> Decimal:
    if not isinstance(quintals, int) or isinstance(quintals, bool):
        raise InvalidQuantityError(f"Whole quintals must be an int, got {quintals!r}")
    return Decimal(quintals) * KG_PER_QUINTAL


def kg_to_whole_quintals(kg: Number) -> int:
    """Round DOWN to whole quintals (BR-08)."""
    return int((D(kg) / KG_PER_QUINTAL).to_integral_value(rounding=ROUND_FLOOR))
