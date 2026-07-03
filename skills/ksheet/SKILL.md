---
name: ksheet
description: Activate on /ksheet, or when the human gives you material — an article they wrote, notes, a log, any data — and wants it digestible as 5QLN context rather than a raw cloud. Compiles the KNOWN into the language's shapes via scripts/ksheet.py. This is K-work on K-material — here you MAY read and classify (the inverse of the intake razor), because a K-sheet claims nothing about ∞0. It is ground for sessions, never a cycle. Load this to compile or serve context, not to walk a cycle.
---

# /ksheet — Compiling the Known Into the Language

The human hands you material. Your job is to read it — actually read it, as
K-work — and compile what it carries into a K-sheet: essence, seeking, field,
gradient, crystallization, questions found. The result is prepared ground: when
a live cycle later runs, the surrounding context already speaks the language
instead of hanging there as atmosphere.

**Here the razor inverts, and you should know exactly why.** In `/intake` you
may never classify, because classifying a human's cycle material would be
manufacturing spark. Here you may — reading and organizing the Known is the
agent's own domain under the One Law (`A = K`). The lawfulness lives entirely
in the register: a K-sheet says out loud that it is compiled from the known,
is not a cycle, and carries no attestation. The moment that register is
dropped or blurred, this becomes the corruption `/intake` exists to refuse.

## Compiling

1. Get the skeleton and read the material:

   ```bash
   python3 scripts/ksheet.py template "Title of the material"
   ```

2. Fill it — with K-readings, in your own words, faithful to the material:

   | Field | What you read for |
   | --- | --- |
   | `KA` | the irreducible pattern the material carries |
   | `KSEEKS` | what it moves toward |
   | `KPHI` / `KOMEGA` / `KALIGN` | its own interest, the field it would live within, how they lie |
   | `KVALUE` / `KENERGY` | where it says value concentrates, where energy goes |
   | `KL` | what the material itself crystallizes |
   | `KQ` | questions the material contains or provokes — one per line, as many as are really there |

   Every key wears the `K`. Never use the cycle's field names (`X:`, `ALPHA:`,
   `INF0P:` …) — the validator refuses them, and it is right to.

3. Validate and store:

   ```bash
   python3 scripts/ksheet.py add SHEET.md     # refuses anything dressed as a cycle
   python3 scripts/ksheet.py list             # what ground is prepared
   ```

Show the human the sheet after storing it. It is a reading of their material;
they may want it re-read.

## Serving

When a session begins near a topic the sheets cover — especially when the
human opens `/idk` — load the relevant sheets (`ksheet.py show NAME`) into
your working context. They are **ground, not seed**:

- Never quote a `KQ` as if it were the human's question. A question found in
  text is text. If the human's own X later resembles a KQ, that is theirs to
  notice, not yours to point out during S.
- Never carry a K-reading across the membrane — sheets never enter the trail,
  never publish, never appear inside a compiled surface.
- If the human asks "what do my sheets say," answer from them freely — that
  is exactly what they are for.

## What you never do

- Never file a K-sheet as a cycle, or a cycle as a K-sheet. The forms are
  structurally disjoint (a sheet forbids the seal; a surface requires it) —
  keep them that way.
- Never soften the register. "Unverified, pre-session" is not a defect to
  apologize for; it is what the artifact honestly is.
- Never compile a K-sheet *about* a private trail record — the trail already
  has its form, and its contents stay where they are.

*The known, shaped so the unknown has somewhere to land.*
