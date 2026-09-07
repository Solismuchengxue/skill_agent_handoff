"""用合成事件回放外部角色合同换届门禁；不调用 Codex 任务接口。"""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RoleState:
    role_id: str
    role_contract_ref: str
    source_task: str
    adoption_report_to: str
    inbound_routes: dict[str, dict[str, str]]
    outbound_routes: dict[str, dict[str, str]]
    authority_refs: list[str]
    mainline_restore_point: str
    allowed_next_recipients: list[str] = field(default_factory=list)
    has_uncommitted: bool = False
    workspace_visible: bool = True
    evidence_inherited: bool = True
    role_contract_inherited: bool = True
    unresolved_findings: dict[str, str] = field(default_factory=dict)
    pending_decisions: list[str] = field(default_factory=list)
    authority_covers_next_action: bool = True
    has_active_mainline: bool = True
    identity_drift: bool = False
    resume_blocker: str | None = None
    source_pinned: bool = False
    target_pin_required: bool = False
    target_pinned: bool = False
    frozen: bool = False
    create_attempted: bool = False
    target_task: str | None = None
    client_thread_id: str | None = None
    thread_id: str | None = None
    adopted: bool = False
    mapping: str = "source"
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
        self.standby_confirmations: list[str] = []
        self.commit_incomplete = False
        self.routes = deepcopy(case.get("routes", {"inbound": {}, "outbound": {}}))
        self.roles: dict[str, RoleState] = {}

        if len(case.get("roles", {})) != 1:
            self.error("ONE_ROLE_PER_ROTATION_REQUIRED")

        for name, data in case.get("roles", {}).items():
            if not data.get("role_id"):
                self.error("ROLE_ID_REQUIRED")
            if not data.get("role_contract_ref"):
                self.error("ROLE_CONTRACT_REF_REQUIRED")
            if not data.get("adoption_report_to"):
                self.error("ADOPTION_REPORT_TO_REQUIRED")
            if "inbound_routes" not in data or "outbound_routes" not in data:
                self.error("ROUTE_CONTRACT_REQUIRED")
            if not data.get("authority_refs"):
                self.error("AUTHORITY_REFS_REQUIRED")

            self.roles[name] = RoleState(
                role_id=data.get("role_id", ""),
                role_contract_ref=data.get("role_contract_ref", ""),
                source_task=data["source_task"],
                adoption_report_to=data.get("adoption_report_to", ""),
                inbound_routes=deepcopy(data.get("inbound_routes", {})),
                outbound_routes=deepcopy(data.get("outbound_routes", {})),
                authority_refs=list(data.get("authority_refs", [])),
                mainline_restore_point=data.get("mainline_restore_point", ""),
                allowed_next_recipients=list(
                    data.get("allowed_next_recipients", [])
                ),
                has_uncommitted=data.get("has_uncommitted", False),
                workspace_visible=data.get("workspace_visible", True),
                evidence_inherited=data.get("evidence_inherited", True),
                role_contract_inherited=data.get("role_contract_inherited", True),
                unresolved_findings=dict(data.get("unresolved_findings", {})),
                pending_decisions=list(data.get("pending_decisions", [])),
                authority_covers_next_action=data.get(
                    "authority_covers_next_action", True
                ),
                has_active_mainline=data.get("has_active_mainline", True),
                identity_drift=data.get("identity_drift", False),
                resume_blocker=data.get("resume_blocker"),
                source_pinned=data.get("source_pinned", False),
                target_pin_required=data.get("target_pin_required", False),
            )

    def error(self, code: str) -> None:
        if code not in self.errors:
            self.errors.append(code)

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
            if role.create_attempted:
                self.error("DUPLICATE_CREATE")
                return
            role.create_attempted = True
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
            elif role.has_uncommitted and not role.workspace_visible:
                self.error("WORKSPACE_NOT_VISIBLE")
            elif event.get("recipient") != role.adoption_report_to:
                self.error("ADOPTION_REPORT_RECIPIENT_MISMATCH")
            elif self.errors:
                return
            else:
                role.adopted = True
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
            direction = event["direction"]
            if direction not in {"inbound", "outbound"}:
                raise ValueError(f"unknown route direction: {direction}")
            self.routes.setdefault(direction, {})[event["name"]] = deepcopy(
                event["binding"]
            )
        elif kind == "remove_route":
            direction = event["direction"]
            self.routes.setdefault(direction, {}).pop(event["name"], None)
        elif kind == "switch_mapping":
            assert role is not None
            if not role.adopted:
                self.error("MAPPING_BEFORE_ADOPTION")
            else:
                role.mapping = "target"
        elif kind == "pin_target":
            assert role is not None
            role.target_pinned = True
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
            self.commit(role)
        elif kind == "send_cutover":
            assert role is not None
            self.send_cutover(event["role"], role, event)
        else:
            raise ValueError(f"unknown event type: {kind}")

    def commit(self, role: RoleState) -> None:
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
        if role.target_pin_required and not role.target_pinned:
            self.error("TARGET_PIN_REQUIRED")
        if not role.source_renamed:
            self.error("SOURCE_NOT_RENAMED")
        if not role.source_archived:
            self.error("SOURCE_NOT_ARCHIVED")
        if not role.evidence_inherited:
            self.error("EVIDENCE_NOT_INHERITED")
        if not role.role_contract_inherited:
            self.error("ROLE_CONTRACT_NOT_INHERITED")
        if not role.mainline_restore_point:
            self.error("MAINLINE_RESTORE_POINT_MISSING")
        if self.routes.get("inbound", {}) != role.inbound_routes:
            self.error("INBOUND_ROUTE_CONTRACT_DRIFT")
        if self.routes.get("outbound", {}) != role.outbound_routes:
            self.error("OUTBOUND_ROUTE_CONTRACT_DRIFT")

        if self.errors:
            self.commit_incomplete = True
        else:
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
        if event.get("role_id") != role.role_id:
            self.error("CUTOVER_ROLE_ID_MISMATCH")
            return
        if event.get("new_role_mapping") != role.target_task:
            self.error("CUTOVER_MAPPING_MISMATCH")
            return
        if event.get("effective_routes") != self.routes:
            self.error("CUTOVER_ROUTES_MISMATCH")
            return

        required = (
            "rotation_id",
            "role_contract_ref",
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
        if event["role_contract_ref"] != role.role_contract_ref:
            self.error("CUTOVER_ROLE_CONTRACT_MISMATCH")
            return

        identity = "|".join(
            (event["rotation_id"], role.role_id, event["new_role_mapping"])
        )
        if identity in self.activation_identities:
            return

        resume_mode = event["resume_mode"]
        has_pending_decision = bool(role.pending_decisions)
        has_blocker = bool(role.resume_blocker or role.identity_drift)
        recipient = event["next_action_recipient"]

        if resume_mode == "standby":
            if role.has_active_mainline or has_pending_decision or has_blocker:
                self.error("STANDBY_NOT_ALLOWED")
                return
            if event["next_action"] != "none" or recipient != "none":
                self.error("STANDBY_FIELDS_INVALID")
                return
        elif resume_mode == "decision_required":
            decision_identity = event.get("decision_identity")
            if (
                not decision_identity
                or decision_identity not in role.pending_decisions
            ):
                self.error("DECISION_IDENTITY_REQUIRED")
                return
        elif resume_mode == "blocked":
            if not has_blocker:
                self.error("BLOCKED_MODE_REQUIRES_BLOCKER")
                return
        elif resume_mode == "auto_resume":
            if (
                not role.authority_covers_next_action
                or not role.has_active_mainline
                or has_blocker
            ):
                self.error("AUTO_RESUME_NOT_AUTHORIZED")
                return
        else:
            self.error("RESUME_MODE_INVALID")
            return

        if (
            resume_mode != "standby"
            and recipient not in role.allowed_next_recipients
        ):
            self.error("NEXT_ACTION_RECIPIENT_OUTSIDE_CONTRACT")
            return

        self.activation_identities.add(identity)
        if resume_mode == "auto_resume":
            self.activated_actions.append(f"{name}:{event['next_action']}")
        elif resume_mode == "decision_required":
            self.approval_cards.append(identity)
        elif resume_mode == "blocked":
            self.blocker_reports.append(identity)
        else:
            self.standby_confirmations.append(identity)

    def result(self) -> dict[str, Any]:
        if self.commit_incomplete:
            status = "CommitIncomplete"
        elif self.errors:
            status = "Blocked"
        elif self.activation_identities:
            status = "Reported"
        elif any(role.committed for role in self.roles.values()):
            status = "PendingActivation"
        elif any(role.adopted for role in self.roles.values()):
            status = "ReadyToCommit"
        else:
            status = "PreviewOnly"
        return {
            "status": status,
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
            "standby_confirmations": len(self.standby_confirmations),
        }


def assert_expected(
    case_name: str, actual: dict[str, Any], expected: dict[str, Any]
) -> list[str]:
    failures = []
    for key, expected_value in expected.items():
        actual_value = actual.get(key)
        if actual_value != expected_value:
            failures.append(
                f"{case_name}.{key}: expected={expected_value!r}, "
                f"actual={actual_value!r}"
            )
    return failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-prefix")
    args = parser.parse_args()
    fixture = Path(__file__).parent / "fixtures" / "role_contract_cases.json"
    cases = json.loads(fixture.read_text(encoding="utf-8"))
    if args.case_prefix:
        cases = [case for case in cases if case["name"].startswith(args.case_prefix)]
        if not cases:
            print(
                "ROLE_CONTRACT_REPLAY_FAIL "
                f"no cases for prefix={args.case_prefix}"
            )
            return 1

    failures = []
    for case in cases:
        replay = Replay(case)
        for event in case["events"]:
            replay.apply(event)
        failures.extend(assert_expected(case["name"], replay.result(), case["expected"]))

    if failures:
        print("ROLE_CONTRACT_REPLAY_FAIL")
        for failure in failures:
            print(failure)
        return 1

    suffix = f" prefix={args.case_prefix}" if args.case_prefix else ""
    print(f"ROLE_CONTRACT_REPLAY_PASS cases={len(cases)}{suffix}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
