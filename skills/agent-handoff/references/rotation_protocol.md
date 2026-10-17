# Agent Handoff / 任务交接协议

状态：现行协议
更新触发：任务创建、采用、切换、激活或恢复语义变化

## 适用边界

本协议替换承担同一外部 `role_id` 的 Codex 任务。它不定义组织结构，不创建角色权限，也不把历史标题或旧 profile 解释为现行合同。

开始前必须取得 [外部角色合同](role_contract.md)，并使用 [恢复包](handoff_packet.md)记录合同和现场。仅移动同一任务的工作环境时使用 `handoff_thread`；普通重命名、上下文压缩或阶段交接不使用本协议。

## 两阶段

| 阶段 | 允许动作 | 停止点 |
| --- | --- | --- |
| A：准备与采用 | preview、来源冻结、恢复包、创建一次、有界对账、目标采用 | `PendingCreation`、`PendingAdoption`、`ADOPTED` 或 `BLOCKED` 后结束 |
| B：提交切换 | 重新核门、切换唯一映射与合同路由、退役来源、验证恢复点 | 全部门禁成立后发送一次 `CUTOVER_COMMITTED` 并结束 |

默认一次只轮换一个 `role_id`。多个角色分别建立独立 `rotation_id` 和恢复包；不得用一次事务推断或同时改写多个角色合同。

## Preview 与来源冻结

Preview 必须记录：

- `rotation_id + role_id + role_contract_ref`；
- 来源 task ref、当前唯一映射和实际置顶状态；
- 项目、cwd、branch/HEAD、diff/staged 或 `UNKNOWN`；
- 采用回报接收者、权限引用、切换前后完整路由；
- 未决 finding、blocker、决定和 `UNKNOWN`；
- 唯一主线恢复点、下一动作、下一接收者和停止点；
- 既有创建收据、最终 task ref 或同用途候选。

随后冻结来源角色。冻结不等于归档：来源继续作为当前角色持有者和恢复锚点，但停止执行合同中会改变事实、路由、决定或现场的动作。冻结后出现这类新动作时，本次换届失败并保留原映射。

## 阶段 A

### 创建一次

1. 先按 `rotation_id + role_id` 检查来源动作证据、最终 task ref、`clientThreadId` 和同用途候选。
2. 已有创建收据时只能进入 `recover`，不得再次创建。
3. 初始提示包含稳定身份、来源 task、采用接收者和完整入口层恢复包。
4. 取得 `clientThreadId` 时记录 `PendingCreation` 并结束，不因暂不可见而重试。

### 有界对账

每次显式 `recover` 只取一次当前快照：

1. 读取来源创建收据；声称已创建但没有收据时为 `ReconciliationBlocked`。
2. 读取一次任务列表，以项目、标题和创建窗口缩小候选，但不按标题绑定角色。
3. 只有 `rotation_id`、`role_id`、合同引用、来源任务和项目全部匹配的唯一候选，才能绑定最终 task ref。
4. 无候选保持 `PendingCreation`；多个候选进入 `ReconciliationBlocked`；随后结束。

平台提供官方 `clientThreadId → threadId` 映射时优先使用。不可观察字段保持 `UNKNOWN`。

### 采用

目标先读恢复包，再 fresh 核对：

- `role_id` 与外部合同；
- 真实工作区和未提交现场可见性；
- 当前与目标角色映射；
- 切换前后完整 inbound/outbound 路由；
- 权限、未决证据和唯一恢复点。

全部一致时只向 `adoption_report_to` 返回 `ADOPTED`；否则返回精确 `BLOCKED`。回传后结束，不继续主线、不等待。只有 `clientThreadId`、正确标题、可读文件或空 completed turn 都不等于采用。

## 阶段 B

以下条件必须同时成立：

1. 目标有最终 task ref，并明确返回 `ADOPTED`。
2. 唯一角色映射已从来源切到目标，不存在双持有者。
3. 来源冻结后没有新的受冻结动作。
4. inbound/outbound 路由与恢复包的切换后集合精确一致；没有额外、缺失或改向路由。
5. 非角色端点、route_id、权限引用和角色合同保持不变。
6. 来源若曾置顶已经取消置顶；目标仅在 `target_pin_required` 时置顶。
7. 来源按约定退役改名并归档。
8. 未决证据、决定、授权门和 `UNKNOWN` 已引用继承；finding 只有对应 `closure_evidence_ref` 才能关闭。
9. 唯一主线恢复点、下一动作、合同允许的接收者和停止点可定位。

