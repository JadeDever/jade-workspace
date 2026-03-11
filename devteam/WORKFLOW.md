# Dev Team Workflow

多 Agent 协作开发团队的通用工作流定义，服务于 openclaw 的 `devteam` 工作域。这里的重点是让 Orchestrator 能稳定调度角色、追踪状态、复用上下文，而不是直接替代具体项目开发。

## 角色

| 角色 | Skill | 职责 |
| ---- | ----- | ---- |
| PM | dev-pm | 从系统 PRD 和用户补充中拆解任务卡 |
| Designer | dev-designer | 线框、视觉说明、Figma 交付 |
| Architect | dev-architect | 技术方案设计、工程边界和风险评估 |
| Coder | dev-coder | 编码实现 |
| Reviewer | dev-reviewer | Code review、范围校验、设计一致性检查 |
| Tester | dev-tester | 功能测试、验收测试、视觉验收 |
| DevOps | dev-devops | CI/CD、preview、部署、基础设施 |
| Doc Writer | dev-docwriter | 技术文档、交付说明、变更记录 |

## 核心原则

1. 系统 PRD 是默认源输入，任务卡必须可追溯到 PRD。
2. 单任务严格串行推进，不跳阶段。
3. UI 任务必须先有结构化设计输入，再进入工程方案和编码。
4. 代码变更必须经过 review；测试阶段若新增或修改跟踪文件，必须重新 review。
5. 在 `planning_only` 阶段只允许做拆解、设计、方案与文档工作，不允许误触发编码、测试、部署。

## 任务状态机

```text
draft -> ready -> wireframing -> visual_design -> designing -> planned -> in_progress -> in_review -> testing -> documenting -> done
                    ^             |                           |           |
                    |             v                           v           v
                    +------ 设计打回/补充 ----------------> in_progress <- bug 打回
                                                               ^
                                                               |
                                     测试阶段若新增或修改跟踪文件，回到 in_review
```

对于不需要 UI 设计的任务，可直接走：

```text
draft -> ready -> designing -> planned -> in_progress -> in_review -> testing -> documenting -> done
```

| 状态 | 含义 | 下一步由谁驱动 |
| ---- | ---- | ------------- |
| draft | 任务卡已拆解，待 Jade/Orchestrator 确认是否进入执行队列 | Jade / Orchestrator |
| ready | 任务卡已确认，等待进入设计分支或技术方案阶段 | Orchestrator |
| wireframing | 正在产出线框图 | Designer |
| visual_design | 正在产出视觉说明或 Figma 交付物 | Designer |
| designing | 正在产出技术方案 | Architect |
| planned | 技术方案已完成，待进入执行 | Orchestrator |
| in_progress | 编码中 | Coder |
| in_review | 代码已提交，待 review | Reviewer |
| testing | review 通过，测试中 | Tester |
| documenting | 测试通过，补文档中 | Doc Writer |
| done | 全部完成 | - |

## PRD 入口规则

- `project.yaml.product.prd` 是系统级原始输入。
- `dev-pm` 创建或更新任务卡时，必须填写：
  - `source_prd`
  - `prd_sections`
  - `business_goal`
  - `scope_note`
- Architect、Reviewer、Tester 在执行时必须检查任务是否仍与这些 PRD 映射一致。

## 设计分支规则

- 当任务卡 `ui_required: true` 时，默认必须经过 `wireframing -> visual_design -> designing`。
- `wireframing` 用于确认信息架构、布局层级、关键交互。
- `visual_design` 用于沉淀可执行的视觉交付物，至少满足以下之一：
  - `visual_spec` 指向 `designs/VISUAL-DESIGN-NNN.md`
  - `figma` 指向精确 frame/node URL
- 若只有 Figma 没有文字说明，Designer 仍应补足关键视觉约束，避免 Architect/Coder只能看图猜。
- 只有视觉方案确认后，Architect 和 Coder 才进入后续阶段。

## 执行前置门槛

读取 `project.yaml.execution.readiness`：

- `planning_only`：允许 PM / Designer / Architect / Doc Writer；阻止 Coder / Reviewer / Tester / DevOps 的执行态工作。
- `implementation_ready`：允许进入编码、review、测试、CI 配置。
- `active`：允许完整流水线，包括部署准备。

若 `repo`、`workdir`、`stack.language` 或工作空间快照缺失，默认视为未达到 `implementation_ready`。

## 任务卡格式

文件路径：`tasks/TASK-<NNN>.md`

