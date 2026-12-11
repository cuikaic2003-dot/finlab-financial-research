"""FinLab financial research toolkit."""

from finlab.accounting.ratios import FinancialPeriod, calculate_financial_ratios
from finlab.valuation.dcf import DCFInputs, DCFResult, value_dcf

__all__ = [
    "DCFInputs",
    "DCFResult",
    "FinancialPeriod",
    "calculate_financial_ratios",
    "value_dcf",
]
__version__ = "0.0.1"

