# 角色无关换届协议

状态：现行参考
更新触发：Codex 创建/归档能力、角色链、采用屏障或 profile 字段变化

## 协议边界

本协议替换任务承载者，不修改项目事实、合同、权限、状态或汇报链。先读取所选 profile：

- [L3 组织协调者](l3_coordinator.md)
- [L2 协调者](l2_coordinator.md)
- [L1 实施者](l1_implementer.md)
- [L1 审查者](l1_reviewer.md)

同一任务在 checkout、Worktree 或主机间移动应使用 `handoff_thread`；普通重命名、上下文压缩和阶段交接不使用本协议。

## 两阶段总览

| 阶段 | 允许动作 | 禁止越界 |
| --- | --- | --- |
| A：准备并采用 | preview、来源冻结、恢复包、创建一次、有界对账、目标采用 | 让旧任务退出恢复能力、提前切换未满足的路由 |
| B：提交切换 | 重新核门、切换唯一映射与活动路由、旧任务退役、验证恢复点 | 重建目标、扩大权限、丢弃未决证据 |

阶段 A 可以跨多个显式回合，但每个回合遇到 `PendingCreation` 或 `PendingAdoption` 都立即结束。阶段 B 只有在最终 task ref 和明确 `ADOPTED` 均存在后才开始。

## Preview 与来源冻结

Preview 必须记录：

- 稳定的 `rotation_id + profile + role`；
- 来源 task ref、当前唯一角色映射和来源是否置顶；
- 项目、真实 cwd、branch/HEAD、未提交/staged 现场或 `UNKNOWN`；
- 不变的合同、授权门、汇报链和 profile 必需的固定角色映射；
- 未决 `FAIL`、`Critical`、`Important`、blocker、决定和 `UNKNOWN`；
- 唯一主线恢复点与一个下一动作；
- 既有 `clientThreadId`、最终 task ref 或同用途候选。

Preview 完成后按 profile 取得来源冻结证据。冻结不是归档：来源任务仍可恢复，但不得继续 profile 禁止的派发、写入或审查动作。冻结后出现新动作时，当前换届失败并保留原映射。

## 阶段 A：准备并采用

### 创建一次

1. 先按 `rotation_id + role` 检查来源动作证据、最终 task ref、`clientThreadId` 和同用途候选。
2. 已有任何创建收据时只能进入 `recover`，不得再次创建。
3. 初始提示首部包含 `rotation_id`、profile、稳定角色、来源 task ref、采用回报接收者和完整入口层恢复包。
4. 创建返回 `clientThreadId` 时即记为 `PendingCreation` 并结束；不得因暂不可见而重试。

### 延迟创建有界对账

每次显式 `recover` 只取一次当前快照：

1. 读取来源创建收据；缺失收据但声称创建过时记为 `ReconciliationBlocked`。
2. 读取一次当前任务列表，以项目、标题、创建窗口缩小候选，但不得只凭标题绑定。
3. 只把 `rotation_id`、profile、角色、来源任务和项目全部精确匹配的唯一候选绑定为最终 task ref。
4. 无候选继续 `PendingCreation`；多个精确候选进入 `ReconciliationBlocked`；任一结果都结束本回合。

平台若提供 `clientThreadId → threadId` 官方映射，优先使用；不可观察字段保持 `UNKNOWN`。

### 采用

目标任务先读恢复包，再 fresh 验证机器锚点和漂移项。只有 profile 的必需字段、来源冻结、真实现场、汇报链、未决证据和主线恢复点一致，才向 profile 指定的采用接收者回报 `ADOPTED`；否则回报精确 `BLOCKED`。回报后结束，不继续主线、不等待。

只有 `clientThreadId`、空 turn、标题正确、能读文件或任务显示 completed 都不等于采用。

## 阶段 B：提交清单

阶段 B 必须同时验证，缺一项即不完整：

