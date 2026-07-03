"""ksheet.py — K-sheets, the known compiled into the language's shapes.

Two properties:
  register     — a sheet must wear the K register and only K vocabulary;
  disjointness — a K-sheet can never pass as a cycle surface, and a cycle
                 surface can never pass as a K-sheet. Structurally, both ways.
"""
import copy
import subprocess
import sys
from pathlib import Path

import intake
import ksheet

REPO = Path(__file__).resolve().parent.parent


def valid_sheet():
    return ksheet.template("The path essay").replace(
        "SOURCE: <where this material came from>", "SOURCE: ~/essays/path.md")


# ── register ─────────────────────────────────────────────────────────────

def test_template_validates():
    assert ksheet.check_sheet(valid_sheet()) == []


def test_register_line_is_required():
    text = valid_sheet().replace(ksheet.REGISTER_LINE, "REGISTER: K, more or less")
    issues = ksheet.check_sheet(text)
    assert any("register line" in i for i in issues)


def test_cycle_fields_are_refused():
    text = valid_sheet() + "\nALPHA: dressed as a cycle\n"
    issues = ksheet.check_sheet(text)
    assert any("cycle footer field" in i for i in issues)


def test_seal_is_refused():
    text = valid_sheet() + "\nCODEX_SEAL: " + ksheet.CODEX_HASH + "\n"
    issues = ksheet.check_sheet(text)
    assert any("Codex seal" in i for i in issues)


def test_membrane_symbol_is_refused():
    text = valid_sheet() + "\nKQ: what does ∞0 feel like?\n"
    issues = ksheet.check_sheet(text)
    assert any("other side of the membrane" in i for i in issues)


def test_implied_attestation_is_refused():
    text = valid_sheet() + "\nThe author attests this reading is genuine.\n"
    issues = ksheet.check_sheet(text)
    assert any("attestation" in i for i in issues)


def test_add_and_list_are_separate_from_the_trail(tmp_path):
    src = tmp_path / "sheet.md"
    src.write_text(valid_sheet(), encoding="utf-8")
    dest, issues = ksheet.add_sheet(src, dest_dir=tmp_path / "ksheets")
    assert issues == [] and dest.exists()
    sheets = ksheet.list_sheets(tmp_path / "ksheets")
    assert len(sheets) == 1 and sheets[0]["title"] == "The path essay"
    # nothing touched a cycles.jsonl anywhere
    assert not (tmp_path / "cycles.jsonl").exists()


def test_add_refuses_a_bad_sheet(tmp_path):
    src = tmp_path / "bad.md"
    src.write_text(valid_sheet() + "\nINF0P: not yours to claim?\n",
                   encoding="utf-8")
    dest, issues = ksheet.add_sheet(src, dest_dir=tmp_path / "ksheets")
    assert dest is None and issues
    assert not (tmp_path / "ksheets").exists()


# ── disjointness ─────────────────────────────────────────────────────────

def test_a_ksheet_never_passes_as_a_surface(tmp_path):
    p = tmp_path / "sheet.md"
    p.write_text(valid_sheet(), encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(REPO / "bin" / "lint.py"), str(p)],
        capture_output=True, text=True)
    assert r.returncode != 0  # no law, no seal, no ∞0' — and that is correct


def test_a_surface_never_passes_as_a_ksheet(tmp_path):
    answers = copy.deepcopy(intake.SELFTEST_ANSWERS)
    _, out = intake.compile_cycle(
        raw=None, state_dir=tmp_path / "gates", out=tmp_path / "surface.md",
        ask=None, say=lambda *_: None, answers=answers,
        log=tmp_path / "cycles.jsonl")
    issues = ksheet.check_sheet(out.read_text(encoding="utf-8"))
    assert any("Codex seal" in i for i in issues)
    assert any("other side of the membrane" in i for i in issues)


def test_cli_roundtrip(tmp_path):
    r = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "ksheet.py"), "template", "T"],
        capture_output=True, text=True)
    assert r.returncode == 0
    p = tmp_path / "t.md"
    p.write_text(r.stdout.replace("SOURCE: <where this material came from>",
                                  "SOURCE: test"), encoding="utf-8")
    v = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "ksheet.py"), "validate", str(p)],
        capture_output=True, text=True)
    assert v.returncode == 0, v.stdout
