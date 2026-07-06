from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from data_loader import download_yfinance_data, load_csv_data
from metrics import build_metrics_table
from plots import ensure_output_dir, save_all_plots
from strategy import run_ma_timing_strategy


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ETF 200-day moving-average timing backtest")
    parser.add_argument("--ticker", default="510300.SS", help="Ticker for yfinance download")
    parser.add_argument("--csv", help="Path to local CSV file. Takes priority over --ticker")
    parser.add_argument("--start", default="2010-01-01", help="Download start date")
    parser.add_argument("--end", default=None, help="Download end date")
    parser.add_argument("--ma", type=int, default=200, help="Moving average window")
    parser.add_argument("--cost", type=float, default=0.001, help="One-way transaction cost rate")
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


def main() -> None:
    args = parse_args()
    output_dir = ensure_output_dir(DEFAULT_OUTPUT_DIR)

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


if __name__ == "__main__":
    main()
