---
name: agent-handoff
description: Use $agent-handoff to hand current Codex work directly to one new Local chat so it can continue the remaining work. Explicit preview, rotate, recover, and matching control messages for an existing authorized rotation use the role rotation protocol. Maintenance, discussion, and handoff payloads do not start a new handoff.
---

# Agent Handoff / 任务交接

## 默认直接换届

用户在原聊天直接裸调用 `$agent-handoff`，即请求把当前工作交给同一个已保存项目中的一个新 Local 聊天。现有角色登记、其他聊天、外部引用和路由不参与默认流程。维护、修改、审查、讨论技能或收到接班载荷时，按实际请求处理。当前聊天已有同一未决交接或未结束的正式事务时，按现有证据处理该停点，避免重复创建或并行接手同一工作。

1. 用已知信息整理交接稿，写清现行目标、最新用户决定、已完成事项、停点、剩余问题、已知权限边界和必要的项目文件路径。标明不确定项、未提交改动及用户要求停止或保留的工作。来源不为交接重查证据、读取其他聊天、核对外部登记或维护引用。
2. 用当前工具 schema 和 `list_projects` 核对来源实际 cwd 和主机对应的唯一已保存项目。若列表漏掉 Windows Local 项目，从桌面原生元数据取得本来源聊天的确切 `threadId` 对应的 `projectId`、`hostId=local` 和实际 cwd。确需补取元数据时，只用一次 `list_threads` 的 Codex Local 历史页，按本聊天实际 ID 精确匹配；无需读取其他聊天。将已核的 `projectId` 和实际 cwd 交给[本机项目核验脚本](scripts/verify_local_project.py)的 `--project-id` 与 `--cwd`，只读确认该登记恰有一个根目录且等于来源 cwd。核验通过可使用同一项目 ID。候选歧义、当前聊天身份或登记不可核时停止创建，保留原现场。
3. 调用一次 `create_thread`，指定实际项目 ID 和 `target.environment.type=local`，将下方载荷直接作为初始提示。按当前 schema 使用用户指定的创建选项，其他选项留给宿主默认。创建结果在准备或不明确时保留收据，禁止重试创建。原聊天自派发起停止执行已交接的工作。
4. 收据含真实 `threadId` 和 `hostId` 时，用两者至多等待一次 `wait_threads`，`timeoutMs=45000`。接班可以在首轮继续工作，等待只用于报告观察到的进展，接班无需等待来源确认或发送回报。准备中、进行中、已完成或有阻塞均按实际证据报告，创建成功只表示接班聊天已创建。最终回复按工具合同使用返回的 `::created-thread{threadId="..."}` 或 `::created-thread{clientThreadId="..."}`，单独占一行。临时 ID 不用于等待，缺 ID 时报告可核实状态。

默认流程保留来源聊天、项目现场、外部登记和路由。创建和一次等待是唯一的交接动作。接班载荷只传上下文，具体工作依接班聊天能够核实的现行授权办理。

### 接班载荷模板

将实际目录和交接稿填入下方模板，直接作为创建请求的初始提示。

```text
接班载荷，非技能调用。

预期项目目录为 <来源实际 cwd>。
<交接稿>

先核对当前目录。目录匹配后，按项目规则读取推进剩余工作所需的最少项目材料，依据当前现场和有效授权选择下一步。在同一回合推进可以执行的工作，已有判断需要修正时按新证据调整。授权待核或遇到阻塞时，先完成可独立推进的部分，再报告确切缺项。用户要求待命或确无剩余事项时直接汇报停点。目录无法核实时暂停项目操作。

保持已完成结论、用户明确停止的工作和应保护的现场。把进展、结果或真实阻塞汇报在本聊天。交接本身不要求查阅其他聊天、维护外部登记或引用、向来源回报，也不触发再次换届。
```

## 正式换届与显式兼容入口

下文适用于显式 `preview`、`rotate`、`recover`。已发起的正式事务及匹配的原生控制消息依原冻结协议、权限和实际收据处理。

## 目标

只更换任务承载者，保留外部角色合同中的事实、权限、状态、路由和恢复点。Skill 不定义组织层级，也不把任务标题解释成角色。

## 调用边界

