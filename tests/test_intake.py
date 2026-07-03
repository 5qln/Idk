"""intake.py — the external-cycle compiler.

Three properties, each with its own tests:
  round-trip — an intake cycle is indistinguishable from an /idk cycle
               at every stage of the chain (seal, form, archive, transport);
  razor      — the tool never originates a phase output, never classifies
               raw content into phases, never proceeds without attestation;
  membrane   — exactly X and ∞0' may cross; everything else stays private.

Everything runs in isolated state dirs; nothing touches ~/.5qln.
"""
import copy
import json
import os
import subprocess
import sys
from pathlib import Path

import intake
import pytest

REPO = Path(__file__).resolve().parent.parent


def scripted_answers():
    return copy.deepcopy(intake.SELFTEST_ANSWERS)


def compile_scripted(tmp_path, answers=None):
    log = tmp_path / "cycles.jsonl"
    record, out = intake.compile_cycle(
        raw=None, state_dir=tmp_path / "gates", out=tmp_path / "surface.md",
        ask=None, say=lambda *_: None,
        answers=answers or scripted_answers(), log=log)
    return record, out, log


# ── round-trip ────────────────────────────────────────────────────────────

def test_round_trip_surface_passes_c1(tmp_path):
    _, out, _ = compile_scripted(tmp_path)
    r = subprocess.run(
        [sys.executable, str(REPO / "bin" / "lint.py"), "--seal", str(out)],
        capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_round_trip_archive_record_shape(tmp_path):
    record, _, log = compile_scripted(tmp_path)
    # archive_cycle.py's exact shape: cycle / gates{x..b} / archived_at / session
    assert set(record["gates"]) == {"x", "y", "z", "a", "b"}
    for g in record["gates"].values():
        assert set(g) == {"phase", "name", "content", "opened_at"}
        assert g["content"] and g["opened_at"]
    assert record["cycle"] == 1
    assert record["session"].startswith("intake:")
    # and it round-trips through the JSONL log
    lines = [json.loads(ln) for ln in log.read_text().splitlines() if ln.strip()]
    assert lines[-1]["gates"]["x"]["content"] == record["gates"]["x"]["content"]


def test_round_trip_view_patterns_reads_it(tmp_path):
    compile_scripted(tmp_path)
    env = os.environ.copy()
    env["XYZAB_STATE_DIR"] = str(tmp_path)
    r = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "view_patterns.py"), "--questions"],
        capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    assert "path exist before the first walker" in r.stdout


def test_round_trip_cycle_numbers_continue_the_trail(tmp_path):
    _, _, log = compile_scripted(tmp_path)
    record2, _, _ = compile_scripted(tmp_path / "second")
    # separate logs both start at 1; the same log continues
    assert record2["cycle"] == 1
    record3, _ = intake.compile_cycle(
        raw=None, state_dir=tmp_path / "gates3", out=tmp_path / "s3.md",
        ask=None, say=lambda *_: None, answers=scripted_answers(), log=log)
    assert record3["cycle"] == 2


def test_selftest_command_passes():
    r = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "intake.py"), "selftest"],
        capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PASS" in r.stdout


# ── razor ─────────────────────────────────────────────────────────────────

def test_adapter_output_has_no_phase_fields(tmp_path):
    src = tmp_path / "notes.md"
    src.write_text("I noticed the light change.\nWhere does the path begin?\n"
                   "The walk was long.\n", encoding="utf-8")
    raw = intake.ingest(src)
    # form-sorting only — and structurally NO slot for a classification
    assert set(raw) == {"source_type", "source_path", "statements",
                        "questions", "observations", "raw_text"}
    assert raw["questions"] == ["Where does the path begin?"]
    assert raw["observations"] == ["I noticed the light change."]
    assert raw["statements"] == ["The walk was long."]


def test_missing_output_halts_nothing_archived(tmp_path):
    answers = scripted_answers()
    del answers["fields"]["S"]["X"]
    log = tmp_path / "cycles.jsonl"
    with pytest.raises(intake.IntakeHalt):
        intake.compile_cycle(raw=None, state_dir=tmp_path / "g",
                             out=tmp_path / "s.md", ask=None,
                             say=lambda *_: None, answers=answers, log=log)
    assert not log.exists()


def test_missing_attestation_halts_nothing_archived(tmp_path):
    answers = scripted_answers()
    answers["attest"]["Q"] = ""          # blank is not an attestation
    log = tmp_path / "cycles.jsonl"
    with pytest.raises(intake.IntakeHalt, match="Q-phase"):
        intake.compile_cycle(raw=None, state_dir=tmp_path / "g",
                             out=tmp_path / "s.md", ask=None,
                             say=lambda *_: None, answers=answers, log=log)
    assert not log.exists()


def test_form_violation_halts_scripted_compile(tmp_path):
    answers = scripted_answers()
    answers["fields"]["V"]["INF0P"] = "a closing summary, not a question"
    log = tmp_path / "cycles.jsonl"
    with pytest.raises(intake.IntakeHalt, match="V-phase"):
        intake.compile_cycle(raw=None, state_dir=tmp_path / "g",
                             out=tmp_path / "s.md", ask=None,
                             say=lambda *_: None, answers=answers, log=log)
    assert not log.exists()


def test_interactive_empty_answer_halts(tmp_path):
    # the human gives nothing for X — the cycle did not happen; halt, don't fill
    def ask(_prompt):
        return ""
    with pytest.raises(intake.IntakeHalt, match="S-phase"):
        intake.run_interview(None, tmp_path / "g", ask=ask, say=lambda *_: None)


