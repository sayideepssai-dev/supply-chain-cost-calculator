"""Unit tests for landed-cost and margin calculations."""

from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import unittest
from decimal import Decimal
from unittest.mock import patch

from supply_chain_cost_calculator import (
    CostBreakdown,
    calculate_landed_cost,
    selling_price_for_margin,
)
from supply_chain_cost_calculator.__main__ import main


class LandedCostTests(unittest.TestCase):
    def assertDecimalEqual(self, actual, expected, msg=None):
        self.assertIsInstance(actual, Decimal)
        self.assertEqual(actual, Decimal(str(expected)), msg)

    def test_basic_landed_cost(self):
        result = calculate_landed_cost(
            purchase_cost=100,
            packaging_cost=5,
            handling_cost=3,
            freight_cost=7,
        )
        self.assertIsInstance(result, CostBreakdown)
        self.assertDecimalEqual(result.landed_cost_per_saleable_unit, 115)
        self.assertDecimalEqual(result.financing_cost, 0)
        self.assertDecimalEqual(result.saleable_units_ratio, 1)

    def test_wastage_increases_cost(self):
        result = calculate_landed_cost(purchase_cost=100, wastage_rate_percent=10)
        self.assertDecimalEqual(result.saleable_units_ratio, "0.9")
        self.assertEqual(
            result.landed_cost_per_saleable_unit,
            Decimal(100) / Decimal("0.9"),
        )

    def test_financing_cost(self):
        result = calculate_landed_cost(
            purchase_cost=1000,
            annual_financing_rate_percent=18,
            credit_days=30,
        )
        expected = Decimal("1000") * Decimal("0.18") * Decimal(30) / Decimal(365)
        self.assertEqual(result.financing_cost, expected)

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
        base = Decimal(115)
        expected = (base + base * Decimal("0.12") * Decimal(30) / Decimal(365)) / Decimal("0.95")
        self.assertEqual(result.landed_cost_per_saleable_unit, expected)
        self.assertEqual(
            result.landed_cost_per_saleable_unit,
            Decimal("122.2465753424657534246575342"),
        )

    def test_decimal_inputs_avoid_binary_float_artifacts(self):
        result = calculate_landed_cost(
            purchase_cost=Decimal("0.1"),
            packaging_cost=Decimal("0.2"),
        )
        self.assertDecimalEqual(result.landed_cost_per_saleable_unit, "0.3")

    def test_zero_purchase_is_allowed(self):
        result = calculate_landed_cost(purchase_cost=0)
        self.assertDecimalEqual(result.landed_cost_per_saleable_unit, 0)

    def test_rejects_negative_cost(self):
        for arg in (
            "purchase_cost",
            "packaging_cost",
            "handling_cost",
            "freight_cost",
            "wastage_rate_percent",
            "annual_financing_rate_percent",
        ):
            kwargs = {arg: -1}
            kwargs.setdefault("purchase_cost", 100)
            with self.subTest(arg=arg), self.assertRaises(ValueError):
                calculate_landed_cost(**kwargs)

    def test_rejects_wastage_of_100_percent_or_more(self):
        for value in (100, 100.1, Decimal("150")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                calculate_landed_cost(purchase_cost=100, wastage_rate_percent=value)

    def test_rejects_non_finite_and_bool_costs(self):
        for bad in (float("nan"), float("inf"), float("-inf"), Decimal("NaN"), Decimal("Infinity")):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                calculate_landed_cost(purchase_cost=bad)
        for bad in (True, False, "100", None):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                calculate_landed_cost(purchase_cost=bad)

    def test_credit_days_validation(self):
        with self.assertRaises(TypeError):
            calculate_landed_cost(100, annual_financing_rate_percent=10, credit_days=True)
        for bad in ("30", 30.5, None):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                calculate_landed_cost(100, credit_days=bad)
        with self.assertRaises(ValueError):
            calculate_landed_cost(100, credit_days=-1)
        with self.assertRaises(ValueError):
            calculate_landed_cost(100, credit_days=3651)

    def test_selling_price_for_margin(self):
        self.assertEqual(selling_price_for_margin(80, 20), Decimal(100))
        self.assertEqual(selling_price_for_margin(Decimal("122.25"), 20), Decimal("152.8125"))
        self.assertEqual(selling_price_for_margin(100, 0), Decimal(100))
        self.assertEqual(selling_price_for_margin(0, 20), Decimal(0))

    def test_selling_price_rejects_invalid_margin(self):
        for margin in (100, 120, -1, float("nan"), float("inf"), Decimal("NaN")):
            with self.subTest(margin=margin), self.assertRaises(ValueError):
                selling_price_for_margin(80, margin)
        for bad in (True, "20", None):
            with self.subTest(bad=bad), self.assertRaises(TypeError):
                selling_price_for_margin(80, bad)
        with self.assertRaises(ValueError):
            selling_price_for_margin(float("inf"), 20)


class CommandLineTests(unittest.TestCase):
    def test_main_in_process(self):
        argv = [
            "supply-cost", "--purchase", "100", "--packaging", "5",
            "--handling", "3", "--freight", "7", "--wastage", "5",
            "--financing-rate", "12", "--credit-days", "30", "--target-margin", "20",
        ]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            main()
        self.assertIn("Landed cost per unit:      122.25", out.getvalue())
        self.assertIn("Price at target margin:    152.81", out.getvalue())

    def test_main_without_target_margin(self):
        argv = ["supply-cost", "--purchase", "100"]
        out = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            main()
        self.assertIn("Landed cost per unit:      100.00", out.getvalue())
        self.assertNotIn("Price at target margin", out.getvalue())

    def test_main_in_process_error(self):
        argv = ["supply-cost", "--purchase", "-1"]
        err = io.StringIO()
        with patch.object(sys, "argv", argv), contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as ctx:
                main()
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("purchase_cost cannot be negative", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())

    def test_cli_success(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "supply_chain_cost_calculator",
                "--purchase", "100",
                "--packaging", "5",
                "--handling", "3",
                "--freight", "7",
                "--wastage", "5",
                "--financing-rate", "12",
                "--credit-days", "30",
                "--target-margin", "20",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Financing cost:            1.13", result.stdout)
        self.assertIn("Saleable yield:            95.00%", result.stdout)
        self.assertIn("Landed cost per unit:      122.25", result.stdout)
        self.assertIn("Price at target margin:    152.81", result.stdout)

    def test_cli_invalid_input_reports_clean_error(self):
        result = subprocess.run(
            [sys.executable, "-m", "supply_chain_cost_calculator", "--purchase", "-1"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("purchase_cost cannot be negative", result.stderr)


if __name__ == "__main__":
    unittest.main()
