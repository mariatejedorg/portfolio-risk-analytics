"""Visualizaciones estáticas (matplotlib): composición, VaR rolling, cartera vs. benchmark.

Se generan como PNG porque, a diferencia de P1-P4, aquí se reutilizan también
en la presentación final (python-pptx no puede embeber gráficos interactivos).
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import BENCHMARK_NAME, VAR_CONFIDENCE

OUTPUTS_DIR = Path(__file__).resolve().parent.parent / "outputs"


def plot_composition(by_asset: pd.DataFrame, by_sector: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    ax1.pie(by_asset["peso"], labels=by_asset["nombre"], autopct="%1.0f%%", startangle=90)
    ax1.set_title("Composición por activo")

    ax2.barh(by_sector["sector"], by_sector["peso"] * 100)
    ax2.set_xlabel("Peso (%)")
    ax2.set_title("Exposición por sector")
    ax2.invert_yaxis()
    ax2.grid(alpha=0.3, axis="x")

    fig.tight_layout()
    OUTPUTS_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUTS_DIR / "composicion_cartera.png", dpi=150)
    plt.close(fig)


def plot_var_evolution(rolling_var: pd.Series) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(rolling_var.index, rolling_var.values * 100, color="tab:red", linewidth=1.5)
    ax.fill_between(rolling_var.index, 0, rolling_var.values * 100, color="tab:red", alpha=0.1)

    ax.set_title(f"Evolución del VaR histórico al {VAR_CONFIDENCE:.0%} (ventana rolling)")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("VaR diario (%)")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    OUTPUTS_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUTS_DIR / "evolucion_var.png", dpi=150)
    plt.close(fig)


def plot_portfolio_vs_benchmark(portfolio_equity: pd.Series, benchmark_equity: pd.Series) -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(portfolio_equity.index, portfolio_equity.values, label="Cartera", linewidth=1.8)
    ax.plot(benchmark_equity.index, benchmark_equity.values, label=f"Benchmark ({BENCHMARK_NAME})", linewidth=1.8, linestyle="--")

    ax.set_title("Curva de capital: cartera vs. benchmark")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Capital")
    ax.legend(loc="upper left")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    OUTPUTS_DIR.mkdir(exist_ok=True)
    fig.savefig(OUTPUTS_DIR / "cartera_vs_benchmark.png", dpi=150)
    plt.close(fig)
