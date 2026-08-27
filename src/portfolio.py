"""Retorno ponderado de la cartera, curva de capital y exposición por activo/sector."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import HOLDINGS, INITIAL_CAPITAL


def asset_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Retorno simple diario de cada activo."""
    return prices.pct_change().dropna()


def portfolio_returns(returns: pd.DataFrame, holdings: dict = HOLDINGS) -> pd.Series:
    """Retorno diario de la cartera: suma ponderada de los retornos de cada activo (Σ w_i · r_i,t)."""
    weights = pd.Series({ticker: h["peso"] for ticker, h in holdings.items()})
    return returns[weights.index].mul(weights, axis=1).sum(axis=1)


def equity_curve(returns: pd.Series, capital: float = INITIAL_CAPITAL) -> pd.Series:
    """Curva de capital a partir de una serie de retornos diarios."""
    return capital * (1 + returns).cumprod()


def exposure_by_asset(holdings: dict = HOLDINGS) -> pd.DataFrame:
    """Peso de cada activo en la cartera (tal cual configurado)."""
    df = pd.DataFrame(
        [{"ticker": t, "nombre": h["nombre"], "peso": h["peso"]} for t, h in holdings.items()]
    )
    return df.sort_values("peso", ascending=False).reset_index(drop=True)


def exposure_by_sector(holdings: dict, sectors: dict[str, str]) -> pd.DataFrame:
    """Peso agregado por sector -- mismo concepto de agregación que un GROUP BY en SQL (P4)."""
    df = exposure_by_asset(holdings)
    df["sector"] = df["ticker"].map(sectors)
    return df.groupby("sector", as_index=False)["peso"].sum().sort_values("peso", ascending=False)
