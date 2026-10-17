# Agent Handoff / 任务交接

`agent-handoff` 用于把上下文过长、注意力受污染、角色绑定失真或回传不稳定的 Codex 任务，安全替换为干净的新任务。它只轮换任务承载者，不改变外部角色合同、事实、权限、状态、路由或恢复点。

## 什么时候使用

- 长任务中的旧工具输出和被推翻方案持续干扰判断。
- 任务标题、项目映射或真实职责已经偏离。
- 旧任务无法稳定回传，继续修补成本高于换届。
- 同一稳定角色需要切换到新的 Codex 任务，同时保留可恢复边界。

只需重命名、压缩对话、移动同一任务的工作环境或进行普通里程碑交接时，不使用本 Skill。

## 调用

```text
使用 $agent-handoff 预览并安全更换当前 Codex 任务。
```

Skill 先给出只读 preview；只有取得明确换届授权后，才创建目标任务和退役来源任务。

## 必要输入

换届前必须提供或能够从权威位置读取：

```yaml
role_id: <稳定角色 ID>
role_contract_ref: <角色卡、MANDATE、项目合同或等价权威>
source_task: <当前角色持有者>
adoption_report_to: <采用结果接收者>
inbound_routes: <完整输入路由；无则明确为空>
outbound_routes: <完整输出路由；无则明确为空>
authority_refs: <现有权限与保留决定>
mainline_restore_point: <唯一恢复点>
```

Skill 不内置 L1、L2、L3、秘书、部长、项目负责人或审查者类型，也不根据标题推断角色。独立审查是外部合同中的可选路由：合同声明时保留，未声明时不新增。

## 核心流程

1. `preview` 锁定 `rotation_id + role_id`、外部合同、真实现场、完整路由和恢复点。
2. 阶段 A 冻结来源任务并创建一次；只有 `clientThreadId` 时记录后结束，不重试。
3. 新任务 fresh 核对并向指定接收者返回 `ADOPTED` 或 `BLOCKED`，然后结束。
4. 阶段 B 切换唯一角色映射和合同指定路由，退役并归档来源任务。
5. 全部门禁成立后发送一次 `CUTOVER_COMMITTED`；目标按既有主线授权执行一次、待命、请求决定或报告 blocker。

全程不持续等待或轮询。同一激活 identity 重放不重复执行。

## 旧版兼容边界

`v1.1.0` 是最后一个内置 `l3_coordinator`、`l2_coordinator`、`l1_implementer` 和 `l1_reviewer` 的已发布版本。当前候选是破坏性接口变更：旧恢复包不能自动映射到新的组织角色，也不能自动补齐固定 reviewer 或固定部门路由。

处理旧包时保留来源任务和原路由；取得现行外部角色合同后重新 preview。旧标签继续保留历史实现，不修改既有发布记录。

## 安装

命名说明：项目／仓库为 `skill_agent_handoff`（[公开仓库](https://github.com/Solismuchengxue/skill_agent_handoff)），技能 ID 为 `agent-handoff`，显示名为 `Agent Handoff / 任务交接`。本次只改名称与引用，不扩大 Codex 之外的平台支持；既有版本、制品名称与哈希保留；正式五文件已完成命名迁移的文件核验与显式入口读取，不包含工作区候选。

维护者已验证固定提交 `b667180b0233e09bbda5978b6b1aa9086cc76d5b` 导出的本地安装包，完成普通目录切换和显式加载验收；本次源码交付不附带安装包下载。制品身份、安装证据、更新与回滚边界见[固定安装验收报告](docs/fixed_install_package_review.md)。

普通安装目录不会跟随源码编辑自动更新。后续更新必须重新选择固定提交、生成并核验候选、取得消费入口切换授权，再验证新会话加载。不要用未固定版本的安装命令代替本包交付；历史 `v1.1.0` 是旧接口，不是当前接口的安装或回滚替代品。

安装后仍需显式使用 `$agent-handoff`；普通相似请求不会隐式触发。

## 文档导航

| 文档 | 用途 |
| --- | --- |
| [项目蓝图](docs/blueprint.md) | 项目意图、范围与成功标准 |
| [设计说明](DESIGN.md) | 架构概要和详细协议索引 |
| [外部角色合同](skills/agent-handoff/references/role_contract.md) | 角色身份、路由与权限输入 |
| [换届协议](skills/agent-handoff/references/rotation_protocol.md) | 两阶段切换、激活与恢复 |
| [恢复包](skills/agent-handoff/references/handoff_packet.md) | 新任务的最小入口格式 |
| [固定安装验收报告](docs/fixed_install_package_review.md) | 固定提交、制品、加载证据和交付收口 |

## 当前状态

截至 2026-10-17，本次名称迁移已获 D60 `NAMING_MIGRATION_ACCEPTED_SCOPE_LIMITED`：正式技能仍为五文件／20,978 字节，`allow_implicit_invocation=false` 保持；工作区七文件候选未发布。既有 tag、Release、ZIP 和 manifest 不改写，也不增加功能或支持平台。本次重启后的权限／根有限复验通过，旧源码目录已由用户移除；checkpoint 外置保全及剩余未知见[固定安装验收报告](docs/fixed_install_package_review.md#当前命名迁移状态)。此结论不外推未来所有重启或真实换届；上轮收口（2026-10-17）仅作本地文档同步，当时未追加提交或推送。

### 历史实现与验证记录

外部角色合同实现已形成固定提交，使用 12 个基础状态回放和 12 个角色合同事件回放验证通用角色、直接汇报、可选审查、路由漂移、采用接收者、现场可见性、standby 和幂等激活。维护者本机固定安装状态为 `INSTALLED_LOAD_VERIFIED`，真实换届为 `NOT_RUN`。源码交付与版本发布分开：新版本 tag、Release 和安装资产仍待独立决定，历史 `v1.1.0` 保留旧接口。证据时效、适用范围与交付边界统一见验收报告。
