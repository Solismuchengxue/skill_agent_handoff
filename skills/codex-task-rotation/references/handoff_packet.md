# 角色无关恢复包模板

状态：现行模板
更新触发：共用采用字段、profile overlay 或权威引用方式变化

## 编写原则

- 先给恢复点和一个下一动作，不重放历史故事。
- 先读取所选 profile，只加入该角色必需字段。
- 事实尽量链接到权威对象；不复制完整聊天、源码、长日志或项目文档。
- 不写凭据、Token、Cookie、环境变量值或敏感正文。
- 未决 `FAIL/Critical/Important`、blocker 和 `UNKNOWN` 必须保留，不被较新 PASS 静默覆盖。
- 临时备份是一次性保险，不是项目真源。

## 共用模板

```markdown
# Codex 任务换届恢复包

rotation_id: <稳定身份>
profile: l3_coordinator | l2_coordinator | l1_implementer | l1_reviewer
project: <项目名与 project id 或 UNKNOWN>
role: <显示角色与稳定角色字段>
source_task: <来源 task ref>
target_title: <目标显示名>
target_l2: <目标 L2 引用；L3 为 N/A>
adoption_report_to: <由 profile 决定的唯一接收者>
resume_mode: auto_resume | standby | decision_required | blocked
resume_authority_ref: <既有主线授权引用；无则 UNKNOWN>
decision_identity: <decision_required 时为真实待决定 identity，否则 N/A>
next_action: <唯一下一动作>
next_action_recipient: <动作执行者或接收者>
next_stop_point: <一个可验证停止点>
language: <简体中文或调用者语言>

## 为什么换届

<一句话说明注意力、角色、工作区或回传问题；不粘贴历史>

## 当前里程碑与安全停点

- milestone: <当前可观察结果>
- stop_point: <来源冻结到哪里>
- source_state: frozen_but_recoverable
- unique_changes: <无 / 精确引用 / UNKNOWN>
- mainline_restore_point: <唯一权威引用，不得为空>

## 不变合同与路由

- authority_scope: <已授权动作与未授权动作引用>
- active_role_mapping: <当前唯一映射>
- inbound_route: <谁向本角色交付>
- outbound_route: <本角色向谁汇报>
- fixed_reviewer: <适用时精确 task ref，否则 N/A>

## 未决证据

- unresolved_findings: <稳定 finding_id + evidence_ref，或无>
- pending_decisions: <未决判断引用或无>
- unknowns: <不得推断的字段>

## 冻结决定

1. <最多五条仍生效决定>

## 不要重复

1. <最多三条已完成或已证明无效路径>

## 停止或重新授权触发

- <权限扩大、身份漂移、基线或路由不符等>

## 权威引用

- project_rules: <AGENTS.md 或等价入口>
- source_of_truth: <源码/Git/合同/Registry 引用>
- todo_or_roadmap: <当前工作面引用>
- evidence: <Review Packet、测试、决定或 blocker 引用>
- workspace: <实际 cwd、branch/HEAD、diff/staged 或 UNKNOWN>

## 采用回报

只向 adoption_report_to 返回：
- ADOPTED：profile、角色、现场、合同、路由、未决证据和恢复点一致；或
- BLOCKED：精确差异与一个下一门。

回传后结束，不继续主线、不等待。
```

阶段 A 的 `ADOPTED` 不会激活 `next_action`。只有阶段 B 完整后，换届控制者发送 `CUTOVER_COMMITTED`，目标才解释 `resume_mode`：

- `auto_resume`：`resume_authority_ref` 明确覆盖 `next_action`，且没有新权限门、身份漂移或 blocker；目标直接执行或派发一次，到 `next_stop_point` 停止。
- `standby`：阶段 B 完整，但没有活动主线、待决定项或 blocker；目标只确认激活并结束，0 action / 0 card / 0 blocker，不等待。
- `decision_required`：只有存在可定位的真实未决决定时才使用，引用其 `decision_identity`，不执行主线且只形成一张里程碑审批卡。
- `blocked`：不执行主线，只报告精确 blocker。

`next_action_recipient` 表示下一动作的执行者或接收者，不改变 profile 汇报链：implementer 仍只向 reviewer 报告，reviewer 仍只向 L2汇总；L3 只到对应 L2 或用户，不能指向 L1。

## L3 overlay 字段

选择 `l3_coordinator` 时，恢复包还必须包含：

