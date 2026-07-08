from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from data_loader import download_yfinance_data, load_csv_data
from metrics import build_metrics_table
from plots import ensure_output_dir, save_all_plots
from portfolio import (
    DEFAULT_TICKERS,
    build_simulation_position,
    build_today_signals,
    default_simulation_date,
)
from strategy import run_ma_timing_strategy


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ETF 200-day moving-average timing backtest")
    parser.add_argument("--ticker", default="510300.SS", help="Ticker for yfinance download")
    parser.add_argument("--tickers", nargs="+", help="Multiple tickers for batch backtest")
    parser.add_argument("--csv", help="Path to local CSV file. Takes priority over --ticker")
    parser.add_argument("--start", default="2010-01-01", help="Download start date")
    parser.add_argument("--end", default=None, help="Download end date")
    parser.add_argument("--ma", type=int, default=200, help="Moving average window")
    parser.add_argument("--cost", type=float, default=0.001, help="One-way transaction cost rate")
    parser.add_argument("--today-signal", action="store_true", help="Generate latest ETF signals")
    parser.add_argument("--max-holdings", type=int, default=3, help="Max equity ETF holdings in simulation")
    parser.add_argument("--cash-ticker", default="BIL", help="Cash substitute ticker")
    parser.add_argument("--cash-reserve", type=float, default=0.10, help="Defensive cash reserve weight")
    parser.add_argument(
        "--simulation-date",
        default=default_simulation_date(),
        help="Paper-trading date for generated target positions",
    )
    return parser.parse_args()


def load_data(args: argparse.Namespace) -> pd.DataFrame:
    if args.csv:
        return load_csv_data(args.csv)

    try:
        return download_yfinance_data(args.ticker, start=args.start, end=args.end)
    except RuntimeError as exc:
        raise RuntimeError(f"{exc}\nTip: try --csv data/sample_etf.csv") from exc


def print_metrics(metrics_table: pd.DataFrame) -> None:
    print("================ Backtest Metrics ================")
    print()
    print(f"{'Metric':<24}{'Strategy':>14}{'Benchmark':>14}")
    for metric, row in metrics_table.iterrows():
        if metric == "num_trades":
            strategy_value = f"{row['Strategy']:.0f}"
            benchmark_value = f"{row['Benchmark']:.0f}"
        else:
            strategy_value = f"{row['Strategy']:.4f}"
            benchmark_value = f"{row['Benchmark']:.4f}"
        print(f"{metric:<24}{strategy_value:>14}{benchmark_value:>14}")


def flatten_metrics(ticker: str, results: pd.DataFrame, metrics_table: pd.DataFrame) -> dict[str, float | str]:
    row: dict[str, float | str] = {
        "ticker": ticker,
        "start_date": results.index[0].date().isoformat(),
        "end_date": results.index[-1].date().isoformat(),
    }
    for metric, values in metrics_table.iterrows():
        row[f"strategy_{metric}"] = float(values["Strategy"])
        row[f"benchmark_{metric}"] = float(values["Benchmark"])
    return row


def download_batch_data(tickers: list[str], start: str | None, end: str | None) -> dict[str, pd.DataFrame]:
    price_data = {}
    failures = []

    for ticker in tickers:
        try:
            price_data[ticker] = download_yfinance_data(ticker, start=start, end=end)
        except RuntimeError as exc:
            failures.append(f"{ticker}: {exc}")

    for failure in failures:
        print(f"Warning: {failure}")

    if not price_data:
        raise RuntimeError("No ticker data downloaded. Please check tickers or use CSV input.")

    return price_data


def print_batch_metrics(batch_metrics: pd.DataFrame) -> None:
    print("================ Batch Backtest Metrics ================")
    print()
    columns = [
        "ticker",
        "strategy_annual_return",
        "strategy_annual_volatility",
        "strategy_sharpe",
        "strategy_max_drawdown",
        "strategy_num_trades",
        "benchmark_annual_return",
    ]
    available_columns = [column for column in columns if column in batch_metrics.columns]
    print(batch_metrics[available_columns].to_string(index=False, float_format=lambda x: f"{x:.4f}"))


def print_today_signals(today_signals: pd.DataFrame) -> None:
    print("================ Today Signals ================")
    print()
    print(today_signals.to_string(index=False))


def print_simulation_position(position: pd.DataFrame) -> None:
    print("================ Simulation Position ================")
    print()
    display = position.copy()
    display["target_weight"] = display["target_weight"].map(lambda value: f"{value:.2%}")
    print(display.to_string(index=False))


def run_single_mode(args: argparse.Namespace, output_dir: Path) -> None:
    data = load_data(args)
    results = run_ma_timing_strategy(
        price=data["close"],
        ma_window=args.ma,
        cost_rate=args.cost,
    )

    metrics_table = build_metrics_table(results)
    metrics_table.to_csv(output_dir / "metrics.csv")
    save_all_plots(results, output_dir)
    print_metrics(metrics_table)

    print()
    print(f"Saved outputs to: {output_dir}")


def run_batch_mode(args: argparse.Namespace, output_dir: Path) -> None:
    tickers = args.tickers or DEFAULT_TICKERS
    price_data = download_batch_data(tickers, start=args.start, end=args.end)

    rows = []
    for ticker, data in price_data.items():
        results = run_ma_timing_strategy(
            price=data["close"],
            ma_window=args.ma,
            cost_rate=args.cost,
        )
        metrics_table = build_metrics_table(results)
        rows.append(flatten_metrics(ticker, results, metrics_table))

    batch_metrics = pd.DataFrame(rows).sort_values("strategy_sharpe", ascending=False)
    batch_metrics.to_csv(output_dir / "batch_metrics.csv", index=False)

    today_signals = build_today_signals(
        price_data=price_data,
        ma_window=args.ma,
        simulation_trade_date=args.simulation_date,
    )
    today_signals.to_csv(output_dir / "today_signals.csv", index=False)

    simulation_position = build_simulation_position(
        signals=today_signals,
        max_holdings=args.max_holdings,
        cash_ticker=args.cash_ticker,
        cash_reserve=args.cash_reserve,
    )
    simulation_position.to_csv(output_dir / "simulation_position.csv", index=False)

    print_batch_metrics(batch_metrics)
    print()
    print_today_signals(today_signals)
    print()
    print_simulation_position(simulation_position)

    print()
    print(f"Saved outputs to: {output_dir}")


def main() -> None:
    args = parse_args()
    output_dir = ensure_output_dir(DEFAULT_OUTPUT_DIR)

    if args.csv:
        run_single_mode(args, output_dir)
    elif args.tickers or args.today_signal:
        run_batch_mode(args, output_dir)
    else:
        run_single_mode(args, output_dir)


if __name__ == "__main__":
    main()
