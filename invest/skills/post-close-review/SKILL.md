# post-close-review

> 路径约定：配置文件在 `invest/config/`，运行时数据路径见 `invest/config/paths.yaml`。

## 目标

收盘后复盘组合表现、纪律执行、错误模式，并更新交易日志。覆盖 A 股和港股。

## 输入

- `{data_normalized}/quotes/quotes_daily_YYYY-MM-DD.json`（路径见 paths.yaml）
- `{reports}/daily/risk-report-YYYY-MM-DD.md`
- `{reports}/daily/YYYY-MM-DD-pm.md`
- 当日交易记录

## 输出

- `{reports}/daily/post-close-YYYY-MM-DD.md`
- 更新 `invest/journal/trades.csv`

## 报告结构

- 组合表现（A 股 / 港股分区）
- 持仓复核
- 当日交易回顾（含港股 T+0 交易记录）
- 纪律执行评分
- 错误与偏差
- 明日最重要的三件事

## 注意

- 港股收盘时间 16:00 晚于 A 股 15:00，需等两市均收盘后再生成完整复盘
- 港股交易记录需标注交易货币（HKD）
- 汇率损益单独列示
