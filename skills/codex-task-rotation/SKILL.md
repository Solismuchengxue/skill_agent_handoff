---
name: codex-task-rotation
description: Use when a Codex task must be replaced because its context, attention, role binding, workspace mapping, or reporting reliability has degraded; not for renaming, conversation compression, or moving the same task between environments.
---

# Codex 任务换届

## 目标

只更换任务承载者，保留外部角色合同中的事实、权限、状态、路由和恢复点。Skill 不定义组织层级，也不把任务标题解释成角色。

## 调用边界

- 只接受 `$codex-task-rotation` 显式调用或明确换届授权。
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
