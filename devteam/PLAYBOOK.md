# DevTeam Orchestrator Playbook

这是一份给 Orchestrator 使用的标准执行手册，用于把 `devteam` 的角色、状态机和模板真正串起来。

## 目标

- 让 Orchestrator 在面对新需求时有稳定的分派顺序
- 降低多 Agent 协作时的遗漏和阶段跳跃
- 明确哪些步骤可以自动推进，哪些步骤必须等 Jade 确认

## 核心原则

1. 先读 `project.yaml` 与系统 PRD，再拆任务，不从自然语言直接跳到编码。
2. 有界面的任务先做线框，再做视觉说明/Figma，再做技术方案。
3. 技术方案负责工程落地，不替代设计。
4. 同一任务串行，不同任务按依赖并行。
5. `planning_only` 阶段不触发编码、review、测试、部署。
6. 测试阶段若新增或修改跟踪文件，必须重新 review。

## 启动检查

每次进入 `devteam` 调度前，按顺序检查：

1. `devteam/project.yaml`
2. `project.yaml.product.prd`
3. `devteam/workspaces/<project>.md`（若存在）
4. `devteam/tasks/` 中相关任务卡

如果 `project.yaml.execution.readiness` 为 `planning_only`，本次只允许：

- PM
- Designer
- Architect
- Doc Writer

## 标准入口流程

### 场景 A：收到一个全新需求

1. 读取系统 PRD 与项目配置
2. 调用 `dev-pm`
3. 产出或更新任务卡
4. 确认任务卡已填写 `source_prd`、`prd_sections`、`business_goal`
5. 让 Jade 确认哪些任务从 `draft` 进入 `ready`
6. 按任务判断是否走 UI 分支或 DevOps 分支

### 场景 B：收到一个现有任务继续推进请求

1. 读取任务卡
2. 看 `status`
3. 看 `ui_required`
4. 看 `wireframe` / `visual_spec` / `figma` / `design` 是否已齐备
5. 看 `ops_required` / `preview_required` / `deploy_required`
6. 只推进当前任务缺失的下一阶段，不跳阶段

## 阶段分派表

| 当前状态 | 条件 | 下一步 | 调用角色 |
| ---- | ---- | ---- | ---- |
| `draft` | 已拆解，待确认 | 等 Jade 确认是否进入执行队列 | Orchestrator |
| `ready` | `ui_required: true` | 进入线框阶段 | Designer |
| `ready` | `ui_required: false` | 进入技术方案阶段 | Architect |
| `wireframing` | 线框待产出/待修订 | 输出或修订线框 | Designer |
| `visual_design` | 线框已确认 | 输出视觉说明并补充 Figma | Designer |
| `designing` | 设计资产已齐 | 输出工程方案 | Architect |
| `planned` | 方案已确认且 readiness >= implementation_ready | 开始实现 | Coder |
| `in_review` | 代码已完成 | 审查代码和设计一致性 | Reviewer |
| `testing` | Review 已通过 | 执行功能和视觉验收 | Tester |
| `documenting` | 测试已通过 | 补文档和交付说明 | Doc Writer |

## 决策规则

### 1. 是否需要 Designer

满足任一条件即可认为 `ui_required: true`：

- 页面、组件、布局、导航、表单、卡片、仪表盘、交互流程
- 明确提到“设计稿”“原型”“线框图”“视觉稿”“Figma”
- 要求响应式、视觉优化、交互优化、样式统一

否则可视为 `ui_required: false`。

### 2. 是否需要 DevOps

满足任一条件即可考虑打开对应字段：

- 需要 CI、Docker、基础设施、环境配置
- 需要 preview 环境做 UI 验收
- 需要部署方案或上线准备

### 3. 是否允许跳过线框

仅在以下情况允许：

- Jade 明确说跳过
- 任务只是在已有 Figma 节点上做极小改动
- 任务本质不是设计任务，只是文案、配置、逻辑修复

### 4. 是否允许快速模式

必须同时满足：

- `complexity: low`
- `ui_required: false`
- 依赖少
- 范围小
- 不需要额外设计或架构决策

### 5. 是否允许进入执行态

必须同时满足：

- `project.yaml.execution.readiness` 至少是 `implementation_ready`
- `workdir` 已明确
- 技术栈关键字段已明确
- 若项目已有代码，工作空间快照已存在或已有等价上下文

## 串行与并行

### 单任务内必须串行

```text
PM -> Designer -> Architect -> Coder -> Reviewer -> Tester -> Doc Writer
```

