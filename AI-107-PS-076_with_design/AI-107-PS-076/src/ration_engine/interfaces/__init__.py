"""Interface contracts (typing.Protocol). Implementations arrive in Phase 3."""
from .cards import (
    CardRegistry, CarryForwardService, EntitlementService, MemberService, SuspensionService,
)
from .inventory import (
    AllocationService, InventoryService, ReconciliationService, ShopClosureService, ShopRegistry,
)
from .transactions import (
    AuthService, CommandDispatcher, CommissionService, PortabilityService, ReportService, SalesService,
)
from .orchestration import MonthEndOrchestrator, MonthEndStep, Services

__all__ = [n for n in dir() if not n.startswith("_")]
