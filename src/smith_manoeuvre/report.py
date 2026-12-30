"""Warm editorial HTML + inline SVG report for Canadian Smith Manoeuvre Simulator."""

from __future__ import annotations

from html import escape
from pathlib import Path

from .engine import SmithSimulationReport


def render_smith_report_html(report: SmithSimulationReport, output_path: str | Path | None = None) -> str:
    """Render standalone warm editorial SVG report comparing Smith Manoeuvre vs. Traditional Mortgage."""
    snaps = report.snapshots
    w, h, pad_l, pad_r, pad_t, pad_b = 760, 300, 74, 28, 24, 42
    max_y = max(max(s.smith_portfolio_value, s.smith_heloc_balance, s.baseline_mortgage_balance) for s in snaps) * 1.10
    max_y = max(max_y, 1.0)
    n = max(len(snaps) - 1, 1)

    def xy(idx: int, val: float) -> str:
        x = pad_l + (idx / n) * (w - pad_l - pad_r)
        y = h - pad_b - (val / max_y) * (h - pad_t - pad_b)
        return f"{x:.1f},{y:.1f}"

    port_pts = " ".join(xy(i, s.smith_portfolio_value) for i, s in enumerate(snaps))
    heloc_pts = " ".join(xy(i, s.smith_heloc_balance) for i, s in enumerate(snaps))
    mort_pts = " ".join(xy(i, s.smith_mortgage_balance) for i, s in enumerate(snaps))

    rows = "\n".join(
        f"<tr><td>Year {s.year}</td><td>C${s.smith_mortgage_balance:,.0f}</td><td>C${s.smith_heloc_balance:,.0f}</td>"
        f"<td>C${s.smith_portfolio_value:,.0f}</td><td>C${s.smith_annual_tax_refund:,.0f}</td>"
        f"<td style='color:{'#15803d' if s.wealth_advantage >= 0 else '#b91c1c'};font-weight:600'>C${s.wealth_advantage:+,.0f}</td></tr>"
        for s in snaps
    )
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><title>Canadian Smith Manoeuvre Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#2c1d13;margin:0;padding:32px}}
.wrap{{max-width:920px;margin:0 auto;background:#fffdf9;border:1px solid #efd8c2;border-radius:16px;padding:28px;box-shadow:0 8px 28px rgba(124,45,18,.07)}}
h1{{margin:0 0 6px;color:#7c2d12}} .sub{{color:#6b4c3b;margin:0 0 20px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:22px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px}}
.kpi .lbl{{font-size:12px;color:#9a3412;text-transform:uppercase}} .kpi .val{{font-size:20px;font-weight:700;margin-top:4px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:18px}}
th,td{{padding:8px 10px;border-bottom:1px solid #f1dfce;text-align:right}} th:first-child,td:first-child{{text-align:left}}
th{{background:#fff4e6;color:#7c2d12}}
</style>
</head>
<body><div class="wrap">
<h1>Canadian Smith Manoeuvre Debt-Conversion Report</h1>
<p class="sub">Home C${report.inputs.home_value:,.0f} · Mortgage C${report.inputs.initial_mortgage:,.0f} @ {report.inputs.mortgage_rate:.2%} · HELOC @ {report.inputs.heloc_rate:.2%} · Marginal Tax {report.inputs.marginal_tax_rate:.1%}</p>
<div class="grid">
  <div class="kpi"><div class="lbl">Net Wealth Advantage</div><div class="val">C${report.final_wealth_advantage:+,.0f}</div></div>
  <div class="kpi"><div class="lbl">Total Tax Refunds</div><div class="val">C${report.total_tax_refunds:,.0f}</div></div>
  <div class="kpi"><div class="lbl">After-Tax HELOC Cost</div><div class="val">{report.after_tax_heloc_cost:.2%}</div></div>
  <div class="kpi"><div class="lbl">Pre-Tax Hurdle Return</div><div class="val">{report.breakeven_return:.2%}</div></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" style="background:#fffaf2;border:1px solid #f1dfce;border-radius:12px">
  <line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#d6bfa9"/>
  <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{h-pad_b}" stroke="#d6bfa9"/>
  <polyline fill="none" stroke="#15803d" stroke-width="3" points="{port_pts}"/>
  <polyline fill="none" stroke="#c2410c" stroke-width="2.5" stroke-dasharray="6,4" points="{heloc_pts}"/>
  <polyline fill="none" stroke="#7c2d12" stroke-width="2" points="{mort_pts}"/>
  <text x="{pad_l+10}" y="{pad_t+14}" font-size="12" fill="#15803d">● Investment Portfolio (C${report.final_smith_portfolio:,.0f})</text>
  <text x="{pad_l+250}" y="{pad_t+14}" font-size="12" fill="#c2410c">-- Deductible HELOC (C${report.final_smith_heloc:,.0f})</text>
  <text x="{pad_l+470}" y="{pad_t+14}" font-size="12" fill="#7c2d12">● Non-Deductible Mortgage</text>
</svg>
<table><thead><tr><th>Year</th><th>Non-Deductible Mortgage</th><th>Deductible HELOC</th><th>Portfolio Value</th><th>Tax Refund</th><th>Net Advantage vs Baseline</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="sub" style="margin-top:16px;font-size:12px">{escape("Educational simulation only; consult a Canadian CPA for CRA interest-deductibility tracing compliance.")}</p>
</div></body></html>
"""
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    return html
