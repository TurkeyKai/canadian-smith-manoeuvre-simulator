# Canadian Smith Manoeuvre Simulator (+ Local LM Studio Advisor)

[![CI](https://github.com/TurkeyKai/canadian-smith-manoeuvre-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/canadian-smith-manoeuvre-simulator/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Convert Non-Deductible Canadian Mortgage Debt into Tax-Deductible Investment Debt (EN + 中文详解)**  
> Zero-dependency Python simulator modeling **Canadian semi-annual mortgage compounding**, readvanceable HELOC principal recycling, **CRA deductible HELOC interest tax refunds**, dividend reinvestment, breakeven hurdle returns, and an optional **local LM Studio (`http://localhost:1234/v1`)** Canadian tax/risk advisor.  
> 加拿大经典“史密斯策略（Smith Manoeuvre）”零依赖模拟器：精确建模加拿大半年复利房贷、可循环重贷 HELOC 额度释放、CRA 投资利息抵税退税加速还贷，对比传统房贷净资产差距，并接入本地 LM Studio 输出合规风控备忘录。

---

## 1. Beginner Intuition | 新手直觉速懂

In Canada, primary-residence mortgage interest is **not** tax-deductible, whereas interest borrowed to invest in income-producing non-registered assets **is** tax-deductible under the CRA Income Tax Act (Paragraph 20(1)(c)):
1. Every monthly mortgage payment reduces your non-deductible mortgage principal by $\Delta P$.
2. A **readvanceable mortgage** automatically increases your HELOC credit limit by $\Delta P$.
3. You re-borrow $\Delta P$ into a **clean, dedicated non-registered brokerage account** to buy dividend-paying ETFs/stocks.
4. At tax time, HELOC interest reduces your taxable income at your marginal bracket (e.g., 43.41% in Ontario), generating a **tax refund** that prepays even more non-deductible mortgage principal!

核心直觉：将**不可抵税的自住房贷**逐月转化为**可抵税的投资 HELOC 贷款**；税后 HELOC 成本为 $r_{\text{HELOC}} \times (1 - t_{\text{marginal}})$，只要投资组合税前长期回报高于盈亏平衡门槛，即可实现复利净资产加速。

---

## 2. Step-by-Step Walkthrough | 分步操作指南

```bash
# 1. Run 15-year Canadian Smith Manoeuvre simulation & generate warm SVG dashboard
PYTHONPATH=src python3 -m smith_manoeuvre --home-value 950000 --mortgage 650000 --marginal-tax 0.4341 --report docs/sample_report.html

# 2. Run with local LM Studio Canadian Tax & Risk Advisor (graceful offline fallback if stopped)
PYTHONPATH=src python3 -m smith_manoeuvre --horizon 15 --lm-studio --lm-studio-url http://localhost:1234/v1

# 3. Verify all 8 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 3. CRA Compliance Pitfalls | 新手实操避坑
- **Never commingle personal spending** inside the investment HELOC sub-account (breaks CRA interest-tracing rules).
- **Avoid pure Return-of-Capital (ROC) funds** unless tracked carefully — ROC reduces deductible borrowing eligibility if spent rather than reinvested.
- **Interest-rate stress**: Test higher `--heloc-rate` (e.g., `0.075`) before committing; leverage magnifies drawdowns as well as gains.
