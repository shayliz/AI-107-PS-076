"""Shared data models (plain dataclasses, no business logic beyond input validation)."""
from .card import Member, RationCard
from .commodity import CommodityRate, DistrictAllocation, DistrictConfig, EntitlementRule
from .shop import Shop, ShopCalendar, ShopDistance
from .stock import ApprovedShortage, PhysicalCount, StockReceipt
from .transaction import BiometricAttempt, Command, SaleItem, Transaction
from .results import (
    AllocationResult, AuthResult, CardEntitlement, CarryForwardBucket, CommissionResult,
    EntitlementLine, ReconciliationResult, SaleDecision, ShopAllocation, StatusChange,
)

__all__ = [n for n in dir() if not n.startswith("_")]
