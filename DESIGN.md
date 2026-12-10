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

来源通过 `list_projects` 核对项目。Windows 漏项时按原生聊天绑定补查唯一登记根。两种情况都用 `create_thread` 创建 Local 聊天，默认将来源原名传给 `title`。创建结果未决时保留原收据。

接班首轮收到交接稿、预期目录和来源身份。按原生派发来源核对后，只向该来源调用 `set_thread_archived`，以原生回执确认归档。

## 交付与验证

完整的 `skills/agent-handoff/` 目录作为同一版本交付。源码、安装文件和桌面实测分别取证。验证命令见 [AGENTS.md](AGENTS.md#验证规则)，使用与验收见 [README](README.md) 和[项目蓝图](docs/blueprint.md)。
