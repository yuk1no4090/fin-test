from __future__ import annotations

from pathlib import Path

import pandas as pd


def load_csv_data(csv_path: str | Path) -> pd.DataFrame:
    """Load ETF price data from a CSV with at least date and close columns."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    df = pd.read_csv(path)
    required_columns = {"date", "close"}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

    df = df[["date", "close"]].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df = df.dropna(subset=["date", "close"])
    df = df.sort_values("date").drop_duplicates("date", keep="last")
    df = df.set_index("date")

    if df.empty:
        raise ValueError("CSV contains no valid price rows.")

    return df


def download_yfinance_data(
    ticker: str,
    start: str | None = None,
    end: str | None = None,
) -> pd.DataFrame:
    """Download adjusted close prices from yfinance."""
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("yfinance is not installed. Run: pip install -r requirements.txt") from exc

    try:
        raw = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False)
    except Exception as exc:
        raise RuntimeError(f"Failed to download data for {ticker}. Please use CSV input instead.") from exc

    if raw.empty:
        raise RuntimeError(f"No data downloaded for {ticker}. Please use CSV input instead.")

    close = raw["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]

    df = close.rename("close").to_frame()
    df.index = pd.to_datetime(df.index)
    df = df.dropna().sort_index()

    if df.empty:
        raise RuntimeError(f"Downloaded data for {ticker} has no valid close prices.")

    return df
