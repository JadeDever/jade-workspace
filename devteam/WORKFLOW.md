# Dev Team Workflow

多 Agent 协作开发团队的工作流定义。

## 角色

| 角色 | Skill | 职责 |
|------|-------|------|
| PM | dev-pm | 需求拆解、任务卡管理 |
| Architect | dev-architect | 技术方案设计 |
| Coder | dev-coder | 编码实现（可并行） |
| Reviewer | dev-reviewer | Code review、质量把控 |
| Tester | dev-tester | 测试编写与执行 |
| DevOps | dev-devops | CI/CD、部署、基础设施 |
| Doc Writer | dev-docwriter | 技术文档、API 文档 |

## 任务状态机

```
draft → ready → designing → planned → in_progress → in_review → testing → documenting → done
                                          ↑              |           |
                                          └──── 打回 ────┘           |
                                          ↑                          |
                                          └────── Bug 打回 ──────────┘
```

| 状态 | 含义 | 下一步由谁驱动 |
|------|------|---------------|
| draft | 原始需求，待 PM 拆解 | PM |
| ready | 任务卡已完成，待架构设计 | Architect |
| designing | 架构师正在设计方案 | Architect |
| planned | 技术方案已完成，待开发 | Coder |
| in_progress | 编码中 | Coder |
| in_review | 代码已提交，待 review | Reviewer |
| testing | Review 通过，测试中 | Tester |
| documenting | 测试通过，补文档中 | Doc Writer |
| done | 全部完成 | — |

## 任务卡格式

文件路径：`tasks/TASK-<NNN>.md`

```yaml
---
id: TASK-001
title: "任务标题"
status: draft
priority: high       # critical | high | medium | low
assignee: ""         # pm | architect | coder | reviewer | tester | devops | docwriter
design: ""           # designs/DESIGN-001.md（architect 填写）
branch: ""           # feature/task-001-xxx（coder 填写）
review: ""           # reviews/REVIEW-001.md（reviewer 填写）
test: ""             # tests/TEST-001.md（tester 填写）
depends_on: []       # 依赖的其他 TASK id
created: 2026-03-10
updated: 2026-03-10
---

## 需求描述

（PM 填写）

## 验收条件（AC）

- [ ] AC 1
- [ ] AC 2

## 技术备注

（Architect/Coder 补充）
```

## 调度规则

### 1. 需求入口

用户对龙队说开发需求 → 龙队调用 `dev-pm` skill → 产出任务卡 → 状态设为 `ready`。

### 2. 自动流转

龙队作为 Orchestrator 负责推进：

1. **ready → designing**：调用 `dev-architect` skill 读取任务卡，产出技术方案
2. **planned → in_progress**：通过 `coding-agent` spawn Coder 在 git worktree 中编码
3. **in_progress → in_review**：Coder 完成后，spawn Reviewer 做 code review
4. **in_review → testing / in_progress**：Review 通过流转到 testing，打回回到 in_progress
5. **testing → documenting / in_progress**：测试通过流转到 documenting，有 bug 回到 in_progress
6. **documenting → done**：Doc Writer 完成后标记 done

### 3. 并行规则

- 无依赖关系的任务可以并行编码（每个任务一个 git worktree）
- Review 和 Testing 可以与其他任务的 Coding 并行
- 同一任务的 Coding → Review → Testing 必须串行

### 4. 人工介入点

以下节点需要 Jade 确认后才继续：

- **PM 产出任务卡后**：确认需求拆解是否正确
- **Architect 产出技术方案后**：确认技术方案是否合理
- **Review 发现重大问题时**：决定是打回还是接受
- **部署前**：确认是否执行部署

### 5. 快速模式

对于简单任务（PM 判断为 low complexity），可跳过 Architect 阶段，直接 ready → in_progress。

## project.yaml

每个项目需要一个 `project.yaml` 定义项目元信息，供所有 agent 读取：

```yaml
name: "project-name"
repo: "git@github.com:user/repo.git"
workdir: "/path/to/project"
stack:
  language: typescript
  framework: next.js
  testing: vitest
  ci: github-actions
conventions:
  branch_prefix: "feature/"
  commit_style: conventional  # conventional | gitmoji | freeform
  review_required: true
  test_required: true
  doc_required: true
```

## 文件约定

| 目录 | 内容 | 命名规则 |
|------|------|---------|
| tasks/ | 任务卡 | TASK-NNN.md |
| designs/ | 技术方案 | DESIGN-NNN.md |
| reviews/ | Review 记录 | REVIEW-NNN.md |
| tests/ | 测试报告 | TEST-NNN.md |

编号全局递增，跨类型不重复。

## 与现有系统的关系

- 开发团队 skills 放在 `devteam/skills/` 下，与投研 skills（`workspace/skills/`）隔离
- 编码工作复用 openclaw 内置的 `coding-agent` skill
- GitHub 操作复用 openclaw 内置的 `github` skill
- 任务状态通过文件管理，不引入外部依赖
