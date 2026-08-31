"""用事件序列回放三类角色换届门禁；不调用任何 Codex 任务接口。"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RoleState:
    profile: str
    source_task: str
    target_l2: str
    fixed_reviewer: str | None = None
    mainline_restore_point: str = ""
    has_uncommitted: bool = False
    workspace_visible: bool = True
    evidence_inherited: bool = True
    unresolved_findings: dict[str, str] = field(default_factory=dict)
    authority_covers_next_action: bool = True
    identity_drift: bool = False
    resume_blocker: str | None = None
    frozen: bool = False
    target_task: str | None = None
    client_thread_id: str | None = None
    thread_id: str | None = None
    adopted: bool = False
    mapping: str = "source"
    source_pinned: bool = True
    source_renamed: bool = False
    source_archived: bool = False
    committed: bool = False


class Replay:
    def __init__(self, case: dict[str, Any]) -> None:
        self.errors: list[str] = []
        self.activation_identities: set[str] = set()
        self.activated_actions: list[str] = []
        self.approval_cards: list[str] = []
        self.blocker_reports: list[str] = []
        self.rotation_order = case.get("rotation_order", [])
        self.roles = {
            name: RoleState(
                profile=data["profile"],
                source_task=data["source_task"],
                target_l2=data["target_l2"],
                fixed_reviewer=data.get("fixed_reviewer"),
                mainline_restore_point=data.get("mainline_restore_point", ""),
                has_uncommitted=data.get("has_uncommitted", False),
                workspace_visible=data.get("workspace_visible", True),
                evidence_inherited=data.get("evidence_inherited", True),
                unresolved_findings=dict(data.get("unresolved_findings", {})),
                authority_covers_next_action=data.get(
                    "authority_covers_next_action", True
                ),
                identity_drift=data.get("identity_drift", False),
                resume_blocker=data.get("resume_blocker"),
            )
            for name, data in case["roles"].items()
        }
        self.routes = dict(case.get("routes", {}))
        profiles = {role.profile for role in self.roles.values()}
        if {
            "l2_coordinator",
            "l1_implementer",
            "l1_reviewer",
        }.issubset(profiles):
            self.error("MULTI_ROLE_TRANSACTION_FORBIDDEN")

    def error(self, code: str) -> None:
        if code not in self.errors:
            self.errors.append(code)

    def target_reviewer(self, task_ref: str) -> RoleState | None:
        for role in self.roles.values():
            if role.profile == "l1_reviewer" and role.target_task == task_ref:
                return role
        return None

    def apply(self, event: dict[str, Any]) -> None:
        kind = event["type"]
        role = self.roles.get(event.get("role", ""))

        if kind == "freeze":
            assert role is not None
            role.frozen = True
        elif kind == "source_action":
            assert role is not None
            if role.frozen:
                self.error("SOURCE_ACTION_AFTER_FREEZE")
        elif kind == "create":
            assert role is not None
            role.target_task = event["target_task"]
            if event["receipt_kind"] == "client":
                role.client_thread_id = event["receipt"]
            else:
                role.thread_id = event["receipt"]
        elif kind == "adopt":
            assert role is not None
            if not role.frozen:
                self.error("SOURCE_NOT_FROZEN")
            elif not role.thread_id:
                self.error("FINAL_TASK_REF_REQUIRED")
            elif (
                role.profile == "l1_implementer"
                and role.has_uncommitted
                and not role.workspace_visible
            ):
                self.error("WORKSPACE_NOT_VISIBLE")
            else:
                role.adopted = True
        elif kind == "report":
            assert role is not None
            recipient = event["recipient"]
            if role.profile == "l1_implementer" and recipient != "reviewer":
                self.error("IMPLEMENTER_REPORT_ROUTE_INVALID")
            if role.profile == "l1_reviewer" and recipient != "l2":
                self.error("REVIEWER_REPORT_ROUTE_INVALID")
        elif kind == "record_pass":
            assert role is not None
            closure_refs = event.get("closure_evidence_ref", {})
            for finding_id in event.get("closes", []):
                if finding_id not in role.unresolved_findings:
                    continue
                if not closure_refs.get(finding_id):
                    self.error("FINDING_CLOSURE_EVIDENCE_REQUIRED")
                    continue
                del role.unresolved_findings[finding_id]
        elif kind == "set_route":
            route_name = event["name"]
            route_value = event["value"]
            if route_name == "implementer_to_reviewer":
                reviewer = self.target_reviewer(route_value)
                if reviewer is not None and not reviewer.adopted:
                    self.error("REVIEWER_ROUTE_BEFORE_ADOPTION")
                    return
            self.routes[route_name] = route_value
        elif kind == "switch_mapping":
            assert role is not None
            if not role.adopted:
                self.error("MAPPING_BEFORE_ADOPTION")
            else:
                role.mapping = "target"
        elif kind == "unpin_source":
            assert role is not None
            role.source_pinned = False
        elif kind == "rename_source":
            assert role is not None
            role.source_renamed = True
        elif kind == "archive_source":
            assert role is not None
            role.source_archived = True
        elif kind == "commit":
            assert role is not None
            self.commit(event["role"], role)
        elif kind == "send_cutover":
            assert role is not None
            self.send_cutover(event["role"], role, event)
        else:
            raise ValueError(f"unknown event type: {kind}")

    def commit(self, name: str, role: RoleState) -> None:
        if not role.thread_id:
            self.error("FINAL_TASK_REF_REQUIRED")
        if not role.adopted:
            self.error("TARGET_NOT_ADOPTED")
        if role.mapping != "target":
            self.error("UNIQUE_MAPPING_NOT_SWITCHED")
        if not role.frozen:
            self.error("SOURCE_NOT_FROZEN")
        if role.source_pinned:
            self.error("SOURCE_STILL_PINNED")
        if not role.source_renamed:
            self.error("SOURCE_NOT_RENAMED")
        if not role.source_archived:
            self.error("SOURCE_NOT_ARCHIVED")
        if not role.evidence_inherited:
            self.error("EVIDENCE_NOT_INHERITED")
        if not role.mainline_restore_point:
            self.error("MAINLINE_RESTORE_POINT_MISSING")

        if role.profile == "l1_implementer":
            if self.routes.get("implementer_to_reviewer") != role.fixed_reviewer:
                self.error("IMPLEMENTER_ROUTE_MISMATCH")
            if (
                self.rotation_order == ["reviewer", "implementer"]
                and "reviewer" in self.roles
                and not self.roles["reviewer"].committed
            ):
                self.error("DUAL_L1_ORDER_INVALID")
        elif role.profile == "l1_reviewer":
            if self.routes.get("implementer_to_reviewer") != role.target_task:
                self.error("REVIEWER_INBOUND_ROUTE_MISMATCH")
            if self.routes.get("reviewer_to_l2") != role.target_l2:
                self.error("REVIEWER_OUTBOUND_ROUTE_MISMATCH")
        elif role.profile == "l2_coordinator":
            if self.routes.get("reviewer_to_l2") != role.target_task:
                self.error("L2_ROUTE_MISMATCH")

        if not self.errors:
            role.committed = True

    def send_cutover(
        self, name: str, role: RoleState, event: dict[str, Any]
    ) -> None:
        if not role.committed:
            self.error("CUTOVER_NOT_COMPLETE")
            return
        if event.get("message_type") != "CUTOVER_COMMITTED":
            self.error("CUTOVER_MESSAGE_TYPE_INVALID")
            return
        if event.get("profile") != role.profile:
            self.error("CUTOVER_PROFILE_MISMATCH")
            return
        if event.get("new_role_mapping") != role.target_task:
            self.error("CUTOVER_MAPPING_MISMATCH")
            return
        if event.get("effective_routes") != self.routes:
            self.error("CUTOVER_ROUTES_MISMATCH")
            return

        required = (
            "rotation_id",
            "resume_mode",
            "resume_authority_ref",
            "next_action",
            "next_action_recipient",
            "next_stop_point",
            "recovery_packet_ref",
        )
        if any(not event.get(field_name) for field_name in required):
            self.error("CUTOVER_FIELD_MISSING")
            return

        identity = "|".join(
            (event["rotation_id"], role.profile, event["new_role_mapping"])
        )
        if identity in self.activation_identities:
            return
        self.activation_identities.add(identity)

        resume_mode = event["resume_mode"]
        if resume_mode == "auto_resume":
            if (
                not role.authority_covers_next_action
                or role.identity_drift
                or role.resume_blocker
            ):
                self.error("AUTO_RESUME_NOT_AUTHORIZED")
                return
            self.activated_actions.append(f"{name}:{event['next_action']}")
        elif resume_mode == "decision_required":
            self.approval_cards.append(identity)
        elif resume_mode == "blocked":
            self.blocker_reports.append(identity)
        else:
            self.error("RESUME_MODE_INVALID")

    def result(self) -> dict[str, Any]:
        return {
            "errors": sorted(self.errors),
            "committed": sorted(
                name for name, role in self.roles.items() if role.committed
            ),
            "routes": self.routes,
            "unresolved_findings": {
                name: sorted(role.unresolved_findings)
                for name, role in sorted(self.roles.items())
            },
            "activation_identities": sorted(self.activation_identities),
            "activated_actions": self.activated_actions,
            "approval_cards": len(self.approval_cards),
            "blocker_reports": len(self.blocker_reports),
        }


def assert_expected(
    case_name: str, actual: dict[str, Any], expected: dict[str, Any]
) -> list[str]:
    failures = []
    for key, expected_value in expected.items():
        actual_value = actual.get(key)
        if actual_value != expected_value:
            failures.append(
                f"{case_name}.{key}: expected={expected_value!r}, actual={actual_value!r}"
            )
    return failures


def main() -> int:
    fixture = Path(__file__).parent / "fixtures" / "role_profile_cases.json"
    cases = json.loads(fixture.read_text(encoding="utf-8"))
    failures = []
    for case in cases:
        replay = Replay(case)
        for event in case["events"]:
            replay.apply(event)
        failures.extend(assert_expected(case["name"], replay.result(), case["expected"]))

    if failures:
        print("ROLE_PROFILE_REPLAY_FAIL")
        for failure in failures:
            print(failure)
        return 1

    print(f"ROLE_PROFILE_REPLAY_PASS cases={len(cases)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
