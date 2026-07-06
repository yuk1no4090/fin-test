from __future__ import annotations

import pandas as pd


def run_ma_timing_strategy(
    price: pd.Series,
    ma_window: int = 200,
    cost_rate: float = 0.001,
) -> pd.DataFrame:
    """Run a 200-day moving-average timing backtest.

    The signal is generated after today's close and applied to the next trading
    day via shift(1), avoiding look-ahead bias.
    """
    if ma_window <= 0:
        raise ValueError("ma_window must be positive.")
    if cost_rate < 0:
        raise ValueError("cost_rate cannot be negative.")

    price = pd.to_numeric(price, errors="coerce").dropna()
    if price.empty:
        raise ValueError("price series is empty.")

    returns = price.pct_change()
    ma = price.rolling(ma_window).mean()
    signal = price > ma
    position = signal.shift(1).fillna(False).astype(int)
    turnover = position.diff().abs().fillna(0)
    cost = turnover * cost_rate

    strategy_returns = position * returns - cost
    strategy_nav = (1 + strategy_returns.fillna(0)).cumprod()
    benchmark_nav = (1 + returns.fillna(0)).cumprod()

    return pd.DataFrame(
        {
            "close": price,
            "returns": returns,
            "ma": ma,
            "signal": signal,
            "position": position,
            "turnover": turnover,
            "cost": cost,
            "strategy_returns": strategy_returns,
            "benchmark_returns": returns,
            "strategy_nav": strategy_nav,
            "benchmark_nav": benchmark_nav,
        }
    )