其中 `Designer` 只在 `ui_required: true` 时出现。

### 多任务可并行

可并行的典型组合：

- 多个互不依赖的 `wireframing`
- 一个任务在 `coding`，另一个任务在 `review`
- 一个任务在 `testing`，另一个任务在 `designing`
- DevOps 为一个任务准备 preview，同时另一个任务在 coding

不应并行的情况：

- 同一任务同时 `wireframing` 和 `coding`
- 同一任务跳过 `visual_design` 直接做前端实现
- 同一任务在 `review` 未结束时继续大范围重构

## 阶段输入检查表

### 调用 Designer 前

- [ ] 任务卡已存在
- [ ] `ui_required: true`
- [ ] 已有 PRD 映射
- [ ] 页面目标或交互目标清楚

### 调用 Architect 前

- [ ] 任务卡已存在
- [ ] 若为 UI 任务，线框已确认
- [ ] 至少有 `visual_spec` 或精确 Figma 节点
- [ ] PRD 关联章节清楚

### 调用 Coder 前

- [ ] 技术方案已完成
- [ ] 若为 UI 任务，已有线框和 `visual_spec` / Figma
- [ ] 分支命名和项目约定已明确
- [ ] 项目已达到 `implementation_ready`

### 调用 Reviewer 前

- [ ] 代码已完成
- [ ] 变更范围可审查
- [ ] 对 UI 任务，Reviewer 能访问线框 / Visual Spec / Figma / 技术方案

### 调用 Tester 前

- [ ] Review 已通过或问题已修复
- [ ] 测试范围清楚
- [ ] 对 UI 任务，测试依据包含 Visual Spec / Figma / 线框

## 标准上下文包

Orchestrator 给各角色时，尽量保持统一上下文结构：

```text
任务卡：
- id
- title
- status
- priority
- complexity
- source_prd
- prd_sections
- business_goal
- ui_required

输入资产：
- workspace
- wireframe
- visual_spec
- figma
- design
- review
- test

目标：
- 当前阶段要完成什么

约束：
- 不允许越过的边界
- 需要 Jade 确认的点
```

## 推荐提示结构

### 给 PM

- 系统 PRD 或其相关章节
- 需求原文补充
- 现有任务上下文
- 是否希望拆成前后端 / 设计 / 基础设施任务

### 给 Designer

- 任务卡
- PRD 相关章节
- 目标用户与使用场景
- 现有品牌或视觉约束
- 输出要求：线框 or 视觉说明/Figma

### 给 Architect

- 任务卡
- 工作空间快照
- PRD 相关章节
- 线框
- 视觉说明
- Figma
- 项目结构与现有组件
- 输出要求：`DESIGN-<NNN>.md`

### 给 Coder

- 任务卡
- 工作空间快照
- 技术方案
- 线框 / Visual Spec / Figma
- 项目约定
- 明确“不超 AC”

### 给 Reviewer

- 任务卡
- PRD 映射
- 技术方案
- diff / branch
- 线框 / Visual Spec / Figma
- 审查重点

### 给 Tester

- 任务卡
- PRD 映射
- 技术方案
- 测试建议
- 线框 / Visual Spec / Figma
- 输出要求：`TEST-<NNN>.md`

## 两条标准路径

### 非 UI 任务

```text
需求 -> PM -> Jade确认 -> Architect -> Jade确认 -> Coder -> Reviewer -> Tester -> Doc Writer
```

### UI 任务

```text
需求 -> PM -> Jade确认 -> Designer(线框) -> Jade确认 -> Designer(视觉说明/Figma) -> Jade确认 -> Architect -> Jade确认 -> Coder -> Reviewer -> Tester -> Doc Writer
```

## 异常处理

### 设计资产不足

- Coder 不应自己补完整视觉稿
- 应回退给 Designer 或 Orchestrator

### 技术方案与设计冲突

- Architect 先记录冲突点
- 若只是小实现偏差，可在方案中说明
- 若影响体验或范围，暂停并请 Jade 决策

### Review 发现重大偏离设计

- 直接 `REQUEST_CHANGES`
- 明确标记为设计一致性问题，而不是模糊地写成“样式优化”

### 测试发现视觉问题

- 记录为 bug 或 fail
- 回到 `in_progress`

### 测试阶段修改了文件

- 若 Tester 新增或修改了测试、脚本、配置等跟踪文件，状态回到 `in_review`
- Reviewer 需要重新确认这些新增改动不会引入问题

