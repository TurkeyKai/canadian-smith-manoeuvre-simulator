"""Zero-dependency local LM Studio advisor for Canadian Smith Manoeuvre risk review."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from .engine import SmithSimulationReport


@dataclass(frozen=True)
class SmithAdvisorMemo:
    """Structured Canadian mortgage/tax leverage memo from LM Studio or offline fallback."""

    source: str
    model: str
    memo_markdown: str


def build_smith_prompt(report: SmithSimulationReport) -> str:
    """Build a concise Canadian tax & leverage review prompt."""
    inp = report.inputs
    return (
        "You are a Canadian CFP & Actuarial Risk Advisor reviewing a Smith Manoeuvre simulation.\n"
        f"Home Value: C${inp.home_value:,.0f} | Initial Mortgage: C${inp.initial_mortgage:,.0f} "
        f"at {inp.mortgage_rate:.2%} | HELOC Rate: {inp.heloc_rate:.2%} | Marginal Tax: {inp.marginal_tax_rate:.2%}.\n"
        f"After-Tax HELOC Cost: {report.after_tax_heloc_cost:.2%} | Pre-Tax Breakeven Return: {report.breakeven_return:.2%}.\n"
        f"Horizon: {inp.horizon_years} yrs | Total Tax Refunds: C${report.total_tax_refunds:,.0f} | "
        f"Final Investment Portfolio: C${report.final_smith_portfolio:,.0f} | Final HELOC: C${report.final_smith_heloc:,.0f}.\n"
        f"Net Wealth Advantage vs Traditional Mortgage: C${report.final_wealth_advantage:+,.0f}.\n\n"
        "Give 4 concise bullets on: (1) spread vs after-tax borrowing hurdle, (2) CRA interest-deductibility tracing rules "
        "(no Return-of-Capital contamination, non-registered account only), (3) rate-hike stress risk, and (4) action verdict."
    )


def _offline_memo(report: SmithSimulationReport, model: str, reason: str) -> SmithAdvisorMemo:
    inp = report.inputs
    expected_total_ret = inp.dividend_yield + inp.capital_growth_rate
    spread = expected_total_ret - report.breakeven_return
    verdict = "FAVORABLE_SPREAD" if spread > 0.015 else "MARGINAL_CAUTION"
    md = (
        f"### Canadian Smith Manoeuvre Review ({verdict} — Offline Fallback)\n"
        f"- **Spread Above Hurdle**: Expected pre-tax return (**{expected_total_ret:.2%}**) vs. breakeven hurdle "
        f"(**{report.breakeven_return:.2%}**, after-tax HELOC **{report.after_tax_heloc_cost:.2%}**) yields a "
        f"**{spread:+.2%}** annual spread and **C${report.final_wealth_advantage:+,.0f}** net wealth advantage over {inp.horizon_years} years.\n"
        f"- **CRA Deductibility Audit Trail**: Keep a dedicated non-registered brokerage account and separate HELOC sub-account; "
        "invest strictly in income-producing Canadian/global equities (avoid pure Return-of-Capital funds that erode deductibility).\n"
        f"- **Tax Refund Accelerator**: Cumulative tax refunds reach **C${report.total_tax_refunds:,.0f}** at the "
        f"{inp.marginal_tax_rate:.1%} marginal bracket, accelerating non-deductible mortgage conversion.\n"
        f"- *Note: Local LM Studio server unavailable ({reason}); deterministic Canadian tax review used.*"
    )
    return SmithAdvisorMemo(source="offline_fallback", model=model, memo_markdown=md)


def generate_smith_memo(
    report: SmithSimulationReport,
    base_url: str = "http://localhost:1234/v1",
    model: str = "local-model",
    timeout: float = 15.0,
) -> SmithAdvisorMemo:
    """Query local LM Studio server via stdlib urllib with graceful offline fallback."""
    endpoint = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 420,
        "messages": [
            {"role": "system", "content": "You are a precise Canadian personal-finance & CRA tax specialist."},
            {"role": "user", "content": build_smith_prompt(report)},
        ],
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer lm-studio"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"].strip()
        if not content:
            return _offline_memo(report, model, "empty completion")
        return SmithAdvisorMemo(source="lm_studio", model=str(body.get("model") or model), memo_markdown=content)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError) as exc:
        return _offline_memo(report, model, str(exc))
