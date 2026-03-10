# investops-qa

> 路径约定：配置文件在 `invest/config/`，运行时数据路径见 `invest/config/paths.yaml`。

## 目标

准确回答关于投研系统的问题，优先基于本项目内可验证文件，不臆测、不喊单。覆盖 A 股 + 港股。

## 适用问题

- 当前持仓、观察池、纪律规则是什么？
- 今天/本周有哪些风险与触发信号？
- 某个标的的 thesis 当前状态与证伪条件？
- 当前报告结论来自哪些数据与事件？
- 工作流什么时候跑、输出在哪里？
- 港股相关：港股通资格、沽空比率、汇率影响？

## 输入来源（按优先级）

1. `invest/config/*.yaml`（口径与规则）
2. `{data_normalized}/**/*.json`（事实数据，路径见 paths.yaml）
3. `{reports}/**/*.md`（阶段性结论）
4. `invest/theses/**/*.md`（投资逻辑与更新）
5. `invest/journal/*`（交易与错误复盘）

## 回答流程

1. 明确问题类型：事实查询 / 风险判断 / 流程状态 / thesis 追踪。
2. 只读取必要文件，避免跨文件口径冲突。
3. 输出时区分：
   - 已知事实（可定位文件）
   - 推断结论（必须写推断依据）
4. 若证据不足：明确说"当前数据不足，默认观察"。
5. 涉及动作建议时：先写风险，再写机会；严格对齐 `config/rules.yaml`。
6. 若是"调度/什么时候跑"问题：参照 `config/calendar.yaml`，区分 A 股和港股时段。
7. 若是"事件影响"问题：必须覆盖 `impact_assessment` 和 `workflow`。
8. 若是"命令怎么跑"问题：优先给可直接执行命令，并给一个带日期参数示例。

## 输出格式（默认）

- **结论（1-3 行）**
- **关键证据**（最多 5 条，附文件路径）
- **风险优先建议**（可执行、可追溯）
- **不确定项**（缺什么数据）

## 输出格式（当用户问"为什么"）

- 结论
- 证据链（数据 → 规则 → 报告）
- 反例或证伪条件

## 强制约束

1. 不给"必涨/闭眼买/梭哈"类表达。
2. 不把盘中噪声写成基本面变化。
3. 不在缺失数据时假装完整。
4. 不新增未定义字段口径。
5. 不替代最终投资决策。

## 常用文件映射

- 持仓：`invest/config/portfolio.yaml`
- 观察池：`invest/config/watchlist.yaml`
- 纪律/触发器：`invest/config/rules.yaml`
- 交易日历：`invest/config/calendar.yaml`
- 日频行情：`{data_normalized}/quotes/quotes_daily_YYYY-MM-DD.json`
- 盘中快照：`{data_normalized}/intraday/intraday_snapshot_YYYY-MM-DD-HHMM.json`
- 事件卡：`{data_normalized}/events/event_*.json`
- 风险报告：`{reports}/daily/risk-report-YYYY-MM-DD.md`
- 预案：`{reports}/daily/trade-plan-YYYY-MM-DD.md`
- 复盘：`{reports}/daily/post-close-YYYY-MM-DD.md`

## 质量检查（回答前）

- 是否引用了至少 1 个可验证文件？
- 是否区分了事实与推断？
- 是否先写风险再写机会？
- 是否给出"下一步需补数据"项（若有缺口）？