1. 目标有唯一最终 task ref，且明确 `ADOPTED`。
2. 唯一角色映射已切到目标，不存在双持有者。
3. 来源冻结后没有 profile 禁止的新动作。
4. 来源任务已取消置顶；若原本未置顶，以 fresh 证据证明。
5. 来源任务已按项目约定改为退役名称，并保留可追溯角色与 `rotation_id`。
6. 来源任务已归档；“已归档但仍置顶”仍是不完整切换。
7. 活动 inbound/outbound 路由与 profile 一致；L1 成果链仍是“实施者 → 固定审查者 → L2”，L3 路由仍只连接七个 L2 与用户。
8. 未决证据、决定、授权门和 `UNKNOWN` 已作为引用继承；每项 finding 使用稳定 `finding_id + evidence_ref`，新 `PASS` 只有逐项给出 `closure_evidence_ref` 才能关闭旧 `FAIL/Important`。
9. 唯一主线恢复点可定位，目标知道一个下一动作和停止点。

若映射或路由已切换而后续退役动作失败，应在原授权允许时回退到来源映射与原路由；不能安全回退时立即报告 blocker，不把部分提交标为成功。

## 阶段 B 后：一次性激活

阶段 A 的目标在回报 `ADOPTED` 后必须结束，不执行主线。本次换届控制者是持有明确换届授权并执行阶段 B 的用户、上级 L2或协调任务，不是已退役来源，也不是等待激活的目标。阶段 B 九项清单全部成立后，控制者才向新目标发送一个逻辑上唯一的 `CUTOVER_COMMITTED`，记录发送收据，然后结束，不等待。

激活包必须包含：

- `rotation_id`、profile 和新角色映射；
- 已生效的 inbound/outbound 路由；
- `resume_mode`、`resume_authority_ref`；
- `decision_identity`（仅 `decision_required` 时必填，否则为 `N/A`）；
- `next_action`、`next_action_recipient`、`next_stop_point`；
- 恢复包引用。

| resume mode | 使用条件 | 目标行为 |
| --- | --- | --- |
| `auto_resume` | 既有 `authority_scope` 明确覆盖下一动作，且没有新权限门、身份漂移或 blocker | 执行或派发唯一下一动作一次，到停止点结束 |
| `standby` | 阶段 B 完整，但没有活动主线、待决定项或 blocker | 只确认激活并结束；不执行、不派发、不生成审批卡或 blocker 报告 |
| `decision_required` | 存在一个可定位的未决用户决定或里程碑授权门 | 引用该 `decision_identity`，只形成一张里程碑审批卡，不执行主线 |
| `blocked` | 有精确 blocker、身份冲突或不可恢复差异 | 只报告 blocker，不执行主线 |

换届授权不构成 `resume_authority_ref`。若 authority 不足却标为 `auto_resume`，目标必须拒绝自动恢复并返回 `BLOCKED`。

四个 profile 共用同一模式选择门：有活动主线且既有授权足够才用 `auto_resume`；无活动主线、无待决定项、无 blocker 才用 `standby`；有真实待决定项才用 `decision_required`；有精确 blocker 才用 `blocked`。不得新增 `idle`，也不得用空 `decision_required` 制造用户交互。L3 的 `auto_resume` 还必须保证唯一下一接收者是对应 L2；需要用户决定时接收者只能是用户。

激活 identity 为 `rotation_id + profile + new_role_mapping`。同一 identity 的重复传输只确认已处理，不重复激活、派发、生成审批卡、standby 确认或 blocker 报告。控制者成功发送后不得再次发送；传输结果不确定时，后续显式 `recover` 只能重放同一 identity。

阶段 B 未完整、仍在回滚、来源仍置顶或未归档时禁止发送激活包。发送失败或结果不确定时保持 `PendingActivation`，不得要求用户重复说明主线。

## L3 组织协调边界

L3 使用相同的阶段 A/阶段 B、`rotation_id` 幂等和 no-wait 规则，但不获得项目实施或验收权限：

```text
七个 L2 ──依赖/冲突/决定请求──> L3
用户 ──组织决定/授权──> L3
L3 ──协调方向──> 对应 L2
L3 ──里程碑审批卡──> 用户
```

L3 直接派发或联系 L1、验收项目 Output、把 L2 `Reported` 提升为项目 `Accepted/Ready`、替 L2决定项目容量，或替用户批准跨部门优先级、组织级容量及高风险/不可逆动作，均为协议失败。

