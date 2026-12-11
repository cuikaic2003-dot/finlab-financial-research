# Roadmap

Status terms: **Completed** means implemented and covered by basic tests;
**In Progress** means active work exists but acceptance criteria are incomplete;
**Planned** means no production-ready implementation is claimed.

## v0.1.0 target — Financial analysis and DCF

- **Completed:** normalized financial record and CSV loader.
- **Completed:** profitability, solvency, efficiency and cash-flow ratios.
- **Completed:** FCFF DCF, enterprise-to-equity bridge and per-share value.
- **Completed:** WACC / terminal-growth sensitivity matrix.
- **Completed:** synthetic end-to-end case and Markdown report.
- **Completed:** standard-library tests and optional pytest configuration.
- **Completed:** SEC Company Facts annual importer with filing and field provenance.
- **Completed:** Walmart SEC FY2026 data regression and four-year source check.
- **Planned:** sourced real-company valuation case with independently justified assumptions.

## v0.2.0 — Portfolio analysis

- **Planned:** return normalization and benchmark construction.
- **Planned:** equal-weight and constrained mean-variance portfolios.
- **Planned:** annual return, volatility, Sharpe ratio and maximum drawdown.
- **Planned:** transaction costs and out-of-sample evaluation.

## v0.3.0 — Backtesting and risk

- **Planned:** event-aware backtest interface.
- **Planned:** VaR, expected shortfall and stress scenarios.
- **Planned:** explicit checks for look-ahead and survivorship bias.

## v0.4.0 — AI-assisted research

- **Planned:** evidence-linked anomaly summaries over deterministic calculations.
- **Planned:** provider-neutral model adapter and prompt versioning.
- **Planned:** hallucination and unsupported-claim evaluation set.

