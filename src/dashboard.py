"""Dashboard HTML interactivo con Plotly: un único archivo autocontenido en outputs/.

Mismo sistema de diseño que Proyectos 1-4 (paleta ya validada con el script de
accesibilidad del skill dataviz).
"""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import BENCHMARK_NAME, PORTFOLIO_NAME, VAR_CONFIDENCE

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"

CATEGORICAL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
RED = "#e34948"

SURFACE = "#fcfcfb"
PAGE_PLANE = "#f9f9f7"
INK_PRIMARY = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"
GOOD = "#006300"
CRITICAL = "#d03b3b"
BORDER = "rgba(11,11,11,0.10)"

FONT_FAMILY = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def _base_layout(title: str, **extra) -> dict:
    layout = dict(
        title=dict(text=title, font=dict(family=FONT_FAMILY, size=15, color=INK_PRIMARY)),
        font=dict(family=FONT_FAMILY, size=12, color=INK_SECONDARY),
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        legend=dict(font=dict(color=INK_SECONDARY, size=11), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=50, r=30, t=50, b=40),
    )
    layout.update(extra)
    return layout


def _axis(**extra) -> dict:
    axis = dict(
        gridcolor=GRIDLINE, gridwidth=1, linecolor=BASELINE,
        tickfont=dict(color=INK_MUTED, size=11), title_font=dict(color=INK_SECONDARY, size=12),
        zeroline=False,
    )
    axis.update(extra)
    return axis


def _composition_figure(by_asset: pd.DataFrame) -> go.Figure:
    colors = [CATEGORICAL[i % len(CATEGORICAL)] for i in range(len(by_asset))]
    fig = go.Figure(
        go.Pie(
            labels=by_asset["nombre"], values=by_asset["peso"], hole=0.45,
            marker=dict(colors=colors, line=dict(color=SURFACE, width=2)),
            textfont=dict(color=INK_PRIMARY, family=FONT_FAMILY),
            hovertemplate="%{label}: %{percent}<extra></extra>",
        )
    )
    fig.update_layout(**_base_layout("Composición por activo"))
    return fig


def _var_evolution_figure(rolling_var: pd.Series) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=rolling_var.index, y=rolling_var.values * 100, mode="lines",
            line=dict(color=RED, width=2), fill="tozeroy", fillcolor="rgba(227,73,72,0.1)",
            hovertemplate="%{y:.2f}%<extra></extra>",
        )
    )
    fig.update_layout(
        **_base_layout(
            f"Evolución del VaR histórico al {VAR_CONFIDENCE:.0%}",
            xaxis=_axis(), yaxis=_axis(title="VaR diario (%)"),
        )
    )
    return fig


def _portfolio_vs_benchmark_figure(portfolio_equity: pd.Series, benchmark_equity: pd.Series) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=portfolio_equity.index, y=portfolio_equity.values, mode="lines",
                              name="Cartera", line=dict(color=CATEGORICAL[0], width=2)))
    fig.add_trace(go.Scatter(x=benchmark_equity.index, y=benchmark_equity.values, mode="lines",
                              name=f"Benchmark ({BENCHMARK_NAME})", line=dict(color=INK_SECONDARY, width=2, dash="dash")))
    fig.update_layout(
        **_base_layout(
            "Cartera vs. benchmark",
            xaxis=_axis(), yaxis=_axis(title="Capital (€)"),
            hovermode="x unified", hoverlabel=dict(bgcolor=SURFACE, font=dict(color=INK_PRIMARY, family=FONT_FAMILY)),
        )
    )
    return fig


def _stat_tile(label: str, value: str, sublabel: str) -> str:
    return f"""<div class="tile">
  <div class="tile-label">{label}</div>
  <div class="tile-value">{value}</div>
  <div class="tile-sublabel">{sublabel}</div>
</div>"""


def _kpi_tiles_html(risk: dict) -> str:
    tiles = [
        _stat_tile("Beta de la cartera", f'{risk["beta"]:.2f}', f"vs. {BENCHMARK_NAME}"),
        _stat_tile("VaR histórico (95%)", f'{risk["var_historico"] * 100:.2f}%', "pérdida diaria estimada"),
        _stat_tile("VaR paramétrico (95%)", f'{risk["var_parametrico"] * 100:.2f}%', "asume normalidad"),
        _stat_tile("Sharpe Ratio — cartera", f'{risk["sharpe_cartera"]:.2f}', f'benchmark: {risk["sharpe_benchmark"]:.2f}'),
        _stat_tile("Rentabilidad anualizada", f'{risk["rentabilidad_anual_cartera"] * 100:+.1f}%', f'benchmark: {risk["rentabilidad_anual_benchmark"] * 100:+.1f}%'),
    ]
    return '<div class="tiles">' + "".join(tiles) + "</div>"


