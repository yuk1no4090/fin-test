from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from metrics import calculate_drawdown


def ensure_output_dir(output_dir: str | Path) -> Path:
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_nav_curve(results: pd.DataFrame, output_dir: str | Path) -> None:
    output_dir = ensure_output_dir(output_dir)
    plt.figure(figsize=(10, 5))
    plt.plot(results.index, results["strategy_nav"], label="Strategy NAV")
    plt.plot(results.index, results["benchmark_nav"], label="Benchmark NAV")
    plt.title("Strategy NAV vs Buy and Hold NAV")
    plt.xlabel("Date")
    plt.ylabel("NAV")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "nav_curve.png", dpi=150)
    plt.close()


def save_drawdown_curve(results: pd.DataFrame, output_dir: str | Path) -> None:
    output_dir = ensure_output_dir(output_dir)
    strategy_drawdown = calculate_drawdown(results["strategy_nav"])
    benchmark_drawdown = calculate_drawdown(results["benchmark_nav"])

    plt.figure(figsize=(10, 5))
    plt.plot(results.index, strategy_drawdown, label="Strategy Drawdown")
    plt.plot(results.index, benchmark_drawdown, label="Benchmark Drawdown")
    plt.title("Strategy Drawdown vs Benchmark Drawdown")
    plt.xlabel("Date")
    plt.ylabel("Drawdown")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "drawdown_curve.png", dpi=150)
    plt.close()


def save_relative_nav_curve(results: pd.DataFrame, output_dir: str | Path) -> None:
    output_dir = ensure_output_dir(output_dir)
    relative_nav = results["strategy_nav"] / results["benchmark_nav"]

    plt.figure(figsize=(10, 5))
    plt.plot(results.index, relative_nav, label="Relative NAV")
    plt.axhline(1, color="black", linewidth=1, linestyle="--")
    plt.title("Relative NAV: Strategy / Benchmark")
    plt.xlabel("Date")
    plt.ylabel("Relative NAV")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "relative_nav_curve.png", dpi=150)
    plt.close()


def save_all_plots(results: pd.DataFrame, output_dir: str | Path) -> None:
    save_nav_curve(results, output_dir)
    save_drawdown_curve(results, output_dir)
    save_relative_nav_curve(results, output_dir)
