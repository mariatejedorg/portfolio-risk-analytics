"""Prueba de humo: la cadena completa con retornos sintéticos genera gráficos, dashboard y
presentación en una carpeta temporal (nunca en outputs/)."""

import numpy as np
import pandas as pd
import pytest
from pptx import Presentation

import dashboard
import presentation
import visualize
from config.portfolio import HOLDINGS
from portfolio import equity_curve, exposure_by_asset, exposure_by_sector, portfolio_returns
from risk import risk_summary, rolling_historical_var


@pytest.fixture
def outputs(tmp_path, monkeypatch):
    """Los tres módulos que escriben ficheros apuntan a la misma carpeta temporal."""
    for module in (visualize, dashboard, presentation):
        monkeypatch.setattr(module, "OUTPUTS_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def analysis():
    rng = np.random.default_rng(12)
    index = pd.bdate_range("2023-01-02", periods=400)
    benchmark = pd.Series(rng.normal(0.0003, 0.01, size=400), index=index)
    assets = pd.DataFrame(
        {ticker: 0.9 * benchmark + rng.normal(0, 0.008, size=400) for ticker in HOLDINGS}, index=index
    )
    port = portfolio_returns(assets)
    port_equity, bench_equity = equity_curve(port), equity_curve(benchmark)
    sectors = {ticker: f"Sector {i % 3}" for i, ticker in enumerate(HOLDINGS)}
    return {
        "by_asset": exposure_by_asset(),
        "by_sector": exposure_by_sector(HOLDINGS, sectors),
        "port_equity": port_equity,
        "bench_equity": bench_equity,
        "rolling_var": rolling_historical_var(port),
        "risk": risk_summary(port, port_equity, benchmark, bench_equity),
    }


def _plot_everything(a: dict) -> None:
    visualize.plot_composition(a["by_asset"], a["by_sector"])
    visualize.plot_var_evolution(a["rolling_var"])
    visualize.plot_portfolio_vs_benchmark(a["port_equity"], a["bench_equity"])


def test_the_three_charts_are_written(analysis, outputs):
    _plot_everything(analysis)

    assert sorted(p.name for p in outputs.glob("*.png")) == [
        "cartera_vs_benchmark.png",
        "composicion_cartera.png",
        "evolucion_var.png",
    ]


def test_the_dashboard_is_a_single_html_file(analysis, outputs):
    a = analysis

    path = dashboard.build_dashboard(a["by_asset"], a["port_equity"], a["bench_equity"], a["rolling_var"], a["risk"])

    assert path == outputs / "dashboard.html"
    assert path.read_text(encoding="utf-8").lstrip().lower().startswith("<!doctype html>")


def test_the_client_presentation_has_six_slides_and_embeds_the_charts(analysis, outputs):
    _plot_everything(analysis)  # la presentación inserta los PNG generados por visualize

    path = presentation.build_presentation(analysis["risk"], "ene 2023", "jul 2024", ["Una conclusión."])

    slides = Presentation(str(path)).slides
    pictures = [shape for slide in slides for shape in slide.shapes if shape.shape_type == 13]
    assert len(slides) == 6
    assert len(pictures) == 3
