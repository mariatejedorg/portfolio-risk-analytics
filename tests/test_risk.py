"""Tests de `risk.py`: beta, VaR histórico y paramétrico, VaR rolling y Sharpe."""

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

from risk import (
    TRADING_DAYS_PER_YEAR,
    annualized_return,
    annualized_volatility,
    historical_var,
    parametric_var,
    portfolio_beta,
    risk_summary,
    rolling_historical_var,
    sharpe_ratio,
)


def _normal_returns(n: int = 50_000, mu: float = 0.0, sigma: float = 0.01, seed: int = 0) -> pd.Series:
    return pd.Series(np.random.default_rng(seed).normal(mu, sigma, size=n))


# --------------------------------------------------------------------- beta
def test_beta_of_the_benchmark_against_itself_is_one():
    benchmark = _normal_returns(1_000)

    assert portfolio_beta(benchmark, benchmark) == pytest.approx(1.0)


def test_beta_of_a_leveraged_benchmark_is_the_leverage():
    benchmark = _normal_returns(1_000)

    assert portfolio_beta(2.5 * benchmark, benchmark) == pytest.approx(2.5)
    assert portfolio_beta(-1.0 * benchmark, benchmark) == pytest.approx(-1.0)


def test_beta_recovers_the_slope_of_a_noisy_linear_relation():
    benchmark = _normal_returns(seed=1)
    portfolio = 0.0002 + 0.7 * benchmark + _normal_returns(sigma=0.005, seed=2)

    assert portfolio_beta(portfolio, benchmark) == pytest.approx(0.7, abs=0.01)


def test_beta_of_an_independent_series_is_close_to_zero():
    assert portfolio_beta(_normal_returns(seed=3), _normal_returns(seed=4)) == pytest.approx(0.0, abs=0.02)


def test_beta_is_the_covariance_over_the_benchmark_variance():
    portfolio = pd.Series([0.01, -0.02, 0.03, 0.00, -0.01])
    benchmark = pd.Series([0.02, -0.01, 0.02, 0.01, -0.02])
    expected = np.cov(portfolio, benchmark, ddof=1)[0, 1] / np.var(benchmark, ddof=1)

    assert portfolio_beta(portfolio, benchmark) == pytest.approx(expected)


# ---------------------------------------------------------------------- VaR
def test_historical_var_matches_the_hand_computed_case():
    # 101 retornos de -5.0% a +5.0% en pasos de 0.1%: el percentil 5 es exactamente -4.5%.
    returns = pd.Series(np.linspace(-0.05, 0.05, 101))

    assert historical_var(returns, confidence=0.95) == pytest.approx(0.045)


def test_var_is_reported_as_a_positive_loss():
    returns = _normal_returns()

    assert historical_var(returns) > 0
    assert parametric_var(returns) > 0


def test_var_grows_with_the_confidence_level():
    returns = _normal_returns()

    assert historical_var(returns, 0.90) < historical_var(returns, 0.95) < historical_var(returns, 0.99)
    assert parametric_var(returns, 0.90) < parametric_var(returns, 0.95) < parametric_var(returns, 0.99)


def test_parametric_var_matches_the_normal_formula():
    returns = pd.Series([0.012, -0.008, 0.004, -0.015, 0.007, 0.001])
    expected = -(returns.mean() - norm.ppf(0.95) * returns.std())

    assert parametric_var(returns, 0.95) == pytest.approx(expected)


def test_both_vars_agree_when_returns_really_are_normal():
    returns = _normal_returns(n=200_000, sigma=0.01)

    # Para N(0, 1%) el VaR al 95% teórico es 1.645 * 1% = 1.645%.
    assert parametric_var(returns) == pytest.approx(0.01645, rel=0.01)
    assert historical_var(returns) == pytest.approx(parametric_var(returns), rel=0.02)


def test_historical_var_exceeds_the_parametric_one_at_99_with_fat_tails():
    # t de Student con 3 grados de libertad: colas mucho más gruesas que la normal.
    returns = pd.Series(np.random.default_rng(5).standard_t(3, size=200_000) * 0.01)

    assert historical_var(returns, 0.99) > parametric_var(returns, 0.99)


