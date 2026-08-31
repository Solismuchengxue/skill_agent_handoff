# Codex 任务换届设计

状态：现行架构概要
更新触发：换届阶段、幂等规则、工作区选择或采用协议发生变化

## 当前结论

本技能采用“角色无关核心 + 四个 profile overlay + 三层记忆外化 + 两阶段切换”。恢复包只给新任务最小入口，详细过程按需下钻到项目证据，源码和 Git 等权威对象负责最终裁决；角色 profile 只补充各自的冻结、恢复字段和路由门。

## 架构

```mermaid
flowchart LR
    A[明确的换届请求] --> B[预览与风险核对]
    subgraph P1[阶段 A：准备并采用]
        C[冻结旧任务实施\n保留任务、现场和映射]
        D[生成精简恢复包]
        E[按 rotation_id + role 创建一次]
        R{取得最终 threadId}
        P[PendingCreation\n结束本回合]
        Q[后续显式 recover\n一次有界对账]
        F{新任务明确采用}
        C --> D --> E --> R
        R -->|是| F
        R -->|否| P --> Q --> R
    end
    subgraph P2[阶段 B：提交切换]
        H{重新核门：\n目标角色 ADOPTED}
        I[切换唯一角色映射]
        J[验证路由/证据/恢复点\n旧任务取消置顶、改名、归档]
        H -->|是| I --> J
    end
    subgraph P3[一次性激活]
        M[CUTOVER_COMMITTED]
        N{resume_mode}
        O[auto_resume\n唯一下一动作一次]
        S[standby\n只确认激活并结束]
        U[decision_required\n一张审批卡]
        V[blocked\n精确 blocker]
        M --> N
        N --> O
        N --> S
        N --> U
        N --> V
    end
    B --> C
    F -->|ADOPTED| H
    F -->|BLOCKED| K[保留旧任务并记录精确 blocker]
    H -->|否| K
    J --> M
```

## 三层信息结构

| 层级 | 作用 | 内容边界 |
| --- | --- | --- |
| 入口层 | 新任务立即恢复行动 | 换届原因、冻结决定、下一动作、停止门、权威引用 |
| 证据层 | 仅在有差异时下钻 | TODO、DEVLOG、Review Packet、测试结果、决定记录 |
| 权威层 | 最终裁决 | 源码、Git、项目合同、Studio OS 或其他正式真源 |

入口层不得复制证据层和权威层正文。若三层冲突，以权威层为准并修正恢复包。

## 固定角色链

L3 是组织协调路由，不是更高权限的实施者：

```mermaid
flowchart LR
    U[用户] -->|组织决定/授权| L3[L3 组织协调者]
    L2S[七个 L2] -->|依赖/冲突/决定请求| L3
    L3 -->|协调方向| L2S
    L3 -->|里程碑审批卡| U
```

L3 不直接连接 L1，不验收项目 Output，也不替代 L2或用户的状态、容量、优先级与高风险动作决定。

L2 可以直接指派两个 L1，但成果只沿固定链路上行：

```mermaid
flowchart LR
    L2[L2 协调者] -->|指派| I[L1 实施者]
    L2 -->|指派| R[L1 固定独立审查者]
    I -->|Report / Packet| R
    R -->|Review 汇总| L2
```

实施者换届不改变固定 reviewer；reviewer 换届只有在新 reviewer `ADOPTED` 后才切换实施者汇报路由。两个 L1 同时需要换届时，采用 reviewer-first 的两个顺序事务。

## 关键设计原则

- 两阶段切换：阶段 A 只准备和采用，阶段 B 在后续显式调用中重新核门并提交角色映射与归档。
- 租约式唯一归属：同一角色只有一个当前持有者；新任务采用通过前旧任务仍持有。
- 幂等：`rotation_id` 是一次换届的稳定身份；重放只对账，不再创建。
- 指针优先：恢复包引用权威证据，不复制完整聊天、日志或文档。
- Local 优先：注意力重置不等于代码隔离；没有真实隔离需求就不建 Worktree。
- 异步结束：待创建、采用回报和 L2 决定通过后续主动消息或一次有界对账连接，不持续等待。
- 状态克制：`ADOPTED` 只确认任务采用，换届执行者最终只报 `Reported`，不自我 `Accepted`。
- 角色保真：轮换不改变事实、合同、权限、状态、白名单、容量或汇报链。
- 提交完整性：映射、旧任务退役、活动路由、未决证据和唯一主线恢复点必须同时成立。
- 一次性激活：`ADOPTED` 不恢复主线；只有完整 cutover 后的 `CUTOVER_COMMITTED` 才按既有授权激活一次，同一 identity 重放幂等。
- 证据闭合：未决 finding 使用稳定 `finding_id`；新 PASS 只有给出逐项 `closure_evidence_ref` 才能关闭。
- 无副作用待命：四个 profile 在没有活动主线、待决定项或 blocker 时都使用 `standby`；空闲本身不生成审批卡，也不新增 `idle`。
- 决定门可定位：`decision_required` 必须引用真实 `decision_identity`，不能把“没有工作”伪装成用户决定。
- 注意力预算：恢复包优先；默认只 fresh 验证机器锚点和漂移项，没有冲突不全文重读所有上游合同。

## 详细协议

- [换届协议](skills/codex-task-rotation/references/rotation_protocol.md)
- [恢复包模板](skills/codex-task-rotation/references/handoff_packet.md)
- [L3 组织协调者 profile](skills/codex-task-rotation/references/l3_coordinator.md)
- [L2 协调者 profile](skills/codex-task-rotation/references/l2_coordinator.md)
- [L1 实施者 profile](skills/codex-task-rotation/references/l1_implementer.md)
- [L1 审查者 profile](skills/codex-task-rotation/references/l1_reviewer.md)

## 试点证据边界

真实试点证据仅在维护者本地保存，不进入公开仓库；公开内容只保留通用协议和合成回放。历史试点早于 `CUTOVER_COMMITTED` schema，不得作为现行可执行恢复包。

## 未决事项

- 官方任务创建接口对延迟 `clientThreadId` 的长期保证。
- 多主机和云任务的统一采用核对字段。
- 是否需要平台原生的机器可读换届收据；首版只使用来源任务动作证据，不新增状态存储。

## 修订记录

- 2026-08-31：建立首版设计，并收敛两阶段边界、延迟创建对账和采用状态语义。
- 2026-08-31：扩展为角色无关核心与三个 profile，增加固定角色链、完整退役门和角色事件回放。
- 2026-08-31：在阶段 B 后增加幂等 `CUTOVER_COMMITTED`，区分采用与主线恢复，并收紧 finding closure 证据门。
- 2026-08-31：发布 `v1.0.0` 时将真实试点证据收敛为本地留存，公开仓库只发布通用协议和合成回放。
- 2026-08-31：新增 `l3_coordinator` 下一版本候选，固定七个 L2/用户路由、组织协调权限边界和无主线决定门。
- 2026-08-31：NeedsRevision 1/2 将无主线语义修正为通用 `standby`，并要求 `decision_required` 绑定真实决定 identity。
- 2026-08-31：发布 `v1.1.0`，正式纳入 `l3_coordinator` 与四 profile 通用 `standby`。
