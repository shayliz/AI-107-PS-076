# DECISION_LOG.md

Team AI-107 | PS-076. Status: **CONFIRMED** (stated in the assignment email), **PROVISIONAL** (our placeholder for an OPEN item, never final), **OPEN** (needs the organizers).
All examples are synthetic. No official sample data has been received yet (expected Week 2).

## 1. Confirmed decisions

| ID | Source | Decision | Tests | Status |
|---|---|---|---|---|
| D-01 | Typing policy | Types per Typing Policy sheet. | Type-check tests, no-float lint | CONFIRMED |
| D-02 | BR-01 | Split is a per-district input. 35 kg at 70:30 gives 24.5 rice / 10.5 wheat; at 30:70 gives 10.5 / 24.5. | E2 in both district kinds | CONFIRMED |
| D-03 | BR-03 | A member added in month M first counts in M+1. A DECEASED or MIGRATED event in M still counts in M and stops from M+1. | Month-boundary tests | CONFIRMED |
| D-04 | BR-04 | 3-failure counter is per visit. Override quota is 2 per card per quarter, only for cards with no seeded member. | 2 vs 3 failures, 2nd vs 3rd override | CONFIRMED |
| D-05 | BR-05 | 50% minimum applies to rice only. Steps are 0.5 kg. At most 3 visits. Shop stock lower than the minimum relaxes it. | 4th visit rejected | CONFIRMED |
| D-06 | BR-06 | Carry-forward is AAY/PHH foodgrain only, cap 50% of one month's entitlement. Lapses after one month, never chains. | E4 | CONFIRMED |
| D-07 | BR-07 | Portability shift lands in the next month's allocation. | Two-month portability test | CONFIRMED |
| D-08 | BR-08 / E7 | If every share floors to zero, the whole district quantity is the remainder and goes to the highest-entitlement shop, subject to capacity. | E7 | CONFIRMED |
| D-09 | BR-09 / E6 | 'Above' means strictly greater than, base is receipts. Exactly 0.5% or 2% triggers nothing. | E6 | CONFIRMED |
| D-10 | BR-10 | Rates as stated. Serving shops earn on portability sales. | Rate tests | CONFIRMED |
| D-11 | BR-11 | Windows are 3 months (non-AAY) and 6 months (AAY). Re-verification is a command. | 2/3 and 5/6 boundaries | CONFIRMED |
| D-12 | BR-12 | 'More than 7' means 8 or more consecutive scheduled closed days. Exactly 7 does not qualify. | 7 vs 8 days | CONFIRMED |
| D-13 | E8 | A card re-verified on day 1 of month 4 must be able to lift on that day. | E8 | CONFIRMED |

## 2. Provisional decisions (each answers one open question)