```yaml
---
id: TASK-001
title: "任务标题"
status: draft
priority: high
complexity: medium
project: eclab
source_prd: "devteam/references/eclab-prd.md"
prd_sections: []
business_goal: ""
scope_note: ""
ui_required: false
ops_required: false
preview_required: false
deploy_required: false
assignee: ""
wireframe: ""
visual_spec: ""
figma: ""
design: ""
branch: ""
review: ""
test: ""
workspace: "devteam/workspaces/eclab.md"
depends_on: []
created: 2026-03-10
updated: 2026-03-10
---
```

## 调度规则

### 1. 需求入口

用户提出需求或 PRD 被补充后，Orchestrator 调用 `dev-pm`，基于系统 PRD 生成或更新任务卡并标记为 `draft`。

### 2. 自动流转

1. `draft -> ready`：Jade 或 Orchestrator 确认任务可进入执行队列
2. `ready -> wireframing`：若 `ui_required: true`
3. `wireframing -> visual_design`：线框确认后由 Designer 产出视觉说明 / Figma
4. `ready / visual_design -> designing`：Architect 产出技术方案
5. `planned -> in_progress`：仅在 `implementation_ready` 及以上时由 Coder 实施
6. `in_progress -> in_review`：Coder 完成后交给 Reviewer
7. `in_review -> testing / in_progress`：Review 通过则测试，打回则回到开发
8. `testing -> documenting / in_review / in_progress`：
   - 测试通过且无新增跟踪文件：进入文档阶段
   - 测试通过但修改了测试/脚本/配置等跟踪文件：回到 `in_review`
   - 测试失败或发现 bug：回到 `in_progress`
9. `documenting -> done`：Doc Writer 完成后标记 done

### 3. DevOps 触发规则

- `ops_required: true`：Architect 完成后可触发 DevOps 补环境、CI、容器等能力。
- `preview_required: true`：优先在开发期准备 preview/演示环境，便于 Designer / Reviewer / Tester 验收。
- `deploy_required: true`：在测试通过后由 DevOps 先产出部署方案；真正执行部署必须等 Jade 确认。

### 4. 并行规则

- 无依赖关系的任务可以并行推进。
- 同一任务的 `线框 -> 视觉 -> 技术方案 -> 编码 -> Review -> 测试 -> 文档` 必须串行。
- DevOps 可与 Coding / Review 并行，但不能绕开任务主状态机。

### 5. 快速模式

- 仅适用于 `complexity: low` 且 `ui_required: false` 的小任务。
- 快速模式可跳过 Architect，直接 `ready -> in_progress`。
- 即便是快速模式，也必须保留 PRD 映射、Review、Testing 三个闭环。

## 文件约定

| 目录 | 内容 | 命名规则 |
| ---- | ---- | -------- |
| tasks/ | 任务卡 | `TASK-NNN.md` |
| wireframes/ | 线框方案 | `WIREFRAME-NNN.md` |
| designs/ | 视觉说明 | `VISUAL-DESIGN-NNN.md` |
| designs/ | 技术方案 | `DESIGN-NNN.md` |
| reviews/ | Review 记录 | `REVIEW-NNN.md` |
| tests/ | 测试报告 | `TEST-NNN.md` |
| workspaces/ | 项目工作空间快照 | `<project-name>.md` |

编号规则统一为：

- `TASK-NNN` 由 PM 全局递增。
- 派生工件复用同一个 `NNN`，即 `TASK-001` 对应 `WIREFRAME-001`、`VISUAL-DESIGN-001`、`DESIGN-001`、`REVIEW-001`、`TEST-001`。

## workspaces/ 目录

- 用于记录项目环境、入口、技术栈、活跃分支和已知阻塞。
- Architect 或 DevOps 在首次探索项目后创建/更新。
- 其他角色优先读取工作空间快照，避免每次全量探索项目。

## 与现有系统的关系

- `devteam/skills/` 负责角色行为。
- `WORKFLOW.md` 定义状态机和契约。
- `PLAYBOOK.md` 定义 Orchestrator 的执行动作。
- `references/design-flow-prompts.md` 提供标准提示结构。
- 任务状态全部通过文件持久化，不引入额外服务。

## 多项目支持

当前仍是单项目模式，但任务卡已经预留 `project` 字段，未来可扩展到多项目并行。

## 参考文件

- `PLAYBOOK.md`
- `tasks/TASK-TEMPLATE.md`
- `designs/DESIGN-TEMPLATE.md`
- `designs/VISUAL-DESIGN-TEMPLATE.md`
- `wireframes/WIREFRAME-TEMPLATE.md`
- `reviews/REVIEW-TEMPLATE.md`
- `tests/TEST-TEMPLATE.md`
- `workspaces/WORKSPACE-TEMPLATE.md`
- `references/design-flow-prompts.md`
- `references/bootstrap-guide.md`
