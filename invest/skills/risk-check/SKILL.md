# risk-check

> 路径约定：配置文件在 `invest/config/`，运行时数据路径见 `invest/config/paths.yaml`。

## 目标

对组合进行风控检查并输出交易预案：仓位、赛道暴露、止损、回撤、事件风险，覆盖 A 股和港股。

## 输入

- `invest/config/portfolio.yaml`
- `invest/config/rules.yaml`（含触发器和港股特有规则）
- `invest/config/sectors.yaml`
- `{data_normalized}/quotes/quotes_daily_YYYY-MM-DD.json`（路径见 paths.yaml）
- `{data_normalized}/events/events_index_YYYY-MM-DD.json`
- 可选：`{data_normalized}/intraday/intraday_snapshot_*.json`
- 可选：`{reports}/daily/YYYY-MM-DD-am.md` 或 `-pm.md`
- 可选：`invest/theses/*.md`

## 输出

- `{reports}/daily/risk-report-YYYY-MM-DD.md`
- `{reports}/daily/trade-plan-YYYY-MM-DD.md`（交易预案）

## 报告结构

### 风险报告

- 风险总览（RED / YELLOW / GREEN）
- 红色风险（A 股 + 港股分区）
- 黄色风险
- 绿色项目
- 组合层面问题（仓位集中度、赛道暴露）
- 建议动作

### 交易预案

- 总体原则
- A 股持仓计划
- 港股持仓计划
- 观察池计划
- 禁止动作
- 最重要的三条纪律

## 港股特有检查

- 无涨跌停：单日波动 ≥10% 自动升级为 RED
- T+0：提醒避免冲动交易
- 做空风险：关注沽空比率异常
- 流动性：日成交额低于阈值时标注 YELLOW
- 汇率：重大汇率波动时提醒
