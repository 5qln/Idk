"""Canonical 5QLN /idk Hermes plugin.

The plugin is the sole owner of constitutional cycle state. Stateful operations
fail closed until Hermes or a trusted release adapter supplies authenticated
scope metadata outside model-controlled tool arguments.
"""

from __future__ import annotations

import json
from pathlib import Path

try:
    from .idk_plugin import selftest, state
except ImportError:  # Directory plugins are also loaded with their root on sys.path.
    from idk_plugin import selftest, state


PLUGIN_VERSION = "0.1.0"
CONTRACT_VERSION = "1.0.0"
STATE_SCHEMA_VERSION = "1"
MIGRATION_LEVEL = "1"
CANONICAL_SEAL = "feaa46b4147d4e023cdd3fd59c051d063e8ec654ee7b38a481dcd5e4c781859b"
ROOT = Path(__file__).resolve().parent

OPERATIONS = [
    "contract",
    "self_test",
    "gate_status",
    "start_cycle",
    "add_fragment",
    "record_output",
    "attest_crossing",
    "release_cycle",
    "export_participant",
    "delete_participant",
    "migrate_legacy",
]


def _json(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


def idk_contract(_args: dict, **_kwargs) -> str:
    return _json(
        {
            "ok": True,
            "authority": "5qln-idk",
            "contract_version": CONTRACT_VERSION,
            "plugin_version": PLUGIN_VERSION,
            "canonical_seal": CANONICAL_SEAL,
            "state_schema_version": STATE_SCHEMA_VERSION,
            "migration_level": MIGRATION_LEVEL,
            "operations": OPERATIONS,
            "scope_binding_required": True,
            "human_attestation_required": True,
            "pending_migration": False,
        }
    )


def _not_implemented(_args: dict, **_kwargs) -> str:
    return _json(
        {
            "ok": False,
            "error": "participant_scope_missing",
            "safe_message": (
                "Canonical /idk cannot change state without authenticated "
                "participant scope."
            ),
            "retryable": False,
        }
    )


def _slash_idk(raw_args: str) -> str:
    suffix = f" Arguments received: {raw_args.strip()}" if raw_args.strip() else ""
    return (
        "[S-PHASE · VOID] Canonical /idk is available. Load the namespaced "
        "5qln-idk:idk skill. Stateful entry requires trusted participant scope; "
        "no cycle has been started by this command alone." + suffix
    )


def _schema(
    name: str, description: str, properties: dict | None = None, required: list[str] | None = None
) -> dict:
    parameters = {
        "type": "object",
        "properties": properties or {},
        "additionalProperties": False,
    }
    if required:
        parameters["required"] = required
    return {"name": name, "description": description, "parameters": parameters}


TOOL_ARGUMENTS = {
    "idk_add_fragment": (
        {"text": {"type": "string", "minLength": 1, "maxLength": 100000}},
        ["text"],
    ),
    "idk_record_output": (
        {
            "content": {"type": "string", "minLength": 1, "maxLength": 100000},
            "phase": {"type": "string", "enum": ["S", "G", "Q", "P", "V"]},
        },
        ["content", "phase"],
    ),
    "idk_attest_crossing": (
        {
            "gate": {"type": "string", "enum": ["x", "y", "z", "a", "b"]},
            "content": {"type": "string", "minLength": 1, "maxLength": 100000},
            "artifact_digest": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        },
        ["gate", "content", "artifact_digest"],
    ),
    "idk_release_cycle": (
        {"reason": {"type": "string", "maxLength": 10000}},
        [],
    ),
    "idk_delete_participant": (
        {"confirmation": {"type": "string", "enum": ["DELETE MY IDK DATA"]}},
        ["confirmation"],
    ),
}


def register(ctx) -> None:
    ctx.register_skill(
        name="idk",
        path=ROOT / "skills" / "idk" / "SKILL.md",
        description="Canonical gate-enforced 5QLN cycle; articulate, never originate.",
    )
    ctx.register_command(
        "idk",
        handler=_slash_idk,
        description="Enter canonical /idk Void posture.",
        args_hint="[status|release]",
    )

    tools = {
        "idk_contract": (idk_contract, "Return the canonical /idk compatibility contract."),
        "idk_self_test": (selftest.run, "Run isolated canonical constitutional self-tests."),
        "idk_gate_status": (state.gate_status, "Read the current participant-scoped gate."),
        "idk_start_cycle": (state.start_cycle, "Start a participant-scoped canonical cycle."),
        "idk_add_fragment": (
            state.add_fragment,
            "Record participant material without crossing a gate.",
        ),
        "idk_record_output": (
            state.record_output,
            "Record attributed proposed output without attesting it.",
        ),
        "idk_attest_crossing": (state.attest_crossing, "Attest one ordered human-origin crossing."),
        "idk_release_cycle": (state.release_cycle, "Release or complete a canonical cycle."),
        "idk_export_participant": (
            state.export_participant,
            "Export canonical participant-owned records.",
        ),
        "idk_delete_participant": (
            state.delete_participant,
            "Delete canonical participant-owned records.",
        ),
        "idk_migrate_legacy": (
            state.migrate_legacy,
            "Migrate host-supplied legacy state with staged validation and atomic cutover.",
        ),
    }
    for name, (handler, description) in tools.items():
        properties, required = TOOL_ARGUMENTS.get(name, ({}, []))
        ctx.register_tool(
            name=name,
            toolset="idk",
            schema=_schema(name, description, properties, required),
            handler=handler,
            description=description,
        )
