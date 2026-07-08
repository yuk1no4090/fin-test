from __future__ import annotations

from datetime import date

import pandas as pd


DEFAULT_TICKERS = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "GLD", "BIL"]
EQUITY_TICKERS = ["SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ"]
DEFENSIVE_TICKERS = ["TLT", "IEF", "GLD", "BIL"]


def get_asset_group(ticker: str) -> str:
    if ticker in EQUITY_TICKERS:
        return "equity"
    if ticker in DEFENSIVE_TICKERS:
        return "defensive"
    return "other"


def build_today_signals(
    price_data: dict[str, pd.DataFrame],
    ma_window: int,
    simulation_trade_date: str,
) -> pd.DataFrame:
    """Build after-close trend signals for the next trading day."""
    rows = []

    for ticker, data in price_data.items():
        close = pd.to_numeric(data["close"], errors="coerce").dropna()
        if close.empty:
            continue

        ma = close.rolling(ma_window).mean()
        last_date = close.index[-1]
        last_close = close.iloc[-1]
        last_ma = ma.iloc[-1]
        has_ma = pd.notna(last_ma)
        above_ma = bool(last_close > last_ma) if has_ma else False

        rows.append(
            {
                "ticker": ticker,
                "asset_group": get_asset_group(ticker),
                "signal_date": last_date.date().isoformat(),
                "simulation_trade_date": simulation_trade_date,
                "close": float(last_close),
                f"ma{ma_window}": float(last_ma) if has_ma else float("nan"),
                "above_ma": above_ma,
                "next_day_target_position": int(above_ma),
            }
        )

    return pd.DataFrame(rows)


def build_simulation_position(
    signals: pd.DataFrame,
    max_holdings: int = 3,
    cash_ticker: str = "BIL",
    cash_reserve: float = 0.10,
) -> pd.DataFrame:
    """Create a simple simulated target portfolio from today's signals."""
    if signals.empty:
        raise ValueError("signals is empty.")
    if max_holdings <= 0:
        raise ValueError("max_holdings must be positive.")
    if not 0 <= cash_reserve < 1:
        raise ValueError("cash_reserve must be in [0, 1).")

    trade_date = signals["simulation_trade_date"].iloc[0]
    equity_order = {ticker: idx for idx, ticker in enumerate(EQUITY_TICKERS)}
    equity_signals = signals[
        (signals["asset_group"] == "equity") & (signals["above_ma"])
    ].copy()
    equity_signals["sort_order"] = equity_signals["ticker"].map(equity_order).fillna(999)
    selected = equity_signals.sort_values("sort_order").head(max_holdings)

    rows = []
    cash_available = cash_ticker in set(signals["ticker"])

    if selected.empty:
        rows.append(
            {
                "simulation_trade_date": trade_date,
                "ticker": cash_ticker if cash_available else "CASH",
                "target_weight": 1.0,
                "reason": "no equity ETF above moving average; use cash substitute",
            }
        )
        return pd.DataFrame(rows)

    reserve = cash_reserve if cash_available else 0.0
    equity_weight = (1.0 - reserve) / len(selected)

    for _, row in selected.iterrows():
        rows.append(
            {
                "simulation_trade_date": trade_date,
                "ticker": row["ticker"],
                "target_weight": equity_weight,
                "reason": "equity ETF above moving average",
            }
        )

    if reserve > 0:
        rows.append(
            {
                "simulation_trade_date": trade_date,
                "ticker": cash_ticker,
                "target_weight": reserve,
                "reason": "defensive cash reserve",
            }
        )

    return pd.DataFrame(rows)


def default_simulation_date() -> str:
    # Project v2 starts the paper-trading record on 2026-07-08.
    return date(2026, 7, 8).isoformat()
