# 📁 Proyecto 5 — Portfolio Risk Analytics (capstone)

> El cierre del portfolio: une los Proyectos 1-3 en un análisis de cartera completo, empaquetado como si fuera una entrega a cliente — el día a día real de un Quant Analyst (Sales).

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy%2FSciPy-riesgo-013243?logo=numpy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-dashboard-3F4F75?logo=plotly&logoColor=white)
![pptx](https://img.shields.io/badge/python--pptx-presentaci%C3%B3n-B7472A?logo=microsoftpowerpoint&logoColor=white)

---

## Qué hace

Analiza el riesgo de una cartera de 8 activos europeos (igual ponderada) frente al IBEX 35: **beta**, **Value at Risk (VaR)** histórico y paramétrico al 95%, **Sharpe Ratio** y **exposición/concentración** por activo y por sector. El entregable final no es solo un dashboard — es una **presentación de 6 diapositivas en lenguaje de cliente**, generada automáticamente con `python-pptx`, que es el artefacto más parecido al trabajo real de la vacante de referencia.

## Vista previa

| Composición | Evolución del VaR | Cartera vs. benchmark |
|---|---|---|
| ![Composición](outputs/composicion_cartera.png) | ![VaR](outputs/evolucion_var.png) | ![Cartera vs benchmark](outputs/cartera_vs_benchmark.png) |

- Dashboard interactivo completo: [`outputs/dashboard.html`](outputs/dashboard.html) (doble clic, no necesita servidor)
- Presentación de cliente: [`outputs/presentacion_portfolio_risk.pptx`](outputs/presentacion_portfolio_risk.pptx) (6 diapositivas)

## Estructura del proyecto

```
proyecto-5-portfolio-risk-analytics/
├── README.md
├── requirements.txt
├── config/
│   └── portfolio.py       <- activos + pesos, benchmark, capital inicial, nivel de confianza VaR
├── data/                  <- caché de precios y sectores descargados
├── notebooks/             <- exploración en Jupyter
├── src/
│   ├── data.py               <- descarga precios (cartera + benchmark) y sectores
│   ├── portfolio.py           <- retorno ponderado de cartera, exposición por activo/sector
│   ├── risk.py                  <- beta, VaR histórico/paramétrico, Sharpe, VaR rolling
│   ├── visualize.py              <- gráficos estáticos (matplotlib), reutilizados en la presentación
│   ├── dashboard.py               <- dashboard interactivo (Plotly) -> outputs/dashboard.html
│   ├── presentation.py             <- genera la presentación .pptx de 6 diapositivas
│   └── main.py                       <- orquesta el pipeline completo
└── outputs/               <- gráficos, dashboard y presentación generados
```

## La cartera

| Activo | Peso | Sector |
|---|---|---|
| Banco Santander | 12.5% | Financial Services |
| Inditex | 12.5% | Consumer Cyclical |
| Iberdrola | 12.5% | Utilities |
| Repsol | 12.5% | Energy |
| ASML | 12.5% | Technology |
| SAP | 12.5% | Technology |
| LVMH | 12.5% | Consumer Cyclical |
| Airbus | 12.5% | Industrials |

Los mismos 8 activos individuales usados en el Proyecto 1, igual ponderados a propósito: el foco de este proyecto es la **metodología de riesgo**, no la selección o convicción sobre los activos. Benchmark: IBEX 35 (mismo activo de referencia que P2/P3).

## Cómo ejecutarlo

```bash
python -m venv venv
source venv/bin/activate  # en Windows: venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

Al terminar, la consola imprime la composición, la exposición por sector y las métricas de riesgo, y se generan en `outputs/`: 3 gráficos PNG, `dashboard.html` y `presentacion_portfolio_risk.pptx`.

### Nota sobre certificados SSL
Mismo mecanismo que en los Proyectos 1-4: si `yfinance` falla con `CERTIFICATE_VERIFY_FAILED` (típico con antivirus que inspeccionan el tráfico HTTPS, p. ej. Norton), `src/data.py` usa automáticamente un bundle de certificados local en `.certs/cacert.pem` si existe.

## Metodología de las métricas de riesgo

| Métrica | Fórmula | Qué responde |
|---|---|---|
| Beta | `cov(r_cartera, r_benchmark) / var(r_benchmark)` | ¿Cuánto se mueve la cartera por cada 1% que se mueve el mercado? |
| VaR histórico (95%) | percentil 5 de la distribución empírica de retornos diarios | En el peor 5% de los días reales, ¿cuánto se perdió en un día? |
| VaR paramétrico (95%) | `-(μ - z·σ)`, z = 1.645, asume retornos ~ N(μ,σ) | Misma pregunta, bajo el supuesto de normalidad |
| Sharpe Ratio | `(rentabilidad anualizada - rf) / volatilidad anualizada` | Rentabilidad obtenida por unidad de riesgo asumida |
| VaR rolling | VaR histórico recalculado cada 60 sesiones | ¿Cómo cambia el riesgo estimado en el tiempo? |

## Resultados
_(sobre los últimos ~3 años de datos, a fecha de ejecución)_

| Métrica | Cartera | Benchmark (IBEX 35) |
|---|---|---|
| Rentabilidad anualizada | +25.2% | +27.6% |
| Volatilidad anualizada | 15.5% | — |
| Beta | 0.81 | 1.00 |
| Sharpe Ratio | 1.63 | 1.82 |
| VaR histórico (95%) | 1.53% diario | — |
| VaR paramétrico (95%) | 1.51% diario | — |

## Conclusiones clave

- La cartera obtuvo una rentabilidad anualizada del +25.2%, ligeramente por debajo del +27.6% del benchmark — coherente con su **beta de 0.81**: al ser menos sensible que el índice, participa algo menos de las subidas (y, simétricamente, amortiguaría más las caídas).
- El VaR histórico (1.53%) y el paramétrico (1.51%) son casi idénticos, lo que indica que la distribución real de retornos de la cartera se parece razonablemente a una normal en este periodo — no siempre es así, y es un supuesto que hay que verificar, no dar por hecho.
- La cartera concentra el 50% del peso en solo dos sectores (Tecnología y Consumo Cíclico), a pesar de estar "diversificada" en 8 activos distintos — ilustra un punto clave para la entrevista: diversificar por número de activos no es lo mismo que diversificar por exposición sectorial real.
- El Sharpe Ratio de la cartera (1.63) es inferior al del benchmark (1.82): en este periodo concreto, el índice ofreció mejor rentabilidad ajustada al riesgo que la cesta activa — un resultado honesto, no maquillado, coherente con la conclusión ya observada en el Proyecto 2 (superar al mercado de forma sistemática es difícil).

## Conceptos para poder explicar en entrevista

- **Qué mide el VaR y sus limitaciones**: no captura eventos de cola (lo que pasa el 5% peor de las veces, más allá del propio umbral) ni garantiza que el futuro se parezca al pasado usado para estimarlo.
- **Qué es la beta de una cartera** y por qué una beta < 1 no significa "menos riesgo" en términos absolutos, solo menor sensibilidad al movimiento del mercado de referencia.
- **Cómo se combina el riesgo de activos individuales en riesgo de cartera**: no es una simple suma ponderada de volatilidades individuales — las correlaciones entre activos (ver Proyecto 1) determinan cuánto se cancela o se amplifica el riesgo conjunto.
