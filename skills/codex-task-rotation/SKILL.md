---
name: codex-task-rotation
description: 当 Codex 任务因上下文过长、注意力污染、角色偏离、工作区失配或失去稳定回传能力，需要在不改变事实、合同、权限、状态与汇报链的前提下更换执行任务时使用。支持 L3 组织协调者、L2 协调者、L1 实施者和 L1 审查者的显式换届；不用于普通重命名、对话压缩或仅移动现有任务工作区。
---

# Codex 任务换届

## 目标

轮换任务，不轮换事实；更换执行者，不改变合同、权限、状态或汇报链。新任务只接管同一角色的可验证恢复点，旧任务在采用与提交完成前保持可恢复。

## 显式调用与操作分类

- 只接受 `$codex-task-rotation` 显式调用或明确换届授权；不得因观察到长会话而自行创建、归档或替换任务。
- `preview` 只读形成范围、profile、恢复点和风险。
- `rotate` 在明确授权内执行两阶段换届。
- `recover` 只对账原 `rotation_id` 的待创建、待采用或失败状态，不扩大授权。
- 同一任务只在 Local、Worktree 或主机间移动时使用 `handoff_thread`；仅重命名或压缩上下文不属于换届。

## 选择角色 profile

先确定且只确定一个目标 profile，再读取对应 reference：

| profile | 适用角色 | 必读 reference |
| --- | --- | --- |
| `l3_coordinator` | 跨部门依赖、容量/优先级冲突、用户决定汇总与 L2 路由协调 | [L3 组织协调者](references/l3_coordinator.md) |
| `l2_coordinator` | L2 协调、派发、授权门与主线恢复 | [L2 协调者](references/l2_coordinator.md) |
| `l1_implementer` | 有界实施、代码或制品修改与交审 | [L1 实施者](references/l1_implementer.md) |
| `l1_reviewer` | 固定独立审查、FAIL 延续与向 L2 汇总 | [L1 审查者](references/l1_reviewer.md) |

默认一次只轮换一个角色。若两个 L1 都必须轮换，读取两个 L1 profile，并按 [换届协议](references/rotation_protocol.md) 的 reviewer-first 顺序执行。不得在同一事务中同时轮换 L2 与两个 L1。L3 使用同一两阶段、幂等和 no-wait 协议，但只协调 L2 与用户，不接触 L1。

## 注意力预算

1. 先读恢复包，再读其权威引用。
2. 默认 fresh 验证机器锚点和漂移项：task ref、项目与 cwd、branch/HEAD、未提交现场、Review Packet identity、角色映射、活动路由和未决证据。
3. 没有冲突时，不全文重读所有上游治理合同；只核对版本锚点、适用条款和被恢复包标记为变化的部分。
4. 发现冲突、缺失或陈旧引用时再下钻；不可观察的模型、推理档位或环境字段写 `UNKNOWN`，不得从标题推断。

## 共用路线

执行 `rotate` 或 `recover` 前完整读取 [换届协议](references/rotation_protocol.md)；生成恢复包前完整读取 [恢复包模板](references/handoff_packet.md) 和所选 profile。

1. `preview`：锁定 `rotation_id + profile + role`、来源任务、唯一角色映射、合同、汇报链、真实工作区、未决证据和唯一主线恢复点。
2. 阶段 A：按 profile 冻结来源角色，生成指针式恢复包；每个 `rotation_id + role` 只创建一次，目标只读核对后向 profile 指定接收者回报 `ADOPTED` 或精确 `BLOCKED`。
3. 阶段 A 恢复：只得到 `clientThreadId`、目标暂不可见或尚无采用回报时，记录后结束；后续显式 `recover` 只做一次有界对账，不等待、不轮询、不重建。
4. 阶段 B：重新验证采用屏障、唯一角色映射、旧任务取消置顶/退役改名/归档、profile 必需路由、未决证据继承和唯一主线恢复点。
5. 阶段 B 全部完成后，本次换届控制者向新目标发送一个逻辑上唯一的 `CUTOVER_COMMITTED` 激活包，然后结束，不等待。目标按 `resume_mode` 激活一次、进入无副作用待命、形成一张真实审批卡或只报告 blocker。

