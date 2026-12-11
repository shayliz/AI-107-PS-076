# TRACEABILITY.md

Business rule to module to tests. Test IDs follow `T-BRxx-nn`. Rows are filled as tests are written; Phase 2 only has the core-level edge-case checks listed in section 3.

## 1. Rule text

| BR | Title | Confirmed rule (from the assignment email) |
|---|---|---|
| BR-01 | Entitlements | AAY: 35 kg foodgrain per card plus 1 kg sugar per card. PHH: 5 kg foodgrain per counting member. Foodgrain splits rice:wheat 70:30 in rice-eating districts and 30:70 otherwise, supplied per district. NPHH: 2 kg rice per counting member, rice only, non-subsidised. APL: nothing subsidised, but may buy up to 10 kg rice at market rate if the shop has surplus after all other categories are served. |
| BR-02 | Prices and eligibility | Per kg: rice Rs 3, wheat Rs 2, sugar Rs 13.50 (AAY and PHH). NPHH rice Rs 15. APL market rate supplied. Kerosene: 1 litre per card per month at Rs 36, only for cards without an LPG-connection flag. Dal: 1 kg per card at Rs 50 when that month's district allocation includes dal. Rates and entitlement rules carry effective dates. |
| BR-03 | Member counting | Members under 1 year don't count for PHH. A member added mid-month counts from the next month. A DECEASED or MIGRATED member stops counting from the month after the event. A card with 0 counting members is SUSPENDED. |
| BR-04 | Authentication | A sale needs an Aadhaar-seeded member of the card to authenticate. After 3 consecutive biometric failures in a visit, OTP or nominee authentication (by command) is allowed. Cards with no seeded member may lift only against a manual-override command, limited to 2 per card per quarter. |
| BR-05 | Partial lifting | Up to 3 visits per month. Each visit must lift at least 50% of the remaining rice entitlement unless the shop's remaining stock is lower. Quantities move in 0.5 kg steps, and the last visit may take any remainder. |
| BR-06 | Carry-forward | Unlifted foodgrain carries forward only for AAY and PHH, capped at 50% of one month's entitlement, and lapses if not lifted in the following month. Sugar, kerosene and dal never carry forward. Suspended months do not carry forward. |
| BR-07 | Portability | A card may lift at any shop in the state. The home shop's allocation is reduced and the serving shop's increased by the lifted quantity in the next month's allocation. A shop may serve portability cards only up to 20% of its monthly allocation per commodity, then home cards only. |
| BR-08 | Shop allocation | District allocation divided in proportion to each shop's active-card entitlement total, rounded down to whole quintals, remainder to the highest-entitlement shop. A shop's allocation may not exceed its storage capacity; the excess is redistributed proportionally to other shops. Previous month's closing stock reduces the new allocation. |
| BR-09 | Reconciliation | Closing stock = opening + receipts - sales - approved shortages. Unexplained variance above 0.5% of receipts suspends the dealer's commission for the month. Variance above 2% suspends the shop, and its cards are temporarily mapped to the nearest shop in the district. |
| BR-10 | Commission | Rs 90 per quintal of foodgrain sold, Rs 50 per quintal of sugar, Rs 1.50 per litre of kerosene. Portability sales earn commission for the serving shop. Paid only if the shop was open on at least 25 of its scheduled opening days (door-step delivery days supplied). |
| BR-11 | No-lifting suspension | A card that lifts nothing for 3 consecutive months is SUSPENDED and must be re-verified by command to become ACTIVE. AAY cards get a 6-month window. Suspended months do not carry forward. |
| BR-12 | Shop closure | If a shop is closed for more than 7 consecutive scheduled days, its cards may lift from the two nearest shops without counting against the 20% portability cap for that month. |

## 2. Rule to module matrix

