"""Isolated end-to-end state round trip used by idk_self_test."""

from __future__ import annotations

import hashlib
import json
import sys

from idk_plugin import state


def _scope(
    request_id: str,
    actor_kind: str = "participant",
    participant_id: str = "selftest-participant",
) -> dict[str, str]:
    return {
        "customer_space_id": "selftest-space",
        "participant_id": participant_id,
        "session_id": "selftest-session",
        "channel": "selftest",
        "channel_subject_digest": ("c" if participant_id == "selftest-participant" else "d") * 64,
        "request_id": request_id,
        "actor_kind": actor_kind,
    }


def _actor(kind: str = "participant") -> dict[str, object]:
    return {"kind": kind, "authenticated": True}


def _call(
    handler, args, request_id, *, actor_kind="participant", participant_id="selftest-participant"
):
    return json.loads(
        handler(
            args,
            idk_scope=_scope(request_id, actor_kind, participant_id),
            idk_actor=_actor(actor_kind),
        )
    )


def main() -> int:
    payloads = {
        "x": "X: Does a path exist before the first walker, or only after?",
        "y": (
            "ALPHA: the path and the walker co-arise\n"
            "SEEKS: being walked into being, one actual step at a time"
        ),
        "z": (
            "PHI: the co-arising seeks ground that answers footsteps\n"
            "OMEGA: every practice that begins before it is understood\n"
            "ALIGNMENT: natural\nEXTENT: 8\n"
            "Z: the path appears exactly as far as it is walked"
        ),
        "a": (
            "VALUE_MAX: a working intake for every cycle walked outside the agent\n"
            "ENERGY: one interview per cycle; the chain already exists\n"
            "A: compile what was walked, through the gates that already stand"
        ),
        "b": (
            "L: this selftest cycle\nB2: a finished artifact\n"
            "INF0P: Who walks when the walker forgets to look for the path?\n"
            "LIVENESS: 7"
        ),
    }
    headless = _call(
        state.attest_crossing,
        {
            "gate": "x",
            "content": payloads["x"],
            "artifact_digest": hashlib.sha256(payloads["x"].encode()).hexdigest(),
        },
        "headless",
    )
    started = _call(state.start_cycle, {}, "start")
    if not started.get("ok"):
        return 1

    out_of_order = _call(
        state.attest_crossing,
        {
            "gate": "y",
            "content": payloads["y"],
            "artifact_digest": hashlib.sha256(payloads["y"].encode()).hexdigest(),
        },
        "out-of-order",
    )
    ai_attestation = _call(
        state.attest_crossing,
        {
            "gate": "x",
            "content": payloads["x"],
            "artifact_digest": hashlib.sha256(payloads["x"].encode()).hexdigest(),
        },
        "ai-attestation",
        actor_kind="agent",
    )
    isolated = _call(
        state.gate_status,
        {},
        "other-status",
        participant_id="other-participant",
    )

    for gate in "xyza":
        content = payloads[gate]
        result = _call(
            state.attest_crossing,
            {
                "gate": gate,
                "content": content,
                "artifact_digest": hashlib.sha256(content.encode("utf-8")).hexdigest(),
            },
            f"open-{gate}",
        )
        if not result.get("ok"):
            return 2

    bad_v = "L: this selftest cycle\nB2: a finished artifact\nLIVENESS: 7"
    rejected_v = _call(
        state.attest_crossing,
        {
            "gate": "b",
            "content": bad_v,
            "artifact_digest": hashlib.sha256(bad_v.encode()).hexdigest(),
        },
        "bad-v",
    )
    result = _call(
        state.attest_crossing,
        {
            "gate": "b",
            "content": payloads["b"],
            "artifact_digest": hashlib.sha256(payloads["b"].encode()).hexdigest(),
        },
        "open-b",
    )
    if not result.get("ok"):
        return 2

    exported = _call(state.export_participant, {}, "export")
    if not exported.get("ok") or len(exported["bundle"]["cycle"]["attestations"]) != 5:
        return 3
    cycle = exported["bundle"]["cycle"]
    checks = {
        "schema_ok": cycle.get("schema_version") == state.SCHEMA_VERSION,
        "migration_ok": cycle.get("schema_version") == state.SCHEMA_VERSION,
        "gate_order_ok": out_of_order.get("error") == "gate_rejected",
        "headless_cycle_rejected": headless.get("error") == "cycle_not_active",
        "human_attestation_required": ai_attestation.get("error") == "human_attestation_required",
        "return_question_required_for_v": rejected_v.get("error") == "gate_rejected",
        "scope_isolation_ok": isolated.get("error") == "cycle_not_found",
    }
    print(json.dumps(checks, sort_keys=True))
    return 0 if all(checks.values()) else 4


if __name__ == "__main__":
    sys.exit(main())
