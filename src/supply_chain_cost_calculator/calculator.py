from dataclasses import dataclass


@dataclass(frozen=True)
class CostBreakdown:
    purchase_cost: float
    packaging_cost: float
    handling_cost: float
    freight_cost: float
    financing_cost: float
    wastage_rate_percent: float
    saleable_units_ratio: float
    landed_cost_per_saleable_unit: float


def calculate_landed_cost(
    purchase_cost: float,
    packaging_cost: float = 0.0,
    handling_cost: float = 0.0,
    freight_cost: float = 0.0,
    wastage_rate_percent: float = 0.0,
    annual_financing_rate_percent: float = 0.0,
    credit_days: int = 0,
) -> CostBreakdown:
    """
    Calculate landed cost per saleable unit.

    All monetary inputs must use the same currency and unit basis.
    Wastage is applied as a yield adjustment.
    Financing is calculated on the pre-wastage procurement and
    operating cost for the specified number of credit days.
    """

    costs = {
        "purchase_cost": purchase_cost,
        "packaging_cost": packaging_cost,
        "handling_cost": handling_cost,
        "freight_cost": freight_cost,
        "wastage_rate_percent": wastage_rate_percent,
        "annual_financing_rate_percent": annual_financing_rate_percent,
    }

    for name, value in costs.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError(f"{name} must be a number")
        if value < 0:
            raise ValueError(f"{name} cannot be negative")

    if credit_days < 0:
        raise ValueError("credit_days cannot be negative")

    if wastage_rate_percent >= 100:
        raise ValueError("wastage_rate_percent must be below 100")

    base_cost = (
        purchase_cost
        + packaging_cost
        + handling_cost
        + freight_cost
    )

    financing_cost = (
        base_cost
        * (annual_financing_rate_percent / 100)
        * (credit_days / 365)
    )

    saleable_ratio = 1 - (wastage_rate_percent / 100)

    landed_cost = (base_cost + financing_cost) / saleable_ratio

    return CostBreakdown(
        purchase_cost=float(purchase_cost),
        packaging_cost=float(packaging_cost),
        handling_cost=float(handling_cost),
        freight_cost=float(freight_cost),
        financing_cost=financing_cost,
        wastage_rate_percent=float(wastage_rate_percent),
        saleable_units_ratio=saleable_ratio,
        landed_cost_per_saleable_unit=landed_cost,
    )


def selling_price_for_margin(
    landed_cost: float,
    target_margin_percent: float,
) -> float:
    """Calculate selling price for a target gross margin."""

    if landed_cost < 0:
        raise ValueError("landed_cost cannot be negative")

    if not 0 <= target_margin_percent < 100:
        raise ValueError("target_margin_percent must be from 0 to below 100")

    return landed_cost / (1 - target_margin_percent / 100)