| ID | Question | Chosen interpretation (provisional, never final) | Status |
|---|---|---|---|
| P-01 | Q-01 | PHH sugar entitlement is 0 (literal BR-01). The PHH sugar price stays in config. | PROVISIONAL |
| P-02 | Q-02 | Kerosene and dal apply to all card types except APL. Kerosene also needs no LPG flag; dal needs a dal line in that month's district allocation. | PROVISIONAL |
| P-03 | Q-03 | Surplus = shop rice stock minus remaining rice entitlement of the shop's non-APL home cards, if positive. APL lifts min(10 kg, surplus) per card per month. 50% rule doesn't apply; no APL carry-forward. | PROVISIONAL |
| P-04 | Q-04 | Entitlement rules use the effective rule on the 1st of the month. Prices use the effective rate on the transaction date. | PROVISIONAL |
| P-05 | Q-05 | Age evaluated on the 1st of the month. A member turning 1 on the 1st is age 1 and counts that month. Under-1 exclusion is PHH only. A member added on the 1st counts that month; day 2 or later counts next month. | PROVISIONAL |
| P-06 | Q-06 | 0-member check runs at the start of each month. Card gets no entitlement and is SUSPENDED for that month; returns to ACTIVE automatically once it has a counting member. CANCELLED only by explicit command, terminal. | PROVISIONAL |
| P-07 | Q-07 | Calendar quarters. | PROVISIONAL |
| P-08 | Q-08 | One visit = one transaction record for (card, shop, date) with its biometric attempts. Failure counter resets on success and each new visit. Only visits ending in a completed sale count toward 3. | PROVISIONAL |
| P-09 | Q-09 | Minimum = 50% of remaining rice rounded up to the 0.5 grid, capped by remaining entitlement and shop stock. Zero stock means no sale and the visit isn't counted. 'Last visit' = 3rd visit or any visit that lifts all remaining rice. Remainder needn't be on the 0.5 grid. | PROVISIONAL |
| P-10 | Q-10 | Cap applied per commodity (rice, wheat), each 50% of that commodity's monthly entitlement. Carry bucket consumed first and counts as remaining rice for BR-05. Unlifted part lapses at end of the next month. | PROVISIONAL |
| P-11 | Q-11 | Suspension evaluated at end of month N; N then counts as a suspended month (no carry-forward from N). 'Lifts nothing' = no sale of any commodity. Only ACTIVE months count; counter resets on any lifting or re-verification. Entitled in month M if ACTIVE at any moment of M, full amount, no pro-rating. Same-date commands apply in file order. | PROVISIONAL |
| P-12 | Q-12 | Base is the shop's final computed allocation for that commodity. Exactly 20% allowed (E5). A sale exceeding the cap is rejected whole. Closure-exempt sales don't count toward the cap. | PROVISIONAL |
| P-13 | Q-13 | Shift applied last, after BR-08 steps, as +/- previous month's portability quantity, floored at zero per shop. Cross-district shifts allowed. | PROVISIONAL |
| P-14 | Q-14 | Ties go to lowest shop ID. Redistribution iterates among shops with spare capacity, floors to whole units, remainder to highest-entitlement shop with room. Unplaceable amounts reported as unallocated. Rice, wheat, sugar, dal in whole quintals; kerosene in whole litres. Closing-stock reduction floored at 0. | PROVISIONAL |
| P-15 | Q-15 | Entitlement total = sum of the month's new entitlements of cards ACTIVE at month-end, excluding carry-forward. Snapshot taken before day-1 re-verifications, so the E8 card is excluded from month-4 allocation. | PROVISIONAL |
| P-16 | Q-16 | Variance = \|book closing - physical count\| after approved shortages, per commodity as % of that commodity's receipts. Shop outcome is the worst commodity. If receipts are 0, any variance above 0 exceeds the threshold. Physical counts and approved shortages are inputs. | PROVISIONAL |
| P-17 | Q-17 | A shop breaching 2% has its cards mapped to the nearest same-district shop for the following month and makes no sales then. Reinstated automatically afterwards unless the next reconciliation also breaches. | PROVISIONAL |
| P-18 | Q-18 | Open days = scheduled days - closed days; door-step delivery days count as open. Eligible if open days >= 25 (shops with fewer than 25 scheduled days ineligible, literal). Foodgrain commission covers rice and wheat incl. NPHH/APL rice at Rs 0.90/kg. Sugar Rs 0.50/kg, kerosene Rs 1.50/litre. Dal earns none. Each head rounded ROUND_HALF_UP to 2 dp. | PROVISIONAL |
| P-19 | Q-19 | Closure days and a distance table come from input files. Exemption runs from the 8th consecutive closed scheduled day to month-end. Two nearest shops selected from the same district. | PROVISIONAL |
| P-20 | Q-20 | Month-end order as on the Month-End Workflow sheet. | PROVISIONAL |
| P-21 | Q-21 | Canonical internal CSV formats, adapted when the Week 2 files arrive. | PROVISIONAL |

## 3. Open questions (source of the provisional decisions)

