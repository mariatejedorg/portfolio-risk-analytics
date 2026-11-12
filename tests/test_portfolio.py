"""Tests de `portfolio.py`: retorno ponderado, curva de capital y exposiciones."""

import numpy as np
import pandas as pd
import pytest

from config.portfolio import HOLDINGS
from portfolio import asset_returns, equity_curve, exposure_by_asset, exposure_by_sector, portfolio_returns

TWO_ASSETS = {
    "AAA": {"nombre": "Alfa", "peso": 0.6},
    "BBB": {"nombre": "Beta", "peso": 0.4},
}


def _prices(values: dict[str, list[float]]) -> pd.DataFrame:
    n = len(next(iter(values.values())))
    return pd.DataFrame(values, index=pd.bdate_range("2024-01-01", periods=n))


def test_the_configured_weights_add_up_to_one():
    assert sum(h["peso"] for h in HOLDINGS.values()) == pytest.approx(1.0)
    assert all(h["peso"] > 0 for h in HOLDINGS.values())


def test_asset_returns_are_simple_daily_returns():
    returns = asset_returns(_prices({"AAA": [100.0, 110.0, 99.0]}))

    assert returns["AAA"].tolist() == pytest.approx([0.10, -0.10])


def test_portfolio_return_is_the_weighted_sum_of_asset_returns():
    returns = pd.DataFrame({"AAA": [0.10, -0.05], "BBB": [-0.02, 0.03]})

    # Día 1: 0.6 * 10% + 0.4 * (-2%) = 5.2%.  Día 2: 0.6 * (-5%) + 0.4 * 3% = -1.8%.
    assert portfolio_returns(returns, TWO_ASSETS).tolist() == pytest.approx([0.052, -0.018])


def test_columns_outside_the_holdings_such_as_the_benchmark_are_ignored():
    returns = pd.DataFrame({"AAA": [0.10], "BBB": [-0.02], "^IDX": [0.99]})

    assert portfolio_returns(returns, TWO_ASSETS).tolist() == pytest.approx([0.052])


def test_a_single_asset_portfolio_is_that_asset():
    returns = pd.DataFrame({"AAA": [0.01, -0.02, 0.03]})
    only = {"AAA": {"nombre": "Alfa", "peso": 1.0}}

    assert portfolio_returns(returns, only).tolist() == pytest.approx(returns["AAA"].tolist())


def test_diversification_lowers_volatility_below_the_average_of_the_assets():
    # Dos activos con la misma volatilidad y correlación < 1: la cartera es menos volátil.
    rng = np.random.default_rng(0)
    returns = pd.DataFrame(rng.normal(0, 0.01, size=(5_000, 2)), columns=["AAA", "BBB"])
    equal = {"AAA": {"nombre": "A", "peso": 0.5}, "BBB": {"nombre": "B", "peso": 0.5}}

    portfolio_vol = portfolio_returns(returns, equal).std()

    assert portfolio_vol < returns.std().mean()
    assert portfolio_vol == pytest.approx(0.01 / np.sqrt(2), rel=0.05)  # independientes: sigma / sqrt(2)


def test_equity_curve_compounds_the_returns():
    curve = equity_curve(pd.Series([0.10, -0.10, 0.0]), capital=1000.0)

    assert curve.tolist() == pytest.approx([1100.0, 990.0, 990.0])


def test_exposure_by_asset_is_sorted_and_adds_up_to_one():
    exposure = exposure_by_asset(TWO_ASSETS)

    assert exposure["ticker"].tolist() == ["AAA", "BBB"]
    assert exposure["peso"].tolist() == [0.6, 0.4]
    assert exposure_by_asset()["peso"].sum() == pytest.approx(1.0)


def test_exposure_by_sector_adds_the_weights_of_each_sector():
    holdings = {**TWO_ASSETS, "BBB": {"nombre": "Beta", "peso": 0.3}, "CCC": {"nombre": "Gamma", "peso": 0.1}}
    sectors = {"AAA": "Banca", "BBB": "Energía", "CCC": "Energía"}

    by_sector = exposure_by_sector(holdings, sectors).set_index("sector")["peso"]

    assert by_sector["Banca"] == pytest.approx(0.6)
    assert by_sector["Energía"] == pytest.approx(0.4)
    assert by_sector.sum() == pytest.approx(1.0)  # agrupar no pierde ni duplica peso
