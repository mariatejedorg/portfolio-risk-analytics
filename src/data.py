"""Descarga de precios (cartera + benchmark) y sectores con yfinance."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.portfolio import BENCHMARK_TICKER, HISTORICAL_PERIOD, HOLDINGS

# Algunos equipos con antivirus que inspecciona el tráfico HTTPS (p. ej. Norton)
# rompen la verificación del certificado que usa yfinance por defecto. Si existe
# un bundle de certificados local (ver README), se usa aquí; si no, se usa la
# verificación estándar. Mismo mecanismo que en Proyectos 1-4.
_CUSTOM_CA_BUNDLE = Path(__file__).resolve().parent.parent / ".certs" / "cacert.pem"

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Los precios son una serie diaria: una caché de semanas de antigüedad puede
# servir sin avisar un rango de fechas que ya no llega a "hoy". Se considera
# fresca durante un día; pasado ese tiempo se intenta descargar de nuevo y solo
# se recurre a la caché vieja si la descarga falla (p. ej. yfinance caído).
CACHE_MAX_AGE = timedelta(days=1)


def _build_session():
    if not _CUSTOM_CA_BUNDLE.exists():
        return None
    from curl_cffi import requests as curl_requests

    return curl_requests.Session(impersonate="chrome", verify=str(_CUSTOM_CA_BUNDLE))


def download_prices(tickers: list[str], period: str = HISTORICAL_PERIOD) -> pd.DataFrame:
    """Descarga precios de cierre ajustado diarios para una lista de tickers (mismo patrón que P1)."""
    raw = yf.download(tickers, period=period, auto_adjust=True, progress=False, session=_build_session())
    prices = raw["Close"]

    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    return prices.dropna(how="all").ffill().dropna()


def load_or_download_prices(tickers: list[str], period: str = HISTORICAL_PERIOD) -> pd.DataFrame:
    """Usa la caché en data/prices.csv si es reciente (< CACHE_MAX_AGE); si no,
    descarga datos frescos y solo recurre a la caché vieja si la descarga falla.
    """
    DATA_DIR.mkdir(exist_ok=True)
    cache_path = DATA_DIR / "prices.csv"

    cache_is_fresh = (
        cache_path.exists()
        and datetime.now() - datetime.fromtimestamp(cache_path.stat().st_mtime) < CACHE_MAX_AGE
    )
    if cache_is_fresh:
        prices = pd.read_csv(cache_path, index_col=0, parse_dates=True)
        if set(tickers).issubset(prices.columns):
            return prices[tickers]

    try:
        prices = download_prices(tickers, period=period)
    except Exception:
        if cache_path.exists():
            cached = pd.read_csv(cache_path, index_col=0, parse_dates=True)
            if set(tickers).issubset(cached.columns):
                return cached[tickers]
        raise

    prices.to_csv(cache_path)
    return prices


def load_or_download_sectors(holdings: dict = HOLDINGS) -> dict[str, str]:
    """Sector de cada activo de la cartera, vía yfinance .info (mismo criterio que P4)."""
    DATA_DIR.mkdir(exist_ok=True)
    cache_path = DATA_DIR / "sectores.csv"

    if cache_path.exists():
        cached = pd.read_csv(cache_path, index_col="ticker")["sector"]
        if set(holdings).issubset(cached.index):
            return cached.to_dict()

    session = _build_session()
    sectors = {}
    for ticker in holdings:
        info = yf.Ticker(ticker, session=session).info
        sectors[ticker] = info.get("sector") or "Sin clasificar"

    pd.Series(sectors, name="sector").rename_axis("ticker").to_csv(cache_path)
    return sectors


if __name__ == "__main__":
    all_tickers = list(HOLDINGS.keys()) + [BENCHMARK_TICKER]
    df = download_prices(all_tickers)
    print(df.tail())
