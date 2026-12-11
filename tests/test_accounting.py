import unittest

from finlab.accounting.ratios import FinancialPeriod, calculate_financial_ratios


def make_period(period: str, **overrides: float) -> FinancialPeriod:
    values: dict[str, str | float] = {
        "period": period,
        "revenue": 100.0,
        "cost_of_goods_sold": 60.0,
        "ebit": 15.0,
        "net_income": 10.0,
        "total_assets": 200.0,
        "total_liabilities": 80.0,
        "current_assets": 90.0,
        "current_liabilities": 45.0,
        "cash": 20.0,
        "accounts_receivable": 25.0,
        "inventory": 30.0,
        "interest_expense": 3.0,
        "operating_cash_flow": 14.0,
        "capital_expenditure": 6.0,
    }
    values.update(overrides)
    return FinancialPeriod(**values)  # type: ignore[arg-type]


class FinancialRatioTests(unittest.TestCase):
    def test_calculates_core_ratios_and_free_cash_flow(self) -> None:
        result = calculate_financial_ratios([make_period("2025")])[0]

        self.assertAlmostEqual(result["gross_margin"], 0.4)
        self.assertAlmostEqual(result["operating_margin"], 0.15)
        self.assertAlmostEqual(result["return_on_assets"], 0.05)
        self.assertAlmostEqual(result["current_ratio"], 2.0)
        self.assertAlmostEqual(result["quick_ratio"], 1.0)
        self.assertAlmostEqual(result["interest_coverage"], 5.0)
        self.assertEqual(result["free_cash_flow"], 8.0)

    def test_uses_average_balance_after_first_period(self) -> None:
        first = make_period("2024", total_assets=180.0, accounts_receivable=15.0)
        second = make_period("2025", total_assets=220.0, accounts_receivable=25.0)

        result = calculate_financial_ratios([first, second])[1]

        self.assertAlmostEqual(result["return_on_assets"], 0.05)
        self.assertAlmostEqual(result["receivables_turnover"], 5.0)
        self.assertEqual(result["uses_average_balance"], 1.0)

    def test_zero_denominator_is_reported_as_missing(self) -> None:
        result = calculate_financial_ratios(
            [make_period("2025", interest_expense=0.0, current_liabilities=0.0)]
        )[0]

        self.assertIsNone(result["interest_coverage"])
        self.assertIsNone(result["current_ratio"])

    def test_rejects_empty_and_duplicate_periods(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            calculate_financial_ratios([])
        with self.assertRaisesRegex(ValueError, "unique"):
            calculate_financial_ratios([make_period("2025"), make_period("2025")])


if __name__ == "__main__":
    unittest.main()

