# Release Notes — supply-chain-cost-calculator 0.1.0

## Release decisions

- **Copyright attribution:** `Copyright (c) 2026 sayideepssai-dev` (public GitHub
  identity; no unverified legal name is asserted). Licence: MIT.
- **Project scope:** documented accurately as a standalone utility/library; no
  unimplemented production-platform features are advertised.
- **Financial and numeric arithmetic:** `decimal.Decimal` is used throughout for
  deterministic precision. No runtime dependencies.
- **Backward compatibility / breaking change:** the 0.1.0 release returns
  `Decimal` rather than binary `float`/`int` for numeric results. Callers that
  require floats or fixed display precision should cast or format explicitly.
  This change removes binary floating-point currency drift and is intentional.
- **Validation:** `NaN`, positive/negative infinity, negative values where
  invalid, invalid percentages, `bool` as a number, and wrong types are rejected
  with `ValueError` or `TypeError` instead of silently propagating bad results.

- **CLI:** `supply-cost` (and `python -m supply_chain_cost_calculator`); invalid
  inputs now exit 2 with a concise argparse error instead of a traceback.
- **Formula:** `B = purchase + packaging + handling + freight`;
  `F = B * (rate/100) * (credit_days/365)`; `Y = 1 - (wastage/100)`;
  `landed = (B + F)/Y`; `price = landed / (1 - margin/100)`.
  `credit_days` is an integer in `[0, 3650]`; `wastage < 100`; `margin < 100`.
  `CostBreakdown` fields are `Decimal`.
- **Backward compatibility:** formulas and CLI flags are unchanged; result types
  changed from `float` to `Decimal`.

## Verification

Install with `python -m pip install -e .`, then run `python -m unittest discover -s tests -v`. Full verification evidence is recorded in the workspace `GITHUB_RELEASE_REPORT.md`.
