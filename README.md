# ETF 200 日均线择时回测

这是一个本地可运行的 Python 教学项目，用于回测一个简单的 ETF 200 日均线择时策略，并和买入并持有 ETF 的基准结果进行对比。

## 策略逻辑

- 当 ETF 收盘价高于 200 日均线时，持有 ETF。
- 当 ETF 收盘价低于 200 日均线时，空仓。
- 信号在当天收盘后生成，第二个交易日才生效，代码中使用 `shift(1)` 避免未来函数。
- 每次仓位变化时扣除单边交易成本，默认 `0.001`，即 0.1%。
- 同时计算买入并持有 ETF 的基准净值。

## 安装方式

建议使用虚拟环境：

```bash
cd etf_ma_backtest
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS 或 Linux 激活虚拟环境：

```bash
source .venv/bin/activate
```

## 运行方式

使用本地 CSV：

```bash
python src/main.py --csv data/sample_etf.csv --ma 200 --cost 0.001
```

使用 yfinance 下载数据：

```bash
python src/main.py --ticker SPY --start 2010-01-01 --ma 200 --cost 0.001
```

默认 ticker 是：

```txt
510300.SS
```

如果 yfinance 下载失败，请改用本地 CSV。中国市场 ETF 的在线行情源有时不稳定，真实研究时应优先使用可靠的复权行情数据。

## 参数说明

- `--ticker`：yfinance ticker，例如 `SPY`、`QQQ`、`510300.SS`。
- `--csv`：本地 CSV 路径。若同时传入 `--csv` 和 `--ticker`，优先使用 CSV。
- `--start`：下载数据起始日期，默认 `2010-01-01`。
- `--end`：下载数据结束日期，默认不填。
- `--ma`：均线窗口，默认 `200`。
- `--cost`：单边交易成本，默认 `0.001`。

CSV 至少包含两列：

```csv
date,close
2020-01-02,1.023
2020-01-03,1.031
2020-01-06,1.018
```

## 输出文件说明

运行结束后会在 `outputs/` 目录生成：

- `metrics.csv`：策略和基准的指标对比。
- `nav_curve.png`：策略净值与买入持有净值。
- `drawdown_curve.png`：策略回撤与基准回撤。
- `relative_nav_curve.png`：策略净值 / 基准净值。

终端也会打印：

- `total_return`：总收益。
- `annual_return`：年化收益。
- `annual_volatility`：年化波动率。
- `sharpe`：夏普比率，暂不考虑无风险利率。
- `max_drawdown`：最大回撤。
- `num_trades`：交易次数。

## 回测注意事项

- 当前策略是最小教学版，只用于演示量化回测流程。
- 策略使用收盘价和均线生成信号，并在下一交易日生效，避免直接使用当天信号计算当天收益。
- 交易成本只使用固定比例估算，没有模拟更真实的滑点、成交约束和冲击成本。
- 示例 CSV 仅用于验证程序能跑通，不代表任何真实 ETF 的历史走势。

## 风险提示

- 本项目仅用于学习，不构成投资建议。
- 回测结果不代表未来收益。
- 策略使用历史数据，存在过拟合风险。
- 实盘需要考虑更真实的滑点、手续费、流动性、停牌、涨跌停等问题。
- 当前策略只是最小教学版，不应直接用于实盘交易。

## 后续扩展方向

- 测试不同均线参数：100、150、200、250。
- 增加 ETF 动量轮动策略。
- 增加股债 60/40 配置策略。
- 增加波动率目标仓位。
- 增加样本内/样本外测试。
- 增加机器学习 ETF 轮动模型。
- 增加 OpenAI API 自动生成回测报告功能。
