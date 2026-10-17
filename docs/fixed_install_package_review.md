# 固定安装验收与交付报告

证据日期：2026-09-23。范围：固定提交的本机安装与显式加载验收，以及源码交付边界；不是 Release 或跨设备运行认证。

## 固定制品身份

| 项目 | 固定值 |
| --- | --- |
| 来源仓库 | `git@github.com:Solismuchengxue/skill_codex_task_rotation.git` |
| 来源 commit | `b667180b0233e09bbda5978b6b1aa9086cc76d5b` |
| 技能子树 | `skills/codex-task-rotation` |
| 子树 tree | `0654e6cc2f5bb1da0ba0e9962b646296eef1243a` |
| 安装包名称 | `codex-task-rotation-b667180.zip` |
| ZIP SHA256 | `40e991b81ff675d4833f3178e2b63636335de28953b12647a1c981b0dab59116` |
| 版本标识 | `commit-b667180`；未赋予 Release tag |

包内只有顶层 `codex-task-rotation/` 下的以下五个文件。manifest 在包外，不向技能正文注入安装器 metadata；本包不宣称由 `gh skill install` 安装。

| 包内相对路径 | 字节数 | SHA256 |
| --- | ---: | --- |
| `SKILL.md` | 4557 | `ee2ad3bea01dbb88ba16cb75df9a3722b53f9427bcefa1651b5e37442f199120` |
| `agents/openai.yaml` | 304 | `d096f6cc053936031db3276e310e3799a9e6d0647745fb0912875ef3933b2de5` |
| `references/handoff_packet.md` | 4607 | `c3b69d73b7d6057958ecdfc0d2cb2dec815f017932d3df5026f528a678a323ed` |
| `references/role_contract.md` | 3761 | `800990bf399a50cc6073995725de7d5ee170d1246786f6ba6127b6176b30b8f4` |
| `references/rotation_protocol.md` | 7727 | `aea2cdc67baa02225392aaf0cf5a839bac2fc2ba93ae6a1bd4828631272a219d` |

ZIP、manifest 和准备期构建脚本仅作为本地制品保留，不在本次源码提交中，也未上传 Release 资产。公开仓库不依赖本地临时目录的链接。

## 安装与加载证据

| 层 | 结论 | 依据与限制 |
| --- | --- | --- |
| 制品完整性 | PASS | 来源提交、源码及准备期消费文件集合和原始字节一致；ZIP CRC、解包逐字节核对通过 |
| 安装完整性 | PASS | 安装执行方回报入口已由 Junction 切换为普通目录，五个文件哈希匹配 |
| 选择器发现 | PASS | 用户在新会话通过技能选择器显式选择 |
| 显式加载 | PASS | 独立验收会话完整读取入口、角色合同及协议，正确说明八个必需字段和采用/激活分离 |
| 综合安装状态 | INSTALLED_LOAD_VERIFIED | 只覆盖已验收本机固定安装 |
| 真实任务换届 | NOT_RUN | 没有以安装验收触发换届业务动作 |
| 回滚执行 | false | 本次未使用回滚 |

最初验收会话的注入技能清单没有列出本技能，按当时条件记录 discovered=false、loaded=false；后续选择器发现与显式加载是独立证据，不改写初始观察。普通文件读取不替代新会话加载证据，显式加载通过也不代表隐式调用通过；`allow_implicit_invocation=false` 保持不变。

切换收据保留当时 `SWITCHED_PENDING_LOAD_VERIFICATION`、`load_verification=NOT_VERIFIED` 的历史快照，最终状态由后续验收补充，不改写收据。精确本机位置、任务标识、收据和授权追溯保留于维护者既有本地记录，不进入公开报告。

## 验证

| 检查 | 已有结果 |
| --- | --- |
| Skill creator 的 `quick_validate.py` 检查解包技能 | exit 0，Skill is valid |
| 同提交 `tests/replay_rotation.py` | 12/12 PASS |
| 同提交 `tests/replay_role_contracts.py` | 12/12 PASS |
| `python -B tests/validate_repository.py` | 文档收口时 37 个本地文本文件通过 UTF-8、空白、末尾换行及相对链接检查 |
| `git diff --check` | 文档收口检查通过 |

37 包含 ignored 本地证据和验证副本，不是公开仓库固定文件数。合成状态机验证只支持协议逻辑，不证明真实 Codex 换届或跨设备安装。当前文档交付不改变技能字节，也不重新生成已验收包。

## 固定交付复现

