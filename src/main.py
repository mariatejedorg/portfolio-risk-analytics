"""Punto de entrada: descarga datos, calcula riesgo de cartera y genera dashboard + presentación."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import BENCHMARK_TICKER, HOLDINGS

from dashboard import build_dashboard
from data import load_or_download_prices, load_or_download_sectors
from portfolio import asset_returns, equity_curve, exposure_by_asset, exposure_by_sector, portfolio_returns
from presentation import build_presentation
from risk import risk_summary, rolling_historical_var
from visualize import plot_composition, plot_portfolio_vs_benchmark, plot_var_evolution


def main() -> None:
    tickers = list(HOLDINGS.keys())
    prices = load_or_download_prices(tickers + [BENCHMARK_TICKER])
    sectors = load_or_download_sectors()

    returns = asset_returns(prices)
    port_returns = portfolio_returns(returns)
    bench_returns = returns[BENCHMARK_TICKER]

    port_equity = equity_curve(port_returns)
    bench_equity = equity_curve(bench_returns)

    by_asset = exposure_by_asset()
    by_sector = exposure_by_sector(HOLDINGS, sectors)

    risk = risk_summary(port_returns, port_equity, bench_returns, bench_equity)
    rolling_var = rolling_historical_var(port_returns)

    print("\n=== Composición de la cartera ===")
    print(by_asset.to_string(index=False))
    print(f'\nSuma de pesos por activo: {by_asset["peso"].sum():.2%}')

    print("\n=== Exposición por sector ===")
    print(by_sector.to_string(index=False))
    print(f'Suma de pesos por sector: {by_sector["peso"].sum():.2%}')

    print("\n=== Métricas de riesgo ===")
    for key, value in risk.items():
        print(f"{key}: {value:.4f}")

    plot_composition(by_asset, by_sector)
    plot_var_evolution(rolling_var)
    plot_portfolio_vs_benchmark(port_equity, bench_equity)

    dashboard_path = build_dashboard(by_asset, port_equity, bench_equity, rolling_var, risk)
    print(f"\nDashboard interactivo generado en: {dashboard_path}")

    conclusions = [
        f'La cartera obtuvo una rentabilidad anualizada del {risk["rentabilidad_anual_cartera"] * 100:+.1f}%, '
        f'frente al {risk["rentabilidad_anual_benchmark"] * 100:+.1f}% del benchmark en el mismo periodo.',
        f'Con una beta de {risk["beta"]:.2f}, la cartera es '
        f'{"más" if risk["beta"] > 1 else "menos"} volátil que el mercado de referencia.',
        f'En el peor 5% de los días históricos, la cartera podría perder alrededor de un '
        f'{risk["var_historico"] * 100:.1f}% de su valor en una sola sesión (VaR histórico).',
        "El VaR es una estimación de riesgo bajo el histórico reciente, no una garantía: "
        "no captura eventos extremos fuera de muestra ni cambios estructurales de mercado.",
    ]
    presentation_path = build_presentation(
        risk,
        prices.index.min().strftime("%b %Y"),
        prices.index.max().strftime("%b %Y"),
        conclusions,
    )
    print(f"Presentación generada en: {presentation_path}")


if __name__ == "__main__":
    main()
