# Design Document (Week 1): PS-076 Public Distribution (Ration) Entitlement and Stock Engine

Team AI-107 | Section 6BTCSDS | Language: **Python 3.10+** (fixed for the whole project, standard library only)

Diagrams are written in Mermaid and render directly on GitHub. This markdown becomes the PDF design document in Week 4.

## 1. Team and module ownership

| Member | Roll no. | Module | Package |
|---|---|---|---|
| Shreya Elizabeth Joseph | 2462364 | Card Management and Entitlement Engine | `cards/` |
| Sneha T | 2462365 | Fair Price Shop and Inventory Management | `inventory/` |
| Soumya Ranjan Behera | 2462366 | Transaction Processing and Reconciliation, command processing, reports | `transactions/`, `io/`, `commands/`, `reports/` |

Shared by all three (changes need everyone's agreement): `core/`, `models/`, `interfaces/`.

## 2. Business rules

Full wording is in `TRACEABILITY.md` section 1. Summary:

| BR | Rule | Owner |
|---|---|---|
| BR-01 | Entitlements: AAY 35 kg foodgrain + 1 kg sugar per card; PHH 5 kg foodgrain per member; NPHH 2 kg rice per member (non-subsidised); APL none, but up to 10 kg rice at market rate from shop surplus. Rice:wheat split 70:30 or 30:70 per district. | Shreya |
| BR-02 | Prices (rice Rs 3, wheat Rs 2, sugar Rs 13.50, NPHH rice Rs 15, APL market rate); kerosene 1 litre at Rs 36 for cards without LPG; dal 1 kg at Rs 50 when allocated. Effective-dated. | Shreya |
| BR-03 | Member counting: under-1 excluded for PHH; added mid-month counts from next month; DECEASED/MIGRATED stop from the month after; 0 counting members means SUSPENDED. | Shreya |
| BR-04 | Aadhaar-seeded member must authenticate; after 3 consecutive biometric failures in a visit OTP or nominee is allowed; no seeded member means manual override, max 2 per card per quarter. | Soumya |
| BR-05 | Up to 3 visits a month; each visit lifts at least 50% of remaining rice unless shop stock is lower; 0.5 kg steps; last visit takes any remainder. | Soumya |
| BR-06 | Carry-forward of unlifted foodgrain for AAY and PHH only, capped at 50% of one month's entitlement, lapses if not lifted next month; sugar, kerosene, dal never. | Shreya |
| BR-07 | Portability: lift at any shop; home allocation reduced and serving allocation increased next month; serving shop limited to 20% of its monthly allocation per commodity. | Soumya (cap), Sneha (allocation) |
| BR-08 | Allocation proportional to active-card entitlement totals, floor to whole quintals, remainder to highest-entitlement shop, capacity cap with redistribution, previous closing stock reduces allocation. | Sneha |
| BR-09 | Closing = opening + receipts - sales - approved shortages; variance above 0.5% of receipts suspends commission; above 2% suspends the shop and maps its cards to the nearest shop. | Sneha |
| BR-10 | Commission: Rs 90 per quintal foodgrain, Rs 50 per quintal sugar, Rs 1.50 per litre kerosene; serving shop earns on portability; paid only if open at least 25 scheduled days. | Soumya |
| BR-11 | A card with no lifting for 3 consecutive months (AAY 6) is SUSPENDED until re-verified; suspended months do not carry forward. | Shreya |
| BR-12 | Shop closed more than 7 consecutive scheduled days: its cards may lift from the two nearest shops outside the 20% cap that month. | Sneha |

Edge cases E1 to E8 and their handling are in `TRACEABILITY.md` and `tests/edge_cases/`.

## 3. Architecture

```mermaid
flowchart TB
    CLI["main / command file"] --> DISP["commands: parser + dispatcher"]
    DISP --> ORCH["Orchestrator (Soumya)"]
    ORCH --> CARDS["cards (Shreya)"]
    ORCH --> INV["inventory (Sneha)"]
    ORCH --> TXN["transactions (Soumya)"]
    CARDS --> MODELS["models + core"]
    INV --> MODELS
    TXN --> MODELS
    ORCH --> REP["reports"]
```

Rule: `cards` and `inventory` never import each other. The orchestrator passes data between them.

## 4. Entities and relationships

```mermaid
erDiagram
    DISTRICT ||--o{ SHOP : "has"
    DISTRICT ||--o{ RATION_CARD : "has"
    DISTRICT ||--o{ DISTRICT_ALLOCATION : "receives monthly"
    SHOP ||--o{ RATION_CARD : "is home shop of"
    RATION_CARD ||--|{ MEMBER : "has"
    RATION_CARD ||--o{ CARRY_FORWARD_BUCKET : "accumulates"
    RATION_CARD ||--o{ TRANSACTION : "lifts via"
    SHOP ||--o{ TRANSACTION : "serves"
    TRANSACTION ||--|{ SALE_ITEM : "contains"
    TRANSACTION ||--o{ BIOMETRIC_ATTEMPT : "records"
    MEMBER ||--o{ BIOMETRIC_ATTEMPT : "authenticates with"
    SHOP ||--o{ SHOP_ALLOCATION : "gets monthly"
    DISTRICT_ALLOCATION ||--o{ SHOP_ALLOCATION : "is divided into"
    SHOP ||--o{ STOCK_RECEIPT : "receives"
    SHOP ||--o{ SHOP_CALENDAR : "follows"
    SHOP ||--o{ RECONCILIATION : "is reconciled"
    SHOP ||--o{ COMMISSION : "earns"
    COMMODITY_RATE }o--|| COMMODITY : "prices"
    ENTITLEMENT_RULE }o--|| RATION_CARD_TYPE : "applies to"
    RATION_CARD }o--|| RATION_CARD_TYPE : "is of"
```

Key attributes (see `src/ration_engine/models/`):

| Entity | Main attributes |
|---|---|
| RATION_CARD | card_id, type (AAY/PHH/NPHH/APL), district, home shop, status, LPG flag |
| MEMBER | member_id, date of birth, Aadhaar-seeded flag, date added, status (ACTIVE/DECEASED/MIGRATED) |
| SHOP | shop_id, district, dealer, storage capacity per commodity, status |
| SHOP_CALENDAR | scheduled opening days, closed days, door-step delivery days per month |
| COMMODITY_RATE / ENTITLEMENT_RULE | card type, commodity or item, price or quantity, effective date |
| DISTRICT_ALLOCATION | district, month, commodity, whole units (quintals; litres for kerosene) |
| TRANSACTION | txn_id, date, card, shop, items, biometric attempts, fallback method |
| CARRY_FORWARD_BUCKET | card, from month, commodity, quantity, expires after next month |
| RECONCILIATION | opening, receipts, sales, approved shortages, closing, variance, outcome |

## 5. State diagrams

### Ration card

```mermaid
stateDiagram-v2
    [*] --> ACTIVE : registered
    ACTIVE --> SUSPENDED : no lifting for 3 months (AAY 6)
    ACTIVE --> SUSPENDED : 0 counting members
    SUSPENDED --> ACTIVE : re-verification command
    SUSPENDED --> ACTIVE : counting member appears (provisional)
    ACTIVE --> CANCELLED : cancel command (provisional)
    SUSPENDED --> CANCELLED : cancel command (provisional)
    CANCELLED --> [*]
```

Edge case E8: suspended at the end of month 3, re-verified on day 1 of month 4, and able to lift on that day. Month 3 gives no carry-forward.

### Member

```mermaid
stateDiagram-v2
    [*] --> ADDED : added on date d
    ADDED --> COUNTING : next month starts
    COUNTING --> NOT_COUNTING : DECEASED or MIGRATED, from the month after the event
```

### Fair-price shop

```mermaid
stateDiagram-v2
    [*] --> OPEN
    OPEN --> CLOSURE_EXEMPT : closed more than 7 consecutive scheduled days
    CLOSURE_EXEMPT --> OPEN : shop reopens or month ends
    OPEN --> SUSPENDED : variance above 2 percent of receipts
    SUSPENDED --> OPEN : next reconciliation within limits (provisional)
```

## 6. Sale flow

```mermaid
flowchart LR
    A["Sale request"] --> B{"Card ACTIVE?"}
    B -- no --> X["Reject"]
    B -- yes --> C{"Authenticated? biometric, OTP, nominee, override"}
    C -- no --> X
    C -- yes --> D{"Within entitlement, visits and minimum lift?"}
    D -- no --> X
    D -- yes --> E{"Portability cap ok?"}
    E -- no --> X
    E -- yes --> F{"Shop stock ok?"}
    F -- no --> X
    F -- yes --> G["Deduct stock and record"]
```

## 7. Month-end order

```mermaid
flowchart TB
    S0["0 Freeze month"] --> S1["1 Aggregate sales"]
    S1 --> S2["2 Reconcile stock"]
    S2 --> S3["3 No-lifting suspension"]
    S3 --> S4["4 Carry-forward"]
    S4 --> S5["5 Dealer commission"]
    S5 --> S6["6 Portability shift"]
    S6 --> S7["7 Shop mappings"]
    S7 --> S8["8 Allocate next month"]
    S8 --> S9["9 Reports"]
```

Confirmed by the rule text: reconciliation comes before commission and before allocation. Suspension before carry-forward is our provisional reading (Q-20).

## 8. Decisions and open questions

Every ambiguity is recorded in `DECISION_LOG.md` with its chosen interpretation and a CONFIRMED / PROVISIONAL / OPEN label. Open questions go to the organizers on the assignment email thread.

## 9. Test strategy

Each BR has tests named `T-BRxx-nn`. Edge cases E1 to E8 get dedicated tests. Unit tests live in `tests/unit/`, cross-module flows in `tests/integration/`, and edge cases in `tests/edge_cases/`. All sample data is synthetic until the Week 2 files arrive.
