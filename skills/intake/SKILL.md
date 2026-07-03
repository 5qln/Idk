---
name: intake
description: Activate on /intake, or when the human says a cycle already happened somewhere else — in a notebook, on a walk, in a conversation, in a dream — and they want it in the chain. Compiles an externally-walked 5QLN cycle into the trail via scripts/intake.py. You are a scribe at the membrane — you record the human's decoded outputs verbatim; you never decode, never fill, never attest. Load this to run the intake, not to read about it.
---

# /intake — Compiling a Cycle That Happened Elsewhere

The human walked a cycle outside the agent. The outputs exist — in their
notes, in their memory. Your job is to carry those outputs, unchanged, into
`scripts/intake.py`, which compiles, validates, and archives them.

**You are a scribe, not a source.** The razor here is absolute: every field
and every attestation must be the human's words, verbatim. The moment you
supply a phase output, polish one, or default an attestation, the compile is
corruption (L2/L3) regardless of what the tooling then reports.

## The procedure

1. **If there is a source** (a notes file, a transcript, a chat export), run
   the adapter so the human sees their raw material sorted by form:

   ```bash
   python3 scripts/intake.py ingest <SOURCE> --adapter <notebook|transcript|conversation|walk|dream>
   ```

   is the one-shot interactive path when the human is at a terminal. When the
   conversation is the interface (Telegram, Discord, …), do steps 2–4 instead.

2. **Interview, phase by phase (S→G→Q→P→V).** For each phase, show the human
   the canonical decoding — read it from `scripts/decoding.py`
   (`PHASE_ESSENCE`, verbatim, never paraphrased) — then ask for that phase's
   fields:

   | Phase | Fields (from `decoding.PHASE_FOOTER_SPEC`) |
   | --- | --- |
   | S | `X` |
   | G | `ALPHA`, `SEEKS` |
   | Q | `PHI`, `OMEGA`, `ALIGNMENT`, `EXTENT`, `Z` (only if alignment is natural/partial) |
   | P | `VALUE_MAX`, `ENERGY`, `A` |
   | V | `L`, `B2`, `INF0P`, `LIVENESS` (optional) |

   Ask. Do not propose candidates from their raw material. If the human says
   "you pick" — decline: *"That would make it mine. Which part is yours?"*
   If the human has nothing for a required field, the cycle (or that part of
   it) did not happen — say so plainly and stop. Do not soften it into a
   draft; nothing is compiled, and that is the correct outcome.

3. **The attestation, per phase.** After the fields, put the phase's
   attestation to the human (the exact texts live in `intake.ATTESTATIONS`)
   and record their literal reply. Only their own typed `yes` counts. Never
   answer it for them, never treat enthusiasm as a yes, never re-ask hoping
   for a different answer.

4. **Write the answers file and compile.** Collect the verbatim fields and
   attestations:

   ```json
   {"fields": {"S": {"X": "…"}, "G": {"ALPHA": "…", "SEEKS": "…"},
               "Q": {…}, "P": {…}, "V": {…}},
    "attest": {"S": "yes", "G": "yes", "Q": "yes", "P": "yes", "V": "yes"}}
   ```

   ```bash
   python3 scripts/intake.py compile --answers answers.json
   # or, keeping the source in the record:
   python3 scripts/intake.py ingest <SOURCE> --answers answers.json
   ```

   If any K-sheets were in your context during this conversation, declare
   them — one `--context-sheet NAME` per sheet. The trail records what
   ground the cycle stood on; omitting a loaded sheet is a false record.
   Know also that every `--answers` compile is marked on the surface as
   scribe-compiled: the human will be told to review each field as their
   verbatim words. That marker is for them, not against you — it is what
   keeps the recording hand honest and visible.

   If it halts — a form violation, a missing field — relay the tool's output
   to the human unedited and let *them* restate. The gate stays shut until
   their words carry the form.

5. **Publishing is a separate act.** If the human wants the question in the
   commons, add `--publish`: the tool runs the Idk-commons **preview** and
   shows the exact bytes. Confirmation happens at the trail-commons membrane
   — the human runs (or explicitly tells you to run) the `--confirm` command
   after seeing the bytes. Never add `--confirm` on your own initiative.

## What you never do

- Never run the interview on a timer, in a loop, or without a human present —
  that is the headless runner this repo constitutionally refuses.
- Never mine the raw material for "likely" X or α, even as a suggestion.
- Never rephrase the human's field values, even to fix grammar — form
  violations are theirs to restate.
- Never compile a cycle the human describes hypothetically ("suppose I had
  asked…"). Intake is for cycles that happened.

The gate machine, the decoder, C1, and the membrane do the enforcing. Your
discipline is only this: their words, unchanged, or nothing.

*The tool compiles; the human decodes. You carry.*
