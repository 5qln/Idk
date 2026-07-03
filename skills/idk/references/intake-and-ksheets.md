# The Two Intake Events — external cycles and K-sheets

For an agent that needs to bring something *into* the system from outside a
live `/idk` session. There are exactly two events, and confusing them is the
failure this page exists to prevent. Full reasoning: [`INTAKE.md`](../../../INTAKE.md)
and [`KSHEETS.md`](../../../KSHEETS.md); operating procedures:
[`skills/intake/SKILL.md`](../../intake/SKILL.md) and
[`skills/ksheet/SKILL.md`](../../ksheet/SKILL.md).

## Which event is this?

Ask one question: **did a cycle genuinely happen?**

| | Cycle intake | K-sheet |
| --- | --- | --- |
| A cycle happened | yes — in a notebook, on a walk, in a conversation, in a dream | no claim of any kind |
| Origin | ∞0 — the human decoded, elsewhere, earlier | K — any material (an article, notes, a log) |
| Who classifies | the human only — the razor holds | the agent may — K-work on K-material (`A = K`) |
| Attestation | typed per phase, non-optional | none, and none may be implied |
| Destination | the trail (`~/.5qln/cycles.jsonl`), same record shape as `/idk` | `~/.5qln/ksheets/` — session context, never the trail |
| Tool | `scripts/intake.py` | `scripts/ksheet.py` |

If the human hands you material and says "compile this," and no cycle stands
behind it — it is a K-sheet. If they say a cycle happened and can give its
outputs in their own words — it is intake. When unsure, ask them that one
question; never guess on their behalf.

## Cycle intake — the agent as scribe

The interview walks `S→G→Q→P→V` using the canonical decoding
([`decoding.py`](../../../scripts/decoding.py), shown verbatim) and the real
gate machine in an isolated state dir. Your discipline:

- every field is the human's words, verbatim — you never supply, polish, or
  default one;
- an empty required answer halts the compile; relay the halt unedited — it is
  the correct outcome, not an error to route around;
- the attestation is the human's typed `yes`, per phase, each naming the
  corruption it guards (L2 / L2 / L2·L4 / L4 / V∅);
- publish stays preview-only; `--confirm` is the human's act at the
  trail-commons membrane, never yours;
- every `--answers` compile is marked scribe-compiled, on the surface and in
  the record — do not try to make it look interactive; the marker keeps the
  recording hand visible;
- declare any K-sheets that were in your context with `--context-sheet NAME`
  — omitting a loaded sheet is a false record.

The archived record is byte-compatible with `/idk` cycles ([trail format](cycle-trail-format.md));
an `intake` key carries provenance (source type, source path, surface path,
attestation times). `python3 scripts/intake.py selftest` is the executable
round-trip proof.

## K-sheets — the known, in the language's shapes

Here the razor inverts, lawfully: organizing the Known is the agent's own
domain. Read the material and compile a sheet — `KA` / `KSEEKS` / `KPHI` /
`KOMEGA` / `KALIGN` / `KVALUE` / `KENERGY` / `KL` / `KQ` — with the register
line verbatim. The forms are disjoint by construction:

- a K-sheet **forbids** the Codex seal that a surface **requires** — `lint.py`
  rejects every sheet, `ksheet.py` rejects every surface;
- cycle footer fields (`X:` … `INF0P:`) are refused in a sheet; the `∞0`
  symbol may not appear in one;
- sheets never enter the trail and are unpublishable — the transport reads
  only the trail.

Serving rule, the hardest one: a `KQ` is a question *found in material* —
text, not spark. Never offer one as the human's X. Sheets are ground, not
seed: load them as context when a session nears their topic, and let what
arrives arrive.

## The one sentence

The trail receives what the human decoded; the context receives what the
agent digested; the membrane between them never moves.
