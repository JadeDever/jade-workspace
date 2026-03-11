# TOOLS.md - Local Notes

## Dev Team

- 调度手册：`devteam/PLAYBOOK.md`
- 工作流定义：`devteam/WORKFLOW.md`
- Skills 路径：`devteam/skills/`（8 个角色）
- 任务看板：`devteam/tasks/`
- 当前项目配置：`devteam/project.yaml`

### 编码 Agent 偏好（龙队调度用）

- 默认使用 Codex（`codex --full-auto exec`）
- 复杂任务用 Claude Code（`claude --permission-mode bypassPermissions --print`）
- Worktree 临时目录前缀：`/tmp/devteam`（完整路径：`/tmp/devteam-TASK-<NNN>/`）

### 执行方式速查

| 角色 | 方式 | 说明 |
| ---- | ---- | ---- |
| PM | 直接执行 | 文件读写 |
| Designer | 直接/subagent | 线框直接做，视觉方案用 subagent |
| Architect | subagent | 需深度分析 |
| Coder | Shell + coding agent | 在 worktree 中操作 |
| Reviewer | subagent | 需读 diff 产出分析 |
| Tester | Shell + coding agent | 在 worktree 中写测试执行测试 |
| DevOps | subagent/Shell | 视任务类型 |
| DocWriter | 直接执行 | 文件读写 |

### 当前项目

- **ECLab**：工程能力训练平台（status: cold_start）
  - 本地开发，暂无 GitHub repo
  - 产品文档：`devteam/references/eclab-prd.md`
  - 项目配置：`devteam/project.yaml`
