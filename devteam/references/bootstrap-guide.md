# DevTeam 冷启动指南

适用于一个新项目刚接入 `devteam` 工作流、设计系统尚未稳定、或团队准备从需求直接切入多 Agent 协作的阶段。

## 冷启动目标

冷启动阶段的首要目标不是立刻编码，而是把 `系统 PRD -> 任务卡 -> 设计/方案 -> 实施` 这条链先跑通。

## 推荐顺序

1. 确认 `project.yaml.product.prd` 指向系统 PRD，且 PRD 至少具备范围、流程、模块、规则、NFR 与验收基线。
2. 用 `dev-pm` 基于 PRD 拆出第一批任务卡，并填写 `source_prd`、`prd_sections`、`business_goal`。
3. 对 UI 任务先进入 `wireframing`，确认页面结构和交互块。
4. 线框确认后进入 `visual_design`，补充 `visual_spec` 和 Figma 链接或高保真设计说明。
5. 由 `dev-architect` 将 PRD + 线框 + 视觉交付物转换为工程方案。
6. 仅当 `project.yaml.execution.readiness` 至少为 `implementation_ready` 时，才允许 `dev-coder`、`dev-reviewer`、`dev-tester`、`dev-devops` 进入执行态。
7. 由 `dev-reviewer`、`dev-tester` 分别做代码检查和设计对照验收；若测试阶段改动了代码或测试资产，必须回到 review。
8. 最后由 `dev-docwriter` 记录功能与设计交付说明。

## 冷启动检查清单

- [ ] `project.yaml` 已声明 PRD 是源输入
- [ ] 已有清晰的任务卡结构，且任务卡可追溯到 PRD
- [ ] UI 任务已标记 `ui_required: true`
- [ ] 已明确哪些任务需要线框、视觉说明、Figma
- [ ] 技术方案不会跳过已确认的设计资产
- [ ] `workspaces/<project>.md` 已创建或已有等价上下文快照
- [ ] 在 `planning_only` 阶段不会误触发编码/测试/部署
- [ ] Review / Testing 已包含视觉一致性检查
- [ ] 当前团队知道快速模式只适用于低复杂度、低设计依赖任务

## 备注

- 在冷启动阶段，优先先把流程跑顺，而不是一次性把所有项目脚手架和规范定义到极致。
- 如果 Figma MCP 当前只能读取不能生成，Designer 仍应先交付线框和视觉说明，再由人工或外部流程补齐 Figma 链接。
- 若一个任务既包含复杂后端能力又包含复杂界面，建议拆为多个任务，避免设计和实现相互阻塞。
