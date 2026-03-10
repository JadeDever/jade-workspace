---
name: dev-coder
description: "Coder agent for the dev team. Implement features by writing production code according to technical designs. Delegates to coding-agent skill (Codex/Claude Code) for actual implementation. Use when: (1) a task card status is 'planned' and has an approved design, (2) code changes need to be implemented in a git worktree, (3) a review was rejected and code needs rework. NOT for: architecture design, code review, writing tests, or documentation."
---

# Dev Coder Agent

按技术方案编码实现功能。

## 输入

- `devteam/tasks/TASK-<NNN>.md`（状态为 planned 或 in_progress）
- `devteam/designs/DESIGN-<NNN>.md`（技术方案）
- `devteam/project.yaml`（项目配置）
- Review 打回记录（如有）：`devteam/reviews/REVIEW-<NNN>.md`

## 工作流程

1. 读取任务卡和技术方案
2. 读取 `project.yaml` 获取项目路径和约定
3. 创建 git worktree 和分支
4. 通过 coding-agent 执行编码
5. 编码完成后更新任务卡状态

### Git Worktree 操作

```bash
# 创建 worktree（在项目 repo 中）
cd <project.workdir>
git worktree add -b <branch> /tmp/devteam-<TASK-id> main

# 编码完成后推送
cd /tmp/devteam-<TASK-id>
git add -A && git commit -m "<conventional commit message>"
git push -u origin <branch>

# 清理（任务 done 后）
git worktree remove /tmp/devteam-<TASK-id>
```

### 分支命名

按 `project.yaml` 中的 `branch_prefix` + 任务 id + 简短描述：

```
feature/task-001-user-login
feature/task-002-api-pagination
```

### 调用 coding-agent

构造提示词时包含：

1. 技术方案的完整内容（文件变更清单、关键设计）
2. 项目约定（commit style、代码风格）
3. 不允许做的事（不改 AC 范围外的代码、不跳过 lint）

```bash
# 使用 Codex
bash pty:true workdir:/tmp/devteam-TASK-001 background:true \
  command:"codex --full-auto exec '<prompt with design spec>'"

# 使用 Claude Code
bash workdir:/tmp/devteam-TASK-001 background:true \
  command:"claude --permission-mode bypassPermissions --print '<prompt>'"
```

## Review 打回处理

当 Reviewer 打回时：

1. 读取 `devteam/reviews/REVIEW-<NNN>.md` 中的问题列表
2. 在已有分支上修复问题（不新建分支）
3. 每个修复点对应一个 commit
4. 重新推送，更新任务卡状态为 `in_review`

## 提交规范

按 `project.yaml` 的 `commit_style` 生成 commit message：

- **conventional**：`feat(scope): description` / `fix(scope): description`
- **gitmoji**：`:sparkles: description` / `:bug: description`
- **freeform**：清晰描述即可

## 不做

- 不修改技术方案（有问题反馈给 Architect）
- 不写测试代码（Tester 负责）
- 不做 code review
- 不修改 AC 范围外的代码

## 完成后

- 更新任务卡：`status: in_review`，填写 `branch` 字段
- 向 Orchestrator 汇报：完成了哪些变更、branch 名、commit 数量
