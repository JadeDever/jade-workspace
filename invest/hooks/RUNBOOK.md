# 运行说明（Runbook）

## 架构

DragonQuant 是 A 股 + 港股投研助手，基于 OpenClaw 框架。

核心数据流：`数据源 → providers.py → fetch 脚本 → raw → normalize → normalized → 技能 → 报告`

## 统一入口

```bash
./bin/dragon.sh pre-market   # 盘前
./bin/dragon.sh intraday     # 盘中
./bin/dragon.sh post-close   # 盘后
./bin/dragon.sh event        # 事件触发
```

## 依赖

```bash
pip install requests pyyaml akshare jsonschema
```

## 推荐日常执行序列

1. 盘前 (08:45)：`./bin/dragon.sh pre-market`
2. 盘中 (多个时点)：`./bin/dragon.sh intraday`
3. 盘后 (16:30)：`./bin/dragon.sh post-close`
4. 事件触发 (随时)：`./bin/dragon.sh event`
5. 周/月汇总：手动整理

## 数据校验

```bash
python3 scripts/validate_data.py                    # 校验最新数据
python3 scripts/validate_data.py --date 2026-03-10   # 校验指定日期
```

## 故障排查

- 数据源不可用：检查网络，脚本会输出 provider_meta 状态
- schema 校验失败：检查 raw 数据格式，对照 data/schemas/*.json
- 港股数据缺失：确认腾讯行情是否支持该标的前缀
