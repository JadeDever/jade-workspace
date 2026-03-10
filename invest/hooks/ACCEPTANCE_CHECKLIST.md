# 验收清单

## 结构验收

- [x] 目录与文件齐全
- [x] 命名符合规范

## 配置验收

- [x] YAML 合法
- [x] 字段口径一致
- [x] 支持 market 字段（CN-A / HK）

## Schema 验收

- [x] 三个 schema 已创建
- [x] schema 支持 market 枚举
- [x] 放宽了 date-time 格式校验

## 数据源验收

- [x] providers.py 统一适配层
- [x] A 股双源交叉验证
- [x] 港股腾讯单源
- [x] 事件抓取覆盖 A 股 + 港股 + 宏观

## 技能验收

- [x] 5 个核心 skill 文件存在
- [x] market-brief 合并了盘中监控
- [x] risk-check 合并了交易预案
- [x] thesis-update 合并了事件影响评估
- [x] 所有 skill 已更新港股指引

## 报告验收

- [x] 盘前简报
- [x] 盘中监控摘要
- [x] 风险报告（含港股特有检查）
- [x] 交易预案
- [x] 收盘复盘

## 一致性验收

- [x] config/schema/skills/scripts 字段对齐
- [x] reports 输出路径一致
- [x] 统一入口 bin/dragon.sh
- [x] 统一工作流 hooks/WORKFLOW.md