def test_interactive_refused_attestation_halts(tmp_path):
    answers = scripted_answers()["fields"]
    feed = []
    for phase in "SGQPV":
        for key in intake.PHASE_FIELDS[phase]:
            if key in answers[phase]:
                feed.append(answers[phase][key])
        feed.append("no")                # the human does not attest S
    it = iter(feed)

    def ask(_prompt):
        return next(it)
    with pytest.raises(intake.IntakeHalt, match="not attested"):
        intake.run_interview(None, tmp_path / "g", ask=ask, say=lambda *_: None)


def test_gate_sequence_is_the_real_gate_machine(tmp_path):
    # opening gate b first must be refused — enforcement is xyzab_state.py's
    with pytest.raises(intake.IntakeHalt, match="stayed shut"):
        intake._open_gate("b", "INF0P: Where next?", tmp_path)


# ── membrane ─────────────────────────────────────────────────────────────

def test_publish_args_carry_exactly_x_and_inf0(tmp_path):
    record, _, _ = compile_scripted(tmp_path)
    args = intake.publish_args(record)
    assert args[0] == "publish" and args[1] == "--x" and args[3] == "--inf0"
    assert len(args) == 5
    payload = " ".join(args)
    # nothing from G through V may appear
    for private in ("ALPHA", "SEEKS", "PHI", "OMEGA", "VALUE_MAX", "ENERGY",
                    "B2", "LIVENESS", "co-arise", "footsteps", "selftest"):
        assert private not in payload, private


def test_publish_args_refuse_incomplete_record(tmp_path):
    record, _, _ = compile_scripted(tmp_path)
    record["gates"]["b"]["content"] = "L: something\nB2: something"
    assert intake.publish_args(record) is None


def test_transport_parser_reads_intake_record(tmp_path):
    tc = intake.find_trail_commons()
    if tc is None:
        pytest.skip("Idk-commons not installed")
    record, _, _ = compile_scripted(tmp_path)
    sys.path.insert(0, str(tc.parent))
    import trail_commons
    parsed = trail_commons.parse_archive_entry(record)
    assert parsed["x"] == record["gates"]["x"]["content"].split("X:", 1)[1].strip()
    assert parsed["inf0"].endswith("?")


def test_surface_never_leaves_state_dirs(tmp_path):
    # the compiled surface is private trail material; the emitter must keep
    # the codex seal on it (lint requires it) — and that same seal is exactly
    # what the membrane check forbids in a public question. Belt: confirm the
    # surface would be refused as public bytes.
    _, out, _ = compile_scripted(tmp_path)
    surface = out.read_text(encoding="utf-8")
    assert intake.decoding.CODEX_HASH in surface


# ── provenance (review inputs 2-4) ───────────────────────────────────────

def test_scribe_compile_is_marked_and_fingerprinted(tmp_path):
    import re
    record, out, _ = compile_scripted(tmp_path)
    assert record["intake"]["mode"] == "scribe"
    assert re.fullmatch(r"[0-9a-f]{16}", record["intake"]["session_fingerprint"])
    assert "scribe path" in out.read_text(encoding="utf-8")


def test_adversarial_scribe_fill_is_visible_not_invisible(tmp_path):
    # An agent that fills a field the human left blank passes the form check —
    # no tool can read minds, and one that claimed to would be L3. What the
    # system CAN do is refuse to let the scribe path look like an interactive
    # one: the surface names itself scribe-compiled and tells the human to
    # review every field as their verbatim words. This test pins that the
    # mitigation is present exactly where the drift would hide.
    answers = scripted_answers()
    answers["fields"]["S"]["X"] = "A question the agent manufactured?"
    record, out = intake.compile_cycle(
        raw=None, state_dir=tmp_path / "g", out=tmp_path / "s.md",
        ask=None, say=lambda *_: None, answers=answers,
        log=tmp_path / "cycles.jsonl")
    surface = out.read_text(encoding="utf-8")
    assert "scribe path" in surface and "verbatim" in surface
    assert record["intake"]["mode"] == "scribe"


def test_interactive_compile_is_marked_interactive(tmp_path):
    fields = scripted_answers()["fields"]
    feed = []
    for phase in "SGQPV":
        for key in intake.PHASE_FIELDS[phase]:
            if key in fields[phase]:
                feed.append(fields[phase][key])
        feed.append("yes")
    it = iter(feed)
    record, out = intake.compile_cycle(
        raw=None, state_dir=tmp_path / "g", out=tmp_path / "s.md",
        ask=lambda _p: next(it), say=lambda *_: None, answers=None,
        log=tmp_path / "cycles.jsonl")
    assert record["intake"]["mode"] == "interactive"
    assert "scribe path" not in out.read_text(encoding="utf-8")


def test_context_sheets_recorded_for_audit(tmp_path):
    record, out = intake.compile_cycle(
        raw=None, state_dir=tmp_path / "g", out=tmp_path / "s.md",
        ask=None, say=lambda *_: None, answers=scripted_answers(),
        log=tmp_path / "cycles.jsonl",
        context_sheets=["the-throughline-c78e9bdb"])
    assert record["intake"]["ksheets_in_context"] == ["the-throughline-c78e9bdb"]
    # declared, not detected — absent declaration records an empty list
    record2, _, _ = compile_scripted(tmp_path / "second")
    assert record2["intake"]["ksheets_in_context"] == []