任一项缺失为 `CommitIncomplete`。映射或路由已切换而退役失败时，在原授权允许范围内恢复来源映射与原路由；不能安全恢复时报告 blocker，不把部分提交标为成功。

## 激活

阶段 B 完整后，换届控制者发送逻辑上唯一的 `CUTOVER_COMMITTED`。控制者是执行阶段 B 的有权主体，不是已退役来源，也不是等待激活的目标。

| `resume_mode` | 条件 | 目标行为 |
| --- | --- | --- |
| `auto_resume` | 既有主线授权覆盖唯一下一动作，接收者在合同允许集合中，无身份漂移或 blocker | 执行或派发一次，到停止点结束 |
| `standby` | 无活动主线、待决定项和 blocker | 只确认激活并结束；不执行、不派发、不生成审批卡 |
| `decision_required` | 存在真实未决决定 | 引用 `decision_identity`，向合同允许的接收者形成一张审批卡 |
| `blocked` | 有精确 blocker 或身份冲突 | 只向合同允许的接收者报告 blocker |

换届授权不是 `resume_authority_ref`。激活 identity 为 `rotation_id + role_id + new_role_mapping`；同一 identity 重放只确认已处理，不重复产生任何动作或报告。

发送成功后控制者结束，不 wait、poll 或 babysit。传输结果不确定时保持 `PendingActivation`；后续显式 `recover` 只能重放同一 identity。

## 路由与审查

路由只来自外部角色合同：

- 没有 reviewer 路由时，阶段 B 不得新增 reviewer。
- 合同存在 reviewer 路由时，完整保留该路由及其权限边界。
- 合同允许角色直接向部长、用户、项目负责人或其他接收者汇报时，Skill 不插入中间层。
- 合同改变审查条件或汇报对象属于外部治理变更，不是换届行为；先由有权主体更新合同，再重新 preview。

## 失败与恢复

| 情况 | 处理 |
| --- | --- |
| 缺少现行外部角色合同 | `Blocked / ROLE_CONTRACT_REQUIRED`；不从旧 profile 推断 |
| 来源冻结后仍产生受冻结动作 | `Blocked`；保持原映射与路由 |
| 只有 `clientThreadId` | `PendingCreation`；不得切换 |
| 无明确采用回报 | `PendingAdoption`；不切换、不重建 |
| 未提交现场对目标不可见 | `Blocked`；保留来源现场 |
| 路由集合漂移 | `CommitIncomplete`；恢复或保留原路由 |
| 新 PASS 缺少 closure 证据 | finding 继续有效 |
| 来源仍处于活动角色状态 | `CommitIncomplete`；不得激活目标 |
| 没有唯一恢复点 | `CommitIncomplete`；保留来源 |
| 多个精确候选 | `ReconciliationBlocked`；不得自动选主或清理 |
| 已采用但未提交 cutover | `ReadyToCommit`；目标不得恢复主线 |
| cutover 完整但激活未确认 | `PendingActivation`；只可重放同一 identity |

再次执行始终对账原 `rotation_id`，不从头创建。

## 最小状态

| 状态 | 含义 |
| --- | --- |
| `PreviewOnly` | 只有预览，没有执行授权或冻结证据 |
| `PendingCreation` | 已创建一次，只有 `clientThreadId` |
| `PendingAdoption` | 有最终 task ref，尚无明确采用回报 |
| `Blocked` | 合同、现场、冻结、接收者或权限门失败 |
| `ReconciliationBlocked` | 收据或候选无法唯一对账 |
| `ReadyToCommit` | 目标已采用，阶段 B 尚未完成 |
| `CommitIncomplete` | 阶段 B 至少一项未满足 |
| `PendingActivation` | 阶段 B 已完成，激活包尚未确认 |
| `Reported` | 激活 identity 已处理；仍不等于验收 |