| Q | BR | Question for the organizers | Provisional answer |
|---|---|---|---|
| Q-01 | 01, 02 | Sugar is priced for AAY and PHH, but only AAY has a stated sugar quantity. Does PHH get sugar, and how much? | P-01 |
| Q-02 | 02 | Kerosene and dal are 'per card'. Do they apply to all card types, including APL? | P-02 |
| Q-03 | 01 | What defines APL 'surplus', and do APL purchases have visit limits or the 50% rule? | P-03 |
| Q-04 | 02 | Which date selects the effective rate or rule: the 1st of the month or the transaction date? | P-04 |
| Q-05 | 03 | On which date is age evaluated? Does the under-1 exclusion apply to non-PHH types? Does a member added on the 1st count as 'mid-month'? | P-05 |
| Q-06 | 03 | How is a card suspended for 0 counting members reinstated, and what triggers CANCELLED? | P-06 |
| Q-07 | 04 | Is 'quarter' calendar or financial? | P-07 |
| Q-08 | 04, 05 | What defines a 'visit' in the transaction file? Does a visit with failed authentication count toward the 3? | P-08 |
| Q-09 | 05 | How is the minimum lift rounded when 50% isn't on the 0.5 kg grid? Does 'last visit' mean the 3rd, or any visit that clears the remainder? What happens at zero stock? | P-09 |
| Q-10 | 06 | Is the 50% cap applied per commodity or to combined foodgrain? Is carry-forward consumed before the new entitlement? Does BR-05's 'remaining rice entitlement' include carried rice? | P-10 |
| Q-11 | 11, 06 | Is the month in which suspension triggers itself a 'suspended month'? Does 'lifts nothing' mean no commodity at all? Is entitlement pro-rated after mid-month re-verification? | P-11 |
| Q-12 | 07 | What is the base of the 20% cap: the final allocation, or the proportional share? Is an over-cap sale rejected or partially served? | P-12 |
| Q-13 | 07, 08 | Where in the allocation pipeline is the portability shift applied? How are cross-district shifts treated? | P-13 |
| Q-14 | 08 | Tie-break for 'highest entitlement'? Rounding when redistributing capacity excess? Rounding unit for kerosene and dal? | P-14 |
| Q-15 | 08, 11 | Does 'active-card entitlement total' use card status at month-end, or after day-1 re-verifications? Does it include carry-forward? | P-15 |
| Q-16 | 09 | How is 'unexplained variance' derived (physical count input)? Signed or absolute, per commodity or aggregate? Zero receipts? How are 'approved shortages' supplied? | P-16 |
| Q-17 | 09 | How long does a shop suspension last, how is it lifted, and can a suspended shop still sell? | P-17 |
| Q-18 | 10 | Do door-step delivery days count as open days? Is a shop with fewer than 25 scheduled days ever eligible? Is dal commission zero? Do NPHH/APL rice sales count as foodgrain? Rounding of fractional quintals? | P-18 |
| Q-19 | 12 | Where do closure days and nearest-shop distances come from? From which day does the exemption start? Are the two nearest shops restricted to the same district? | P-19 |
| Q-20 | all | Is the month-end order correct, in particular suspension evaluated before carry-forward? The email lists carry-forward, reconciliation, commission, suspension. | P-20 |
| Q-21 | I/O | Command syntax, file schemas (including whether district split is a flag or percentages) and report layouts. Due Week 2. | P-21 |

## 4. Card status transitions

| From | To | Trigger | Status |
|---|---|---|---|
| ACTIVE | SUSPENDED | 3 months (AAY: 6) with no lifting | CONFIRMED |
| ACTIVE | SUSPENDED | 0 counting members | CONFIRMED (timing PROVISIONAL, P-06) |
| SUSPENDED | ACTIVE | Re-verification command (no-lifting case) | CONFIRMED |
| SUSPENDED | ACTIVE | A counting member appears (0-member case) | PROVISIONAL (P-06) |
| any | CANCELLED | Explicit command, terminal | PROVISIONAL (P-06) |

## 5. Phase 2 engineering decisions

| ID | Decision | Reason | Impact |
|---|---|---|---|
| P2-01 | Package `ration_engine` under `src/`; folders `cards/`, `inventory/`, `transactions/`, `io/`, `commands/`, `reports/` | Matches the approved layout; `commands/` (parser, dispatcher) is separated from `io/` (CSV readers) | Phase 3 file placement |
| P2-02 | `D()` accepts only str, int, Decimal. Floats and bools raise `InvalidQuantityError` | One stray float breaks financial correctness (dev rule 7) | Every loader must pass strings |
| P2-03 | Models demand ready-made `Decimal`s and never convert | Conversion happens once, at the file-reading edge | Loader tests |
| P2-04 | Percent thresholds use cross-multiplication (`part*100 > pct*base`), no division | Makes exact 0.5% / 2% / 20% boundaries (E5, E6) exact | Reconciliation, commission, portability |
| P2-05 | Sneha exposes `monthly_allocation()`; Soumya computes portability headroom (20% minus served) | Sneha owns allocation, Soumya owns portability (C-02). Refines the Phase 1 note that headroom came from Sneha | Traceability BR-07 |
| P2-06 | `EntitlementItem.FOODGRAIN` rules are split into rice and wheat by `DistrictConfig.rice_share_percent` | Supports either a flag or explicit percentages in the district file (Q-21) | Entitlement service |
| P2-07 | `DistrictAllocation.units` is a whole `int` (quintals; litres for kerosene) | BR-08 rounds down to whole quintals (P-14) | Allocation service |
| P2-08 | Interfaces are `typing.Protocol` classes; `Services` bundles them; the orchestrator receives implementations | Modules can be tested alone with fakes | Phase 3 and 4 wiring |
| P2-09 | Month-end order is the `MonthEndStep` IntEnum | The order is a viva topic, so it lives in code | `test_interfaces.py` |
| P2-10 | Tests use stdlib `unittest` (no pytest) | No external dependencies (dev rule 14) | Run command |
| P2-11 | All structural constants live in `RuleParameters`; prices, quantities and splits are effective-dated input data | Dev rule 9 and hidden data | Config tests |
