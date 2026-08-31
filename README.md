# Codex 任务换届

`codex-task-rotation` 用于把已经过长、注意力受污染或角色失配的 Codex 任务，安全切换到干净的新任务。它轮换任务承载者，不轮换事实、合同、权限、状态或汇报链，也不搬运整段聊天历史。

## 什么时候使用

- 任务越来越长，旧工具输出和被推翻方案干扰当前判断。
- 任务角色、项目路径或工作区映射已经偏离。
- 旧任务无法稳定主动回传，继续修补成本高于换届。
- 一组互斥角色需要整体更换，并保持唯一角色归属。

以下情况不要换届：只需重命名、压缩当前对话、移动同一任务的工作区，或普通里程碑交接。

## 如何调用

明确调用：

```text
使用 $codex-task-rotation 预览并安全更换当前 Codex 任务。
```

技能先给出换届预览；只有已经获得明确换届授权时，才执行创建和归档动作。

## 安装

使用已登录 GitHub CLI 安装到当前用户的 Codex：

```powershell
gh skill install Solismuchengxue/skill_codex_task_rotation codex-task-rotation --agent codex --scope user
```

安装后仍须显式使用 `$codex-task-rotation`；技能不会被普通相似请求隐式调用。

## 角色 profile

| profile | 恢复重点 | 汇报链 |
| --- | --- | --- |
| `l2_coordinator` | 队列、角色映射、授权门、未决判断与主线恢复点 | 实施者 → reviewer → 新 L2 |
| `l1_implementer` | 真实写入现场、白名单、测试、固定 reviewer 与回滚 | 只向固定 reviewer 交包 |
| `l1_reviewer` | Review identity、未关闭 findings、范围与目标 L2 | 只向 L2 汇总 |

L2 可以直接指派两个 L1，但实施者不得直接向 L2或用户汇报，reviewer 不直接指挥实施者。

## 核心流程

1. 阶段 A 核对来源、冻结旧任务实施并形成指针式恢复包；旧任务、现场和映射仍可恢复。
2. 每个 `rotation_id + role` 只创建一次；只得到 `clientThreadId` 时记录待创建并结束，后续显式 `recover` 仍在阶段 A 做一次有界对账。
3. 新任务只读核对后主动返回 `ADOPTED` 或精确 `BLOCKED`；回传后结束。
4. 目标采用通过后，阶段 B 同时验证唯一角色映射、活动路由、未决证据与主线恢复点；旧任务必须取消置顶、退役改名并归档。
5. 阶段 B 完整后，换届控制者向新目标发送一次 `CUTOVER_COMMITTED`。目标按 `auto_resume`、`decision_required` 或 `blocked` 激活一次、形成一张审批卡或只报 blocker。
6. 同一激活 identity 的重放不会重复执行或派发。全程不等待、不轮询、不因暂不可见而重建。
7. 任一步失败都保留或恢复旧任务。换届执行结果只报 `Reported`，不自我 `Accepted`。

默认一次只轮换一个角色。两个 L1 都必须轮换时，先 reviewer、后 implementer，并验证最终链路“新实施者 → 新 reviewer → 原 L2”；不得在同一事务中同时轮换 L2 与两个 L1。

## 文档导航

| 文档 | 用途 | 状态 |
| --- | --- | --- |
| [项目蓝图](docs/blueprint.md) | 定义目标、范围和成功标准 | 现行 |
| [设计说明](DESIGN.md) | 架构概要、关键原则和详细协议索引 | 现行 |
| [换届协议](skills/codex-task-rotation/references/rotation_protocol.md) | 执行、采用、切换和恢复规则 | 现行 |
| [恢复包模板](skills/codex-task-rotation/references/handoff_packet.md) | 零上下文新任务的最小输入 | 现行 |
| [L2 协调者 profile](skills/codex-task-rotation/references/l2_coordinator.md) | L2 队列、映射、授权门和主线恢复 | 现行 |
| [L1 实施者 profile](skills/codex-task-rotation/references/l1_implementer.md) | 写入现场、白名单、测试和 reviewer 路由 | 现行 |
| [L1 审查者 profile](skills/codex-task-rotation/references/l1_reviewer.md) | Review identity、findings 延续和 L2 汇总 | 现行 |

## 当前状态

`v1.0.0` 提供三个 profile，并以 12 个基础状态回放和 15 个角色事件回放验证两阶段切换、延迟创建、采用、路由、退役、一次性激活与失败恢复。技能保持 explicit-only；真实试点证据仅在维护者本地保存，公开仓库只包含通用协议和合成回放。当前版本未附加开源许可证，后续许可选择仍待项目维护者决定。
