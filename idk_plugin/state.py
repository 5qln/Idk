"""Participant-scoped state adapter for the canonical 5QLN /idk plugin."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1"
_SCOPE_FIELDS = (
    "customer_space_id",
    "participant_id",
    "session_id",
    "channel",
    "channel_subject_digest",
    "request_id",
    "actor_kind",
)
_ID_RE = re.compile(r"^[A-Za-z0-9._:@-]{1,160}$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
_THREAD_LOCKS: dict[str, threading.Lock] = {}
_THREAD_LOCKS_GUARD = threading.Lock()
try:
    import fcntl
except ImportError:  # pragma: no cover - Workhorse target is Linux
    fcntl = None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


def _error(code: str, message: str, retryable: bool = False) -> str:
    return _json(
        {
            "ok": False,
            "error": code,
            "safe_message": message,
            "retryable": retryable,
        }
    )


def _atomic_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def _validated_context(kwargs: dict[str, Any]) -> tuple[dict[str, str], dict[str, Any]] | None:
    """Accept scope only from host kwargs, never model-controlled tool args."""
    raw_scope = kwargs.get("idk_scope")
    raw_actor = kwargs.get("idk_actor")
    if not isinstance(raw_scope, dict) or not isinstance(raw_actor, dict):
        return None
    if set(raw_scope) != set(_SCOPE_FIELDS):
        return None

    scope = {name: str(raw_scope.get(name, "")) for name in _SCOPE_FIELDS}
    for name in ("customer_space_id", "participant_id", "session_id", "channel", "request_id"):
        if not _ID_RE.fullmatch(scope[name]):
            return None
    if not _HEX64_RE.fullmatch(scope["channel_subject_digest"]):
        return None
    if scope["actor_kind"] not in {"participant", "facilitator", "operator", "agent", "system"}:
        return None
    if raw_actor.get("authenticated") is not True:
        return None
    if str(raw_actor.get("kind", "")) != scope["actor_kind"]:
        return None
    return scope, dict(raw_actor)


def _scope_digest(scope: dict[str, str]) -> str:
    identity = {
        name: scope[name] for name in _SCOPE_FIELDS if name not in {"request_id", "actor_kind"}
    }
    canonical = json.dumps(identity, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _state_root(scope: dict[str, str]) -> tuple[str, Path]:
    digest = _scope_digest(scope)
    configured = os.environ.get("IDK_PLUGIN_STATE_ROOT")
    base = (
        Path(configured).expanduser()
        if configured
        else Path.home() / ".hermes" / "state" / "5qln-idk"
    )
    return digest, base / digest


@contextmanager
def _scope_lock(scope: dict[str, str]):
    digest, root = _state_root(scope)
    with _THREAD_LOCKS_GUARD:
        thread_lock = _THREAD_LOCKS.setdefault(digest, threading.Lock())
    with thread_lock:
        lock_dir = root.parent / ".locks"
        lock_dir.mkdir(parents=True, exist_ok=True)
        lock_path = lock_dir / f"{digest}.lock"
        with open(lock_path, "a+", encoding="utf-8") as handle:
            if fcntl is not None:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                if fcntl is not None:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def serialized(handler):
    """Serialize a plugin handler by host-injected participant scope."""

    @wraps(handler)
    def wrapped(args: dict[str, Any], **kwargs: Any) -> str:
        context = _validated_context(kwargs)
        if context is None:
            return handler(args, **kwargs)
        scope, _actor = context
        try:
            with _scope_lock(scope):
                return handler(args, **kwargs)
        except (OSError, ValueError, TypeError, json.JSONDecodeError, subprocess.SubprocessError):
            return _error(
                "state_operation_failed",
                "Canonical /idk state could not be processed safely.",
                retryable=True,
            )

    return wrapped


def _request_path(root: Path, request_id: str) -> Path:
    digest = hashlib.sha256(request_id.encode("utf-8")).hexdigest()
    return root / "requests" / f"{digest}.json"


def _cached(root: Path, request_id: str, operation: str) -> str | None:
    path = _request_path(root, request_id)
    if not path.is_file():
        return None
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return _error("state_invalid", "Canonical request replay state is unreadable.")
    if not isinstance(record, dict) or record.get("operation") != operation:
        return _error(
            "request_replay_mismatch",
            "This request identifier was already used for another canonical operation.",
        )
    result = record.get("result")
    if not isinstance(result, dict):
        return _error("state_invalid", "Canonical request replay state is malformed.")
    return _json(result)


def _remember(root: Path, request_id: str, operation: str, result: dict[str, Any]) -> str:
    _atomic_write(
        _request_path(root, request_id),
        {"operation": operation, "result": result},
    )
    return _json(result)


def start_cycle(_args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk cannot change state without authenticated participant scope.",
        )
    scope, actor = context
    if actor["kind"] != "participant":
        return _error(
            "human_initiation_required", "A participant must directly initiate the /idk cycle."
        )

    scope_digest, root = _state_root(scope)
    cached = _cached(root, scope["request_id"], "start_cycle")
    if cached is not None:
        return cached

    cycle_path = root / "cycle.json"
    if cycle_path.is_file():
        current = _cycle(root)
        state_error = _state_error(current, scope_digest)
        if state_error is not None:
            return state_error
        if current.get("active"):
            return _error(
                "cycle_already_active", "A canonical /idk cycle is already active for this session."
            )

    cycle_count = 1
    if cycle_path.is_file():
        _archive_cycle(root, current)
        reset_ok, reset = _run_gate(root, "reset", "--no-archive")
        if not reset_ok:
            return _error("gate_reset_failed", "The completed cycle could not be archived safely.")
        cycle_count = int(reset["new_cycle"])

    state = {
        "schema_version": SCHEMA_VERSION,
        "scope_digest": scope_digest,
        "cycle_id": uuid.uuid4().hex,
        "cycle_count": cycle_count,
        "active": True,
        "started_at": _now(),
        "released_at": None,
        "fragments": [],
        "proposals": [],
        "attestations": [],
    }
    _atomic_write(cycle_path, state)
    result = {
        "ok": True,
        "action": "cycle_started",
        "scope_digest": scope_digest,
        "schema_version": SCHEMA_VERSION,
        "cycle_id": state["cycle_id"],
        "cycle_count": cycle_count,
        "gate": "x",
        "phase": "S",
        "posture": "VOID",
    }
    return _remember(root, scope["request_id"], "start_cycle", result)


def _cycle(root: Path) -> dict[str, Any] | None:
    path = root / "cycle.json"
    if not path.is_file():
        return None
    try:
        cycle = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"__invalid_state__": True}
    if not isinstance(cycle, dict):
        return {"__invalid_state__": True}
    if any(
        not isinstance(cycle.get(name, []), list)
        for name in ("fragments", "proposals", "attestations")
    ):
        return {"__invalid_state__": True}
    if "active" in cycle and not isinstance(cycle["active"], bool):
        return {"__invalid_state__": True}
    return cycle


def _archives(root: Path) -> list[dict[str, Any]]:
    archive_dir = root / "archives"
    if not archive_dir.is_dir():
        return []
    archives = []
    for path in sorted(archive_dir.glob("*.json")):
        archive = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(archive, dict) or not isinstance(archive.get("cycle"), dict):
            raise ValueError("canonical archive is malformed")
        archives.append(archive)
    return archives


def _archive_cycle(root: Path, cycle: dict[str, Any]) -> None:
    cycle_id = str(
        cycle.get("cycle_id")
        or hashlib.sha256(json.dumps(cycle, sort_keys=True).encode("utf-8")).hexdigest()
    )
    _atomic_write(
        root / "archives" / f"{cycle_id}.json",
        {
            "schema_version": SCHEMA_VERSION,
            "archived_at": _now(),
            "cycle": cycle,
            "gate_state": _gate_state(root),
        },
    )


def _state_error(cycle: dict[str, Any] | None, expected_scope_digest: str) -> str | None:
    if cycle is not None and cycle.get("__invalid_state__") is True:
        return _error(
            "state_invalid",
            "Canonical /idk state failed structural validation; interpretation is blocked.",
        )
    if cycle is not None and str(cycle.get("schema_version", "")) != SCHEMA_VERSION:
        return _error(
            "pending_migration",
            "Canonical /idk state uses an unsupported schema; all interpretation "
            "is blocked until migration.",
        )
    if cycle is not None and cycle.get("scope_digest") != expected_scope_digest:
        return _error(
            "state_scope_mismatch",
            "Canonical /idk state does not match the authenticated participant scope.",
        )
    return None


def _gate_state(root: Path) -> dict[str, Any]:
    path = root / "gates" / "xyzab_state.json"
    if not path.is_file():
        return {
            "version": 1,
            "cycle_count": 1,
            "gates": {
                gate: {"open": False, "content": None, "opened_at": None} for gate in "xyzab"
            },
            "current_gate": "x",
        }
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"__invalid_state__": True}
    gates = state.get("gates") if isinstance(state, dict) else None
    if not isinstance(gates, dict) or set(gates) != set("xyzab"):
        return {"__invalid_state__": True}
    if any(
        not isinstance(gates[gate], dict) or not isinstance(gates[gate].get("open"), bool)
        for gate in "xyzab"
    ):
        return {"__invalid_state__": True}
    if state.get("current_gate") not in set("xyzab"):
        return {"__invalid_state__": True}
    return state


def _next_gate(gates: dict[str, Any]) -> str | None:
    for gate in "xyzab":
        if not gates["gates"][gate]["open"]:
            return gate
    return None


def gate_status(_args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk status requires authenticated participant scope.",
        )
    scope, _actor = context
    scope_digest, root = _state_root(scope)
    cycle = _cycle(root)
    if cycle is None:
        return _error("cycle_not_found", "No canonical /idk cycle exists for this session.")
    state_error = _state_error(cycle, _scope_digest(scope))
    if state_error is not None:
        return state_error
    gates = _gate_state(root)
    if gates.get("__invalid_state__") is True:
        return _error(
            "state_invalid",
            "Canonical gate state failed structural validation; interpretation is blocked.",
        )
    pending = _next_gate(gates)
    phase = {"x": "S", "y": "G", "z": "Q", "a": "P", "b": "V", None: None}[pending]
    return _json(
        {
            "ok": True,
            "action": "gate_status",
            "scope_digest": scope_digest,
            "cycle_id": cycle.get("cycle_id"),
            "cycle_count": cycle.get("cycle_count", gates.get("cycle_count")),
            "active": bool(cycle.get("active")),
            "gate": pending,
            "phase": phase,
            "fragment_count": len(cycle.get("fragments", [])),
            "proposal_count": len(cycle.get("proposals", [])),
            "attestation_count": len(cycle.get("attestations", [])),
        }
    )


def add_fragment(args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk cannot record material without authenticated participant scope.",
        )
    scope, actor = context
    if actor["kind"] != "participant":
        return _error(
            "human_fragment_required",
            "Only directly attributed participant material may enter the Void buffer.",
        )
    text = args.get("text")
    if not isinstance(text, str) or not text.strip() or len(text) > 100_000:
        return _error("invalid_fragment", "A non-empty participant fragment is required.")

    _scope, root = _state_root(scope)
    cached = _cached(root, scope["request_id"], "add_fragment")
    if cached is not None:
        return cached
    cycle = _cycle(root)
    state_error = _state_error(cycle, _scope_digest(scope))
    if state_error is not None:
        return state_error
    if cycle is None or not cycle.get("active"):
        return _error("cycle_not_active", "Start a canonical /idk cycle before adding a fragment.")
    cycle.setdefault("fragments", []).append(
        {
            "recorded_at": _now(),
            "digest": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "text": text,
            "origin": "participant",
        }
    )
    _atomic_write(root / "cycle.json", cycle)
    return _remember(
        root,
        scope["request_id"],
        "add_fragment",
        {"ok": True, "action": "fragment_added", "fragment_count": len(cycle["fragments"])},
    )


def _run_gate(root: Path, *arguments: str) -> tuple[bool, dict[str, Any]]:
    script = Path(__file__).resolve().parents[1] / "scripts" / "xyzab_state.py"
    env = os.environ.copy()
    env["XYZAB_STATE_DIR"] = str(root / "gates")
    result = subprocess.run(
        [sys.executable, str(script), *arguments],
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )
    raw = result.stdout.strip()
    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        payload = {}
    return result.returncode == 0, payload


def attest_crossing(args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk attestation requires authenticated participant scope.",
        )
    scope, actor = context
    if actor["kind"] != "participant":
        return _error(
            "human_attestation_required",
            "Only the authenticated participant may attest a canonical crossing.",
        )

    gate = args.get("gate")
    content = args.get("content")
    supplied_digest = args.get("artifact_digest")
    if gate not in set("xyzab") or not isinstance(content, str) or not content.strip():
        return _error(
            "invalid_attestation", "Attestation requires one gate and the exact non-empty artifact."
        )
    actual_digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    if supplied_digest != actual_digest:
        return _error(
            "attestation_digest_mismatch",
            "The attested artifact does not match the exact proposed bytes.",
        )

    _scope, root = _state_root(scope)
    cached = _cached(root, scope["request_id"], "attest_crossing")
    if cached is not None:
        return cached
    cycle = _cycle(root)
    state_error = _state_error(cycle, _scope_digest(scope))
    if state_error is not None:
        return state_error
    if cycle is None or not cycle.get("active"):
        return _error(
            "cycle_not_active", "Start a canonical /idk cycle before attesting a crossing."
        )
    existing_gates = _gate_state(root)
    if existing_gates.get("__invalid_state__") is True:
        return _error(
            "state_invalid",
            "Canonical gate state failed structural validation; interpretation is blocked.",
        )

    opened, gate_payload = _run_gate(root, "open", gate, "-c", content)
    if not opened:
        return _error(
            "gate_rejected",
            "The canonical gate stayed shut; phase order or structural form was not satisfied.",
        )

    gates = _gate_state(root)
    next_gate = _next_gate(gates)
    cycle.setdefault("attestations", []).append(
        {
            "gate": gate,
            "artifact_digest": actual_digest,
            "attested_at": _now(),
            "actor_kind": "participant",
            "scope_digest": _scope_digest(scope),
            "cycle_id": cycle.get("cycle_id"),
            "request_id": scope["request_id"],
            "gate_result_digest": hashlib.sha256(
                json.dumps(gate_payload, sort_keys=True).encode("utf-8")
            ).hexdigest(),
        }
    )
    if next_gate is None:
        cycle["active"] = False
        cycle["completed_at"] = _now()
    _atomic_write(root / "cycle.json", cycle)
    result = {
        "ok": True,
        "action": "gate_opened",
        "gate": gate,
        "phase": {"x": "S", "y": "G", "z": "Q", "a": "P", "b": "V"}[gate],
        "next_gate": next_gate,
        "completed": next_gate is None,
        "artifact_digest": actual_digest,
    }
    return _remember(root, scope["request_id"], "attest_crossing", result)


def record_output(args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk cannot record a proposal without authenticated scope.",
        )
    scope, actor = context
    if actor["kind"] != "agent":
        return _error(
            "agent_attribution_required",
            "This operation records explicitly attributed agent proposals only.",
        )
    content = args.get("content")
    phase = args.get("phase")
    if (
        not isinstance(content, str)
        or not content.strip()
        or len(content) > 100_000
        or phase not in set("SGQPV")
    ):
        return _error(
            "invalid_proposal", "An attributed non-empty proposal and canonical phase are required."
        )

    _scope, root = _state_root(scope)
    cached = _cached(root, scope["request_id"], "record_output")
    if cached is not None:
        return cached
    cycle = _cycle(root)
    state_error = _state_error(cycle, _scope_digest(scope))
    if state_error is not None:
        return state_error
    if cycle is None or not cycle.get("active"):
        return _error(
            "cycle_not_active", "Start a canonical /idk cycle before recording a proposal."
        )
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    proposal_id = hashlib.sha256(f"{scope['request_id']}:{digest}".encode()).hexdigest()[:24]
    cycle.setdefault("proposals", []).append(
        {
            "proposal_id": proposal_id,
            "artifact_digest": digest,
            "content": content,
            "phase": phase,
            "origin": "agent_proposal",
            "recorded_at": _now(),
        }
    )
    _atomic_write(root / "cycle.json", cycle)
    return _remember(
        root,
        scope["request_id"],
        "record_output",
        {
            "ok": True,
            "action": "proposal_recorded",
            "origin": "agent_proposal",
            "proposal_id": proposal_id,
            "artifact_digest": digest,
            "phase": phase,
            "gate_opened": False,
        },
    )


def release_cycle(args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk release requires authenticated participant scope.",
        )
    scope, actor = context
    if actor["kind"] != "participant":
        return _error(
            "human_release_required", "Only the authenticated participant may release the cycle."
        )
    reason = args.get("reason", "")
    if not isinstance(reason, str) or len(reason) > 10_000:
        return _error("invalid_release_reason", "The optional release reason must be text.")

    _scope, root = _state_root(scope)
    cached = _cached(root, scope["request_id"], "release_cycle")
    if cached is not None:
        return cached
    cycle = _cycle(root)
    if cycle is None:
        return _error("cycle_not_found", "No canonical /idk cycle exists for this session.")
    state_error = _state_error(cycle, _scope_digest(scope))
    if state_error is not None:
        return state_error
    if not cycle.get("active"):
        return _error("cycle_not_active", "The canonical /idk cycle is already closed.")
    cycle["active"] = False
    cycle["released_at"] = _now()
    cycle["release_reason"] = reason
    _atomic_write(root / "cycle.json", cycle)
    return _remember(
        root,
        scope["request_id"],
        "release_cycle",
        {"ok": True, "action": "cycle_released", "fragment_count": len(cycle.get("fragments", []))},
    )


def export_participant(_args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk export requires authenticated participant scope.",
        )
    scope, actor = context
    if actor["kind"] not in {"participant", "operator"}:
        return _error(
            "export_not_authorized", "This actor cannot export participant-owned canonical records."
        )
    scope_digest, root = _state_root(scope)
    cycle = _cycle(root)
    if cycle is None:
        return _error("cycle_not_found", "No canonical /idk cycle exists for this session.")
    state_error = _state_error(cycle, _scope_digest(scope))
    if state_error is not None:
        return state_error
    gates = _gate_state(root)
    return _json(
        {
            "ok": True,
            "action": "participant_export",
            "export_version": "1",
            "scope_digest": scope_digest,
            "exported_at": _now(),
            "bundle": {"cycle": cycle, "gates": gates, "archives": _archives(root)},
        }
    )


def delete_participant(args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing",
            "Canonical /idk deletion requires authenticated participant scope.",
        )
    scope, actor = context
    if actor["kind"] not in {"participant", "operator"}:
        return _error(
            "deletion_not_authorized",
            "This actor cannot delete participant-owned canonical records.",
        )
    if args.get("confirmation") != "DELETE MY IDK DATA":
        return _error(
            "deletion_confirmation_required",
            "Deletion requires the exact confirmation phrase: DELETE MY IDK DATA.",
        )
    scope_digest, root = _state_root(scope)
    existed = root.is_dir()
    if existed:
        shutil.rmtree(root)
    return _json(
        {
            "ok": True,
            "action": "participant_deleted",
            "scope_digest": scope_digest,
            "deleted": existed,
        }
    )


def _digest_legacy_source(source: Path) -> str:
    digest = hashlib.sha256()
    for name in ("idk_state.json", "xyzab_state.json"):
        path = source / name
        if not path.is_file() or path.is_symlink():
            continue
        data = path.read_bytes()
        if len(data) > 10_000_000:
            raise ValueError("legacy file exceeds migration size limit")
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(data)
    return digest.hexdigest()


def migrate_legacy(_args: dict[str, Any], **kwargs: Any) -> str:
    context = _validated_context(kwargs)
    if context is None:
        return _error(
            "participant_scope_missing", "Legacy migration requires authenticated operator scope."
        )
    scope, actor = context
    if actor["kind"] != "operator":
        return _error(
            "migration_not_authorized", "Only an authenticated operator may migrate legacy state."
        )
    raw_source = kwargs.get("idk_legacy_source")
    if not isinstance(raw_source, (str, os.PathLike)):
        return _error(
            "legacy_source_missing", "A trusted host adapter must supply the legacy source."
        )
    source = Path(raw_source).expanduser().resolve()
    if not source.is_dir() or source.is_symlink():
        return _error(
            "legacy_source_invalid", "The trusted legacy source is not a readable directory."
        )
    idk_path = source / "idk_state.json"
    gate_path = source / "xyzab_state.json"
    if not idk_path.is_file():
        return _error("legacy_source_invalid", "Legacy idk_state.json was not found.")

    scope_digest, root = _state_root(scope)
    if root.exists():
        return _error(
            "migration_target_exists",
            "Canonical state already exists; migration will not overwrite it.",
        )

    staging: Path | None = None
    try:
        legacy_idk = json.loads(idk_path.read_text(encoding="utf-8"))
        legacy_gates = (
            json.loads(gate_path.read_text(encoding="utf-8"))
            if gate_path.is_file()
            else _gate_state(root)
        )
        if not isinstance(legacy_idk, dict) or not isinstance(legacy_gates, dict):
            raise ValueError("legacy JSON roots must be objects")
        gates = legacy_gates.get("gates")
        if not isinstance(gates, dict) or set(gates) != set("xyzab"):
            raise ValueError("legacy gate state is malformed")
        if (
            any(bool(gates[gate].get("open")) for gate in "xyzab")
            and kwargs.get("idk_legacy_attestation_verified") is not True
        ):
            return _error(
                "legacy_attestation_unverified",
                "Open legacy gates require explicit host verification of their human attestations.",
            )

        fragments = []
        for raw in legacy_idk.get("fragments", []):
            if not isinstance(raw, dict) or not isinstance(raw.get("text"), str):
                raise ValueError("legacy fragment is malformed")
            text = raw["text"]
            fragments.append(
                {
                    "recorded_at": raw.get("time") or _now(),
                    "digest": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                    "text": text,
                    "origin": "participant_legacy",
                }
            )

        source_digest = _digest_legacy_source(source)
        root.parent.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix=f".migrate-{scope_digest[:12]}-", dir=root.parent))
        backup = staging / "migration-backup"
        backup.mkdir()
        shutil.copy2(idk_path, backup / "idk_state.json")
        if gate_path.is_file():
            shutil.copy2(gate_path, backup / "xyzab_state.json")

        cycle = {
            "schema_version": SCHEMA_VERSION,
            "scope_digest": scope_digest,
            "active": bool(legacy_idk.get("active")),
            "started_at": legacy_idk.get("started"),
            "released_at": None,
            "fragments": fragments,
            "proposals": [],
            "attestations": [],
            "legacy": {
                "agent_outputs_in_void": int(legacy_idk.get("agent_outputs_in_void", 0)),
                "corruption_flags": legacy_idk.get("corruption_flags", []),
                "crystallized_x": legacy_idk.get("crystallized_x"),
                "mode": legacy_idk.get("mode"),
            },
            "migration": {
                "level": "1",
                "source_format": "loose-skill-v1",
                "source_digest": source_digest,
                "migrated_at": _now(),
                "source_preserved": True,
            },
        }
        _atomic_write(staging / "cycle.json", cycle)
        _atomic_write(staging / "gates" / "xyzab_state.json", legacy_gates)

        # Validate the staged cutover before the single atomic rename.
        validated_cycle = json.loads((staging / "cycle.json").read_text(encoding="utf-8"))
        validated_gates = json.loads(
            (staging / "gates" / "xyzab_state.json").read_text(encoding="utf-8")
        )
        if validated_cycle.get("schema_version") != SCHEMA_VERSION or set(
            validated_gates["gates"]
        ) != set("xyzab"):
            raise ValueError("staged migration validation failed")
        os.replace(staging, root)
        staging = None
        result = {
            "ok": True,
            "action": "legacy_migrated",
            "scope_digest": scope_digest,
            "source_digest": source_digest,
            "source_preserved": True,
            "fragment_count": len(fragments),
            "migration_level": "1",
        }
        return _remember(root, scope["request_id"], "migrate_legacy", result)
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return _error(
            "migration_failed",
            "Legacy migration failed validation; canonical cutover was not performed.",
        )
    finally:
        if staging is not None:
            shutil.rmtree(staging, ignore_errors=True)


# Atomic replacement protects file integrity; serialization protects the whole
# read-modify-write transaction, including request replay and gate subprocesses.
start_cycle = serialized(start_cycle)
gate_status = serialized(gate_status)
add_fragment = serialized(add_fragment)
attest_crossing = serialized(attest_crossing)
record_output = serialized(record_output)
release_cycle = serialized(release_cycle)
export_participant = serialized(export_participant)
delete_participant = serialized(delete_participant)
migrate_legacy = serialized(migrate_legacy)
