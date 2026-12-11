"""Month and age helpers. Months are (year, month) pairs; there is no day-of-month in a Month."""
from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date

from .errors import ValidationError


@dataclass(frozen=True, order=True)
class Month:
    year: int
    month: int

    def __post_init__(self) -> None:
        if not (1 <= self.month <= 12) or not (1 <= self.year <= 9999):
            raise ValidationError(f"Invalid month: {self.year}-{self.month}")

    @classmethod
    def from_date(cls, d: date) -> "Month":
        return cls(d.year, d.month)

    @classmethod
    def parse(cls, text: str) -> "Month":
        """Parse 'YYYY-MM'."""
        try:
            y, m = text.strip().split("-")
            return cls(int(y), int(m))
        except (ValueError, AttributeError):
            raise ValidationError(f"Month must look like YYYY-MM, got {text!r}") from None

    @property
    def first_day(self) -> date:
        return date(self.year, self.month, 1)

    @property
    def last_day(self) -> date:
        return date(self.year, self.month, calendar.monthrange(self.year, self.month)[1])

    @property
    def quarter(self) -> tuple[int, int]:
        """Calendar quarter (year, 1..4). PROVISIONAL P-07 (Q-07)."""
        return (self.year, (self.month - 1) // 3 + 1)

    def plus(self, months: int) -> "Month":
        index = self.year * 12 + (self.month - 1) + months
        return Month(index // 12, index % 12 + 1)

    def contains(self, d: date) -> bool:
        return d.year == self.year and d.month == self.month

    def __str__(self) -> str:
        return f"{self.year:04d}-{self.month:02d}"


def age_in_years(date_of_birth: date, on: date) -> int:
    """Completed years of age on a given date.

    Someone born 2024-03-01 is age 1 on 2025-03-01 (E1: turning one on the 1st).
    A 29 Feb birthday is reached on 1 Mar in non-leap years.
    """
    return on.year - date_of_birth.year - ((on.month, on.day) < (date_of_birth.month, date_of_birth.day))
