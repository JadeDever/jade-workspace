# 工作流（A 股 + 港股）

统一入口：`./bin/dragon.sh <command>`

## 盘前 (pre-market)

时间：A 股 08:45 / 港股 09:00

```
1. python3 scripts/fetch_quotes.py        # 拉取日频行情（A+港）
2. python3 scripts/fetch_events.py         # 拉取事件（A+港+宏观）
3. python3 scripts/normalize_events.py     # 归一化事件 → event cards
4. python3 scripts/build_quotes_snapshot.py # 生成 normalized quotes
5. python3 scripts/validate_data.py        # schema 校验
6. → skill: market-brief (am)              # 盘前简报
7. → skill: risk-check                     # 风控检查 + 交易预案
```

输出:

- `data/raw/quotes/quotes_YYYY-MM-DD.json`
- `data/raw/events/events_raw_YYYY-MM-DD.json`
- `data/normalized/events/event_*.json`
- `data/normalized/quotes/quotes_daily_YYYY-MM-DD.json`
- `reports/daily/YYYY-MM-DD-am.md`
- `reports/daily/risk-report-YYYY-MM-DD.md`
- `reports/daily/trade-plan-YYYY-MM-DD.md`

## 盘中 (intraday)

时间：A 股 10:00–14:30 / 港股 10:00–15:30（按 calendar.yaml 配置）

```
1. python3 scripts/fetch_intraday_quotes.py     # 拉取盘中快照（A+港）
2. python3 scripts/build_intraday_snapshot.py    # 生成 normalized intraday
3. → skill: market-brief (intraday)              # 盘中监控摘要
4. 若触发规则 → skill: risk-check               # 临时风控
```

输出:

- `data/raw/quotes/intraday_quotes_YYYY-MM-DD-HHMM.json`
- `data/normalized/intraday/intraday_snapshot_YYYY-MM-DD-HHMM.json`
- `reports/intraday/YYYY-MM-DD-HHMM.md`

## 盘后 (post-close)

时间：A 股 15:20 / 港股 16:30

```
1. python3 scripts/fetch_quotes.py               # 拉取收盘行情
2. python3 scripts/build_quotes_snapshot.py       # 生成 normalized quotes
3. python3 scripts/validate_data.py               # schema 校验
4. → skill: market-brief (pm)                     # 盘后简报
5. → skill: post-close-review                     # 复盘
6. → skill: risk-check                            # 风控报告（最终版）
```

输出:

- `reports/daily/YYYY-MM-DD-pm.md`
- `reports/daily/post-close-YYYY-MM-DD.md`
- `reports/daily/risk-report-YYYY-MM-DD.md`
- `journal/trades.csv`（更新）

## 事件触发 (event)

时间：任意（有新事件时）

```
1. python3 scripts/fetch_events.py               # 拉取事件
2. python3 scripts/normalize_events.py            # 归一化
3. → skill: thesis-update (事件影响评估)          # 生成 event cards
4. python3 scripts/risk_engine.py                 # 风控引擎
5. → skill: risk-check（如触发）                  # 更新风险报告
```

输出:

- `data/normalized/events/event_*.json`
- `reports/daily/risk-report-YYYY-MM-DD.md`（更新）

## 注意事项

- 港股收盘晚于 A 股 1 小时，盘后复盘应等两市均收盘后再生成
- 港股 T+0 交易需在当日复盘中完整记录
- 所有命令支持 `--date YYYY-MM-DD` 参数指定日期