- 只接受 `$agent-handoff` 显式调用或明确换届授权。
- `preview` 只读形成范围、恢复点和风险。
- `rotate` 在明确授权内执行两阶段换届。
- `recover` 只对账原 `rotation_id`，不扩大授权。
- 同一任务仅在 checkout、Worktree 或主机间移动时使用 `handoff_thread`。

## 外部角色合同

先读取 [外部角色合同](references/role_contract.md)。必须从权威角色卡、MANDATE、项目合同或等价来源取得：

- `role_id` 与 `role_contract_ref`；
- 当前角色持有者和采用回报接收者；
- 完整 inbound/outbound 路由；
- 权限引用、未决证据和唯一主线恢复点。

不得自行推断 L1、L2、L3、秘书、部长、项目负责人、审查者或其他角色语义。独立审查只有在外部合同明确声明时才作为普通路由保留；Skill 不默认增加或删除审查门。

旧版仅含 `l3_coordinator`、`l2_coordinator`、`l1_implementer` 或 `l1_reviewer` 的恢复包不能自动升级。缺少现行外部角色合同时保留来源任务并返回 `BLOCKED`。

## 执行路线

执行 `rotate` 或 `recover` 前完整读取 [换届协议](references/rotation_protocol.md)；生成恢复包前完整读取 [恢复包模板](references/handoff_packet.md)。

1. `preview`：锁定 `rotation_id + role_id`、来源任务、角色合同、当前映射、路由、真实工作区、未决证据和恢复点。
2. 阶段 A：冻结来源角色；生成指针式恢复包；同一身份只创建一次。目标 fresh 核对后向 `adoption_report_to` 返回 `ADOPTED` 或精确 `BLOCKED`，然后结束。
3. 有延迟创建或未采用状态时立即结束。后续显式 `recover` 只做一次有界对账，不等待、不轮询、不重建。
4. 阶段 B：重新核对采用、唯一角色映射、合同指定路由、证据继承、恢复点和来源退役。
5. 阶段 B 完整后，换届控制者发送唯一 `CUTOVER_COMMITTED`；目标按现有主线授权激活一次或无副作用待命。

## 不变量

- 默认一次只轮换一个 `role_id`；多个角色分别使用独立事务。
- `rotation_id + role_id` 最多创建一个目标任务。
- 新任务采用前，来源任务保持可恢复且不继续产生被冻结动作。
- `ADOPTED` 不等于验收，也不产生新权限或恢复主线。
- 阶段 B 只把合同中指向来源任务的角色映射和路由切到目标；其他端点保持不变，不新增路由。
- 有未提交现场时，目标必须看到同一真实现场；注意力重置不等于 Git 隔离。
- 恢复包只引用权威对象，不复制完整聊天、源码、项目文档、长日志或秘密。
- 未关闭 finding 必须保留稳定 `finding_id + evidence_ref`；没有逐项 `closure_evidence_ref` 的新 PASS 不能关闭它。
- `CUTOVER_COMMITTED` 的激活身份是 `rotation_id + role_id + new_role_mapping`；重放不得重复执行。
- `auto_resume` 只复用既有主线授权；`standby` 要求无活动主线、无待决定项、无 blocker；`decision_required` 必须引用真实决定；`blocked` 只报告精确 blocker。
- 创建、采用回报和激活包发送后都不 wait、poll 或 babysit。
- 换届授权不传递 Git、部署、联网、凭据、删除、发布或运行态权限。
- 结果只报告 `Reported`；验收仍由外部合同指定的权威主体完成。

## 停止条件

- `role_id`、`role_contract_ref`、当前持有者、采用接收者、完整路由或唯一恢复点无法确定。
- 来源未冻结，或冻结后继续执行受冻结动作。
- 目标看不到真实未提交现场。
- 只有 `clientThreadId`、缺少最终 task ref，或候选无法唯一对账。
- 目标采用结果、角色映射、合同路由、权限或未决证据无法保真。
- 阶段 B 未完整、仍在回滚，或来源仍保持活动角色状态。
- 需要读取秘密、删除证据或伪造采用/验收回报。

命中停止条件时保留来源任务和现有路由，只报告精确 blocker 与一个下一门。