1. 锁定上表完整 commit，从该 Git 对象导出 `skills/codex-task-rotation` 和同提交 `tests`；不得从脏工作树或活动消费入口打包。可使用 `git archive --format=zip <commit> skills/codex-task-rotation tests` 导出到全新隔离目录。
2. 比较技能完整文件集合与上表逐文件哈希。最终安装 ZIP 只包含五个技能文件，按相对路径排序，顶层为 `codex-task-rotation/`；使用 Python `zipfile.ZipInfo`，固定时间 `(2026, 9, 23, 0, 0, 0)`、`ZIP_STORED`、`external_attr = 0o100644 << 16`，其余字段采用默认值。准备期使用 Python 3.12.2；其他实现必须核对最终 ZIP 哈希，不假定不同打包器输出相同。
3. 包外 manifest 记录来源仓库、完整 commit、技能子树/tree、包名称与 SHA256，以及每个文件的路径、字节数和 SHA256。核对 CRC、解包完整集合和逐字节一致性。
4. 对同提交隔离副本运行上述 Skill 校验和两个静态回放。不得以功能测试创建、归档或替换真实任务。
5. 不覆盖已有验收包；复现必须使用新的输出目录。传递制品时连同 manifest 核对接收端哈希。哈希只证明内容一致，不是签名或来源认证。

本报告给出公开复现所需身份与算法，不宣称仓库已经提供自动构建工具或安装包下载。制品传输、消费入口切换和新会话验收均需各自适用授权。

## 更新与回滚边界

普通安装目录不会跟随源码编辑自动变化。更新需重新选定固定提交、生成隔离候选并验证，再取得明确切换授权；先保留原入口身份和证据，再移动候选，并在新会话验收。两次移动之间有短暂空窗，不宣称原子切换。

本次原 Junction 保留在技能扫描目录之外。仅当候选目录未被后续修改、原 Junction 身份与其源码目标仍匹配切换前证据时，才可在授权内移走候选并恢复原入口。源码已漂移或目标路径已占用时停止，不能把重新链接当作内容回滚。历史 `v1.1.0` 是旧 profile 接口，不是本包的回滚替代品。

制品、manifest、原 Junction、切换收据及历史证据继续保留。解包验证副本与准备/失败槽位只是未来可评估的清理候选，不能据槽位定义推断实体存在或允许删除。未确认的失败导出保持 UNKNOWN。删除前须核实精确目标、链接属性和授权；不得递归沿 Junction 删除源码。本次文档交付不删除任何文件或目录。

## 交付收口（2026-09-23）

README、DESIGN、蓝图和本报告已分离源码、制品、安装、加载与真实运行状态，修正“尚未提交”“当前未安装”的过期描述。公开报告移除非必要本机绝对路径、真实任务标识及私有临时链接，完整本地证据保留于既有 ignored 记录，不另建备份。

本次授权仅允许上述四份文档提交和 SSH 普通 push，并明确允许既有接口提交 `b667180b0233e09bbda5978b6b1aa9086cc76d5b` 随推送交付。当前工作树中另有的 AGENTS 治理修改、TODO/DEVLOG 与 tmp 不纳入本次文档提交；既有接口提交本身的历史内容不重写。实际提交及远端一致性由交付回执记录，不由本文预先宣称。

### 推送前远端快照

2026-09-23，Git over SSH 的 `git ls-remote --heads --tags origin` 核验结果：

| 引用 | SHA |
| --- | --- |
| `refs/heads/main` | `fbe4957d28b842c6f91a00adb7325d8fafb9c802` |
| `refs/tags/v1.0.0` | tag `13b5cb1c66107920a30573ba1ec834ecd22a971d`；peeled commit `fa065bf7d122fe2f05c4ba54d6f13590ec089d27` |
| `refs/tags/v1.1.0` | tag `88562e23ca073892eb2c939c86a2b6c0838ade32`；peeled commit `fbe4957d28b842c6f91a00adb7325d8fafb9c802` |

此前同日通过 `gh api repos/Solismuchengxue/skill_codex_task_rotation/releases` 取得两条可见正式 Release：`v1.1.0`（2026-08-31T14:22:45Z）及 `v1.0.0`（2026-08-31T12:45:14Z），均非 draft、非 prerelease。认证状态检查失败与公开 API 读取成功是独立事实，不宣称认证已修复；SSH 查询成功也不依赖该认证检查结论。

此表是明确的推送前快照，不应解释为文档提交后的 main 状态。源码普通推送不等于新版本发布：本次不创建 tag、Release 或上传资产，不安装、不改变配置、不执行真实换届。版本号、迁移说明与新版本发布仍待独立决定；外部验收由授权验收方完成。

## 名称映射（2026-10-17）

当前项目／仓库名称为 `skill_agent_handoff`，技能 ID 为 `agent-handoff`，显示名为 `Agent Handoff / 任务交接`，当前源码目录为 `skills/agent-handoff`。本报告前文保留原始仓库、技能子树、包名、哈希和验收时点，不改写历史。