| BR | Owner | Module (src/ration_engine/...) | Calls / needs | Edge cases | Decisions | Open Qs | Test IDs |
|---|---|---|---|---|---|---|---|
| BR-01 | Shreya | cards/entitlement_service.py | member_service, rate config | E2 | D-02 | Q-01, 02, 03 | T-BR01-* |
| BR-02 | Shreya | cards/rate_service.py | effective-dated config | none | D-10 | Q-02, 04 | T-BR02-* |
| BR-03 | Shreya | cards/member_service.py | member records | E1 | D-03 | Q-05, 06 | T-BR03-* |
| BR-04 | Soumya | transactions/auth_service.py | seeded flags (Shreya) | none | D-04 | Q-07, 08 | T-BR04-* |
| BR-05 | Soumya | transactions/sales_service.py | remaining entitlement (Shreya), stock (Sneha) | E2, E3 | D-05 | Q-08, 09 | T-BR05-* |
| BR-06 | Shreya | cards/carry_forward_service.py | lifted totals via orchestrator | E4 | D-06 | Q-10, 11 | T-BR06-* |
| BR-07 | Soumya | transactions/portability.py | allocation headroom (Sneha) | E5 | D-07 | Q-12, 13 | T-BR07-* |
| BR-08 | Sneha | inventory/allocation_service.py | entitlement totals via orchestrator, closing stock | E7 | D-08 | Q-13, 14, 15 | T-BR08-* |
| BR-09 | Sneha | inventory/reconciliation.py | sales totals via orchestrator | E6 | D-09 | Q-16, 17 | T-BR09-* |
| BR-10 | Soumya | transactions/commission.py | variance outcome (Sneha), open days | E6 | D-10 | Q-18 | T-BR10-* |
| BR-11 | Shreya | cards/suspension_service.py | lifting history via orchestrator | E8 | D-11, D-13 | Q-06, 11, 15 | T-BR11-* |
| BR-12 | Sneha | inventory/shop_closure.py | closure calendar, distances | none | D-12 | Q-19 | T-BR12-* |
| Orchestration, commands, reports | Soumya | io/, reports/, orchestrator | all services | all | - | Q-20, 21 | T-INT-* |

Phase 2 note (P2-05): for BR-07, Sneha provides `monthly_allocation()` and Soumya computes headroom from it.

## 3. Tests that exist now (Phase 2)

| Test file | Covers |
|---|---|
| `tests/unit/test_quantity.py` | Decimal factory, step rounding, exact percent comparison (BR-05, 07, 09) |
| `tests/unit/test_period.py` | Month arithmetic, calendar quarter (P-07), age on the 1st (E1, BR-03) |
| `tests/unit/test_models.py` | Model validation (BR-03, BR-04, BR-08 inputs) |
| `tests/unit/test_config.py` | Rule parameters equal the assignment values |
| `tests/unit/test_interfaces.py` | Contracts and month-end order (BR-09, BR-10, BR-08, Q-20) |
| `tests/edge_cases/test_core_boundaries.py` | Arithmetic of E1 to E7 (synthetic) |

## 4. Month-end workflow

| Step | Action (processing month M) | BR | Owner of logic | Why here | Status |
|---|---|---|---|---|---|
| 0 | Close M: reject transactions dated in M | - | Soumya | Totals must be frozen. | PROVISIONAL |
| 1 | Aggregate sales per card, commodity and shop, flagging portability and closure-exempt lines | 05, 07 | Soumya | Feeds every later step. | CONFIRMED need |
| 2 | Reconcile stock: closing = opening + receipts - sales - approved shortages. Variance vs receipts; set flags (>0.5% commission, >2% shop). | 09 | Sneha | Precedes commission and allocation (forced by rule text). | CONFIRMED |
| 3 | Evaluate no-lifting suspension (3 months, AAY 6) | 11 | Shreya | Before step 4 (P-11). | PROVISIONAL |
| 4 | Compute carry-forward for AAY/PHH foodgrain of non-suspended cards, apply 50% cap, lapse last month's unlifted carry bucket | 06 | Shreya | Needs step 3 because suspended months don't carry forward. | PROVISIONAL order |
| 5 | Compute dealer commission, withheld if variance >0.5% or open days <25 | 10 | Soumya | Depends on step 2. | CONFIRMED |
| 6 | Compute net portability shift per shop and commodity for M+1 | 07 | Soumya | Needs step 1. | CONFIRMED need |
| 7 | Apply shop-suspension mapping and closure mappings for M+1 | 09, 12 | Sneha | Must precede allocation. | PROVISIONAL |
| 8 | Allocate M+1: entitlement totals of cards ACTIVE after step 3, floor and remainder, capacity cap with redistribution, minus closing stock (step 2), plus portability shift (step 6) | 08 | Sneha | Needs closing stock. Snapshot per P-15. | CONFIRMED need; snapshot PROVISIONAL |
| 9 | Generate the four reports for M in sorted, deterministic order | - | Soumya | Last, so reports show final state. | PROVISIONAL (layout OPEN, Q-21) |
