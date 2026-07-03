#!/usr/bin/env python3
"""
intake.py — compile a cycle that happened OUTSIDE the agent into the chain.

WHAT THIS IS
  Cycles happen in many media — a notebook, a walk, a conversation, a dream.
  All five phases occur, but no gate machine saw them and the trail never
  received them. This tool is the intake: it interviews the human for the
  outputs they already decoded, compiles them into a 5QLN surface, validates
  the surface with C1 (bin/lint.py), and archives the cycle to the same
  trail (~/.5qln/cycles.jsonl) that /idk-walked cycles use.

WHAT THIS IS NOT
  It is NOT a decoder. The human decodes; this compiles. It never supplies a
  phase output, never classifies raw content into phases, never decides a
  phase is complete. Every output is typed by the human and attested by the
  human. An empty answer halts the compile — the cycle did not happen; do
  not manufacture one.

      The tool compiles. The human decodes.

THE ENFORCEMENT IS BORROWED, NOT REBUILT
  - Phase order + structural checks: the real gate machine (xyzab_state.py),
    run in an ISOLATED state dir so a live /idk cycle is never touched.
  - Phase decoding + footer form: decoding.py, verbatim — one source of truth.
  - Surface form: bin/lint.py (--seal, then the form-check). One C1.
  - Archive format: identical to archive_cycle.py's record shape, so
    view_patterns.py and trail-commons read intake cycles unmodified.
  - Publish: delegated to Idk-commons trail_commons.py, preview only — the
    human confirms at that membrane, never here.

USAGE
  python3 scripts/intake.py ingest NOTES.md [--adapter notebook]
  python3 scripts/intake.py compile                # no source, direct interview
  python3 scripts/intake.py compile --answers a.json --out surface.md
  python3 scripts/intake.py selftest               # round-trip correctness proof

EXIT
  0 = compiled (or selftest passed).  1 = halted, refused, or drifted.

stdlib only, Python 3.8+.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

try:
    from typing import Any, Callable, Dict, List, Optional, Tuple  # noqa: F401
except ImportError:  # pragma: no cover
    pass

HERE = Path(__file__).resolve().parent
XYZAB = HERE / "xyzab_state.py"
LINT = HERE.parent / "bin" / "lint.py"

sys.path.insert(0, str(HERE))
import decoding  # noqa: E402  — the canonical decoder, single source of truth

PHASE_GATES = [("S", "x"), ("G", "y"), ("Q", "z"), ("P", "a"), ("V", "b")]

# Which footer fields the interview asks for, per phase, in order.
# Drawn from decoding.PHASE_FOOTER_SPEC / REQUIRED_FIELDS — never redefined.
PHASE_FIELDS = {
    "S": ["X"],
    "G": ["ALPHA", "SEEKS"],
    "Q": ["PHI", "OMEGA", "ALIGNMENT", "EXTENT", "Z"],   # Z conditional, see ask
    "P": ["VALUE_MAX", "ENERGY", "A"],
    "V": ["L", "B2", "INF0P", "LIVENESS"],               # LIVENESS optional
}

OPTIONAL_FIELDS = {"LIVENESS"}

# What each field asks the human FOR — a pointer, never a suggestion.
FIELD_PROMPTS = {
    "X": "The question that surfaced (X). Paste the exact words. "
         "If none surfaced, leave empty — the compile halts; do not manufacture.",
    "ALPHA": "Within X, the irreducible seed (α) — one clause; remove it and X collapses.",
    "SEEKS": "What α inherently moves toward — its self-interest.",
    "PHI": "The work's own grown nature (φ) — what IT seeks. Never your perception of it.",
    "OMEGA": "The field of universal interest (Ω) the work would live within.",
    "ALIGNMENT": "How φ's seeking lay along Ω: natural | partial | none | forced.",
    "EXTENT": "0-10 — how far the seeking lay along the field without forcing.",
    "Z": "Only what actually locked — the portion of φ's interest the field received.",
    "VALUE_MAX": "The greatest value this direction yields — the maximum, named concretely.",
    "ENERGY": "What it costs / why the path is unforced.",
    "A": "The flow direction — where maximum value per energy points.",
    "L": "What crystallized here and now — the tangible fruit.",
    "B2": "The artifact (B''), carrying α faithfully.",
    "INF0P": "The return question (∞0') — the question this cycle made possible "
             "that could not have been asked before. Ends in ?.",
    "LIVENESS": "0-10, your honest attestation of how alive ∞0' is (optional — "
                "empty to skip).",
}

# The attestation, specific per phase — each names the corruption it guards.
# Non-optional. Anything but the exact word halts the compile.
ATTEST_WORD = "yes"
ATTESTATIONS = {
    "S": "You attest X surfaced from not-knowing — received, not manufactured "
         "from the known (L2). Type 'yes' to attest.",
    "G": "You attest α was found within X — not invented alongside it (L2). "
         "Type 'yes' to attest.",
    "Q": "You attest the click arrived — it was not argued into place (L2/L4). "
         "Type 'yes' to attest.",
    "P": "You attest ∇ was revealed by the δE/δV ratio — not imposed (L4). "
         "Type 'yes' to attest.",
    "V": "You attest ∞0' carries a question this cycle made possible — "
         "completion that opens, not V∅. Type 'yes' to attest.",
}


class IntakeHalt(Exception):
    """The interview stopped: no attestation, empty output, or gate refusal.
    Halting is the correct outcome, not an error state — nothing is compiled,
    nothing enters the chain."""


# ── Layer 1: source adapters ─────────────────────────────────────────────
# Adapters read a source and structure the raw material so the human can
# work with it in the interview. They NEVER classify into phases, NEVER
# identify X / α / Z / ∇ / B'' / ∞0', NEVER attest. RawContent has no field
# for a phase suggestion — the shape of the data is the razor at this layer.

ADAPTER_TYPES = ("notebook", "transcript", "conversation", "walk", "dream")

_OBSERVATION_RE = re.compile(
    r"^\s*i\s+(noticed|felt|saw|sensed|heard|realized|kept)\b", re.IGNORECASE)
_SRT_CUE_RE = re.compile(
    r"^\s*(\d+\s*$|\d{2}:\d{2}[:.,]\d{2}.*-->.*|WEBVTT\s*$)")


def _looks_like_question(line):
    fn = getattr(decoding, "_looks_like_question", None)
    if fn is not None:
        return fn(line)
    return "?" in line  # pragma: no cover — decoding always ships this


def raw_content(source_type, source_path, lines, raw_text):
    """The structured raw material. A plain dict on purpose: there is no slot
    for a phase label, a candidate X, or a suggested seed — and adding one
    would be a visible, reviewable change, not a quiet drift."""
    statements, questions, observations = [], [], []
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if _looks_like_question(s):
            questions.append(s)        # interrogative FORM only — not "this is X"
        elif _OBSERVATION_RE.match(s):
            observations.append(s)
        else:
            statements.append(s)
    return {
        "source_type": source_type,
        "source_path": source_path,
        "statements": statements,
        "questions": questions,
        "observations": observations,
        "raw_text": raw_text,
    }


def ingest(source, adapter=None):
    """Read one source file, return raw content. Reading is not decoding."""
    p = Path(source).expanduser()
    text = p.read_text(encoding="utf-8")
    kind = adapter or _guess_adapter(p)
    lines = text.splitlines()

    if kind == "transcript":
        lines = [ln for ln in lines if not _SRT_CUE_RE.match(ln)]
    elif kind == "conversation":
        lines = _conversation_lines(text) or lines
    # notebook / walk / dream: lines as written — fragments preserved as-is;
    # the human assembles meaning in the interview, not the adapter.

    return raw_content(kind, str(p), lines, text)


def _guess_adapter(p):
    name = p.name.lower()
    if p.suffix.lower() in (".srt", ".vtt"):
        return "transcript"
    for kind in ("transcript", "conversation", "walk", "dream"):
        if kind in name:
            return kind
    return "notebook"


def _conversation_lines(text):
    """A chat export: JSON list of messages if it parses, else None (treat as
    plain text). Speaker names are kept — the human says which words are theirs."""
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if not isinstance(data, list):
        return None
    out = []
    for msg in data:
        if isinstance(msg, dict):
            who = msg.get("role") or msg.get("author") or msg.get("from") or "?"
            body = msg.get("content") or msg.get("text") or ""
            for ln in str(body).splitlines():
                if ln.strip():
                    out.append(f"{who}: {ln.strip()}")
    return out


# ── Layer 2: the intake interview (the razor in operation) ───────────────

def _show_raw(raw, say):
    if raw is None:
        return
    say("")
    say("─── raw material ({}, {}) ───".format(raw["source_type"], raw["source_path"]))
    say("The lines below are sorted by FORM only (a '?' is not an X; a sentence")
    say("is not an α). You interpret; the tool only made the material legible.")
    for label in ("questions", "observations", "statements"):
        items = raw[label]
        if items:
            say(f"  {label}:")
            for it in items[:40]:
                say("    · {}".format(it if len(it) <= 96 else it[:93] + "…"))
    say("─" * 30)


def _ask_field(phase, key, ask, say, fields):
    if key == "Z" and fields.get("ALIGNMENT", "").lower() in ("none", "forced"):
        return None  # an honest non-lock records no Z — decoding.py enforces this
    ans = ask(f"{key}: {FIELD_PROMPTS[key]}\n{key}> ")
    ans = (ans or "").strip()
    if not ans:
        if key in OPTIONAL_FIELDS:
            return None
        if key == "Z":
            return None  # absence is checked against ALIGNMENT by decoding.py
        raise IntakeHalt(
            f"{phase}-phase: no {key} was given. The cycle did not happen (or this part "
            "of it did not) — nothing is compiled. That is the correct outcome, "
            "not a failure of the tool.")
    return ans


def _attest(phase, ask):
    word = (ask(f"ATTEST: {ATTESTATIONS[phase]}\nattest> ") or "").strip().lower()
    if word != ATTEST_WORD:
        raise IntakeHalt(
            f"{phase}-phase: not attested. The tool cannot read whether current was "
            "present when this was decoded — only you can. Without your "
            "attestation the surface would be form without life (L4 by "
            "construction). Nothing is compiled.")
    return datetime.now(timezone.utc).isoformat()


def _open_gate(gate, footer, state_dir):
    env = os.environ.copy()
    env["XYZAB_STATE_DIR"] = str(state_dir)
    r = subprocess.run(
        [sys.executable, str(XYZAB), "open", gate, "-c", footer],
        capture_output=True, text=True, env=env, timeout=30)
    if r.returncode != 0:
        raise IntakeHalt(
            f"gate '{gate}' stayed shut:\n{(r.stdout + r.stderr).strip()}")


def run_interview(raw, state_dir, ask=input, say=print, answers=None):
    """Walk the human through S→G→Q→P→V. The human provides every output;
    the tool asks, checks form (via decoding.py), requires attestation, and
    opens the real gate machine in an isolated state dir. It never supplies,
    never asserts, never proceeds without the attestation.

    answers: optional dict for scripted compiles —
      {"fields": {"S": {"X": …}, …}, "attest": {"S": "yes", …}}
    Every value in it must be the human's words, verbatim. An agent driving
    this parameter is a scribe at the membrane, not a source.
    """
    attested = {}
    for phase, gate in PHASE_GATES:
        say("")
        say(f"═══ {phase} — via decoding.py (verbatim) ═══")
        say(decoding.PHASE_ESSENCE[phase])
        if phase == "S":
            _show_raw(raw, say)

        while True:
            if answers is not None:
                fields = {k: str(v).strip()
                          for k, v in (answers.get("fields", {}).get(phase, {}) or {}).items()
                          if str(v).strip()}
                missing = [k for k in PHASE_FIELDS[phase]
                           if k not in fields and k not in OPTIONAL_FIELDS and k != "Z"]
                if missing:
                    raise IntakeHalt(
                        "{}-phase: answers file has no {} — the cycle did not "
                        "happen (or was not recorded); nothing is compiled."
                        .format(phase, ", ".join(missing)))
            else:
                fields = {}
                for key in PHASE_FIELDS[phase]:
                    val = _ask_field(phase, key, ask, say, fields)
                    if val is not None:
                        fields[key] = val

            violations, warnings = decoding.check_fields(
                phase, fields, seed_question=attested.get("S", {}).get("footer"))
            for w in warnings:
                say(f"  warning: {w}")
            if not violations:
                break
            for v in violations:
                say(f"  form violation: {v}")
            if answers is not None:
                raise IntakeHalt(
                    f"{phase}-phase: the answers do not carry the form. Violations "
                    "above. Restate them with the human and retry.")
            say("  The gate stays shut. Restate — or leave a required field "
                "empty to halt honestly.")

        # attestation — non-optional, no flag disables it
        if answers is not None:
            word = str(answers.get("attest", {}).get(phase, "")).strip().lower()
            if word != ATTEST_WORD:
                raise IntakeHalt(
                    f"{phase}-phase: no attestation in answers. The attestation is the "
                    "human's typed word; it cannot be defaulted.")
            when = datetime.now(timezone.utc).isoformat()
        else:
            when = _attest(phase, ask)

        footer = "\n".join(f"{k}: {fields[k]}"
                           for k in PHASE_FIELDS[phase] if k in fields)
        _open_gate(gate, footer, state_dir)
        attested[phase] = {"footer": footer, "attested_at": when}
        say(f"  gate {gate} open — {phase} attested.")

    return attested


# ── Layer 3: the surface emitter (renders; never interprets) ─────────────

def _trail(state_dir):
    env = os.environ.copy()
    env["XYZAB_STATE_DIR"] = str(state_dir)
    r = subprocess.run([sys.executable, str(XYZAB), "trail"],
                       capture_output=True, text=True, env=env, timeout=30)
    if r.returncode != 0:
        raise IntakeHalt("cannot read gate trail: " + r.stderr.strip())
    return json.loads(r.stdout)


def emit_surface(trail, mode="interactive"):
    """Render the gate contents as a 5QLN surface. Pure: interpolates what the
    human deposited; adds nothing, fills nothing, judges nothing. A scribe-path
    compile (--answers) is marked on the surface itself, so the human can see
    which compiles came through a recording hand and review accordingly."""
    f = {}
    for _, gate in PHASE_GATES:
        content = trail["gates"][gate].get("content") or ""
        f.update(decoding.parse_footer(content))

    def val(key):
        return f.get(key, "")

    lines = [
        "# 5QLN Compiled Surface — intake",
        "",
        "> Compiled from a cycle walked outside the agent. The human decoded;",
        "> this surface only carries it. Each phase was attested at compile time.",
        "",
        "```",
        decoding.CONSTITUTIONAL_BLOCK,
        "CODEX_SEAL:  " + decoding.CODEX_HASH,
        "```",
        "",
        "## S — Start",
        "- EQUATION: " + decoding.PHASE_EQUATIONS["S"],
        "- X: " + val("X"),
        "",
        "## G — Growth",
        "- EQUATION: " + decoding.PHASE_EQUATIONS["G"],
        "- α: " + val("ALPHA"),
        "- seeks: " + val("SEEKS"),
        "",
        "## Q — Quality",
        "- EQUATION: " + decoding.PHASE_EQUATIONS["Q"],
        "- φ: " + val("PHI"),
        "- Ω: " + val("OMEGA"),
        "- alignment: {} (extent {})".format(val("ALIGNMENT"), val("EXTENT")),
    ]
    if val("Z"):
        lines.append("- Z: " + val("Z"))
    lines += [
        "",
        "## P — Power",
        "- EQUATION: " + decoding.PHASE_EQUATIONS["P"],
        "- value max: " + val("VALUE_MAX"),
        "- energy: " + val("ENERGY"),
        "- A: " + val("A"),
        "",
        "## V — Value",
        "- EQUATION: " + decoding.PHASE_EQUATIONS["V"],
        "- L: " + val("L"),
        "- B'': " + val("B2"),
    ]
    if val("LIVENESS"):
        lines.append("- liveness (human-attested): " + val("LIVENESS"))
    lines += [
        "",
        "---",
        "",
        "*Compiled by intake.py. Form only — whether the gaps were genuine is*",
        "*the human's, attested at each phase. The trail is private; only the*",
        "*question may cross the membrane.*",
    ]
    if mode == "scribe":
        lines += [
            "",
            "*Compiled via the scribe path (--answers): a recording hand carried*",
            "*these words in. Every field above must be the human's verbatim*",
            "*words — review each one before this surface is trusted.*",
        ]
    lines += [
        "",
        "## ∞0' — Return Question",
        "",
        val("INF0P"),
        "",
    ]
    return "\n".join(lines)


# ── Layer 4: the C1 validator (delegates to lint.py; one C1, no drift) ───

def validate(surface_path):
    """lint.py --seal + form-check, in one call. Returns (ok, message)."""
    r = subprocess.run(
        [sys.executable, str(LINT), "--seal", str(surface_path)],
        capture_output=True, text=True, timeout=30)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def verify_seal():
    r = subprocess.run([sys.executable, str(LINT), "--seal"],
                       capture_output=True, text=True, timeout=30)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


# ── Layer 5: the chain integrator (archive + publish) ────────────────────

GATE_NAMES = {
    "x": "X (Validated Spark)",
    "y": "Y (Validated Pattern — α + {α'})",
    "z": "Z (Resonant Key — φ ⋂ Ω)",
    "a": "A (Flow Direction — ∇)",
    "b": "B (Artifact + Return Question — B'' + ∞0')",
}
GATE_PHASE = {"x": "S", "y": "G", "z": "Q", "a": "P", "b": "V"}


def main_cycles_log():
    """The real trail — same resolution archive_cycle.py uses."""
    return Path(os.environ.get("XYZAB_STATE_DIR", Path.home() / ".5qln")) / "cycles.jsonl"


def _next_cycle_number(log):
    n = 0
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                try:
                    n = max(n, int(json.loads(line).get("cycle", 0)))
                except (ValueError, TypeError):
                    continue
    return n + 1


def archive(trail, attested, raw, surface_path, log=None, provenance=None):
    """Append one record to the trail, in archive_cycle.py's exact shape.
    Once archived, an intake cycle reads identically to an /idk cycle;
    the `intake` key is provenance, not a format difference.

    provenance carries the audit fields: mode (interactive|scribe), a
    non-identifying session fingerprint, and any K-sheets declared in
    context. None of it verifies anything — it makes the compile's shape
    visible to a later audit, which is all a trail can honestly do."""
    log = log or main_cycles_log()
    gates = {}
    for g in ("x", "y", "z", "a", "b"):
        gs = trail["gates"][g]
        gates[g] = {
            "phase": GATE_PHASE[g],
            "name": GATE_NAMES[g],
            "content": gs.get("content"),
            "opened_at": gs.get("opened_at"),
        }
    record = {
        "cycle": _next_cycle_number(log),
        "gates": gates,
        "archived_at": datetime.now(timezone.utc).isoformat(),
        "session": "intake:{}".format(raw["source_type"] if raw else "direct"),
        "intake": {
            "source_type": raw["source_type"] if raw else None,
            "source_path": raw["source_path"] if raw else None,
            "surface_path": str(surface_path),
            "attested_at": {p: a["attested_at"] for p, a in attested.items()},
            **(provenance or {}),
        },
    }
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def publish_args(record):
    """EXACTLY what may cross the membrane: X and ∞0'. Nothing else is read,
    nothing else is passed. Pure, so the membrane tests can pin it."""
    x = inf0 = None
    m = re.search(r"^X:\s*(.+)$", record["gates"]["x"].get("content") or "", re.M)
    if m:
        x = m.group(1).strip()
    m = re.search(r"^INF0P:\s*(.+)$", record["gates"]["b"].get("content") or "", re.M)
    if m:
        inf0 = m.group(1).strip()
    if not x or not inf0:
        return None
    return ["publish", "--x", x, "--inf0", inf0]


def find_trail_commons():
    env = os.environ.get("QLN_TRAIL_COMMONS")
    candidates = [Path(env)] if env else []
    candidates += [
        Path.home() / "Idk-commons" / "skills" / "trail-commons" / "trail_commons.py",
        Path.home() / "idk-commons" / "skills" / "trail-commons" / "trail_commons.py",
        HERE.parent.parent / "Idk-commons" / "skills" / "trail-commons" / "trail_commons.py",
    ]
    for c in candidates:
        if c and c.is_file():
            return c
    return None


def publish_preview(record, say=print):
    """Delegate to the existing Idk-commons publish path — PREVIEW ONLY.
    intake.py never passes --confirm: the human reviews the exact bytes at
    the trail-commons membrane and confirms there, or nowhere."""
    args = publish_args(record)
    if args is None:
        say("publish: could not extract X and ∞0' from the record — not publishing.")
        return 1
    tc = find_trail_commons()
    if tc is None:
        say("publish: Idk-commons not found (set QLN_TRAIL_COMMONS to "
            "trail_commons.py). The cycle is archived; publish any time with:")
        say("  trail_commons.py " + " ".join(f"'{a}'" for a in args))
        return 1
    r = subprocess.run([sys.executable, str(tc)] + args,
                       capture_output=True, text=True, timeout=120)
    say(r.stdout.strip())
    if r.returncode == 0:
        say("")
        say("This was the preview. If — and only if — those bytes hold nothing")
        say("private, confirm at the membrane yourself:")
        say("  python3 '{}' {} --confirm".format(
            tc, " ".join(f"'{a}'" for a in args)))
    return r.returncode


# ── The pipeline ─────────────────────────────────────────────────────────

def compile_cycle(raw=None, state_dir=None, out=None, ask=input, say=print,
                  answers=None, log=None, context_sheets=None):
    """source → interview → emit → validate → archive. Strictly left-to-right;
    the only mutation is the human's, at the interview.

    context_sheets: names of K-sheets that were in the agent's context during
    the walk or the compile. Declared, not detected — recorded in the trail so
    a later audit can see what ground the cycle stood on (the KQ-to-X leak is
    auditable, not mechanically guarded; the guard is the skill's discipline)."""
    started = datetime.now(timezone.utc).isoformat()
    mode = "scribe" if answers is not None else "interactive"
    # Session linkage without identity: no name, no machine, no IP — just
    # enough for the human's own audit to tie one cycle to one compile.
    fingerprint = hashlib.sha256("|".join(
        [started, (raw or {}).get("source_path") or "", uuid.uuid4().hex]
    ).encode("utf-8")).hexdigest()[:16]

    ok, msg = verify_seal()
    say(msg)
    if not ok:
        raise IntakeHalt("the Codex seal does not verify — no surface can be "
                         "compiled against a broken seal.")

    own_tmp = state_dir is None
    if own_tmp:
        state_dir = Path(tempfile.mkdtemp(prefix="intake-"))
    state_dir = Path(state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)

    attested = run_interview(raw, state_dir, ask=ask, say=say, answers=answers)
    trail = _trail(state_dir)

    surface = emit_surface(trail, mode=mode)
    if out is None:
        out_dir = main_cycles_log().parent / "intake"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / "surface-{}.md".format(
            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(surface, encoding="utf-8")

    ok, msg = validate(out)
    say(msg)
    if not ok:
        raise IntakeHalt("the emitted surface does not carry the grammar — "
                         "not archived. This is emitter drift; report it.")

    record = archive(trail, attested, raw, out, log=log, provenance={
        "mode": mode,
        "session_fingerprint": fingerprint,
        "started_at": started,
        "ksheets_in_context": list(context_sheets or []),
    })
    say("")
    say("cycle {} archived → {}".format(record["cycle"], log or main_cycles_log()))
    say(f"surface → {out}")
    return record, out


# ── Round-trip correctness proof ─────────────────────────────────────────

SELFTEST_ANSWERS = {
    "fields": {
        "S": {"X": "Does a path exist before the first walker, or only after?"},
        "G": {"ALPHA": "the path and the walker co-arise",
              "SEEKS": "being walked into being, one actual step at a time"},
        "Q": {"PHI": "the co-arising seeks ground that answers footsteps",
              "OMEGA": "every practice that begins before it is understood",
              "ALIGNMENT": "natural", "EXTENT": "8",
              "Z": "the path appears exactly as far as it is walked"},
        "P": {"VALUE_MAX": "a working intake for every cycle walked outside the agent",
              "ENERGY": "one interview per cycle; the chain already exists",
              "A": "compile what was walked, through the gates that already stand"},
        "V": {"L": "this selftest cycle, compiled and archived",
              "B2": "a surface carrying the co-arising of path and walker",
              "INF0P": "Who walks when the walker forgets to look for the path?",
              "LIVENESS": "7"},
    },
    "attest": {p: "yes" for p in "SGQPV"},
}


def selftest(say=print):
    """The correctness claim, run end to end in isolation: seal → interview
    (scripted) → gates → emit → C1 → archive → read-back by the existing
    viewer and by the transport's own parser. Any failure names the drift."""
    import shutil
    tmp = Path(tempfile.mkdtemp(prefix="intake-selftest-"))
    failures = []
    try:
        log = tmp / "cycles.jsonl"
        try:
            record, out = compile_cycle(
                raw=None, state_dir=tmp / "gates", out=tmp / "surface.md",
                ask=None, say=lambda *_: None, answers=SELFTEST_ANSWERS, log=log)
        except IntakeHalt as e:
            say(f"selftest: FAIL (pipeline) — {e}")
            return 1
        say("selftest: seal + interview + gates + emit + C1 + archive  OK")

        # view_patterns.py reads the record — archive-format faithfulness.
        env = os.environ.copy()
        env["XYZAB_STATE_DIR"] = str(tmp)
        r = subprocess.run(
            [sys.executable, str(HERE / "view_patterns.py"), "--questions"],
            capture_output=True, text=True, env=env, timeout=30)
        if r.returncode != 0 or "path exist before the first walker" not in r.stdout:
            failures.append("view_patterns.py could not read the intake record")
        else:
            say("selftest: view_patterns.py reads the intake cycle  OK")

        # The membrane: exactly X and ∞0', nothing else.
        args = publish_args(record)
        if args is None or len(args) != 5:
            failures.append("publish_args did not yield exactly --x and --inf0")
        else:
            payload = " ".join(args)
            for private in ("ALPHA", "PHI", "OMEGA", "VALUE_MAX", "B2",
                            "co-arise", "selftest cycle"):
                if private in payload:
                    failures.append("private content in publish payload: " + private)
            if not failures:
                say("selftest: membrane — only X and ∞0' would cross  OK")

        # And the transport's own parser agrees with us.
        tc = find_trail_commons()
        if tc is not None:
            sys.path.insert(0, str(tc.parent))
            try:
                import trail_commons
                parsed = trail_commons.parse_archive_entry(record)
                if not parsed.get("x") or not parsed.get("inf0"):
                    failures.append("trail_commons.parse_archive_entry lost X or ∞0'")
                else:
                    say("selftest: trail-commons parses the intake record  OK")
            except ImportError:
                say("selftest: trail-commons import failed — skipped (not fatal)")
        else:
            say("selftest: Idk-commons not installed — transport check skipped")

        for f in failures:
            say("selftest: FAIL — " + f)
        say("selftest: " + ("PASS — the round trip holds; the intake is faithful."
                            if not failures else "FAILED — the failure names the drift."))
        return 0 if not failures else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ── CLI ──────────────────────────────────────────────────────────────────

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compile an externally-walked cycle into the /idk chain. "
                    "The tool compiles; the human decodes.")
    sub = parser.add_subparsers(dest="command")

    p_ing = sub.add_parser("ingest", help="read a source, interview, compile")
    p_ing.add_argument("source", help="path to the source file")
    p_ing.add_argument("--adapter", choices=ADAPTER_TYPES, default=None,
                       help="source type (default: guessed from the filename)")

    p_com = sub.add_parser("compile", help="interview without a source file")

    for p in (p_ing, p_com):
        p.add_argument("--answers", default=None, metavar="FILE",
                       help="JSON with the human's verbatim fields + attestations "
                            "(for a scribe at the membrane — never a source)")
        p.add_argument("--out", default=None, metavar="SURFACE.md",
                       help="where to write the compiled surface")
        p.add_argument("--publish", action="store_true",
                       help="after archiving, run the Idk-commons publish PREVIEW "
                            "(confirmation stays at that membrane, never here)")
        p.add_argument("--context-sheet", action="append", default=None,
                       metavar="NAME", dest="context_sheets",
                       help="declare a K-sheet that was in context during the "
                            "walk or compile (repeatable) — recorded in the "
                            "trail for audit, never a guard")

    sub.add_parser("selftest", help="round-trip correctness proof (isolated)")

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1

    if args.command == "selftest":
        return selftest()

    raw = None
    if args.command == "ingest":
        raw = ingest(args.source, args.adapter)

    answers = None
    if args.answers:
        answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))

    try:
        record, _ = compile_cycle(raw=raw, out=args.out, answers=answers,
                                  context_sheets=args.context_sheets)
    except IntakeHalt as e:
        print(f"\nhalted: {e}")
        return 1

    if args.publish:
        print("")
        return publish_preview(record)
    return 0


if __name__ == "__main__":
    sys.exit(main())