## 核心不变量

1. `rotation_id` 是稳定身份；同一 `rotation_id + role` 最多创建一个目标任务。
2. 来源冻结后不得再产生该 profile 禁止的新动作；来源任务仍保留为恢复锚点，直到目标 `ADOPTED` 且阶段 B 完整提交。
3. `ADOPTED` 只确认角色、现场和恢复点采用，不等于 `Accepted`，也不产生新权限。
4. L2 可以直接指派实施者和固定独立审查者；成果链恒为“实施者 → 固定审查者 → L2”。实施者不得直接向 L2 或用户汇报，审查者不得直接指挥实施者。
5. 轮换不得改变白名单、容量、授权、状态、合同、目标 L2 或未决判断。
6. 默认 Local。只有真实代码隔离需求才使用 Worktree；有未提交现场时，目标必须能看到同一真实现场。
7. 恢复包使用指针，不复制完整聊天、源码、项目文档、长日志、秘密或凭据，不成为第二真源。
8. 未关闭的 `FAIL`、`Critical`、`Important` 和 blocker 使用稳定 `finding_id` 与证据引用持续有效；新 `PASS` 只有列出对应 `closure_evidence_ref` 才能逐项闭合，不能按时间覆盖。
9. 换届提交不只验证目标存在：旧任务仍置顶、未退役改名、未归档，路由未切换，证据未继承或没有主线恢复点，任一项都使提交不完整。
10. `CUTOVER_COMMITTED` 必须携带 `rotation_id`、profile、新角色映射、有效路由、`resume_mode` 和恢复包引用；同一 identity 的重放不得重复激活或派发。
11. `auto_resume` 只复用恢复包中已存在且足够的活动主线授权；`standby` 只用于无活动主线、无待决定项、无 blocker，并且不产生动作、审批卡或 blocker；`decision_required` 必须引用一个真实未决 `decision_identity` 并只形成一张里程碑审批卡；`blocked` 只报告精确 blocker。换届授权本身不是主线授权。
12. 创建、采用回报和激活包发送后都不 wait、poll 或 babysit。
13. 换届授权不传递 Git、部署、联网、凭据、删除、发布、运行态或下一阶段权限。
14. 结果只报告 `Reported`；只有原治理权威可以验收或改变项目状态。
15. L3 inbound 只来自七个 L2 与用户，outbound 只到对应 L2 或用户审批；L3 不直接联系 L1、不验收项目 Output、不替代 L2或用户的决定权。
16. L3 没有活动协调主线且没有未决用户决定或 blocker 时必须使用通用 `standby`；有真实未决用户决定才用 `decision_required`，不得把“没有工作”伪装成审批门，也不得发明 `idle`。

## 停止条件

- profile、来源/目标角色、固定 reviewer、目标 L2 或唯一映射无法确定。
- 来源尚未按 profile 冻结，或冻结后仍产生新动作。
- 有独有修改但没有可见恢复点，或未提交现场将被切到不可见 Worktree。
- 关键目标只有 `clientThreadId`，没有最终 task ref，或存在重复/无法对账候选。
- 活动路由、未决证据、权限或主线恢复点无法保真。
- L3 的七个 L2 唯一映射、双向路由、跨部门事项或未决用户决定无法完整继承。
- 阶段 B 未完整、仍在回滚、来源仍置顶或未归档；此时禁止发送 `CUTOVER_COMMITTED`。
- 需要读取敏感内容、删除证据或伪造采用/审查回报。

命中停止条件时保留来源任务和现有链路，只报告精确 blocker 与一个下一门。