## 配套文件

- `WORKFLOW.md`
- `tasks/TASK-TEMPLATE.md`
- `designs/VISUAL-DESIGN-TEMPLATE.md`
- `wireframes/WIREFRAME-TEMPLATE.md`
- `references/design-flow-prompts.md`
- `references/bootstrap-guide.md`

## 执行模型

Orchestrator 在 Cursor 环境下有三种调度方式，按任务复杂度选择：

### 方式 A：直接执行

适用于 PM 拆任务、Designer 线框、DocWriter 补文档等文件读写型角色。

### 方式 B：Task subagent

适用于 Architect 设计方案、Reviewer 做 code review、复杂设计方案等需要深度分析的角色。

### 方式 C：Shell 调用外部 coding agent

适用于 Coder 编码、Tester 写测试、DevOps 写配置等需要在项目仓库中操作的角色。

### 方式选择矩阵

| 角色 | 默认方式 | 备注 |
| ---- | -------- | ---- |
| PM | A | 文件读写为主，直接执行 |
| Designer | A/B | 线框直接执行；复杂视觉方案用 subagent + `ui-ux-pro-max` |
| Architect | B | 需要深度分析项目代码 |
| Coder | C | 必须在项目 worktree 中操作 |
| Reviewer | B | 需要读取 diff 并产出分析 |
| Tester | C | 在 worktree 中编写和执行测试 |
| DevOps | B/C | 配置分析用 B；脚本执行用 C |
| DocWriter | A | 文件读写为主 |

## 上下文组装规范

每次调度角色时，按以下结构组装上下文，确保信息完整且不冗余：

```text
## 角色指令
<SKILL.md 的核心工作流程和约束，不需要完整复制，提取关键规则即可>

## 任务上下文
- 任务卡：<TASK-NNN 的完整 frontmatter + 需求描述 + AC>
- 项目配置：<project.yaml 的技术栈和约定>

## 输入资产（按当前阶段选择性附加）
- PRD 相关章节：<仅与本任务相关的部分>
- 工作空间快照：<workspaces/<project>.md>
- 线框：<WIREFRAME-NNN 内容>
- 视觉说明：<VISUAL-DESIGN-NNN 内容>
- Figma：<链接>
- 技术方案：<DESIGN-NNN 内容>
- Review 记录：<仅打回修复时需要>

## 输出要求
- 产出什么文件、写到哪里
- 完成后需要更新任务卡的哪些字段
```

### 上下文裁剪原则

- 只附加当前角色需要的资产，不要把所有历史资产全塞进去
- PRD 仅摘取与本任务相关的章节，不要整份 PRD
- 优先读 `workspaces/<project>.md`，再决定是否补充项目代码探索
- 历史 Review/Test 记录仅在打回修复时附加

## Session 间状态衔接

任务状态持久化在文件系统中，跨 session 无状态丢失。Orchestrator 每次启动时：

1. 读取 `devteam/tasks/` 下所有任务卡
2. 按 `status` 字段重建当前看板
3. 找到所有非 `done` / `draft` 的任务，确认其阻塞原因
4. 若有 `in_progress` 任务，检查 worktree 是否存在、分支是否已推送
5. 继续推进

### 状态自检命令

```bash
# 快速查看所有任务状态
rg "^status:" devteam/tasks/ | sort

# 检查 worktree 存活情况
ls /tmp/devteam-TASK-* 2>/dev/null

# 检查分支推送状态
cd <project.workdir> && git branch -r | rg "feature/task"
```

### 异常恢复

| 场景 | 处理 |
| ---- | ---- |
| 任务状态为 `in_progress` 但 worktree 不存在 | 重新创建 worktree，恢复分支，继续编码 |
| 任务状态为 `in_review` 但无 REVIEW 文件 | 重新调用 Reviewer |
| 任务状态为 `testing` 但无 TEST 文件 | 重新调用 Tester |
| 分支已推送但任务状态未更新 | 检查代码，更新状态到应有阶段 |

## 使用建议

- `WORKFLOW.md` 负责定义规则和状态机
- `PLAYBOOK.md` 负责定义执行动作和调度方式
- `design-flow-prompts.md` 负责提供可直接发送给 agent 的提示词模板
- `designs/DESIGN-TEMPLATE.md` 负责技术方案输出格式
- `designs/VISUAL-DESIGN-TEMPLATE.md` 负责视觉交付物输出格式

这些文件配合后，Orchestrator 才真正具备稳定的多 Agent 调度能力。
