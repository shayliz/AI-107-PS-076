"""Month-end step order (Phase 1, section 6). Explained in the viva, so it lives in code as data.

Confirmed by rule text: RECONCILIATION before COMMISSION and before ALLOCATION.
Provisional (Q-20/P-11): NO_LIFTING_SUSPENSION before CARRY_FORWARD.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Protocol, runtime_checkable

from ..core.period import Month
from .cards import (
    CardRegistry, CarryForwardService, EntitlementService, MemberService, SuspensionService,
)
from .inventory import (
    AllocationService, InventoryService, ReconciliationService, ShopClosureService, ShopRegistry,
)
from .transactions import (
    AuthService, CommandDispatcher, CommissionService, PortabilityService, ReportService, SalesService,
)


class MonthEndStep(IntEnum):
    FREEZE_MONTH = 0
    AGGREGATE_SALES = 1
    RECONCILE_STOCK = 2
    NO_LIFTING_SUSPENSION = 3
    CARRY_FORWARD = 4
    DEALER_COMMISSION = 5
    PORTABILITY_SHIFT = 6
    SHOP_MAPPINGS = 7
    ALLOCATE_NEXT_MONTH = 8
    GENERATE_REPORTS = 9


@dataclass
class Services:
    """Wiring container: the orchestrator receives implementations, never constructs them."""
    cards: CardRegistry
    members: MemberService
    entitlements: EntitlementService
    carry_forward: CarryForwardService
    suspension: SuspensionService
    shops: ShopRegistry
    inventory: InventoryService
    allocation: AllocationService
    reconciliation: ReconciliationService
    closure: ShopClosureService
    auth: AuthService
    sales: SalesService
    portability: PortabilityService
    commission: CommissionService
    reports: ReportService
    commands: CommandDispatcher


@runtime_checkable
class MonthEndOrchestrator(Protocol):
    def run_month_end(self, month: Month) -> None:
        """Run MonthEndStep 0..9 in order for `month`."""
