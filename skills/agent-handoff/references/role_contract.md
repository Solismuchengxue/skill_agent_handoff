# 外部角色合同

状态：现行接口
更新触发：换届所需角色身份、路由或权限引用发生变化

## 边界

任务换届只消费角色合同，不定义角色。角色合同由当前组织或项目权威提供，可以是角色卡、MANDATE、项目合同、决定记录或等价的稳定引用。

任务标题、历史 profile、部门编号和旧汇报习惯都不是角色事实。Skill 不把 `L1`、`L2`、`L3`、秘书、部长、项目负责人、审查者或专家解释为内置类型。

## 最低输入

| 字段 | 含义 |
| --- | --- |
| `role_id` | 在当前权威范围内稳定且唯一的角色身份 |
| `role_contract_ref` | 定义职责、权限和路由的权威引用 |
| `source_task` | 当前角色持有者的最终 task ref |
| `adoption_report_to` | 新任务返回 `ADOPTED/BLOCKED` 的唯一接收者 |
| `inbound_routes` | 当前角色收到输入的完整路由集合 |
| `outbound_routes` | 当前角色交付结果、决定请求或其他输出的完整路由集合 |
| `authority_refs` | 已授权动作及保留权限的引用 |
| `mainline_restore_point` | 唯一可定位的主线恢复点 |

没有路由时，对应集合必须明确为空；不能通过省略表达“无”。不可观察事实写 `UNKNOWN`，但 `role_id`、合同引用、来源任务、采用接收者和恢复点不能为 `UNKNOWN`。

## 路由绑定

每条路由使用稳定 `route_id` 和明确端点：

```yaml
inbound_routes:
  assignment:
    from: minister-d60
    to: project-owner-new
outbound_routes:
  milestone:
    from: project-owner-new
    to: minister-d60
```

恢复包同时记录切换前和切换后的绑定。阶段 B 只能把合同中代表当前角色持有者的端点从来源任务替换为目标任务；其他端点和 route_id 保持不变。

- 合同没有审查路由时，不得因历史惯例或“更安全”而新增 reviewer。
- 合同声明独立审查时，将其作为普通 inbound/outbound 路由完整保留，不赋予额外默认权力。
- 路由数量、部门数量和汇报层级由合同决定；Skill 不要求固定数量。
- 合同外新增、删除或改向任何路由都属于 `ROUTE_CONTRACT_DRIFT`。

## 可选执行字段

| 字段 | 使用条件 |
| --- | --- |
| `allowed_next_recipients` | 限定 `CUTOVER_COMMITTED` 后唯一下一动作的执行者或接收者 |
| `target_pin_required` | 外部合同确实要求该角色在侧栏置顶 |
| `pending_decisions` | 存在真实未决决定，且可能使用 `decision_required` |
| `unresolved_findings` | 需要跨换届保留的稳定 finding 与证据引用 |
| `workspace` | 项目、cwd、branch/HEAD、diff/staged 与目标可见性 |
| `resume_blocker` | 阻止激活的精确事实 |

置顶不是默认组织层级。来源已置顶时，退役前必须取消置顶；目标只有在 `target_pin_required` 明确为真时才必须置顶。

## 合同选择顺序

1. 使用者明确指定的当前角色合同。
2. 项目仓库明确声明的角色卡、MANDATE 或治理合同。
3. 可验证的当前角色映射与路由记录。

多个来源冲突时停止，不按标题、时间较新的摘要或旧 profile 猜测。由有权主体确定唯一合同后重新 `preview`。

## 旧版恢复包

仅包含 `l3_coordinator`、`l2_coordinator`、`l1_implementer` 或 `l1_reviewer` 的旧包没有足够信息证明现行角色合同。不得自动映射为秘书、部长、项目负责人或审查者，也不得自动补齐固定 reviewer 或固定部门路由。

处理方式：保留来源任务和现有路由，返回 `BLOCKED / ROLE_CONTRACT_REQUIRED`。取得现行外部角色合同后重新生成 preview；旧换届收据只作为历史证据，不作为新合同的授权。
