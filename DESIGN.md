# Agent Handoff / 任务交接设计

## 概要

来源与唯一接班共享同一已保存的 Local 项目。

```mermaid
flowchart LR
    S[原聊天整理交接稿] --> P[核对当前 Local 项目与工作目录]
    P --> C[创建一个接班聊天]
    C --> R[原聊天按实际收据报告并结束]
    C --> N[接班核对目录并确认收到交接稿]
    N --> F[核对来源与归档授权并归档]
    F --> R2[确认归档后自行决定下一步]
```

## 组件与接口

| 组件 | 职责 |
| --- | --- |
| [技能入口](skills/agent-handoff/SKILL.md) | 识别显式裸调用，组织交接稿，调用 Codex 原生工具，并提供接班提示 |
| [选择器配置](skills/agent-handoff/agents/openai.yaml) | 描述技能用途，保留显式调用 |
| [Windows 项目核验](skills/agent-handoff/scripts/verify_local_project.py) | 项目列表漏项时，只读比较当前原生项目 ID 的唯一登记根和实际工作目录 |
| [项目核验测试](tests/test_verify_local_project.py) | 以隔离数据验证登记缺失、冲突及匹配等情况 |

来源通过 `list_projects` 核对项目。当前 `list_threads` 的 `projectId` 筛选参数仅用于 ChatGPT 项目。补查 Codex 聊天时按真实主机和聊天 ID 匹配，标题或相同路径都无法单独确定来源。

Windows 漏项时，脚本只验证已知的原生 `projectId` 与登记根、实际 cwd 是否匹配。脚本返回的 `local` 仅描述本机登记，来源主机和聊天身份仍须取自原生元数据。

## 宿主接口与回执

本技能用 `create_thread` 在已核实的项目内新建 Local 聊天，交接稿作为首轮提示。`fork_thread` 的当前参数没有首轮提示和标题。桌面的 [Handoff](https://learn.chatgpt.com/docs/environments/git-worktrees) 用于在 Local 与 Worktree 间移动聊天和 Git 工作。

- 创建时默认传入原名 `title`。当前接口用 `model` 和 `thinking` 指定模型和思考强度，聊天元数据中的思考强度字段为 `reasoningEffort`。技能未自动复制来源配置。核验实际设置时以接班自身可读的元数据为准，缺项记为未知。可选项取决于[宿主和账户](https://learn.chatgpt.com/docs/models)。
- 创建指令、标识和状态分别取自原收据。来源只转达工具实际返回的指令，普通收据用文字报告。`clientThreadId` 用于对账，不能替代真实 `threadId`。结果未决时沿原记录核对，禁止重试创建。
- `wait_threads` 也会在需要处理时返回，判断首轮是否完成要看实际状态和接班报告。归档另查来源回执。
- 接班比对原生派发来源、交接稿中的来源 ID 和来源元数据，核实主机、目录、接班自身 ID 与本次授权。仅向已核实的来源调用 `set_thread_archived`。回执须能确认目标为该来源且 `archived=true`。接班随后报告实际进展、待命或阻塞。

## 交付与验证

完整的 `skills/agent-handoff/` 目录作为同一版本交付。源码、安装文件和桌面实测分别取证。验证命令见 [AGENTS.md](AGENTS.md#验证规则)，使用与验收见 [README](README.md) 和[项目蓝图](docs/blueprint.md)。
