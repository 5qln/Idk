"""Canonical 5qln-idk Hermes plugin contract tests."""

import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class FakeContext:
    def __init__(self):
        self.tools = {}
        self.commands = {}
        self.skills = {}

    def register_tool(self, **entry):
        self.tools[entry["name"]] = entry

    def register_command(self, name, handler, **entry):
        self.commands[name] = {"handler": handler, **entry}

    def register_skill(self, name, path, **entry):
        self.skills[name] = {"path": Path(path), **entry}


def load_plugin():
    path = REPO / "__init__.py"
    spec = importlib.util.spec_from_file_location(
        "fiveqln_idk_plugin", path, submodule_search_locations=[str(REPO)]
    )
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_plugin_registers_canonical_surface_and_contract():
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)

    assert "idk" in ctx.commands
    assert "idk" in ctx.skills
    assert ctx.skills["idk"]["path"] == REPO / "skills" / "idk" / "SKILL.md"

    required_tools = {
        "idk_contract",
        "idk_self_test",
        "idk_gate_status",
        "idk_start_cycle",
        "idk_add_fragment",
        "idk_record_output",
        "idk_attest_crossing",
        "idk_release_cycle",
        "idk_export_participant",
        "idk_delete_participant",
        "idk_migrate_legacy",
    }
    assert required_tools <= set(ctx.tools)

    payload = json.loads(ctx.tools["idk_contract"]["handler"]({}, session_id="test"))
    assert payload["ok"] is True
    assert payload["authority"] == "5qln-idk"
    assert payload["contract_version"] == "1.0.0"
    assert payload["scope_binding_required"] is True
    assert payload["human_attestation_required"] is True
    assert payload["pending_migration"] is False
    assert set(payload["operations"]) == {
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
    }


def test_stateful_start_fails_closed_without_host_injected_scope(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)

    result = json.loads(
        ctx.tools["idk_start_cycle"]["handler"](
            {
                "scope": {
                    "customer_space_id": "forged",
                    "participant_id": "forged",
                    "session_id": "forged",
                }
            }
        )
    )
    assert result["ok"] is False
    assert result["error"] == "participant_scope_missing"
    assert not list(tmp_path.iterdir())


def test_trusted_start_derives_isolated_scope_and_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    handler = ctx.tools["idk_start_cycle"]["handler"]

    scope_a = {
        "customer_space_id": "space-a",
        "participant_id": "participant-a",
        "session_id": "session-a",
        "channel": "cli",
        "channel_subject_digest": "a" * 64,
        "request_id": "request-a",
        "actor_kind": "participant",
    }
    actor = {"kind": "participant", "authenticated": True}

    first = json.loads(handler({}, idk_scope=scope_a, idk_actor=actor))
    second = json.loads(handler({}, idk_scope=scope_a, idk_actor=actor))

    assert first["ok"] is True
    assert first["action"] == "cycle_started"
    assert second == first
    assert first["scope_digest"] != scope_a["participant_id"]
    assert "state_root" not in first
    scope_dirs = [path for path in tmp_path.iterdir() if path.is_dir() and path.name != ".locks"]
    assert len(scope_dirs) == 1
    assert scope_a["participant_id"] not in scope_dirs[0].name


def trusted_scope(
    request_id, *, participant="participant-a", session="session-a", actor_kind="participant"
):
    return {
        "customer_space_id": "space-a",
        "participant_id": participant,
        "session_id": session,
        "channel": "cli",
        "channel_subject_digest": ("a" if participant == "participant-a" else "b") * 64,
        "request_id": request_id,
        "actor_kind": actor_kind,
    }


def trusted_actor(kind="participant"):
    return {"kind": kind, "authenticated": True}


def call(ctx, tool, args, scope, actor):
    return json.loads(ctx.tools[tool]["handler"](args, idk_scope=scope, idk_actor=actor))


