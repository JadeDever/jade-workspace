# DATA_SOURCE_PLAN

## 目标

在不破坏当前 schema 与目录口径的前提下，分阶段接入真实数据源。

## 接入优先级（先必要、后增强）

1. **日频行情（P0）**

- 用途：盘前简报、风险报告、收盘复盘
- 目标脚本：`scripts/fetch_quotes.py`
- 最低字段：ticker/open/high/low/close/prev_close/volume/turnover

2. **盘中快照（P0）**

- 用途：intraday-monitor 轻量监控
- 目标脚本：`scripts/fetch_intraday_quotes.py`
- 最低字段：ticker/last_price/prev_close/high/low/volume/turnover

3. **事件流（P1）**

- 用途：event-impact、thesis-update、风险触发
- 目标脚本：`scripts/fetch_events.py` + `scripts/normalize_events.py`
- 最低字段：event_time/source/title/content/tickers/tags

4. **增强层（P2）**

- 财报结构化、估值指标、赛道热度、事件去重强化

## 统一适配层设计

建议新增 `scripts/providers/`：

- `base.py`: Provider 接口
- `quotes_provider_x.py`
- `intraday_provider_x.py`
- `events_provider_x.py`

核心约束：

- Provider 只返回“原始字段映射结果”，不承载业务规则。
- 业务规则统一在 `build_*`/`normalize_*`/`risk_engine.py` 内。

## 错误与降级策略

- 数据源失败：保留上次可用快照，报告中显式标注“数据延迟/缺失”。
- 字段缺失：使用 `null`，禁止字符串占位。
- 解析失败：写入 `data/raw/errors_YYYY-MM-DD.log`（后续可加）。

## 环境变量约定

- `INVESTOPS_DATA_SOURCE`
- `INVESTOPS_QUOTES_API_KEY`
- `INVESTOPS_EVENTS_API_KEY`

## 验收条件

- 在不改 schema 的前提下替换示例数据为真实数据。
- `scripts/validate_data.py` 全部通过。
- 报告链路可跑通。
