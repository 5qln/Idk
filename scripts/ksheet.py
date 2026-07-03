#!/usr/bin/env python3
"""
ksheet.py — K-sheets: the known, compiled into the language's shapes.

WHAT THIS IS
  The other half of the One Law. H = ∞0 | A = K assigns the Known to the
  agent — and context that arrives in a foreign shape is a rough cloud the
  session cannot digest. A K-sheet is any material (an article, notes, a
  log, anything) organized into the language's own categories — essence,
  seeking, field, gradient, crystallization, questions-found — so an agent
  can hold it as prepared ground when a live cycle runs.

  Compiling a K-sheet is K-work on K-material: here the agent MAY read and
  classify. That is the exact inverse of the intake razor (intake.py), and
  the inversion is lawful because a K-sheet claims nothing about ∞0.

WHAT THIS IS NOT
  A K-sheet is NOT a cycle and can never be mistaken for one — structurally:
    · it must carry the K register line, verbatim;
    · it must NOT carry any cycle footer field (X:, ALPHA:, …, INF0P:) —
      its fields wear the K prefix (KA:, KQ:, …);
    · it must NOT carry the Codex seal, so it can never pass lint.py's
      surface check (a surface REQUIRES the seal; a K-sheet FORBIDS it);
    · it must NOT speak for the other side of the membrane: the symbol ∞0
      may not appear in it, in any form;
    · it is stored apart from the trail (~/.5qln/ksheets/, never
      cycles.jsonl) and is never publishable — the transport only reads
      the trail, and K-sheets never enter it.
  No attestation exists here, and none may be implied. Unverified is the
  register, not a defect.

USAGE
  python3 scripts/ksheet.py template "Title"      print a skeleton
  python3 scripts/ksheet.py validate SHEET.md     form-check a sheet
  python3 scripts/ksheet.py add SHEET.md          validate + store
  python3 scripts/ksheet.py list                  what ground is prepared
  python3 scripts/ksheet.py show NAME             print one sheet

EXIT
  0 = clean.  1 = form issue or not found.

stdlib only, Python 3.8+.
"""

import argparse
import hashlib
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

REGISTER_LINE = ("REGISTER: K — compiled from the known (A = K). "
                 "Not a cycle. No attestation. Unverified, pre-session.")

# The K vocabulary. Parallel to the cycle footers on purpose — same shapes,
# different register — and every key wears the K so the register is visible
# in every line, not just the header.
K_FIELDS = ("KA", "KSEEKS", "KPHI", "KOMEGA", "KALIGN",
            "KVALUE", "KENERGY", "KL", "KQ")

REQUIRED_K_FIELDS = ("KA",)

# Cycle-output fields — the private footer vocabulary of the trail. Any of
# these at a line start means the sheet is dressing as a cycle. Refused.
_CYCLE_FIELD_RE = re.compile(
    r"^\s*(X|ALPHA|SEEKS|PHI|OMEGA|ALIGNMENT|EXTENT|Z|VALUE_MAX|ENERGY|A|L|"
    r"B2|INF0P|LIVENESS)\s*:", re.MULTILINE)

# The seal identifies a compiled surface (lint.py requires it). Its presence
# in a K-sheet would make the two forms confusable — forbidden by value.
CODEX_HASH = "feaa46b4147d4e023cdd3fd59c051d063e8ec654ee7b38a481dcd5e4c781859b"

_K_FIELD_RE = re.compile(
    r"^\s*(" + "|".join(K_FIELDS) + r")\s*:\s*(.*)$", re.MULTILINE)


def ksheets_dir():
    """Sheets live beside the trail, never in it."""
    base = Path(os.environ.get("XYZAB_STATE_DIR", Path.home() / ".5qln"))
    return base / "ksheets"


def check_sheet(text):
    """Form only. Returns a list of issues; empty means the sheet carries
    the K register and cannot be mistaken for a cycle surface."""
    issues = []

    if not re.search(r"^#\s+K-Sheet\s+—\s+.+$", text, re.MULTILINE):
        issues.append("missing title: the first heading must be "
                      "'# K-Sheet — <title>'")
    if REGISTER_LINE not in text:
        issues.append("missing the register line, verbatim: " + REGISTER_LINE)
    if not re.search(r"^SOURCE:\s*\S", text, re.MULTILINE):
        issues.append("missing SOURCE: — where this material came from")

    fields = {m.group(1) for m in _K_FIELD_RE.finditer(text)}
    for req in REQUIRED_K_FIELDS:
        if req not in fields:
            issues.append(f"missing {req}: — the irreducible pattern this "
                          "material carries (a K-reading, not α)")

    if _CYCLE_FIELD_RE.search(text):
        issues.append("carries a cycle footer field (X:/ALPHA:/…/INF0P:) — "
                      "a K-sheet must wear the K prefix; it is not a cycle")
    if CODEX_HASH in text:
        issues.append("carries the Codex seal — only compiled surfaces carry "
                      "it; a K-sheet must stay structurally distinct")
    if "∞0" in text:
        issues.append("speaks for the other side of the membrane (∞0) — the "
                      "K register never does")
    body = text.replace(REGISTER_LINE, "")   # the register itself says "No attestation."
    if re.search(r"\battest", body, re.IGNORECASE):
        issues.append("mentions attestation — no attestation exists on the "
                      "K side, and none may be implied")

    return issues


