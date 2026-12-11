# AI-107-PS-076: Public Distribution (Ration) Entitlement and Stock Engine

Command-file-driven backend engine (Python 3.10+, standard library only). Team AI-107, section 6BTCSDS.

| Member | Module |
|---|---|
| Shreya Elizabeth Joseph (2462364) | Card Management and Entitlement Engine (`cards/`) |
| Sneha T (2462365) | Fair Price Shop and Inventory Management (`inventory/`) |
| Soumya Ranjan Behera (2462366) | Transaction Processing and Reconciliation (`transactions/`, `io/`, `commands/`, `reports/`) |

**Status: Phase 2 complete** (structure, models, interfaces, shared core). Business logic arrives in Phase 3.

## Run the tests
```
python -m unittest discover -s tests -t .
```

## Layout
```
src/ration_engine/{core,models,interfaces}   shared; changes need all three members
src/ration_engine/{cards,inventory,transactions,io,commands,reports}   one owner each
tests/{unit,integration,edge_cases}   docs/   data/sample/{input,expected}
DECISION_LOG.md   TRACEABILITY.md
```

## Rules of the repo
* Weights, litres and money are `Decimal` built from strings; never `float`.
* Business-rule numbers live in `core/config.py`; prices, quantities and splits come from effective-dated input files.
* Synthetic data only. Official sample data and expected outputs are not yet received.
