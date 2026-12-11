"""Exception hierarchy. Every error carries a human-readable message (dev rule 8)."""
from __future__ import annotations
from typing import Optional


class RationEngineError(Exception):
    """Base class for every error raised by the engine."""


class ValidationError(RationEngineError):
    """Input data is malformed or violates a basic constraint."""


class InvalidQuantityError(ValidationError):
    """A quantity or price was not a valid Decimal (floats are rejected on purpose)."""


class UnknownEntityError(RationEngineError):
    """A card, shop, member or district id was not found."""


class RuleViolationError(RationEngineError):
    """A business rule blocks the requested action. `rule_id` is e.g. 'BR-05'."""

    def __init__(self, rule_id: str, message: str):
        super().__init__(f"[{rule_id}] {message}")
        self.rule_id = rule_id


class CommandError(RationEngineError):
    """A line in the command file could not be parsed or executed."""

    def __init__(self, line_no: Optional[int], message: str):
        where = f"line {line_no}: " if line_no is not None else ""
        super().__init__(f"{where}{message}")
        self.line_no = line_no