def template(title):
    today = datetime.now(timezone.utc).date().isoformat()
    return f"""# K-Sheet — {title}

{REGISTER_LINE}
SOURCE: <where this material came from>
COMPILED: {today}

## Essence (K-read)

KA: <the irreducible pattern this material carries>
KSEEKS: <what it moves toward>

## Field (K-read)

KPHI: <the material's own interest, as read from the known>
KOMEGA: <the field it would live within>
KALIGN: <natural | partial | none | unknown>

## Gradient (K-read)

KVALUE: <where the material says value concentrates>
KENERGY: <where it says energy goes>

## Crystallized (K-read)

KL: <what the material itself crystallizes>

## Questions found (candidates, not sparks)

KQ: <a question the material contains or provokes — text found in K>
"""


def _slug(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:48] or "sheet"


def add_sheet(path, dest_dir=None):
    """Validate and store. Returns (stored_path, issues)."""
    text = Path(path).read_text(encoding="utf-8")
    issues = check_sheet(text)
    if issues:
        return None, issues
    m = re.search(r"^#\s+K-Sheet\s+—\s+(.+)$", text, re.MULTILINE)
    title = m.group(1).strip()
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
    d = Path(dest_dir) if dest_dir else ksheets_dir()
    d.mkdir(parents=True, exist_ok=True)
    dest = d / f"{_slug(title)}-{digest}.md"
    dest.write_text(text, encoding="utf-8")
    return dest, []


def list_sheets(d=None):
    d = Path(d) if d else ksheets_dir()
    out = []
    if not d.is_dir():
        return out
    for p in sorted(d.glob("*.md")):
        text = p.read_text(encoding="utf-8")
        m = re.search(r"^#\s+K-Sheet\s+—\s+(.+)$", text, re.MULTILINE)
        src = re.search(r"^SOURCE:\s*(.+)$", text, re.MULTILINE)
        out.append({
            "name": p.stem,
            "title": m.group(1).strip() if m else p.stem,
            "source": src.group(1).strip() if src else "?",
            "path": str(p),
        })
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="K-sheets — the known, compiled into the language's "
                    "shapes. Ground for sessions; never a cycle.")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("template", help="print a K-sheet skeleton")
    p.add_argument("title", nargs="?", default="<title>")

    p = sub.add_parser("validate", help="form-check a sheet")
    p.add_argument("sheet")

    p = sub.add_parser("add", help="validate + store a sheet")
    p.add_argument("sheet")

    sub.add_parser("list", help="list stored sheets")

    p = sub.add_parser("show", help="print one stored sheet")
    p.add_argument("name")

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1

    if args.command == "template":
        print(template(args.title))
        return 0

    if args.command == "validate":
        issues = check_sheet(Path(args.sheet).read_text(encoding="utf-8"))
        if not issues:
            print(f"k-sheet ({args.sheet}): carries the K register. "
                  "(Ground, not seed — unverified is the register, not a defect.)")
            return 0
        print(f"k-sheet ({args.sheet}): {len(issues)} form issue(s):")
        for i in issues:
            print(f"  · {i}")
        return 1

    if args.command == "add":
        dest, issues = add_sheet(args.sheet)
        if issues:
            print(f"k-sheet ({args.sheet}): refused:")
            for i in issues:
                print(f"  · {i}")
            return 1
        print(f"stored → {dest}")
        return 0

    if args.command == "list":
        sheets = list_sheets()
        if not sheets:
            print(f"no k-sheets in {ksheets_dir()} — no ground prepared yet.")
            return 0
        for s in sheets:
            print(f"  {s['name']}\n      {s['title']}  ·  source: {s['source']}")
        return 0

    if args.command == "show":
        for s in list_sheets():
            if s["name"] == args.name or s["name"].startswith(args.name):
                print(Path(s["path"]).read_text(encoding="utf-8"))
                return 0
        print(f"no k-sheet named '{args.name}'.")
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
