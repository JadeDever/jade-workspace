# market-brief

> 路径约定：配置文件在 `invest/config/`，运行时数据路径见 `invest/config/paths.yaml`。

## 目标

生成盘前/盘后市场简报，以及盘中监控摘要，覆盖 A 股和港股的持仓、观察池、赛道、相关 ETF。

## 模式

- **盘前简报** (am)：开盘前生成，聚焦隔夜事件、当日关注点
- **盘后简报** (pm)：收盘后生成，聚焦当日表现、异常波动
- **盘中监控** (intraday)：交易时段内定时刷新，识别异常波动与纪律触发

## 输入

- `invest/config/portfolio.yaml`
- `invest/config/watchlist.yaml`
- `invest/config/sectors.yaml`
- `invest/config/rules.yaml`（含触发器配置）
- `{data_normalized}/quotes/quotes_daily_YYYY-MM-DD.json`（路径见 paths.yaml）
- `{data_normalized}/intraday/intraday_snapshot_YYYY-MM-DD-HHMM.json`（盘中模式）
- `{data_normalized}/events/events_index_YYYY-MM-DD.json`

## 规则

1. 先风险后机会。
2. 区分"已知事实"和"推断结论"。
3. 无证据不做强结论。
4. A 股与港股分区呈现，注意港股特性（T+0、无涨跌停）。
5. 盘中模式：默认短格式输出；无异常仅写"无关键变化"；触发规则时标注依据与建议动作。

## 输出

- `{reports}/daily/YYYY-MM-DD-am.md`（盘前）
- `{reports}/daily/YYYY-MM-DD-pm.md`（盘后）
- `{reports}/intraday/YYYY-MM-DD-HHMM.md`（盘中）

## 报告模板

### 盘前/盘后

- 今日重点
- A 股持仓异动
- 港股持仓异动
- 观察池异动
- 行业与 ETF 摘要
- 风险提示（含港股特有风险）
- 明日关注

### 盘中

- 时间戳
- A 股持仓价格变动表
- 港股持仓价格变动表
- 观察池变动
- 触发信号（若有）
- 建议动作（若有）