```yaml
seven_l2_mappings: <七个部门 -> 当前唯一 L2 task ref>
l2_to_l3_routes: <七个 L2 -> 当前 L3>
l3_to_l2_routes: <当前 L3 -> 对应七个 L2>
user_to_l3_route: <用户决定输入路由>
l3_to_user_route: <里程碑审批卡路由>
cross_department_items: <依赖与冲突引用>
candidate_priorities: <候选顺序；不得标成用户已批准>
pending_user_decisions: <未决用户决定与权限门>
closed_findings: <finding_id -> closure_evidence_ref>
unresolved_findings: <finding_id -> evidence_ref>
authority_refs: <组织规则、项目事实与决定记录>
coordination_mainline: <唯一活动主线；无则 none>
next_action_recipient: <对应 L2 或 user>
actual_model: <值或 UNKNOWN>
actual_reasoning: <值或 UNKNOWN>
```

`coordination_mainline: none` 且没有 `pending_user_decisions` 或 blocker 时，`resume_mode` 必须是 `standby`；存在真实 pending decision 才使用 `decision_required` 并引用其 identity。不得增加 `idle`。

## 字段约束

| 字段 | 约束 |
| --- | --- |
| `rotation_id` | 同一次换届和激活重放始终不变 |
| `source_state` | 新任务采用前必须是可恢复状态 |
| `resume_mode` | 由既有主线授权、身份与 blocker 决定；不得从换届授权推导 |
| `decision_identity` | 仅 `decision_required` 使用，且必须匹配恢复包中的真实未决决定；无工作不构成决定 |
| `next_action` | 非 standby 只能有一个动作；standby 固定为 `none` |
| `next_action_recipient` | standby 固定为 `none`；其他模式必须符合 profile 路由 |
| `workspace` | 使用实际检查结果，不从任务标题推断 |
| `ADOPTED` | 必须来自新任务明确回报，不能由控制者代填 |
| `unresolved_findings` | 每项使用稳定 `finding_id` 和 `evidence_ref` |
| `closure_evidence_ref` | 新 PASS 关闭旧 finding 时逐项必填；缺失则 finding 继续有效 |

## CUTOVER_COMMITTED 激活包

阶段 B 全部门禁完成后，本次换届控制者向新目标发送一个逻辑上唯一的激活包：

```yaml
type: CUTOVER_COMMITTED
rotation_id: <稳定身份>
profile: <角色 profile>
new_role_mapping: <稳定角色 -> 最终 target task ref>
effective_routes: <阶段 B 已验证路由>
resume_mode: auto_resume | standby | decision_required | blocked
resume_authority_ref: <既有主线授权引用>
decision_identity: <真实待决定 identity 或 N/A>
next_action: <唯一下一动作>
next_action_recipient: <执行者或接收者>
next_stop_point: <停止点>
recovery_packet_ref: <本恢复包引用>
```

激活 identity 为 `rotation_id + profile + new_role_mapping`。目标已处理同一 identity 时只确认已处理，不重复执行、派发、生成审批卡或重复报告 blocker。控制者取得成功发送收据后不得再发送；只有传输结果不确定时，后续显式 `recover` 才可重放同一 identity，由目标幂等去重。

阶段 B 未完整、处于回滚、来源仍置顶或未归档时禁止发送激活包。

## Profile overlay

- `l3_coordinator`：补齐七个 L2 唯一映射与双向路由、跨部门事项、候选优先级、用户决定门、findings、权威引用和唯一协调主线；见 [L3 组织协调者](l3_coordinator.md)。
- `l2_coordinator`：补齐队列、角色映射、授权门、未决判断、活动里程碑和 L1 路由；见 [L2 协调者](l2_coordinator.md)。
- `l1_implementer`：补齐真实写入现场、白名单、测试与固定 reviewer；见 [L1 实施者](l1_implementer.md)。
- `l1_reviewer`：补齐审查 identity、Packet、未关闭 findings、范围和目标 L2；见 [L1 审查者](l1_reviewer.md)。

缺少 profile 必需字段时不得生成可执行恢复包，只能返回 `BLOCKED` 草案。

## 来源任务侧创建收据

创建结果只保留在来源任务动作证据中，不写入项目长期文档或 Registry：

```yaml
rotation_id: <稳定身份>
profile: <角色 profile>
role: <稳定角色字段>
create_attempted_once: true
client_thread_id: <值或 null>
thread_id: <值或 null>
creation_state: PendingCreation | PendingAdoption | ReconciliationBlocked
```

只有 `client_thread_id` 时后续只做一次有界对账；多个精确候选或身份不一致时保留来源映射与现有路由。

## 临时备份

需要防止界面或派发故障时，可把完整恢复包写入系统临时目录，文件名包含 `rotation_id`。采用成功且无需恢复后，只能由拥有者按明确范围删除；不得放入项目仓库、Registry 或长期文档目录。
