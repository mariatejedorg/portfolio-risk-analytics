"""Métricas de riesgo de cartera: beta, VaR histórico/paramétrico, Sharpe Ratio."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import RISK_FREE_RATE, VAR_CONFIDENCE, VAR_ROLLING_WINDOW

TRADING_DAYS_PER_YEAR = 252


def annualized_return(equity: pd.Series) -> float:
    # N observaciones contienen N - 1 retornos diarios: ese es el tiempo transcurrido.
    n_years = (len(equity) - 1) / TRADING_DAYS_PER_YEAR
    total_return = equity.iloc[-1] / equity.iloc[0]
    return total_return ** (1 / n_years) - 1


def annualized_volatility(returns: pd.Series) -> float:
    return returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR)


def sharpe_ratio(returns: pd.Series, equity: pd.Series, risk_free_rate: float = RISK_FREE_RATE) -> float:
    """Sharpe Ratio calculado a mano, mismo criterio que el Proyecto 2."""
    vol = annualized_volatility(returns)
    if vol == 0:
        return 0.0
    return (annualized_return(equity) - risk_free_rate) / vol


def portfolio_beta(portfolio_returns: pd.Series, benchmark_returns: pd.Series) -> float:
    """Beta de la cartera frente al benchmark: cov(r_cartera, r_benchmark) / var(r_benchmark)."""
    aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()
    covariance = aligned.cov().iloc[0, 1]
    benchmark_variance = aligned.iloc[:, 1].var()
    return covariance / benchmark_variance


def historical_var(returns: pd.Series, confidence: float = VAR_CONFIDENCE) -> float:
    """VaR histórico: percentil (1 - confianza) de la distribución empírica de
    retornos diarios, expresado como pérdida positiva (p. ej. 0.02 = -2%)."""
    return -np.percentile(returns, (1 - confidence) * 100)


def parametric_var(returns: pd.Series, confidence: float = VAR_CONFIDENCE) -> float:
    """VaR paramétrico (Gaussiano): asume retornos ~ N(mu, sigma).

    VaR = -(mu - z * sigma), con z el percentil de la normal estándar
    correspondiente al nivel de confianza (p. ej. z=1.645 para 95%).
    """
    mu, sigma = returns.mean(), returns.std()
    z = norm.ppf(confidence)
    return -(mu - z * sigma)


def rolling_historical_var(returns: pd.Series, window: int = VAR_ROLLING_WINDOW, confidence: float = VAR_CONFIDENCE) -> pd.Series:
    """VaR histórico recalculado sobre una ventana móvil, para ver cómo cambia
    el riesgo estimado a lo largo del tiempo."""
    return returns.rolling(window).apply(lambda w: -np.percentile(w, (1 - confidence) * 100), raw=True).dropna()


def risk_summary(
    portfolio_ret: pd.Series,
    portfolio_equity: pd.Series,
    benchmark_ret: pd.Series,
    benchmark_equity: pd.Series,
) -> dict:
    return {
        "beta": portfolio_beta(portfolio_ret, benchmark_ret),
        "var_historico": historical_var(portfolio_ret),
        "var_parametrico": parametric_var(portfolio_ret),
        "sharpe_cartera": sharpe_ratio(portfolio_ret, portfolio_equity),
        "sharpe_benchmark": sharpe_ratio(benchmark_ret, benchmark_equity),
        "rentabilidad_anual_cartera": annualized_return(portfolio_equity),
        "rentabilidad_anual_benchmark": annualized_return(benchmark_equity),
        "volatilidad_anual_cartera": annualized_volatility(portfolio_ret),
    }
