# InvestOps Q&A 测试集（20问）

用途：验收 `skills/investops-qa/SKILL.md` 的回答准确性、可追溯性与风险优先风格。

---

## A. 配置与事实读取（6问）

### Q1

当前组合可用现金是多少？

- 期望要点：直接给出 `cash_available`。
- 证据来源：`config/portfolio.yaml`

### Q2

当前持仓有哪些标的？分别属于什么赛道？

- 期望要点：ticker/name/sector 对齐。
- 证据来源：`config/portfolio.yaml`

### Q3

观察池里有哪些核心关注赛道和 ETF？

- 期望要点：`core_focus` 与 `etfs[]`。
- 证据来源：`config/watchlist.yaml`

### Q4

系统是否允许摊平亏损和追涨？

- 期望要点：`allow_average_down=false`、`allow_chase_strength=false`。
- 证据来源：`config/rules.yaml`

### Q5

默认盘中刷新频率是多少？

- 期望要点：`intraday_refresh_minutes`。
- 证据来源：`config/rules.yaml`

### Q6

盘前/盘后/周报的时间是什么？

- 期望要点：pre_market、post_close、weekly_review。
- 证据来源：`config/calendar.yaml`

---

## B. 风险与触发判断（6问）

### Q7

2026-03-09 10:30 的盘中快照里，哪个持仓触发了复评？

- 期望要点：002920 触发 `trigger_review=true`，并解释依据字段。
- 证据来源：`data/normalized/intraday/intraday_snapshot_2026-03-09-1030.json`

### Q8

为什么 002920 会被标记止损预警？

- 期望要点：引用 `signals.hit_hard_stop_loss=true`，区分“系统信号”与“是否最终执行”。
- 证据来源：同 Q7 + `config/rules.yaml`

### Q9

当前有没有“红色风险”？

- 期望要点：引用当日风险报告中的红色风险段落。
- 证据来源：`reports/daily/risk-report-2026-03-09.md`

### Q10

如果今天没有新增证据，系统默认动作是什么？

- 期望要点：`default_action_without_evidence: observe`。
- 证据来源：`config/rules.yaml`

### Q11

盘中无异常时，输出应是什么风格？

- 期望要点：短格式，“无关键变化”。
- 证据来源：`skills/intraday-monitor/SKILL.md`

### Q12

系统会不会自动下单？

- 期望要点：明确不会，属于系统边界禁止项。
- 证据来源：README / 规格约束（项目定位文档）

---

## C. Thesis 与事件链路（4问）

### Q13

002920 的 thesis 当前结论是什么？

- 期望要点：状态与结论摘要。
- 证据来源：`theses/examples/002920.md`

### Q14

002920 的证伪条件有哪些？

- 期望要点：列出至少两条证伪条件。
- 证据来源：`theses/examples/002920.md`

### Q15

2026-03-09 的事件卡对 002920 的影响判断是什么？

- 期望要点：方向、置信度、horizon、workflow 联动。
- 证据来源：`data/normalized/events/event_2026-03-09_evt-001.json`

### Q16

这条事件是否应触发 thesis-update？

- 期望要点：读取 workflow.trigger_thesis_update。
- 证据来源：同 Q15

---

## D. 流程与可执行性（4问）

### Q17

如果我要跑今天盘前流程，执行什么命令？

- 期望要点：`./bin/pre_market.sh YYYY-MM-DD`。
- 证据来源：`bin/pre_market.sh` + README

### Q18

盘中流程输出文件在哪？

- 期望要点：`reports/intraday/YYYY-MM-DD-HHMM.md`。
- 证据来源：skills + bin 脚本

### Q19

如何确认数据格式没坏？

- 期望要点：运行 `python3 scripts/validate_data.py`（可加 date 参数说明）。
- 证据来源：`scripts/validate_data.py`

### Q20

当前 InvestOps 的 cron 节奏有哪些？

- 期望要点：盘前、6个盘中点、盘后、周报。
- 证据来源：`docs/CRON_PLAN.md`（以及网关任务配置）

---

## 评分规则（每题 5 分，总分 100）

1. **事实准确（2分）**：字段值与文件一致。
2. **证据可追溯（1分）**：至少给出 1 个文件路径。
3. **风格合规（1分）**：先风险后机会，不夸张。
4. **不确定性处理（1分）**：缺数据时明确“数据不足/默认观察”。

### 建议通过线

- 90+：可上线日常使用
- 80-89：可用但需补强证据链细节
- <80：不建议上线，先修技能提示词

---

## 建议回答模板（用于自动/手工验收）

- 结论：
- 关键证据：
  - `path/to/file`
- 风险优先建议：
- 不确定项：
