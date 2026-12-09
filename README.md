# 📁 Portfolio Risk Analytics (Capstone)

> The portfolio's closing project: brings together Market Data Analytics, Momentum Backtest and Monte Carlo Price Simulator into a complete portfolio analysis, packaged as if it were a client deliverable — the real day-to-day of a Quantitative Analyst (Sales).

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy%2FSciPy-risk-013243?logo=numpy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-dashboard-3F4F75?logo=plotly&logoColor=white)
![pptx](https://img.shields.io/badge/python--pptx-presentation-B7472A?logo=microsoftpowerpoint&logoColor=white)
![tests](https://github.com/mariatejedorg/portfolio-risk-analytics/actions/workflows/tests.yml/badge.svg)

---

## What it does

Analyzes the risk of an 8-asset, equal-weighted European portfolio against the IBEX 35: **beta**, historical and parametric **Value at Risk (VaR)** at 95%, **Sharpe Ratio**, and **exposure/concentration** by asset and by sector. The final deliverable isn't just a dashboard — it's a **6-slide, client-facing presentation**, auto-generated with `python-pptx`, which is the artifact closest to the actual day-to-day work of the reference job posting.

## Preview

| Composition | VaR evolution | Portfolio vs. benchmark |
|---|---|---|
| ![Composition](outputs/composicion_cartera.png) | ![VaR](outputs/evolucion_var.png) | ![Portfolio vs benchmark](outputs/cartera_vs_benchmark.png) |

- Full interactive dashboard: [`outputs/dashboard.html`](outputs/dashboard.html) (double-click to open, no server required)
- Client presentation: [`outputs/presentacion_portfolio_risk.pptx`](outputs/presentacion_portfolio_risk.pptx) (6 slides)

## Project structure

```
portfolio-risk-analytics/
├── README.md
├── requirements.txt
├── config/
│   └── portfolio.py       <- holdings + weights, benchmark, initial capital, VaR confidence level
├── data/                  <- cached downloaded prices and sectors
├── notebooks/             <- Jupyter exploration
├── src/
│   ├── data.py               <- downloads prices (portfolio + benchmark) and sectors
│   ├── portfolio.py           <- weighted portfolio return, exposure by asset/sector
│   ├── risk.py                  <- beta, historical/parametric VaR, Sharpe, rolling VaR
│   ├── visualize.py              <- static charts (matplotlib), reused in the presentation
│   ├── dashboard.py               <- interactive dashboard (Plotly) -> outputs/dashboard.html
│   ├── presentation.py             <- generates the 6-slide .pptx presentation
│   └── main.py                       <- orchestrates the full pipeline
└── outputs/               <- generated charts, dashboard and presentation
```

## The portfolio

| Holding | Weight | Sector |
|---|---|---|
| Banco Santander | 12.5% | Financial Services |
| Inditex | 12.5% | Consumer Cyclical |
| Iberdrola | 12.5% | Utilities |
| Repsol | 12.5% | Energy |
| ASML | 12.5% | Technology |
| SAP | 12.5% | Technology |
| LVMH | 12.5% | Consumer Cyclical |
| Airbus | 12.5% | Industrials |

The same 8 individual holdings used in [Market Data Analytics](https://github.com/mariatejedorg/market-data-analytics), equal-weighted on purpose: the focus of this project is the **risk methodology**, not asset selection or conviction. Benchmark: IBEX 35 (the same reference asset used in Momentum Backtest and Monte Carlo Price Simulator).

## How to run it

```bash
python -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

On completion, the console prints the composition, sector exposure and risk metrics, and the following are generated in `outputs/`: 3 PNG charts, `dashboard.html` and `presentacion_portfolio_risk.pptx`.

### A note on SSL certificates
Same mechanism as in the other projects in this portfolio: if `yfinance` fails with `CERTIFICATE_VERIFY_FAILED` (typical with antivirus software that inspects HTTPS traffic, e.g. Norton), `src/data.py` automatically uses a local certificate bundle at `.certs/cacert.pem` if present.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

They check beta, historical and parametric VaR, the rolling VaR and the Sharpe ratio against hand-computed cases and known properties (beta of a leveraged benchmark, VaR growing with confidence, both VaRs agreeing on normal data and diverging with fat tails), and that the rolling VaR never uses later returns. The tests run offline on synthetic data: they never download anything and never write into `outputs/` or `data/`.

## Risk metrics methodology

| Metric | Formula | What it answers |
|---|---|---|
| Beta | `cov(r_portfolio, r_benchmark) / var(r_benchmark)` | How much does the portfolio move for every 1% the market moves? |
| Historical VaR (95%) | 5th percentile of the empirical distribution of daily returns | In the worst 5% of real trading days, how much was lost in a single day? |
| Parametric VaR (95%) | `-(μ - z·σ)`, z = 1.645, assumes returns ~ N(μ,σ) | Same question, under the normality assumption |
| Sharpe Ratio | `(annualized return - rf) / annualized volatility` | Return earned per unit of risk taken |
| Rolling VaR | Historical VaR recomputed every 60 sessions | How does estimated risk change over time? |

## Correction (December 2026)

`risk.annualized_return` measured the period as `len(series) / 252` years, but N daily observations contain only N − 1 daily returns, so the elapsed time was overstated by one session and every annualized return came out slightly low (exactly one year of +10% growth gave 9.96%). It now uses `(len(series) − 1) / 252`, and the test that pinned the bug passes as a normal test. On the same cached data (to 25 September 2026) the portfolio's annualized return moves from +26.85% to +26.89% and its Sharpe from 1.7321 to 1.7346. Project 20 reuses only the VaR functions of this module, so it is not affected. The table below is the corrected run on the cached data; the previously published table (+25.2%, Sharpe 1.63) came from an earlier run.

## Results
_(about 3 years of data to 25 September 2026)_

| Metric | Portfolio | Benchmark (IBEX 35) |
|---|---|---|
| Annualized return | +26.89% | +27.75% |
| Annualized volatility | 15.50% | — |
| Beta | 0.8042 | 1.00 |
| Sharpe Ratio | 1.7346 | 1.8218 |
| Historical VaR (95%) | 1.53% daily | — |
| Parametric VaR (95%) | 1.51% daily | — |

## Key findings

- The portfolio returned +26.9% annualized, slightly below the benchmark's +27.8% — consistent with its **beta of 0.81**: being less sensitive than the index, it captures somewhat less of the upside (and, symmetrically, would cushion more of the downside).
- The historical VaR (1.53%) and the parametric VaR (1.51%) are nearly identical, indicating that the portfolio's actual return distribution reasonably resembles a normal distribution over this period — this isn't always the case, and it's an assumption to verify, not take for granted.
- The portfolio concentrates 50% of its weight in just two sectors (Technology and Consumer Cyclical), despite being "diversified" across 8 different holdings — a key point worth making in an interview: diversifying by number of assets is not the same as diversifying by actual sector exposure.
- The portfolio's Sharpe Ratio (1.73) is lower than the benchmark's (1.82): over this specific period, the index delivered better risk-adjusted return than the active basket — an honest, unpolished result, consistent with the finding already observed in Momentum Backtest (consistently beating the market is hard).

## Concepts to be able to explain in an interview

- **What VaR measures and its limitations**: it doesn't capture tail events (what happens in the worst 5% of cases, beyond the threshold itself) and doesn't guarantee the future will resemble the past used to estimate it.
- **What portfolio beta is**, and why a beta below 1 doesn't mean "less risk" in absolute terms — only lower sensitivity to the reference market's movement.
- **How individual-asset risk combines into portfolio risk**: it isn't a simple weighted sum of individual volatilities — correlations between assets (see Market Data Analytics) determine how much combined risk cancels out or amplifies.
