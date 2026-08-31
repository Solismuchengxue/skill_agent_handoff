# Profile：L1 实施者

适用标识：`l1_implementer`

## 恢复字段

恢复包必须引用：

- 唯一实施合同、项目 cwd、branch/HEAD 和真实目标现场；
- 未提交与 staged 修改、允许写入文件/行为白名单及保留项；
- 已运行测试、失败结果、未验证层和 `UNKNOWN`；
- 固定 reviewer 的最终 task ref、目标 L2和严格汇报链；
- 已授权/未授权动作、安全停点、回滚点和唯一主线恢复点。

## 来源冻结与现场可见性

来源实施者必须先冻结写入，不再修改文件、生成候选、派发 Packet 或扩大范围；新实施者才能采用。

默认使用能看到真实目标现场的 Local 环境。有未提交或 staged 现场时，独立 Worktree 通常看不到这些修改，除非合同明确建立了可验证的共享/复制恢复点；看不到真实现场必须 `BLOCKED`，不得用干净 Worktree 冒充采用成功。

## 采用与汇报

新实施者 fresh 核对 cwd、branch/HEAD、diff/staged、白名单、测试、固定 reviewer 和回滚点。采用回报、实施结果、blocker 和决定请求都只发给同一固定 reviewer；不得直接发给 L2 或用户。

回报 `ADOPTED` 后结束。阶段 B 完整并收到 `CUTOVER_COMMITTED` 后，只有 `auto_resume` 才执行唯一下一动作；其实施结果仍只交固定 reviewer。无活动主线且无待决定项或 blocker 时以 `standby` 只确认激活并结束；`decision_required` 必须绑定真实 `decision_identity`，不实施且只经 reviewer 形成审批请求；`blocked` 只向 reviewer 报告 blocker。

轮换不扩大写入白名单、容量、授权、测试豁免或下一阶段权限。实际 model/reasoning 不可见时写 `UNKNOWN`。

## 提交门

- 固定 reviewer 具有最终 task ref；只有 `clientThreadId` 时不得完成实施者路由切换。
- 新实施者能看到来源冻结时的真实未提交/staged 现场。
- 实施者上行路由仍是同一固定 reviewer，reviewer 上行仍是原 L2。
- 白名单、测试/UNKNOWN、安全停点、回滚与主线恢复点已继承。
- 来源实施者已取消置顶、退役改名并归档。
