"""Command-line interface for the landed-cost calculator."""

from __future__ import annotations

import argparse

from .calculator import calculate_landed_cost, selling_price_for_margin


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate supply-chain landed cost per saleable unit."
    )
    parser.add_argument("--purchase", type=float, required=True)
    parser.add_argument("--packaging", type=float, default=0)
    parser.add_argument("--handling", type=float, default=0)
    parser.add_argument("--freight", type=float, default=0)
    parser.add_argument("--wastage", type=float, default=0)
    parser.add_argument("--financing-rate", type=float, default=0)
    parser.add_argument("--credit-days", type=int, default=0)
    parser.add_argument("--target-margin", type=float, default=None)

    args = parser.parse_args()

    try:
        result = calculate_landed_cost(
            purchase_cost=args.purchase,
            packaging_cost=args.packaging,
            handling_cost=args.handling,
            freight_cost=args.freight,
            wastage_rate_percent=args.wastage,
            annual_financing_rate_percent=args.financing_rate,
            credit_days=args.credit_days,
        )
        price = (
            selling_price_for_margin(
                result.landed_cost_per_saleable_unit,
                args.target_margin,
            )
            if args.target_margin is not None
            else None
        )
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))

    print("\nSUPPLY CHAIN COST BREAKDOWN")
    print("-" * 36)
    print(f"Purchase cost:             {result.purchase_cost:.2f}")
    print(f"Packaging cost:            {result.packaging_cost:.2f}")
    print(f"Handling cost:             {result.handling_cost:.2f}")
    print(f"Freight cost:              {result.freight_cost:.2f}")
    print(f"Financing cost:            {result.financing_cost:.2f}")
    print(f"Saleable yield:            {result.saleable_units_ratio:.2%}")
    print("-" * 36)
    print(f"Landed cost per unit:      {result.landed_cost_per_saleable_unit:.2f}")

    if price is not None:
        print(f"Price at target margin:    {price:.2f}")


if __name__ == "__main__":
    main()
