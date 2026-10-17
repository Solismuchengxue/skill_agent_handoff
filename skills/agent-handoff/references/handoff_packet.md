# 任务换届恢复包

状态：现行模板
更新触发：共用采用字段、外部角色合同或激活接口变化

## 编写原则

- 先给唯一恢复点和一个下一动作，不重放历史故事。
- 引用外部角色合同，不复制角色卡或治理正文。
- 不复制完整聊天、源码、长日志、凭据或秘密。
- 未决 finding、blocker、决定和 `UNKNOWN` 必须保留。
- 临时恢复包不是项目、组织或任务状态的第二真源。

## 共用模板

```markdown
# Agent Handoff / 任务交接恢复包

rotation_id: <稳定身份>
role_id: <外部合同中的稳定角色 ID>
role_contract_ref: <权威角色合同>
source_task: <来源 task ref>
target_title: <目标显示名；不能用来推断角色>
adoption_report_to: <唯一采用结果接收者>
resume_mode: auto_resume | standby | decision_required | blocked
resume_authority_ref: <既有主线授权；无则 UNKNOWN>
decision_identity: <decision_required 时为真实决定，否则 N/A>
next_action: <唯一下一动作；standby 为 none>
next_action_recipient: <合同允许的执行者或接收者；standby 为 none>
next_stop_point: <一个可验证停止点>

## 当前里程碑与恢复点

- milestone: <当前可观察结果>
- source_state: frozen_but_recoverable
- mainline_restore_point: <唯一权威引用>
- workspace: <项目、cwd、branch/HEAD、diff/staged 或 UNKNOWN>
- unique_changes: <无、精确引用或 UNKNOWN>

## 角色映射与合同

- current_role_mapping: <role_id -> source_task>
- target_role_mapping: <role_id -> target task 或 PendingCreation>
- authority_refs: <允许与保留动作的权威引用>
- allowed_next_recipients: <合同允许的集合>
- target_pin_required: <true | false>

## 切换前路由

inbound_routes_before:
  <route_id>: {from: <端点>, to: <端点>}
outbound_routes_before:
  <route_id>: {from: <端点>, to: <端点>}

## 切换后路由

inbound_routes_after:
  <相同 route_id>: {from: <不变端点>, to: <目标端点>}
outbound_routes_after:
  <相同 route_id>: {from: <目标端点>, to: <不变端点>}

## 未决证据

- unresolved_findings: <finding_id + evidence_ref，或无>
- pending_decisions: <决定 identity 与引用，或无>
- blockers: <精确事实，或无>
- unknowns: <不可推断字段，或无>

## 冻结决定

1. <最多五条仍生效决定>

## 不要重复

1. <最多三条已完成或已证明无效路径>

## 权威引用

- project_rules: <AGENTS.md 或等价入口>
- role_contract: <role_contract_ref>
- source_of_truth: <源码、Git、合同、决定或 Registry 引用>
- current_work: <TODO、roadmap、Issue 或里程碑引用>
- evidence: <测试、Review、决定或 blocker 引用>

## 采用回报

只向 adoption_report_to 返回：
- ADOPTED：角色合同、现场、映射、路由、权限、证据和恢复点一致；或
- BLOCKED：精确差异与一个下一门。

回传后结束，不继续主线、不等待。
```

路由集合可以为空，但字段不能省略。阶段 B 只能采用 `*_after` 绑定；任何额外、缺失或改向路由都使提交不完整。

## CUTOVER_COMMITTED

阶段 B 全部门禁完成后，换届控制者发送：

```yaml
type: CUTOVER_COMMITTED
rotation_id: <稳定身份>
role_id: <稳定角色 ID>
role_contract_ref: <权威角色合同>
new_role_mapping: <role_id -> 最终 target task ref>
effective_routes:
  inbound: <切换后的完整 inbound_routes>
  outbound: <切换后的完整 outbound_routes>
resume_mode: auto_resume | standby | decision_required | blocked
resume_authority_ref: <既有主线授权>
decision_identity: <真实决定 identity 或 N/A>
next_action: <唯一动作或 none>
next_action_recipient: <合同允许的接收者或 none>
next_stop_point: <停止点>
recovery_packet_ref: <恢复包引用>
```

激活 identity 为 `rotation_id + role_id + new_role_mapping`。同一 identity 重放只确认已处理，不重复执行、派发、生成审批卡、standby 确认或 blocker 报告。

阶段 B 未完整、来源仍保持活动映射、处于回滚或路由不符合合同时，禁止发送激活包。

## 来源侧创建收据

```yaml
rotation_id: <稳定身份>
role_id: <稳定角色 ID>
role_contract_ref: <权威角色合同>
create_attempted_once: true
client_thread_id: <值或 null>
thread_id: <值或 null>
creation_state: PendingCreation | PendingAdoption | ReconciliationBlocked
```

收据保留在来源任务动作证据中，不写入长期项目状态。只有 `client_thread_id` 时，后续只做一次有界对账；候选不唯一时保留来源任务和原路由。