def test_var_scales_with_the_size_of_the_position():
    returns = _normal_returns(5_000)

    assert historical_var(3 * returns) == pytest.approx(3 * historical_var(returns))
    assert parametric_var(3 * returns) == pytest.approx(3 * parametric_var(returns))


# -------------------------------------------------------------- VaR rolling
def test_rolling_var_has_one_value_per_complete_window():
    returns = _normal_returns(300)
    rolling = rolling_historical_var(returns, window=60)

    assert len(rolling) == 300 - 60 + 1
    assert rolling.iloc[-1] == pytest.approx(historical_var(returns.iloc[-60:]))
    assert rolling.iloc[0] == pytest.approx(historical_var(returns.iloc[:60]))


def test_rolling_var_never_uses_returns_after_its_own_date():
    returns = _normal_returns(300)
    altered = returns.copy()
    altered.iloc[200:] = altered.iloc[200:] * 10

    original = rolling_historical_var(returns, window=60)
    changed = rolling_historical_var(altered, window=60)

    assert original.loc[:199].equals(changed.loc[:199])
    assert not original.equals(changed)


# ------------------------------------------------- rentabilidad y Sharpe
def test_annualized_volatility_scales_daily_std_by_sqrt_252():
    returns = _normal_returns(2_000)

    assert annualized_volatility(returns) == pytest.approx(returns.std() * np.sqrt(252))


def test_annualized_return_is_close_to_the_true_growth_rate():
    days = np.arange(4 * TRADING_DAYS_PER_YEAR + 1)
    equity = pd.Series(100_000 * 1.07 ** (days / TRADING_DAYS_PER_YEAR))

    assert annualized_return(equity) == pytest.approx(0.07, abs=1e-3)


@pytest.mark.xfail(
    strict=True,
    reason=(
        "annualized_return usa len(equity)/252 como número de años, pero N valores solo "
        "contienen N-1 retornos. Mismo hallazgo H1 que en los proyectos 1 y 2."
    ),
)
def test_annualized_return_is_exact_over_exactly_one_year():
    days = np.arange(TRADING_DAYS_PER_YEAR + 1)
    equity = pd.Series(100_000 * 1.10 ** (days / TRADING_DAYS_PER_YEAR))

    assert annualized_return(equity) == pytest.approx(0.10, abs=1e-9)


def test_sharpe_ratio_matches_the_formula_and_handles_zero_volatility():
    returns = _normal_returns(756, mu=0.0005)
    equity = 100_000 * (1 + returns).cumprod()
    expected = (annualized_return(equity) - 0.02) / annualized_volatility(returns)

    assert sharpe_ratio(returns, equity, risk_free_rate=0.02) == pytest.approx(expected)
    assert sharpe_ratio(pd.Series([0.0] * 300), pd.Series([1.0] * 300)) == 0.0


def test_risk_summary_is_consistent_with_its_parts():
    benchmark = _normal_returns(756, mu=0.0003, seed=7)
    portfolio = 0.8 * benchmark + _normal_returns(756, sigma=0.004, seed=8)
    port_equity = 100_000 * (1 + portfolio).cumprod()
    bench_equity = 100_000 * (1 + benchmark).cumprod()

    summary = risk_summary(portfolio, port_equity, benchmark, bench_equity)

    assert summary["beta"] == pytest.approx(portfolio_beta(portfolio, benchmark))
    assert summary["var_historico"] == pytest.approx(historical_var(portfolio))
    assert summary["var_parametrico"] == pytest.approx(parametric_var(portfolio))
    assert summary["sharpe_cartera"] == pytest.approx(sharpe_ratio(portfolio, port_equity))
    assert summary["sharpe_benchmark"] == pytest.approx(sharpe_ratio(benchmark, bench_equity))
    assert summary["volatilidad_anual_cartera"] == pytest.approx(annualized_volatility(portfolio))