def test_participant_scopes_cannot_observe_each_other(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)

    assert call(ctx, "idk_start_cycle", {}, trusted_scope("a-start"), trusted_actor())["ok"]
    assert call(
        ctx,
        "idk_start_cycle",
        {},
        trusted_scope("b-start", participant="participant-b", session="session-b"),
        trusted_actor(),
    )["ok"]
    added = call(
        ctx,
        "idk_add_fragment",
        {"text": "Only participant A can read this."},
        trusted_scope("a-fragment"),
        trusted_actor(),
    )
    assert added["ok"]

    status_a = call(ctx, "idk_gate_status", {}, trusted_scope("a-status"), trusted_actor())
    status_b = call(
        ctx,
        "idk_gate_status",
        {},
        trusted_scope("b-status", participant="participant-b", session="session-b"),
        trusted_actor(),
    )
    assert status_a["fragment_count"] == 1
    assert status_b["fragment_count"] == 0
    assert "Only participant A" not in json.dumps(status_b)


def test_crossing_requires_exact_human_attestation_and_real_gate_order(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]

    question = "Does a path exist before the first walker, or only after?"
    digest = __import__("hashlib").sha256(question.encode()).hexdigest()

    forged = call(
        ctx,
        "idk_attest_crossing",
        {"gate": "x", "content": question, "artifact_digest": digest},
        trusted_scope("forged", actor_kind="agent"),
        trusted_actor("agent"),
    )
    assert forged["ok"] is False
    assert forged["error"] == "human_attestation_required"

    out_of_order = call(
        ctx,
        "idk_attest_crossing",
        {
            "gate": "b",
            "content": "INF0P: Where next?",
            "artifact_digest": __import__("hashlib").sha256(b"INF0P: Where next?").hexdigest(),
        },
        trusted_scope("out-of-order"),
        trusted_actor(),
    )
    assert out_of_order["ok"] is False
    assert out_of_order["error"] == "gate_rejected"

    mismatch = call(
        ctx,
        "idk_attest_crossing",
        {"gate": "x", "content": question, "artifact_digest": "0" * 64},
        trusted_scope("mismatch"),
        trusted_actor(),
    )
    assert mismatch["ok"] is False
    assert mismatch["error"] == "attestation_digest_mismatch"

    opened = call(
        ctx,
        "idk_attest_crossing",
        {"gate": "x", "content": question, "artifact_digest": digest},
        trusted_scope("open-x"),
        trusted_actor(),
    )
    assert opened["ok"] is True
    assert opened["action"] == "gate_opened"
    assert opened["gate"] == "x"
    assert opened["next_gate"] == "y"


def attest(ctx, gate, content, request_id):
    digest = __import__("hashlib").sha256(content.encode()).hexdigest()
    return call(
        ctx,
        "idk_attest_crossing",
        {"gate": gate, "content": content, "artifact_digest": digest},
        trusted_scope(request_id),
        trusted_actor(),
    )


def test_agent_proposal_is_attributed_but_never_opens_a_gate(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]

    proposal = call(
        ctx,
        "idk_record_output",
        {"content": "Could this be the question?", "phase": "S"},
        trusted_scope("proposal", actor_kind="agent"),
        trusted_actor("agent"),
    )
    assert proposal["ok"] is True
    assert proposal["origin"] == "agent_proposal"
    assert proposal["artifact_digest"]
    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["gate"] == "x"
    assert status["proposal_count"] == 1
    assert status["attestation_count"] == 0


