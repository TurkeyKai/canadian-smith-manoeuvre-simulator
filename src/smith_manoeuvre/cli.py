"""CLI entrypoint for Canadian Smith Manoeuvre Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import SmithInputs, simulate_smith_manoeuvre
from .lm_studio import generate_smith_memo
from .report import render_smith_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="smith-manoeuvre", description="Canadian Smith Manoeuvre Simulator.")
    parser.add_argument("--home-value", type=float, default=950_000.0)
    parser.add_argument("--mortgage", type=float, default=650_000.0)
    parser.add_argument("--mortgage-rate", type=float, default=0.048)
    parser.add_argument("--heloc-rate", type=float, default=0.0595)
    parser.add_argument("--marginal-tax", type=float, default=0.4341)
    parser.add_argument("--horizon", type=int, default=15)
    parser.add_argument("--report", type=str, default=None)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", type=str, default="http://localhost:1234/v1")
    parser.add_argument("--model", type=str, default="local-model")
    args = parser.parse_args(argv)

    rep = simulate_smith_manoeuvre(
        SmithInputs(
            home_value=args.home_value,
            initial_mortgage=args.mortgage,
            mortgage_rate=args.mortgage_rate,
            heloc_rate=args.heloc_rate,
            marginal_tax_rate=args.marginal_tax,
            horizon_years=args.horizon,
        )
    )
    print(
        f"Smith Manoeuvre ({args.horizon}Y): Advantage=C${rep.final_wealth_advantage:+,.0f}, "
        f"TaxRefunds=C${rep.total_tax_refunds:,.0f}, AfterTaxHELOC={rep.after_tax_heloc_cost:.2%}"
    )
    if args.lm_studio:
        memo = generate_smith_memo(rep, base_url=args.lm_studio_url, model=args.model)
        print(f"\n--- Advisor Memo [{memo.source} / {memo.model}] ---\n{memo.memo_markdown}")
    if args.report:
        render_smith_report_html(rep, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
