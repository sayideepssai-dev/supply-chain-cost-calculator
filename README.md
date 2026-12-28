# Supply Chain Cost Calculator

A dependency-free Python tool for calculating landed cost per saleable unit.

## Features
- Purchase, packaging, handling and freight costs
- Financing cost over a credit period
- Wastage-adjusted landed cost
- Selling price for a target gross margin

## Requirements
Python 3.10 or newer.

## Installation
Run: python -m pip install -e .

## Example
Run: supply-cost --purchase 100 --packaging 5 --handling 3 --freight 7 --wastage 5 --financing-rate 12 --credit-days 30 --target-margin 20

## Calculation
B = purchase + packaging + handling + freight
F = B * annual financing rate * credit days / 365
Y = 1 - wastage percentage
Landed cost per saleable unit = (B + F) / Y

Selling price = landed cost / (1 - target gross margin)

All monetary inputs must use the same currency and unit basis.

## Limitations
- Financing uses simple interest.
- Financing is calculated on pre-wastage costs.
- Taxes, duties, insurance, commissions and overheads are excluded.
- This is an estimation tool, not accounting or tax-compliance software.

## Tests
Run: python -m unittest discover -s tests -v

## Licence
MIT.
