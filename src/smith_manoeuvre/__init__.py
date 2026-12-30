"""Canadian Smith Manoeuvre Mortgage-to-HELOC Tax-Deductible Investing Simulator."""

from .engine import (
    SmithInputs,
    SmithSimulationReport,
    YearSnapshot,
    breakeven_pretax_return,
    canadian_monthly_rate,
    simulate_smith_manoeuvre,
)
from .lm_studio import SmithAdvisorMemo, build_smith_prompt, generate_smith_memo
from .report import render_smith_report_html

__all__ = [
    "SmithInputs",
    "YearSnapshot",
    "SmithSimulationReport",
    "canadian_monthly_rate",
    "breakeven_pretax_return",
    "simulate_smith_manoeuvre",
    "SmithAdvisorMemo",
    "build_smith_prompt",
    "generate_smith_memo",
    "render_smith_report_html",
]
