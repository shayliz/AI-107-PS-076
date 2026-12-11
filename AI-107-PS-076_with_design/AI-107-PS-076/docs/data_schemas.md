# Input file schemas (PROVISIONAL, Q-21)

The organizers have not shared sample files or the command syntax. These schemas mirror the models and **will be adapted in Week 2**. All values below are synthetic. Quantities are strings read straight into `Decimal`.

| File | Columns | Example row |
|---|---|---|
| `districts.csv` | district_id, rice_share_percent | D1,70 |
| `shops.csv` | shop_id, district_id, dealer_name, capacity_RICE, capacity_WHEAT, capacity_SUGAR, capacity_KEROSENE, capacity_DAL | S01,D1,Dealer One,5000,3000,1000,500,500 |
| `shop_calendar.csv` | shop_id, date, kind (SCHEDULED/CLOSED/DOORSTEP) | S01,2025-01-06,SCHEDULED |
| `shop_distances.csv` | from_shop_id, to_shop_id, distance_km | S01,S02,4.5 |
| `cards.csv` | card_id, card_type, district_id, home_shop_id, status, lpg_connected | C0001,PHH,D1,S01,ACTIVE,false |
| `members.csv` | member_id, card_id, date_of_birth, aadhaar_seeded, added_on, status, status_changed_on | M0001,C0001,1990-05-01,true,2025-01-01,ACTIVE, |
| `rates.csv` | card_type, commodity, price_per_unit, effective_from | AAY,RICE,3,2025-01-01 |
| `entitlement_rules.csv` | card_type, item, basis, quantity, effective_from | AAY,FOODGRAIN,PER_CARD,35,2025-01-01 |
| `district_allocations.csv` | district_id, month, commodity, units | D1,2025-01,RICE,40 |
| `receipts.csv` | shop_id, receipt_date, commodity, quantity | S01,2025-01-03,RICE,1500 |
| `shortages.csv` / `physical_counts.csv` | shop_id, month, commodity, quantity | S01,2025-01,RICE,2.5 |
| `transactions.csv` | txn_id, txn_date, card_id, shop_id, items (COMMODITY:qty;...), biometric (member:OK/FAIL;...), fallback | T0001,2025-01-05,C0001,S01,RICE:5.0;SUGAR:1,M0001:OK, |
| `commands.txt` | one command per line (syntax OPEN) | REVERIFY_CARD,C0001,2025-04-01 |
