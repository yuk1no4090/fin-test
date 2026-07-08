# ETF 多资产趋势择时回测

这是一个本地可运行的 Python 教学项目，用于回测 ETF 200 日均线择时策略，并扩展为多 ETF 批量回测、今日信号和模拟持仓记录。

本项目属于入门级量化：规则明确、数据驱动、可回测、可复现、可批量执行。但它不是投资建议，也不是收益预测系统。

## 策略逻辑

- 当 ETF 收盘价高于 200 日均线时，视为趋势向上。
- 当 ETF 收盘价低于 200 日均线时，视为趋势向下。
- 回测中信号在当天收盘后生成，第二个交易日才生效，代码使用 `shift(1)` 避免未来函数。
- 每次仓位变化时扣除单边交易成本，默认 `0.001`，即 0.1%。
- 单 ETF 回测会和买入并持有 ETF 的基准结果对比。

## 安装方式

建议使用虚拟环境：

```bash
cd etf_ma_backtest
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS 或 Linux：

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## 单 ETF 回测

使用 yfinance 下载数据：

```bash
python src/main.py --ticker SPY --start 2010-01-01 --ma 200 --cost 0.001
```

使用本地 CSV：

```bash
python src/main.py --csv data/sample_etf.csv --ma 200 --cost 0.001
```

CSV 至少包含两列：

```csv
date,close
2020-01-02,1.023
2020-01-03,1.031
2020-01-06,1.018
```

## 多 ETF 批量回测

```bash
python src/main.py --tickers SPY QQQ IWM EFA EEM VNQ TLT IEF GLD BIL --start 2010-01-01 --ma 200 --cost 0.001
```

默认 ETF 池：

```txt
SPY QQQ IWM EFA EEM VNQ TLT IEF GLD BIL
```

资产分组：

```txt
权益类：SPY QQQ IWM EFA EEM VNQ
防守类：TLT IEF GLD BIL
```

## 今日信号和模拟持仓

生成最新收盘后的信号：

```bash
python src/main.py --tickers SPY QQQ IWM EFA EEM VNQ TLT IEF GLD BIL --today-signal
```

默认模拟交易日记录为：

```txt
2026-07-08
```

模拟持仓规则：

- 只从站上均线的权益 ETF 中选择。
- 最多持有 3 个权益 ETF，按默认 ETF 顺序选择。
- 权益 ETF 等权。
- 默认保留 10% 到 `BIL` 作为防守仓位，可用 `--cash-reserve 0` 关闭。
- 如果没有权益 ETF 站上均线，则转入 `BIL`。

示例：

```bash
python src/main.py --today-signal --max-holdings 3 --cash-ticker BIL --cash-reserve 0.10
```

## 参数说明

- `--ticker`：单 ETF ticker，例如 `SPY`、`QQQ`、`510300.SS`。
- `--tickers`：多个 ETF ticker，用于批量回测和今日信号。
- `--csv`：本地 CSV 路径。传入后优先使用 CSV 单 ETF 回测。
- `--start`：下载数据起始日期，默认 `2010-01-01`。
- `--end`：下载数据结束日期，默认不填。
- `--ma`：均线窗口，默认 `200`。
- `--cost`：单边交易成本，默认 `0.001`。
- `--today-signal`：生成最新趋势信号和模拟持仓。
- `--max-holdings`：模拟组合最多持有的权益 ETF 数量，默认 `3`。
- `--cash-ticker`：现金替代 ticker，默认 `BIL`。
- `--cash-reserve`：防守仓位比例，默认 `0.10`。
- `--simulation-date`：模拟交易日期，默认 `2026-07-08`。

## 输出文件

单 ETF 回测输出：

- `outputs/metrics.csv`
- `outputs/nav_curve.png`
- `outputs/drawdown_curve.png`
- `outputs/relative_nav_curve.png`

多 ETF 和今日信号输出：

- `outputs/batch_metrics.csv`：每个 ETF 的策略和基准指标。
- `outputs/today_signals.csv`：最新收盘价、均线、趋势信号和下一交易日目标仓位。
- `outputs/simulation_position.csv`：模拟交易日的目标 ETF 权重。

## 回测注意事项

- 当前策略是教学版，只用于模拟投资和学习量化流程。
- yfinance 数据可能延迟或缺失，真实研究应使用可靠复权行情。
- 参数不能只挑历史表现最好的，否则容易过拟合。
- 当前策略只使用日线收盘价，不做盘中预测。
- 交易成本只用固定比例估算，没有完整模拟滑点、冲击成本、成交约束、停牌和涨跌停。

## 风险提示

- 本项目仅用于学习，不构成投资建议。
- 回测结果不代表未来收益。
- 策略使用历史数据，存在过拟合风险。
- 模拟投资不等于真实投资。
- 实盘需要考虑更真实的滑点、手续费、流动性、税费、停牌、涨跌停和交易纪律。
- 当前策略只是最小教学版的扩展，不应直接用于实盘交易。
