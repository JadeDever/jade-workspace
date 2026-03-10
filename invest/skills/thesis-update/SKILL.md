# thesis-update

> 路径约定：配置文件在 `invest/config/`，运行时数据路径见 `invest/config/paths.yaml`。

## 目标

维护单标的投资假设（A 股 + 港股），标记新证据对原逻辑的影响。包含事件影响评估功能：将新闻/公告/财报/政策转为结构化影响卡片。

## 模式

- **thesis 维护**：基于新证据更新投资假设
- **事件影响评估**：将事件归一化为 event card 并评估影响

## 输入

- `invest/theses/<ticker>.md`
- `{data_normalized}/events/event_*.json`（路径见 paths.yaml）
- `{data_raw}/events/events_raw_YYYY-MM-DD.json`（事件影响评估模式）
- 财报/公告摘要
- 行业变化摘要

## 规则

1. 保留历史逻辑，不整篇覆盖。
2. 新证据必须标注：强化 / 维持 / 削弱 / 证伪。
3. 证伪条件触发时明确建议动作。
4. 事实与判断分离。
5. 影响对象至少覆盖：标的 / 赛道 / ETF / 投资逻辑。
6. 港股标的额外关注：做空报告、监管变化、汇率影响。

## 输出

- 更新 `invest/theses/<ticker>.md`
- `{data_normalized}/events/event_*.json`（事件影响评估模式）

## 事件分类规则

| 类型 | 关键词 | 默认严重度 |
|------|--------|-----------|
| regulatory | 证监会、监管、处罚、SFC、沽空 | high |
| earnings | 年报、季报、业绩、profit warning | medium |
| capital-action | 分红、回购、增持、buyback | low |
| policy | 政策、补贴、关税、联储 | medium |
| business-progress | 签约、订单、合作、partnership | medium |
| news | 其他 | low |
