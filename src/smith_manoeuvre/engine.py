"""Core Canadian Smith Manoeuvre math with semi-annual mortgage compounding."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SmithInputs:
    """Parameters for comparing Smith Manoeuvre vs. standard Canadian mortgage."""

    home_value: float = 950_000.0
    initial_mortgage: float = 650_000.0
    mortgage_rate: float = 0.048
    heloc_rate: float = 0.0595
    amortization_years: int = 25
    horizon_years: int = 15
    marginal_tax_rate: float = 0.4341  # Ontario ~$115k-$150k bracket
    dividend_yield: float = 0.032
    capital_growth_rate: float = 0.045
    eligible_dividend_tax_rate: float = 0.2538
    reinvest_tax_refund: bool = True
    capitalize_heloc_interest: bool = True


@dataclass(frozen=True)
class YearSnapshot:
    """End-of-year comparison between Smith Manoeuvre and Traditional Mortgage."""

    year: int
    smith_mortgage_balance: float
    smith_heloc_balance: float
    smith_portfolio_value: float
    smith_annual_tax_refund: float
    smith_net_financial_wealth: float
    baseline_mortgage_balance: float
    baseline_net_financial_wealth: float
    wealth_advantage: float


@dataclass(frozen=True)
class SmithSimulationReport:
    """Summary metrics and annual path for Smith Manoeuvre evaluation."""

    inputs: SmithInputs
    monthly_mortgage_payment: float
    after_tax_heloc_cost: float
    breakeven_return: float
    years_to_convert_mortgage: int | None
    total_tax_refunds: float
    final_smith_portfolio: float
    final_smith_heloc: float
    final_smith_mortgage: float
    final_baseline_mortgage: float
    final_wealth_advantage: float
    snapshots: list[YearSnapshot]


def canadian_monthly_rate(nominal_annual_rate: float) -> float:
    """Convert Canadian fixed-mortgage nominal rate (compounded semi-annually) to monthly effective."""
    if nominal_annual_rate < 0:
        raise ValueError("Mortgage rate must be non-negative.")
    return (1.0 + nominal_annual_rate / 2.0) ** (1.0 / 6.0) - 1.0


def _monthly_payment(principal: float, monthly_r: float, months: int) -> float:
    if months <= 0:
        raise ValueError("Amortization months must be positive.")
    if monthly_r == 0.0:
        return principal / months
    factor = (1.0 + monthly_r) ** months
    return principal * (monthly_r * factor) / (factor - 1.0)


def breakeven_pretax_return(heloc_rate: float, marginal_tax_rate: float, blended_inv_tax_rate: float = 0.20) -> float:
    """Minimum pre-tax portfolio return required to beat after-tax HELOC interest cost."""
    after_tax_heloc = heloc_rate * (1.0 - marginal_tax_rate)
    denom = max(1.0 - blended_inv_tax_rate, 0.25)
    return after_tax_heloc / denom


def simulate_smith_manoeuvre(inputs: SmithInputs) -> SmithSimulationReport:
    """Run month-by-month Canadian Smith Manoeuvre vs. standard mortgage baseline."""
    if inputs.initial_mortgage <= 0 or inputs.home_value <= 0:
        raise ValueError("Home value and initial mortgage must be positive.")
    if inputs.initial_mortgage > inputs.home_value * 0.80 + 1e-6:
        raise ValueError("Readvanceable Smith Manoeuvre mortgage requires <= 80% LTV (20%+ equity).")
    if not (0.0 <= inputs.marginal_tax_rate < 0.65):
        raise ValueError("Marginal tax rate must be in [0, 0.65).")

    m_rate = canadian_monthly_rate(inputs.mortgage_rate)
    h_rate_m = inputs.heloc_rate / 12.0
    g_rate_m = (1.0 + inputs.capital_growth_rate) ** (1.0 / 12.0) - 1.0
    d_rate_m = inputs.dividend_yield / 12.0
    pmt = _monthly_payment(inputs.initial_mortgage, m_rate, inputs.amortization_years * 12)

    smith_mort = inputs.initial_mortgage
    smith_heloc = 0.0
    smith_port = 0.0
    base_mort = inputs.initial_mortgage
    base_port = 0.0

    max_heloc_cap = inputs.home_value * 0.65
    total_refunds = 0.0
    converted_year: int | None = None
    snapshots: list[YearSnapshot] = []

    for yr in range(1, inputs.horizon_years + 1):
        annual_heloc_interest = 0.0
        annual_dividends = 0.0
        for _ in range(12):
            # Traditional baseline: pays same monthly mortgage payment; once paid off, invests freed payment
            if base_mort > 1e-6:
                b_int = base_mort * m_rate
                b_prin = min(base_mort, max(0.0, pmt - b_int))
                base_mort -= b_prin
            else:
                base_port += pmt
            base_port *= 1.0 + g_rate_m + d_rate_m * (1.0 - inputs.eligible_dividend_tax_rate)

            # Smith Manoeuvre: principal paydown unlocks readvanceable HELOC room
            if smith_mort > 1e-6:
                s_int = smith_mort * m_rate
                s_prin = min(smith_mort, max(0.0, pmt - s_int))
                smith_mort -= s_prin
            else:
                s_prin = 0.0
                # Once mortgage is 100% converted, freed mortgage payment invests directly
                smith_port += pmt

            # Portfolio grows & distributes dividends
            div = smith_port * d_rate_m
            annual_dividends += div
            smith_port = smith_port * (1.0 + g_rate_m) + div * (1.0 - inputs.eligible_dividend_tax_rate)

            # HELOC interest & readvance
            h_int = smith_heloc * h_rate_m
            annual_heloc_interest += h_int

            available_cap = max(0.0, min(inputs.home_value * 0.80 - smith_mort, max_heloc_cap) - smith_heloc)
            if inputs.capitalize_heloc_interest:
                # Borrow to invest unlocked principal (and cover HELOC interest from credit line if room exists)
                net_new_invest = min(s_prin, max(0.0, available_cap - h_int))
                heloc_draw = min(available_cap, net_new_invest + h_int)
                smith_heloc += heloc_draw
                smith_port += max(0.0, heloc_draw - h_int)
            else:
                heloc_draw = min(available_cap, s_prin)
                smith_heloc += heloc_draw
                smith_port += heloc_draw

        # Year-end tax refund from deductible HELOC interest (net of tax on dividends already withheld)
        tax_refund = annual_heloc_interest * inputs.marginal_tax_rate
        total_refunds += tax_refund
        if inputs.reinvest_tax_refund and smith_mort > 1e-6:
            prepay = min(smith_mort, tax_refund)
            smith_mort -= prepay
            # Readvance prepaid principal into investment portfolio if under HELOC cap
            avail = max(0.0, min(inputs.home_value * 0.80 - smith_mort, max_heloc_cap) - smith_heloc)
            re_borrow = min(avail, prepay)
            smith_heloc += re_borrow
            smith_port += re_borrow + max(0.0, tax_refund - prepay)
        else:
            smith_port += tax_refund

        if converted_year is None and smith_mort <= 1.0:
            converted_year = yr

        smith_net = smith_port - smith_mort - smith_heloc
        base_net = base_port - base_mort
        snapshots.append(
            YearSnapshot(
                year=yr,
                smith_mortgage_balance=round(smith_mort, 2),
                smith_heloc_balance=round(smith_heloc, 2),
                smith_portfolio_value=round(smith_port, 2),
                smith_annual_tax_refund=round(tax_refund, 2),
                smith_net_financial_wealth=round(smith_net, 2),
                baseline_mortgage_balance=round(base_mort, 2),
                baseline_net_financial_wealth=round(base_net, 2),
                wealth_advantage=round(smith_net - base_net, 2),
            )
        )

    last = snapshots[-1]
    after_tax_h = inputs.heloc_rate * (1.0 - inputs.marginal_tax_rate)
    be_ret = breakeven_pretax_return(inputs.heloc_rate, inputs.marginal_tax_rate)
    return SmithSimulationReport(
        inputs=inputs,
        monthly_mortgage_payment=round(pmt, 2),
        after_tax_heloc_cost=round(after_tax_h, 4),
        breakeven_return=round(be_ret, 4),
        years_to_convert_mortgage=converted_year,
        total_tax_refunds=round(total_refunds, 2),
        final_smith_portfolio=last.smith_portfolio_value,
        final_smith_heloc=last.smith_heloc_balance,
        final_smith_mortgage=last.smith_mortgage_balance,
        final_baseline_mortgage=last.baseline_mortgage_balance,
        final_wealth_advantage=last.wealth_advantage,
        snapshots=snapshots,
    )
