from __future__ import annotations

import numpy as np
import pandas as pd


def calculate_drawdown(nav: pd.Series) -> pd.Series:
    running_max = nav.cummax()
    return nav / running_max - 1


def calculate_metrics(
    nav: pd.Series,
    returns: pd.Series,
    turnover: pd.Series | None = None,
) -> dict[str, float]:
    nav = nav.dropna()
    returns = returns.fillna(0)

    if nav.empty:
        raise ValueError("nav is empty.")

    total_return = nav.iloc[-1] - 1
    annual_return = nav.iloc[-1] ** (252 / len(nav)) - 1
    annual_volatility = returns.std() * np.sqrt(252)
    sharpe = np.nan
    if returns.std() != 0:
        sharpe = returns.mean() / returns.std() * np.sqrt(252)

    drawdown = calculate_drawdown(nav)
    max_drawdown = drawdown.min()
    num_trades = float(turnover.sum()) if turnover is not None else 0.0

    return {
        "total_return": float(total_return),
        "annual_return": float(annual_return),
        "annual_volatility": float(annual_volatility),
        "sharpe": float(sharpe) if not pd.isna(sharpe) else np.nan,
        "max_drawdown": float(max_drawdown),
        "num_trades": num_trades,
    }


def build_metrics_table(results: pd.DataFrame) -> pd.DataFrame:
    strategy = calculate_metrics(
        nav=results["strategy_nav"],
        returns=results["strategy_returns"],
        turnover=results["turnover"],
    )
    benchmark = calculate_metrics(
        nav=results["benchmark_nav"],
        returns=results["benchmark_returns"],
        turnover=None,
    )

    return pd.DataFrame({"Strategy": strategy, "Benchmark": benchmark})