def build_dashboard(
    by_asset: pd.DataFrame,
    portfolio_equity: pd.Series,
    benchmark_equity: pd.Series,
    rolling_var: pd.Series,
    risk: dict,
) -> Path:
    composition_html = pio.to_html(_composition_figure(by_asset), full_html=False, include_plotlyjs="cdn", config={"displaylogo": False})
    var_html = pio.to_html(_var_evolution_figure(rolling_var), full_html=False, include_plotlyjs=False, config={"displaylogo": False})
    perf_html = pio.to_html(_portfolio_vs_benchmark_figure(portfolio_equity, benchmark_equity), full_html=False, include_plotlyjs=False, config={"displaylogo": False})
    tiles_html = _kpi_tiles_html(risk)

    date_start = portfolio_equity.index.min().strftime("%b %Y")
    date_end = portfolio_equity.index.max().strftime("%b %Y")

    run_timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")

    page = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Proyecto 5 — Portfolio Risk Analytics</title>
<style>
  :root {{
    --surface: {SURFACE}; --page-plane: {PAGE_PLANE}; --ink-primary: {INK_PRIMARY};
    --ink-secondary: {INK_SECONDARY}; --ink-muted: {INK_MUTED}; --gridline: {GRIDLINE}; --border: {BORDER};
  }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: {FONT_FAMILY}; margin: 0; background: var(--page-plane); color: var(--ink-primary); }}
  .wrap {{ max-width: 1080px; margin: 0 auto; padding: 0 24px 64px; }}

  .hero {{ background: linear-gradient(135deg, #2e1a4a 0%, #4a3aa7 100%); color: #ffffff; padding: 48px 24px 40px; margin-bottom: 28px; }}
  .hero-inner {{ max-width: 1080px; margin: 0 auto; }}
  .hero h1 {{ font-size: 1.75rem; margin: 0 0 8px; font-weight: 700; }}
  .hero p {{ margin: 0; color: rgba(255,255,255,0.85); font-size: 0.95rem; }}
  .hero .meta {{ margin-top: 18px; font-size: 0.8rem; color: rgba(255,255,255,0.65); letter-spacing: 0.02em; }}

  .tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 14px; margin: 0 0 28px; }}
  .tile {{ background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; }}
  .tile-label {{ font-size: 0.72rem; color: var(--ink-muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .tile-value {{
    font-size: 1.55rem; font-weight: 700; color: var(--ink-primary); margin: 6px 0 2px;
    overflow-wrap: break-word;
  }}
  .tile-sublabel {{ font-size: 0.8rem; color: var(--ink-secondary); }}

  .card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 24px; margin-bottom: 22px; }}
  .card h2 {{ font-size: 1.05rem; margin: 0 0 16px; color: var(--ink-primary); font-weight: 600; }}

  footer {{ text-align: center; font-size: 0.78rem; color: var(--ink-muted); padding-top: 8px; }}
</style>
</head>
<body>

<div class="hero">
  <div class="hero-inner">
    <h1>{PORTFOLIO_NAME}</h1>
    <p>Beta, Value at Risk y Sharpe Ratio de una cartera de 8 activos europeos frente a {BENCHMARK_NAME}.</p>
    <div class="meta">{date_start} — {date_end} · datos diarios vía yfinance · Última ejecución: {run_timestamp}</div>
  </div>
</div>

<div class="wrap">

{tiles_html}

<div class="card">
  <h2>Composición de la cartera</h2>
  {composition_html}
</div>

<div class="card">
  <h2>Evolución del riesgo</h2>
  {var_html}
</div>

<div class="card">
  <h2>Cartera vs. benchmark</h2>
  {perf_html}
</div>

<footer>Proyecto 5 · Roadmap Quant · Python (pandas, numpy, scipy, yfinance, Plotly)</footer>

</div>
</body>
</html>"""

    OUTPUTS_DIR.mkdir(exist_ok=True)
    out_path = OUTPUTS_DIR / "dashboard.html"
    out_path.write_text(page, encoding="utf-8")
    return out_path
