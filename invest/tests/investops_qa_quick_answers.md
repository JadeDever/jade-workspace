# InvestOps QA 快速答案片段（标准口径）

## 1) 数据校验命令

- 默认校验最新文件：
  - `python3 scripts/validate_data.py`
- 按日期校验：
  - `python3 scripts/validate_data.py --date 2026-03-09`
- 按日期+盘中时点校验：
  - `python3 scripts/validate_data.py --date 2026-03-09 --intraday-hhmm 1030`

## 2) 盘前/盘中/盘后执行命令

- 盘前：`./bin/pre_market.sh 2026-03-09`
- 盘中：`./bin/intraday_monitor.sh 2026-03-09 1030`
- 盘后：`./bin/post_close.sh 2026-03-09`
- 事件触发：`./bin/event_trigger.sh 2026-03-09`

## 3) 调度问题回答顺序

1. 先说实际已配置 cron。
2. 再说 `docs/CRON_PLAN.md` 的计划节奏。
3. 若两者不同，以“实际 cron 为准”，并提示需同步文档。

## 4) 事件影响问题必答字段

- `impact_assessment.direction`
- `impact_assessment.confidence`
- `impact_assessment.horizon`
- `workflow.trigger_risk_check`
- `workflow.trigger_thesis_update`