def test_full_attested_cycle_requires_return_question_at_v(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]

    contents = {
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
    }
    for gate in "xyza":
        result = attest(ctx, gate, contents[gate], f"open-{gate}")
        assert result["ok"] is True, result

    bad_v = "L: this cycle\nB2: a finished artifact\nLIVENESS: 7"
    rejected = attest(ctx, "b", bad_v, "bad-v")
    assert rejected["ok"] is False
    assert rejected["error"] == "gate_rejected"

    good_v = (
        "L: this cycle\nB2: a finished artifact\n"
        "INF0P: Who walks when the walker forgets to look for the path?\nLIVENESS: 7"
    )
    completed = attest(ctx, "b", good_v, "good-v")
    assert completed["ok"] is True
    assert completed["completed"] is True
    assert completed["next_gate"] is None
    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["active"] is False
    assert status["gate"] is None
    assert status["attestation_count"] == 5


def test_start_after_completion_archives_cycle_and_resets_gates(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    first = call(ctx, "idk_start_cycle", {}, trusted_scope("first-start"), trusted_actor())

    contents = {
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
            "L: this cycle\nB2: a finished artifact\n"
            "INF0P: Who walks when the walker forgets to look for the path?\nLIVENESS: 7"
        ),
    }
    for gate in "xyzab":
        assert attest(ctx, gate, contents[gate], f"first-{gate}")["ok"]

    second = call(ctx, "idk_start_cycle", {}, trusted_scope("second-start"), trusted_actor())
    status = call(ctx, "idk_gate_status", {}, trusted_scope("second-status"), trusted_actor())
    exported = call(ctx, "idk_export_participant", {}, trusted_scope("export"), trusted_actor())

    assert second["ok"] is True
    assert second["cycle_id"] != first["cycle_id"]
    assert second["cycle_count"] == 2
    assert status["gate"] == "x"
    assert status["attestation_count"] == 0
    assert len(exported["bundle"]["archives"]) == 1
    assert exported["bundle"]["archives"][0]["cycle"]["cycle_id"] == first["cycle_id"]


def test_release_export_and_confirmed_delete_are_scope_bound(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]
    assert call(
        ctx,
        "idk_add_fragment",
        {"text": "Preserve this in my export."},
        trusted_scope("fragment"),
        trusted_actor(),
    )["ok"]

    released = call(
        ctx,
        "idk_release_cycle",
        {"reason": "participant chose to stop"},
        trusted_scope("release"),
        trusted_actor(),
    )
    assert released["ok"] is True
    assert released["action"] == "cycle_released"

    exported = call(ctx, "idk_export_participant", {}, trusted_scope("export"), trusted_actor())
    assert exported["ok"] is True
    assert exported["bundle"]["cycle"]["fragments"][0]["text"] == "Preserve this in my export."
    assert "/opt/" not in json.dumps(exported)

    refused = call(
        ctx,
        "idk_delete_participant",
        {"confirmation": "delete"},
        trusted_scope("delete-bad"),
        trusted_actor(),
    )
    assert refused["ok"] is False
    assert refused["error"] == "deletion_confirmation_required"

    deleted = call(
        ctx,
        "idk_delete_participant",
        {"confirmation": "DELETE MY IDK DATA"},
        trusted_scope("delete-good"),
        trusted_actor(),
    )
    assert deleted["ok"] is True
    assert deleted["action"] == "participant_deleted"
    missing = call(ctx, "idk_gate_status", {}, trusted_scope("after-delete"), trusted_actor())
    assert missing["error"] == "cycle_not_found"


def test_tool_schemas_allow_only_operation_data_never_scope():
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    forbidden = {
        "scope",
        "customer_space_id",
        "participant_id",
        "session_id",
        "channel_subject_digest",
        "actor_kind",
        "request_id",
    }
    for entry in ctx.tools.values():
        parameters = entry["schema"]["parameters"]
        assert parameters["additionalProperties"] is False
        assert forbidden.isdisjoint(parameters.get("properties", {}))

    fragment = ctx.tools["idk_add_fragment"]["schema"]["parameters"]
    assert fragment["required"] == ["text"]
    crossing = ctx.tools["idk_attest_crossing"]["schema"]["parameters"]
    assert set(crossing["required"]) == {"gate", "content", "artifact_digest"}


