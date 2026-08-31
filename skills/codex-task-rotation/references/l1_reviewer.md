# Profile：L1 审查者

适用标识：`l1_reviewer`

## 恢复字段

恢复包必须引用：

- 审查对象 identity、Review Packet、目标路径、commit/diff 和冻结边界；
- 未关闭 `Critical`、`Important`、`FAIL`、blocker 与其证据引用；
- 已审/未审范围、未验证层和 `UNKNOWN`；
- 来源实施者、其固定 reviewer 路由和目标 L2；
- 当前审查停点、回滚点和唯一主线恢复点。

## 来源冻结与 fresh 审查

冻结前，L2 必须让在途 Review 完成，或记录精确停点并暂停实施者发送新 Packet。来源 reviewer 冻结后不再接收新 Packet、发布新 Review 结论或指挥实施者，但仍保留原角色映射和原路由作为恢复锚点，直到新 reviewer 采用并完成路由切换。冻结窗口内不得让新 Packet 落入无人处理状态。

新 reviewer 不得盲继承旧 PASS。它先验证 Packet identity、路径/commit/diff 和被恢复包标记为漂移的范围，再 fresh 复核与当前决定相关的范围；没有冲突时不全文重读所有上游治理合同。

未关闭 `FAIL/Critical/Important` 使用稳定 `finding_id + evidence_ref`，默认持续有效。新 PASS 必须逐项列出 `closure_evidence_ref`；缺少关闭证据的 finding 继续进入新 Review 结果和后续恢复包。

## 采用、路由与汇报

新 reviewer 的采用回报和 Review 汇总只发给目标 L2。Reviewer 不直接指挥实施者；需要修订时通过 Review 结论由 L2继续指派。

回报 `ADOPTED` 后结束。阶段 B 完整并收到 `CUTOVER_COMMITTED` 后，只有 `auto_resume` 才从活动 Packet 恢复点执行唯一 fresh 审查动作，结果仍只向 L2汇总；无活动主线且无待决定项或 blocker 时以 `standby` 只确认激活并结束；`decision_required` 必须绑定真实 `decision_identity`，只向 L2形成一张里程碑审批卡；`blocked` 只向 L2报告精确 blocker。

实施者汇报目标只能在新 reviewer 取得最终 task ref 并明确 `ADOPTED` 后切换。切换前保持旧 reviewer 和原路由，避免审查空窗；只有 `clientThreadId` 不足以切换。

## 提交门

- 实施者上行路由已切到新 reviewer，新 reviewer 上行路由仍指向原 L2。
- Packet identity、未关闭 findings、已审/未审范围和 `UNKNOWN` 已引用继承。
- 来源 reviewer 已取消置顶、退役改名并归档。
- reviewer 与 implementer 同时需要换届时，本角色先完整提交，再开始 implementer 换届。
