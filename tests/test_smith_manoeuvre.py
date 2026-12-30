"""Unit tests for Canadian Smith Manoeuvre Simulator."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from smith_manoeuvre import (
    SmithInputs,
    breakeven_pretax_return,
    canadian_monthly_rate,
    generate_smith_memo,
    render_smith_report_html,
    simulate_smith_manoeuvre,
)
from smith_manoeuvre.cli import main as cli_main


class TestSmithManoeuvre(unittest.TestCase):
    def test_canadian_semiannual_compounding_below_simple_twelfth(self) -> None:
        m = canadian_monthly_rate(0.06)
        self.assertLess(m, 0.06 / 12.0)
        self.assertAlmostEqual((1.0 + m) ** 12, (1.0 + 0.03) ** 2, places=10)

    def test_positive_spread_produces_wealth_advantage_and_tax_refunds(self) -> None:
        rep = simulate_smith_manoeuvre(SmithInputs(horizon_years=15))
        self.assertGreater(rep.total_tax_refunds, 30_000.0)
        self.assertGreater(rep.final_smith_portfolio, rep.final_smith_heloc)
        self.assertGreater(rep.final_wealth_advantage, 0.0)
        self.assertLess(rep.final_smith_mortgage, rep.final_baseline_mortgage)

    def test_higher_marginal_tax_lowers_after_tax_heloc_hurdle(self) -> None:
        h_low = breakeven_pretax_return(0.06, 0.30)
        h_high = breakeven_pretax_return(0.06, 0.5353)
        self.assertLess(h_high, h_low)

    def test_ltv_above_80_percent_raises_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_smith_manoeuvre(SmithInputs(home_value=800_000.0, initial_mortgage=700_000.0))

    def test_low_market_return_can_produce_negative_advantage(self) -> None:
        rep = simulate_smith_manoeuvre(
            SmithInputs(heloc_rate=0.085, dividend_yield=0.01, capital_growth_rate=0.01, horizon_years=10)
        )
        self.assertLess(rep.final_wealth_advantage, 0.0)

    def test_warm_svg_html_report_renders(self) -> None:
        rep = simulate_smith_manoeuvre(SmithInputs(horizon_years=10))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "smith.html"
            html = render_smith_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)
            self.assertIn("Smith Manoeuvre", html)

    def test_lm_studio_live_mock_and_offline_fallback(self) -> None:
        rep = simulate_smith_manoeuvre(SmithInputs(horizon_years=10))
        fake_resp = MagicMock()
        fake_resp.read.return_value = json.dumps(
            {"model": "qwen2.5-7b", "choices": [{"message": {"content": "- Maintain clean HELOC tracing trail."}}]}
        ).encode("utf-8")
        fake_resp.__enter__.return_value = fake_resp
        with patch("urllib.request.urlopen", return_value=fake_resp):
            live = generate_smith_memo(rep, model="qwen2.5-7b")
        self.assertEqual(live.source, "lm_studio")
        self.assertIn("tracing trail", live.memo_markdown)

        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            fb = generate_smith_memo(rep)
        self.assertEqual(fb.source, "offline_fallback")
        self.assertIn("CRA Deductibility", fb.memo_markdown)

    def test_cli_runs_with_lm_studio_flag(self) -> None:
        buf = io.StringIO()
        with patch("urllib.request.urlopen", side_effect=OSError("offline")), patch("sys.stdout", buf):
            rc = cli_main(["--horizon", "8", "--lm-studio"])
        self.assertEqual(rc, 0)
        self.assertIn("Advisor Memo [offline_fallback", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