正式五文件的命名派生仅以 `v2.0.0` 对应提交 `932b8862f7ade4093509ffee142c7cf1592effb6` 为实现基线，替换技能标识与显示名；原协议、依赖及 `allow_implicit_invocation=false` 不变，不扩大支持平台或动作权限。工作区未发布候选不属于本次纯命名交付；正式五文件已完成命名迁移的文件完整性核验与显式入口全文读取。仅这些文件检查不替代自动发现、隐式调用或真实换届验收，后续重启复验单独记录于下表；前序安装、选择器发现及显式加载的原证据保留。原 tag、Release、ZIP 与 manifest 内容保持不变。

### 当前命名迁移状态

以下为 2026-10-17 的最终命名迁移补充。D60 已裁决 `NAMING_MIGRATION_ACCEPTED_SCOPE_LIMITED`，仅接受本次重启后的新根／受限权限、旧目录缺失及 checkpoint 外置保全，不外推未来所有重启或业务验收。前文保留原证据日期，不把历史安装、回滚或待发布描述当作当前动作授权。前序命名 Git 交付保持；上轮收口（2026-10-17）仅作本地文档同步，当时未追加暂存、提交或推送，不创建或修改 tag、Release、ZIP、manifest，也不发布开发候选。

| 层 | 当前事实 | 限制 |
| --- | --- | --- |
| 正式实现 | 固定 `v2.0.0` 提交的五文件名称派生，共 20,978 字节 | 仅替换技能 ID 与显示名，协议不升级；policy=false、无 dependencies |
| 开发候选 | 工作区另有七文件／69,577 字节候选 | 未纳入本次提交或正式安装，不把候选提示语、控制通知或恢复策略发布 |
| 安装与入口 | 五文件集合、大小、SHA256 和显式入口全文读取已核对 | 文件读取不冒充原生选择器发现、隐式调用或真实换届通过 |
| 桌面实际回合 | 用户退出并重启 Codex 后，三个原负责人 fresh 回合的默认 cwd／Git 均为各自新根，原任务及 Saved Project 身份保持；有效权限为 workspace-write／on-request／auto_review，各仅新项目根＋原可视化目录 | 原代理未暴露 approval_policy 而回报的 `UNKNOWN` 保留；秘书从各同一新 turn_context 补核 on-request，不由 config 或菜单推断；CLI cold 回执不替代 Desktop 实际回合 |
| 本次重启有限复验 | 本次用户重启后的权限／根复验通过，已获 D60 有限验收 | 原时点第二次冷重启 `NOT_RUN` 保留为历史；不签所有未来重启稳定、自动发现或业务运行 PASS |
| 配置边界 | 本次助手未写全局配置，本次只读核验首末 SHA256 一致 | 更早配置哈希变化的精确 diff、写入者仍 `UNKNOWN`，不能完整还原；不声称整个迁移跨重启字节未变，不调整全局默认或历史信任项 |
| 旧安装入口 | 仅已核同的旧五文件入口送入 Windows 回收站，仍可恢复 | 未永久删除或清空回收站 |
| 旧源码副本 | 用户退出 Codex 后自行移除旧 `skill_codex_task_rotation` 根，独立核对路径已不存在；本次文档同步前的新目录整体指纹与移除前一致，HEAD、20 项 dirty 及空暂存保持 | 助手此前 `RECYCLE_BLOCKED` 及 `0x80270021` 回收失败保留，不改写为助手删除成功；用户手动回收位置／可恢复性 `NOT_VERIFIED`，原占用者 `UNKNOWN`；本轮无删除或权限调整 |
| checkpoint 保全 | 用户明示许可外置保留 41 字节原文、完整 ref 名、SHA256 及 tree OID，新库未补 ref | 外置保全不等于新库同 ref 或 refs 全集相等，也不是未来 GC 持久性保证；具体位置及原始证据仍由既有本地记录引用 |

名称派生后正式五文件如下；它不是既有 `v2.0.0` ZIP 的重新生成或替换：

| 相对路径 | 字节 | SHA256 |
| --- | ---: | --- |
| `SKILL.md` | 4555 | `105e6639a9feeee7f759436a8c63a55c2ff9ab11740bae7ac8adb6e268ab2d85` |
| `agents/openai.yaml` | 308 | `f68a69a792f2c6f63c0e88481ff9bffb7bac429dda424d02af3db7606334f1da` |
| `references/handoff_packet.md` | 4617 | `7beed872b8aca14447c2a708b463f228e6404a90f30d3405ce58a7494186bf9c` |
| `references/role_contract.md` | 3761 | `800990bf399a50cc6073995725de7d5ee170d1246786f6ba6127b6176b30b8f4` |
| `references/rotation_protocol.md` | 7737 | `2a5e64ab9ccd2aeca3e20984884acf20beca0239aaa0deb62c8bd6ec848b17be` |
