"""用模拟记录静态回放任务换届门禁；不调用任何 Codex 任务接口。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def role_state(role: dict[str, Any]) -> str:
    receipt = role.get("receipt")
    if receipt is None:
        return "CreateOnce"

    thread_id = receipt.get("thread_id")
    matches = role.get("matches", [])
    if thread_id is None:
        if len(matches) > 1:
            return "ReconciliationBlocked"
        if len(matches) == 0:
            return "PendingCreation"
        thread_id = matches[0]

    adoption = role.get("adoption")
    if adoption == "BLOCKED":
        return "Blocked"
    if adoption != "ADOPTED":
        return "PendingAdoption"
    if not thread_id:
        raise ValueError("ADOPTED 必须绑定最终 thread_id")
    return "Adopted"


def rotation_state(case: dict[str, Any]) -> str:
    if not case.get("authorized"):
        return "PreviewOnly"
    if case.get("observation_mode") == "WAIT_READ_POLL":
        return "Blocked"
    if case.get("source_archived_before_commit"):
        return "Blocked"
    if not case.get("receiver_matches_current", True):
        return "Blocked"

    states = [role_state(role) for role in case["roles"]]
    precedence = (
        "ReconciliationBlocked",
        "Blocked",
        "PendingCreation",
        "CreateOnce",
        "PendingAdoption",
    )
    for state in precedence:
        if state in states:
            return state
    return "ReadyToCommit"


def main() -> int:
    fixture = Path(__file__).parent / "fixtures" / "rotation_cases.json"
    cases = json.loads(fixture.read_text(encoding="utf-8"))
    failures = []
    for case in cases:
        actual = rotation_state(case)
        expected = case["expected"]
        if actual != expected:
            failures.append(f"{case['name']}: expected={expected}, actual={actual}")

    if failures:
        print("STATIC_REPLAY_FAIL")
        for failure in failures:
            print(failure)
        return 1

    print(f"STATIC_REPLAY_PASS cases={len(cases)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
