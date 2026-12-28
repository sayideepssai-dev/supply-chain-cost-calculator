# Supply Chain Cost Calculator

A dependency-free Python tool for calculating landed cost per saleable unit using exact `decimal.Decimal` arithmetic.

## Features
- Purchase, packaging, handling and freight costs
- Simple-interest financing cost over a credit period
- Wastage-adjusted landed cost (yield adjustment)
- Selling price for a target gross margin
- Command-line interface (`supply-cost`)

## Requirements
Python 3.10 or newer. No runtime dependencies.

## Installation
```powershell
python -m pip install -e .
```
The `supply-cost` console script is installed into your Python Scripts directory (add it to `PATH` if needed). You can also run `python -m supply_chain_cost_calculator`.

## Example
```powershell
supply-cost --purchase 100 --packaging 5 --handling 3 --freight 7 --wastage 5 --financing-rate 12 --credit-days 30 --target-margin 20
```
Equivalent module invocation:
```powershell
python -m supply_chain_cost_calculator --purchase 100 --packaging 5 --handling 3 --freight 7 --wastage 5 --financing-rate 12 --credit-days 30 --target-margin 20
```
This produces a landed cost of `122.25` per saleable unit and a target-margin price of `152.81`.

### Python API
```python
from decimal import Decimal
from supply_chain_cost_calculator import calculate_landed_cost, selling_price_for_margin

result = calculate_landed_cost(
    purchase_cost=Decimal("100"),
    packaging_cost=Decimal("5"),
    handling_cost=Decimal("3"),
    freight_cost=Decimal("7"),
    wastage_rate_percent=Decimal("5"),
    annual_financing_rate_percent=Decimal("12"),
    credit_days=30,
)
price = selling_price_for_margin(result.landed_cost_per_saleable_unit, Decimal("20"))
```
All numeric inputs accept `int`, `float` or `Decimal` (not `bool`); `credit_days` must be an `int` from 0 to 3650. All results are `Decimal`. `NaN`, infinity, negative costs, wastage at or above 100%, and margins at or above 100% are rejected with `ValueError` or `TypeError`.

## Calculation
Percentages below are expressed as decimal fractions in the formulas (for example, 5% = 0.05):

```text
B = purchase + packaging + handling + freight
F = B * (annual_financing_rate_percent / 100) * (credit_days / 365)
Y = 1 - (wastage_rate_percent / 100)
Landed cost per saleable unit = (B + F) / Y
Selling price = landed cost / (1 - target_margin_percent / 100)
```
All monetary inputs must use the same currency and unit basis. No rounding is applied to returned `Decimal` values; the CLI displays two decimal places.

## Limitations
- Financing uses simple interest (not compounding).
- Financing is calculated on pre-wastage costs.
- Taxes, duties, insurance, commissions and overheads are excluded.
- This is an estimation tool, not accounting or tax-compliance software.

## Tests
```powershell
python -m unittest discover -s tests -v
```

## Release notes
See [RELEASE_NOTES.md](RELEASE_NOTES.md).

## Contributing and security
See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Licence
MIT. See [LICENSE](LICENSE).
