"""Transparent landed-cost and target-margin calculations using Decimal."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

Number = int | float | Decimal
MAX_CREDIT_DAYS = 3650  # 10 years; trade credit beyond this is an input error


def _to_decimal(value: Number, name: str) -> Decimal:
    """Convert a numeric input to Decimal, rejecting bool and non-finite values."""
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise TypeError(f"{name} must be a finite number")
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError(f"{name} must be a finite number")
    return result


def _non_negative(value: Number, name: str) -> Decimal:
    result = _to_decimal(value, name)
    if result < 0:
        raise ValueError(f"{name} cannot be negative")
    return result


@dataclass(frozen=True)
class CostBreakdown:
    purchase_cost: Decimal
    packaging_cost: Decimal
    handling_cost: Decimal
    freight_cost: Decimal
    financing_cost: Decimal
    wastage_rate_percent: Decimal
    saleable_units_ratio: Decimal
    landed_cost_per_saleable_unit: Decimal


def calculate_landed_cost(
    purchase_cost: Number,
    packaging_cost: Number = 0,
    handling_cost: Number = 0,
    freight_cost: Number = 0,
    wastage_rate_percent: Number = 0,
    annual_financing_rate_percent: Number = 0,
    credit_days: int = 0,
) -> CostBreakdown:
    """Calculate landed cost per saleable unit using exact decimal arithmetic.

    All monetary inputs must use the same currency and unit basis.
    Wastage is applied as a yield adjustment; financing is simple interest
    on the pre-wastage procurement and operating cost for ``credit_days``.

    Formulas (percentages divided by 100):
        B = purchase + packaging + handling + freight
        F = B * (annual_financing_rate_percent / 100) * (credit_days / 365)
        Y = 1 - (wastage_rate_percent / 100)
        landed_cost_per_saleable_unit = (B + F) / Y
    """
    purchase = _non_negative(purchase_cost, "purchase_cost")
    packaging = _non_negative(packaging_cost, "packaging_cost")
    handling = _non_negative(handling_cost, "handling_cost")
    freight = _non_negative(freight_cost, "freight_cost")
    wastage = _non_negative(wastage_rate_percent, "wastage_rate_percent")
    financing_rate = _non_negative(
        annual_financing_rate_percent, "annual_financing_rate_percent"
    )

    if isinstance(credit_days, bool) or not isinstance(credit_days, int):
        raise TypeError("credit_days must be an integer")
    if not 0 <= credit_days <= MAX_CREDIT_DAYS:
        raise ValueError(f"credit_days must be from 0 to {MAX_CREDIT_DAYS}")
    if wastage >= 100:
        raise ValueError("wastage_rate_percent must be below 100")

    base_cost = purchase + packaging + handling + freight
    financing_cost = (
        base_cost
        * (financing_rate / Decimal(100))
        * (Decimal(credit_days) / Decimal(365))
    )
    saleable_ratio = Decimal(1) - (wastage / Decimal(100))
    landed_cost = (base_cost + financing_cost) / saleable_ratio

    return CostBreakdown(
        purchase_cost=purchase,
        packaging_cost=packaging,
        handling_cost=handling,
        freight_cost=freight,
        financing_cost=financing_cost,
        wastage_rate_percent=wastage,
        saleable_units_ratio=saleable_ratio,
        landed_cost_per_saleable_unit=landed_cost,
    )


def selling_price_for_margin(
    landed_cost: Number,
    target_margin_percent: Number,
) -> Decimal:
    """Calculate selling price for a target gross margin (percent of selling price).

    Formula: selling_price = landed_cost / (1 - target_margin_percent / 100)
    No rounding is applied; callers choose their own display/invoicing precision.
    """
    cost = _non_negative(landed_cost, "landed_cost")
    margin = _non_negative(target_margin_percent, "target_margin_percent")
    if margin >= 100:
        raise ValueError("target_margin_percent must be from 0 to below 100")
    return cost / (Decimal(1) - margin / Decimal(100))
