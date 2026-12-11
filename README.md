# FinLab — Financial Research & Intelligent Investment Lab

[中文](#中文说明) · [English](#english)

FinLab is a reproducible financial-research toolkit. The initial scaffold focuses on
normalized financial statement analysis, an explicit FCFF discounted cash-flow
model, valuation sensitivity analysis, automated tests and a traceable report.

> For education, research and software demonstration only. Nothing in this
> repository is investment advice or a guarantee of future performance.

## 中文说明

### 项目目标

FinLab 将金融理论、公开数据、可审计的计算与研究报告连接为一条可复现流程。
首版优先保证财务指标和 DCF 公式透明、输入可替换、结果可复核，不用复杂模型掩盖
数据与假设问题。

### 当前状态

| 模块 | 状态 | 说明 |
|---|---|---|
| 财务数据规范化与 CSV 读取 | Completed | 有字段校验与错误定位 |
| 财务比率 | Completed | 盈利、偿债、营运与现金流指标 |
| FCFF DCF | Completed | 预测、终值、企业价值、股权价值与每股价值 |
| 估值敏感性 | Completed | WACC × 永续增长率矩阵 |
| 自动研究报告 | Completed | 从版本化输入生成 Markdown 报告 |
| 上市公司真实案例 | Planned | 需先确认来源、口径和再分发许可 |
| 投资组合、回测、风险与 AI | Planned | 见[路线图](docs/roadmap.md) |

仓库自带的数据全部是合成示例，不对应任何上市公司，也不能支持真实投资结论。

### 快速开始

要求 Python 3.11 或更高版本。核心计算仅使用标准库。

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .
python examples/run_research_case.py
```

报告生成到 `reports/generated/synthetic_company_research.md`。也可以使用命令行入口：

```powershell
finlab-research --help
finlab-research
```

开发和 Notebook 可选依赖：

```powershell
python -m pip install -r requirements-dev.txt
```

### 最小代码示例

```python
from finlab.valuation.dcf import DCFInputs, value_dcf

inputs = DCFInputs(
    base_revenue=100.0,
    revenue_growth=[0.08, 0.07, 0.06, 0.05, 0.04],
    ebit_margin=0.18,
    tax_rate=0.25,
    depreciation_pct_revenue=0.04,
    capex_pct_revenue=0.05,
    nwc_pct_revenue=0.15,
    wacc=0.10,
    terminal_growth=0.025,
    net_debt=20.0,
    shares_outstanding=10.0,
)

result = value_dcf(inputs)
print(result.enterprise_value, result.equity_value, result.value_per_share)
```

### 测试

无需安装 pytest 也能运行完整测试：

```powershell
python -m unittest discover -s tests -v
```

若已安装开发依赖，也可运行：

```powershell
pytest
ruff check .
```

当前测试覆盖手工可复核的单期 DCF、WACC/永续增长约束、比率分母为零、平均
资产口径、敏感性非法单元格以及端到端报告生成。测试验证的是代码与已记录公式
一致，不证明某组真实公司假设合理。

### 数据替换与研究规范

真实案例须先按[数据来源规范](docs/data_sources.md)记录公司、原始文件或 API、
访问日期、字段定义、币种和单位、缺失值、重述以及再分发限制。CSV 规范也在该文档
中列出。不要提交 API Key、付费数据、保密材料或个人信息。

计算口径见[方法说明](docs/methodology.md)，重要假设与不能推出的结论见
[局限性说明](docs/limitations.md)。

### 仓库结构

```text
FINLAB/
├── data/sample/                 # 可公开的合成输入
├── docs/                        # 方法、数据、局限与路线图
├── examples/                    # 完整可复现案例
├── notebooks/                   # 财务分析与 DCF 演示
├── reports/                     # 报告分类与生成目录
├── src/finlab/
│   ├── accounting/              # 财务指标
│   ├── data/                    # 数据读取与规范化
│   ├── reporting/               # Markdown 报告
│   └── valuation/               # DCF 与敏感性
└── tests/                       # 单元与端到端测试
```

### SEC 官方财报数据

运行 `finlab-sec-import` 可按 CIK 从美国 SEC EDGAR 下载年度财报事实，并在
`data/derived/sec/` 保存原始 JSON、规范化 CSV 和逐字段来源记录。请求时需设置包含
联系邮箱的 User-Agent。缺少必需字段时程序会报错，不会自动填零。使用真实公司数据
进行 DCF 前，需另行编写与数据单位一致的估值假设。详见[数据来源说明](docs/data_sources.md)。
已用 Walmart 的真实 SEC 数据完成[四年数据核对](reports/real/walmart_sec_data_check.md)，
其中不包含真实公司的 DCF 估值。

## English

### Official financial data source

The `finlab-sec-import` command imports annual US-GAAP observations from the
[U.S. SEC EDGAR Company Facts API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces).
It saves the original JSON, a normalized USD-million CSV and a field-level
provenance manifest under the Git-ignored `data/derived/sec/` directory. Set a
descriptive contact User-Agent before making a request:

```powershell
$env:FINLAB_SEC_USER_AGENT="FinLab Your Name contact@example.com"
finlab-sec-import --cik YOUR_CIK --years 4
```

See [data sources](docs/data_sources.md) for supported filings, tag mapping,
missing-field behavior and the steps needed before using a real-company DCF.
The [Walmart SEC data check](reports/real/walmart_sec_data_check.md) records one
live four-year import and a reconciled FY2026 regression fixture. It does not
include a real-company valuation.

### Scope and research principles

FinLab connects financial questions, normalized input data, transparent formulas,
validation and written limitations. The first release deliberately emphasizes a
small, auditable baseline:

- financial profitability, solvency, efficiency and cash-conversion indicators;
- a five-year-capable FCFF DCF model;
- enterprise-to-equity and per-share valuation;
- WACC / perpetual-growth sensitivity;
- a deterministic Markdown report and automated test suite.

Every committed sample observation is synthetic. A real-company case remains
planned until primary sources, accounting definitions and redistribution terms
are documented. Portfolio optimization, backtesting, risk analytics and AI
assistance are also planned rather than claimed as complete.

### Install and reproduce

Python 3.11+ is required. The core package has no third-party runtime dependency.

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
python examples/run_research_case.py
python -m unittest discover -s tests -v
```

Use `python -m pip install -r requirements-dev.txt` for Jupyter, Pandas, charts,
pytest and Ruff. Review [methodology](docs/methodology.md),
[data governance](docs/data_sources.md), [limitations](docs/limitations.md) and
the [roadmap](docs/roadmap.md) before applying the code to a real issuer.

### Model warning

DCF output is a scenario result, not an observable fact or price forecast. It can
change materially with WACC, terminal growth, margins, reinvestment and net-debt
definitions. Historical financial data can be incomplete, revised and affected
by accounting choices. Always reconcile normalized inputs to primary filings.

