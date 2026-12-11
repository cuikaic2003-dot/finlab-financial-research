import unittest

from finlab.valuation.dcf import DCFInputs, value_dcf
from finlab.valuation.sensitivity import dcf_sensitivity


def base_inputs(**overrides: object) -> DCFInputs:
    values: dict[str, object] = {
        "base_revenue": 100.0,
        "revenue_growth": [0.0],
        "ebit_margin": 0.2,
        "tax_rate": 0.25,
        "depreciation_pct_revenue": 0.03,
        "capex_pct_revenue": 0.04,
        "nwc_pct_revenue": 0.1,
        "wacc": 0.1,
        "terminal_growth": 0.02,
        "net_debt": 20.0,
        "shares_outstanding": 10.0,
    }
    values.update(overrides)
    return DCFInputs(**values)  # type: ignore[arg-type]


class DCFTests(unittest.TestCase):
    def test_one_year_dcf_can_be_manually_reconciled(self) -> None:
        result = value_dcf(base_inputs())

        self.assertAlmostEqual(result.forecast[0].fcff, 14.0)
        self.assertAlmostEqual(result.terminal_value, 178.5)
        self.assertAlmostEqual(result.enterprise_value, 175.0)
        self.assertAlmostEqual(result.equity_value, 155.0)
        self.assertAlmostEqual(result.value_per_share, 15.5)

    def test_accepts_year_specific_assumptions(self) -> None:
        result = value_dcf(
            base_inputs(
                revenue_growth=[0.1, 0.05],
                ebit_margin=[0.2, 0.22],
                tax_rate=[0.2, 0.25],
                depreciation_pct_revenue=[0.03, 0.03],
                capex_pct_revenue=[0.04, 0.04],
                nwc_pct_revenue=[0.1, 0.1],
            )
        )

        self.assertEqual(len(result.forecast), 2)
        self.assertAlmostEqual(result.forecast[0].revenue, 110.0)
        self.assertAlmostEqual(result.forecast[1].revenue, 115.5)

    def test_rejects_wacc_not_above_terminal_growth(self) -> None:
        with self.assertRaisesRegex(ValueError, "wacc must be greater"):
            value_dcf(base_inputs(wacc=0.02, terminal_growth=0.02))

    def test_rejects_invalid_sequence_length_and_shares(self) -> None:
        with self.assertRaisesRegex(ValueError, "ebit_margin must contain 2"):
            value_dcf(base_inputs(revenue_growth=[0.1, 0.1], ebit_margin=[0.2]))
        with self.assertRaisesRegex(ValueError, "shares_outstanding"):
            value_dcf(base_inputs(shares_outstanding=0.0))

    def test_sensitivity_returns_none_for_invalid_cells(self) -> None:
        matrix = dcf_sensitivity(
            base_inputs(), wacc_values=[0.02, 0.1], terminal_growth_values=[0.02, 0.03]
        )

        self.assertIsNone(matrix[0.02][0.02])
        self.assertIsNone(matrix[0.02][0.03])
        self.assertIsInstance(matrix[0.1][0.02], float)


if __name__ == "__main__":
    unittest.main()

