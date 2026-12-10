---
name: agent-handoff
description: Use a standalone $agent-handoff invocation to pass context to one new Local chat in the same saved project and working directory. The successor confirms receipt, archives the source chat with its history, then decides how to continue.
---

# Agent Handoff / 任务交接

## 默认直接换届

用户在来源聊天直接裸调用 `$agent-handoff`，即授权把当前工作交给同一个已保存项目中的一个新 Local 聊天。接班确认同目录并收到交接稿后归档来源，保留历史。

只有这类裸调用才进入创建流程。维护、审查、讨论和接班载荷按各自的请求处理。带有旧控制参数的调用只说明当前入口，保留原现场。已有同一笔派发或创建未决时，沿原收据对账，避免重复创建或并行接手。

1. 用已知信息整理交接稿，写清现行目标、最新用户决定、已完成事项、停点、剩余问题、已知权限边界和必要的项目文件路径。

   标明不确定项、未提交改动及用户要求停止或保留的工作。只用本聊天已有的工作上下文，引用必要的项目路径，省略凭据、私密信息和完整聊天记录。

2. 用当前工具 schema 和 `list_projects` 核对来源的唯一已保存项目。取得本来源聊天实际的 `threadId`、`hostId`、`projectId`、cwd 和原生显示标题 `title`。

   确需补取元数据时，只用一次 `list_threads` 的 Codex Local 历史页，按本聊天实际 ID 精确匹配。若只有标题缺失，可用 `read_thread` 且设 `includeTurns=false`，按同一来源 ID 补查。

   若列表漏掉 Windows Local 项目，将原生来源元数据中已核的 `projectId` 和实际 cwd 传给[本机项目核验脚本](scripts/verify_local_project.py)的 `--project-id` 与 `--cwd`，只读确认该登记恰有一个根目录且等于来源 cwd。候选歧义、当前聊天身份或登记不可核时停止创建，保留原现场。

3. 调用一次 `create_thread`，指定实际项目 ID 和 `target.environment.type=local`，将下方载荷直接作为初始提示。

   默认把已核实的来源显示标题原样传给创建参数 `title`，保留括号、空格等原有格式。用户明确指定新标题时使用指定值。无法取得来源标题时省略 `title` 并在回执中说明。

   把本轮用户裸调用授权和可核实的来源标识放进载荷，以供接班核验。其他创建选项按当前 schema 和用户指定值提交，其余用宿主默认。创建结果在准备或不明确时保留收据，禁止重试创建。

4. 来源自派发起停止已交接的工作，按创建收据报告并结束当前回合。

   最终回复按工具合同使用返回的 `::created-thread{threadId="..."}` 或 `::created-thread{clientThreadId="..."}`，单独占一行。创建成功时报告接班已创建，归档结果由接班凭实际收据报告。

交接管理限本次唯一接班和归档本次来源。归档保留原聊天历史与共享项目现场。其他聊天及外部引用留在交接范围之外。

### 接班载荷模板

将实际来源标识、目录和交接稿填入下方模板，直接作为创建请求的初始提示。

```text
接班载荷，非技能调用。

本次来源的 threadId 为 <来源实际 threadId>，hostId 为 <来源实际 hostId>，预期项目目录为 <来源实际 cwd>。
来源用户直接裸调用 $agent-handoff，授权在确认同目录并收到交接稿后归档这个来源聊天，保留历史。<可取得的来源用户消息或回合标识>
<交接稿>

先核对实际工作目录，确认与预期一致且已经收到交接稿。这个确认只涉及聊天交接。判断待办、推进业务或写入项目文件均放在归档确认之后。目录不符、交接稿不可用或归档授权无法核实时，保留来源并报告停点。

确认同目录并收到交接稿后，用原生派发来源标识核对载荷中的来源 threadId，并只读核对该来源的主机与 cwd 和自身现场一致。只向这个已核对、且不是本聊天的来源调用一次原生 set_thread_archived，显式传入来源 threadId、hostId、source=codex 和 archived=true。按当前工具合同处理授权或平台批准。授权被拒、身份不符、缺少可用工具或回执未确认时，保留可核实的状态，如实报告，不重试创建或替换归档目标。仅在原生回执确认该来源已归档时报告退役完成。

归档确认后，根据项目现场、交接稿和本聊天可核实的现行授权自行判断下一步。有可执行事项就在本轮继续，无待办则待命，受阻则报告具体停点。归档授权只覆盖本次来源聊天。保留用户决定、已完成结论和应保护的现场，在本聊天汇报归档结果及后续进展。
```
