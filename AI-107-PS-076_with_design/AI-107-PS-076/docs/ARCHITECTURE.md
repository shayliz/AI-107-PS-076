# Architecture and Interface Contracts (Phase 2)

## Layers and dependency rule
```
main / commands  ->  services (cards | inventory | transactions)  ->  models + core
                                         \-> reports
```
* `core/` and `models/` depend on nothing else. `interfaces/` depends only on `core/` and `models/`.
* **Shreya's and Sneha's modules never import each other.** Soumya's orchestrator passes data between them (C-02).
* Services never read files or print. Loaders (`io/`) read; reports (`reports/`) format.

## Who provides what, who calls it

| Interface | Provider | Called by | Key data passed in (never fetched) |
|---|---|---|---|
| `MemberService`, `EntitlementService` | Shreya | Soumya (sales, orchestrator), Sneha via orchestrator totals | lifted quantities |
| `CarryForwardService`, `SuspensionService` | Shreya | Soumya (month-end) | lifted totals, `lifted_anything` flags |
| `InventoryService`, `ShopRegistry` | Sneha | Soumya (sales) | quantities |
| `AllocationService` | Sneha | Soumya (month-end step 8; `monthly_allocation` for the 20% cap) | entitlement totals, closing stock, portability shift |
| `ReconciliationService` | Sneha | Soumya (step 2) | sales, shortages, physical count |
| `ShopClosureService` | Sneha | Soumya (sales routing, step 7) | none |
| `AuthService`, `SalesService`, `PortabilityService`, `CommissionService`, `ReportService`, `CommandDispatcher` | Soumya | main, orchestrator | cards and shop data via the other interfaces |

## Sale pipeline (Soumya, Phase 3)
card status (Shreya) -> authentication (own) -> remaining entitlement (Shreya) -> visit and minimum-lift rules (own) -> portability headroom (own, base from Sneha) -> stock deduction (Sneha) -> record.

## Month-end order
See `MonthEndStep` in `interfaces/orchestration.py` and `TRACEABILITY.md` section 4.

## Units
kg for weights, litres for kerosene, whole quintals only for district allocation units. Money in rupees, 2 dp, `ROUND_HALF_UP` (provisional P-18).
