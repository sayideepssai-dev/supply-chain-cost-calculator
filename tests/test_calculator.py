import unittest

from supply_chain_cost_calculator import (
    calculate_landed_cost,
    selling_price_for_margin,
)


class LandedCostTests(unittest.TestCase):

    def test_basic_landed_cost(self):
        result = calculate_landed_cost(
            purchase_cost=100,
            packaging_cost=5,
            handling_cost=3,
            freight_cost=7,
        )
        self.assertAlmostEqual(result.landed_cost_per_saleable_unit, 115)

    def test_wastage_increases_cost(self):
        result = calculate_landed_cost(
            purchase_cost=100,
            wastage_rate_percent=10,
        )
        self.assertAlmostEqual(result.landed_cost_per_saleable_unit, 100 / 0.9)

    def test_financing_cost(self):
        result = calculate_landed_cost(
            purchase_cost=1000,
            annual_financing_rate_percent=18,
            credit_days=30,
        )
        self.assertAlmostEqual(result.financing_cost, 1000 * 0.18 * 30 / 365)

    def test_combined_costs(self):
        result = calculate_landed_cost(
            purchase_cost=100,
            packaging_cost=5,
            handling_cost=3,
            freight_cost=7,
            wastage_rate_percent=5,
            annual_financing_rate_percent=12,
            credit_days=30,
        )
        expected = (115 + 115 * 0.12 * 30 / 365) / 0.95
        self.assertAlmostEqual(result.landed_cost_per_saleable_unit, expected)

    def test_rejects_negative_cost(self):
        with self.assertRaises(ValueError):
            calculate_landed_cost(purchase_cost=-1)

    def test_rejects_wastage_of_100_percent(self):
        with self.assertRaises(ValueError):
            calculate_landed_cost(
                purchase_cost=100,
                wastage_rate_percent=100,
            )

    def test_selling_price_for_margin(self):
        self.assertAlmostEqual(selling_price_for_margin(80, 20), 100)

    def test_rejects_invalid_margin(self):
        with self.assertRaises(ValueError):
            selling_price_for_margin(80, 100)


if __name__ == "__main__":
    unittest.main()