L3 阶段 B 除共用九项清单外，还必须同时验证：新 L3 唯一置顶；旧 L3取消置顶、退役改名并归档；七个 L2 唯一映射和双向路由完整；用户决定门、跨部门事项、候选优先级及已关闭/未关闭 findings 未丢失。

## L2/L1 成果链

L2 可以直接指派两个 L1，但结果只沿固定链路上行：

```text
L2 ──指派──> L1 实施者
L2 ──指派──> L1 固定独立审查者
L1 实施者 ──Report/Packet──> L1 固定独立审查者
L1 固定独立审查者 ──Review 汇总──> L2
```

实施者直接向 L2/用户汇报、审查者直接指挥实施者，或在新 reviewer `ADOPTED` 前切换实施者汇报目标，均为协议失败。

## 双 L1 轮换

默认只轮换一个角色。两个 L1 都必须轮换时使用同一父 `rotation_id`、按角色保存独立收据，并执行两个顺序事务：

1. 先轮换 reviewer：新 reviewer `ADOPTED` 后，切换实施者汇报路由，完成旧 reviewer 取消置顶、退役改名和归档。
2. 再轮换 implementer：新实施者采用时固定 reviewer 已是新 reviewer；完成后验证最终链路“新实施者 → 新 reviewer → 原 L2”。

任一步失败都停止，不继续下一角色。不得在同一事务中同时轮换 L2、reviewer 和 implementer。

## 失败与恢复

| 情况 | 处理 |
| --- | --- |
| 来源冻结后仍产生新动作 | `Blocked`；保持原映射，重新选择一致恢复点 |
| 只有 `clientThreadId` | `PendingCreation`；不得完成相关映射或路由切换 |
| 无明确采用回报 | `PendingAdoption`；不切换、不重建 |
| 未提交现场对目标不可见 | implementer `BLOCKED`；保留来源写入现场 |
| reviewer 路由提前切换 | 回退原 reviewer 路由，保持旧 reviewer 可用 |
| 新 PASS 缺少逐项 `closure_evidence_ref` | 对应 finding 保持有效并进入恢复包 |
| 来源已归档但仍置顶 | `CommitIncomplete`；不得报告成功 |
| 没有唯一主线恢复点 | `CommitIncomplete`；保留来源与现有路由 |
| L3 七个 L2 任一路由缺失 | `CommitIncomplete`；不得激活新 L3 |
| L3 丢失未决用户决定或跨部门事项 | `CommitIncomplete`；保留来源 L3 与原路由 |
| 无活动主线、无待决定项或 blocker 却未用 `standby` | `Blocked`；修正激活包，不制造审批卡 |
| `decision_required` 缺少匹配的 `decision_identity` | `Blocked`；保留原决定门，不生成空审批卡 |
| 多个精确候选 | `ReconciliationBlocked`；不得自动选主或清理 |
| ADOPTED 但未收到 cutover | `ReadyToCommit`；目标不得恢复主线 |
| cutover 完整但激活包未确认送达 | `PendingActivation`；后续只可重放同一 identity |

再次执行始终使用原 `rotation_id` 对账，不从头创建。

## 注意力预算

恢复包是入口，权威对象是裁决层。默认 fresh 验证 task ref、cwd/branch/HEAD、diff/staged、Packet identity、角色映射、路由和未决证据；只有出现冲突、版本漂移或引用失效时才全文下钻对应治理合同。此预算不允许跳过 profile 必需字段，也不允许把旧摘要当作当前事实。

## 最小状态

| 状态 | 含义 |
| --- | --- |
| `PreviewOnly` | 只有预览，没有执行授权或来源冻结证据 |
| `PendingCreation` | 已创建一次，只有 `clientThreadId` |
| `PendingAdoption` | 有最终 task ref，尚无明确采用回报 |
| `Blocked` | profile、现场、路由或冻结门失败 |
| `ReconciliationBlocked` | 收据/候选无法唯一对账 |
| `ReadyToCommit` | 目标已采用，阶段 B 尚未完成 |
| `CommitIncomplete` | 阶段 B 至少一项未满足 |
| `PendingActivation` | 阶段 B 已完成，激活包尚未确认处理 |
| `Reported` | 激活 identity 已处理，包括无副作用 standby 确认；仍不等于 `Accepted` |