def test_self_test_is_isolated_and_checks_seal_pipeline_and_plugin_state(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    result = json.loads(ctx.tools["idk_self_test"]["handler"]({}))
    assert result["ok"] is True
    assert result["checks"] == {
        "canonical_seal": True,
        "historical_pipeline": True,
        "plugin_state_round_trip": True,
    }
    for field in (
        "contract_ok",
        "seal_ok",
        "schema_ok",
        "migration_ok",
        "gate_order_ok",
        "headless_cycle_rejected",
        "human_attestation_required",
        "return_question_required_for_v",
        "scope_isolation_ok",
    ):
        assert result[field] is True
    assert result["tested_at"].endswith("+00:00")
    assert not list(tmp_path.iterdir())


def test_legacy_migration_path_is_host_only_and_source_is_preserved(tmp_path, monkeypatch):
    state_root = tmp_path / "new-state"
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    (legacy / "idk_state.json").write_text(
        json.dumps(
            {
                "active": True,
                "started": "2026-01-01T00:00:00+00:00",
                "fragments": [{"time": "2026-01-01T00:01:00+00:00", "text": "legacy fragment"}],
                "agent_outputs_in_void": 0,
                "corruption_flags": [],
                "crystallized_x": None,
                "mode": "true_s",
            }
        ),
        encoding="utf-8",
    )
    (legacy / "xyzab_state.json").write_text(
        json.dumps(
            {
                "version": 1,
                "cycle_count": 1,
                "gates": {
                    gate: {"open": False, "content": None, "opened_at": None} for gate in "xyzab"
                },
                "current_gate": "x",
                "created_at": "2026-01-01T00:00:00+00:00",
                "updated_at": "2026-01-01T00:00:00+00:00",
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(state_root))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    handler = ctx.tools["idk_migrate_legacy"]["handler"]
    operator_scope = trusted_scope("migrate", actor_kind="operator")

    forged = json.loads(
        handler(
            {"legacy_source": str(legacy)},
            idk_scope=operator_scope,
            idk_actor=trusted_actor("operator"),
        )
    )
    assert forged["ok"] is False
    assert forged["error"] == "legacy_source_missing"

    migrated = json.loads(
        handler(
            {},
            idk_scope=operator_scope,
            idk_actor=trusted_actor("operator"),
            idk_legacy_source=str(legacy),
        )
    )
    assert migrated["ok"] is True
    assert migrated["action"] == "legacy_migrated"
    assert migrated["source_preserved"] is True
    assert (legacy / "idk_state.json").is_file()

    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["ok"] is True
    assert status["fragment_count"] == 1
    exported = call(ctx, "idk_export_participant", {}, trusted_scope("export"), trusted_actor())
    assert exported["bundle"]["cycle"]["migration"]["source_digest"] == migrated["source_digest"]


def test_stale_schema_blocks_reads_and_writes_until_migrated(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    started = call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())
    assert started["ok"]
    scope_dir = next(path for path in tmp_path.iterdir() if path.is_dir() and path.name != ".locks")
    cycle_path = scope_dir / "cycle.json"
    cycle = json.loads(cycle_path.read_text(encoding="utf-8"))
    cycle["schema_version"] = "0"
    cycle_path.write_text(json.dumps(cycle), encoding="utf-8")

    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["ok"] is False
    assert status["error"] == "pending_migration"
    fragment = call(
        ctx,
        "idk_add_fragment",
        {"text": "must not be written"},
        trusted_scope("fragment"),
        trusted_actor(),
    )
    assert fragment["ok"] is False
    assert fragment["error"] == "pending_migration"


def test_request_replay_cannot_cross_operations(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]

    scope = trusted_scope("shared-request")
    added = call(ctx, "idk_add_fragment", {"text": "one fragment"}, scope, trusted_actor())
    proposal = call(
        ctx,
        "idk_record_output",
        {"content": "a proposal", "phase": "S"},
        trusted_scope("shared-request", actor_kind="agent"),
        trusted_actor("agent"),
    )

    assert added["action"] == "fragment_added"
    assert proposal["ok"] is False
    assert proposal["error"] == "request_replay_mismatch"
    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["fragment_count"] == 1
    assert status["proposal_count"] == 0


def test_state_scope_binding_tamper_fails_closed(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]
    scope_dir = next(path for path in tmp_path.iterdir() if path.is_dir() and path.name != ".locks")
    cycle_path = scope_dir / "cycle.json"
    cycle = json.loads(cycle_path.read_text(encoding="utf-8"))
    cycle["scope_digest"] = "0" * 64
    cycle_path.write_text(json.dumps(cycle), encoding="utf-8")

    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["ok"] is False
    assert status["error"] == "state_scope_mismatch"


def test_corrupt_cycle_and_gate_json_fail_closed(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]
    scope_dir = next(path for path in tmp_path.iterdir() if path.is_dir() and path.name != ".locks")

    (scope_dir / "cycle.json").write_text("{not-json", encoding="utf-8")
    corrupt_cycle = call(ctx, "idk_gate_status", {}, trusted_scope("cycle-status"), trusted_actor())
    assert corrupt_cycle["ok"] is False
    assert corrupt_cycle["error"] == "state_invalid"

    (scope_dir / "cycle.json").write_text(
        json.dumps(
            {
                "schema_version": "1",
                "scope_digest": scope_dir.name,
                "active": True,
                "fragments": [],
                "proposals": [],
                "attestations": [],
            }
        ),
        encoding="utf-8",
    )
    gate_dir = scope_dir / "gates"
    gate_dir.mkdir(exist_ok=True)
    (gate_dir / "xyzab_state.json").write_text("[]", encoding="utf-8")
    corrupt_gate = call(ctx, "idk_gate_status", {}, trusted_scope("gate-status"), trusted_actor())
    assert corrupt_gate["ok"] is False
    assert corrupt_gate["error"] == "state_invalid"


def test_corrupt_replay_and_archive_state_fail_closed(tmp_path, monkeypatch):
    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]
    scope_dir = next(path for path in tmp_path.iterdir() if path.is_dir() and path.name != ".locks")

    request_digest = __import__("hashlib").sha256(b"corrupt-request").hexdigest()
    request_dir = scope_dir / "requests"
    request_dir.mkdir(exist_ok=True)
    (request_dir / f"{request_digest}.json").write_text("{bad-json", encoding="utf-8")
    replay = call(
        ctx,
        "idk_add_fragment",
        {"text": "must not be written"},
        trusted_scope("corrupt-request"),
        trusted_actor(),
    )
    assert replay["ok"] is False
    assert replay["error"] == "state_invalid"

    archive_dir = scope_dir / "archives"
    archive_dir.mkdir(exist_ok=True)
    (archive_dir / "corrupt.json").write_text("[]", encoding="utf-8")
    exported = call(ctx, "idk_export_participant", {}, trusted_scope("export"), trusted_actor())
    assert exported["ok"] is False
    assert exported["error"] == "state_operation_failed"


def test_concurrent_fragments_are_serialized_without_loss(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    monkeypatch.setenv("IDK_PLUGIN_STATE_ROOT", str(tmp_path))
    plugin = load_plugin()
    ctx = FakeContext()
    plugin.register(ctx)
    assert call(ctx, "idk_start_cycle", {}, trusted_scope("start"), trusted_actor())["ok"]

    def add(index):
        return call(
            ctx,
            "idk_add_fragment",
            {"text": f"fragment-{index}"},
            trusted_scope(f"fragment-{index}"),
            trusted_actor(),
        )

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(add, range(24)))
    assert all(result["ok"] for result in results)
    status = call(ctx, "idk_gate_status", {}, trusted_scope("status"), trusted_actor())
    assert status["fragment_count"] == 24
