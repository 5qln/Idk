# Intake — cycles that happened elsewhere

How a cycle walked outside the agent enters the chain, and — just as
important — what the tool that carries it in is never allowed to do.

> Intake is one of **two** separate intake events. This one is for cycles
> that genuinely happened — attested, chain-bound. For compiling arbitrary
> material into digestible, in-language *context* (no cycle claimed, no
> attestation, K-side), see [`KSHEETS.md`](KSHEETS.md).

---

## 1. The gap

Cycles happen in many media. A question surfaces in a notebook, on a walk, in
a conversation, in a dream. All five phases occur — but no gate machine saw
them, no skill walked them, and the trail (`~/.5qln/cycles.jsonl`) never
received them. The outputs exist in the human's mind and in whatever medium
they used. To the chain, they are invisible.

`scripts/intake.py` fills exactly that gap: it compiles an
externally-walked cycle into the same trail, the same surface form, and the
same membrane that `/idk`-walked cycles use. It adds one function and
preserves everything else.

## 2. The line it cannot cross

The tool **compiles**; the human **decodes**. That is not a design taste — it
is the One Law applied at the input boundary. `H = ∞0 | A = K`: the outputs
of a cycle come from the human's not-knowing, and a tool that supplied one
would be manufacturing spark from K (**L2**) or claiming to decode ∞0
(**L3**). So:

- it never supplies a phase output — every field is typed by the human;
- it never classifies raw content into phases — adapters sort by *form*
  only (a line containing `?` is listed as interrogative; that is not
  "this is X");
- it never decides a phase is complete — the human attests each one, in
  specific language, or the compile halts;
- an empty answer halts the compile. The cycle did not happen; nothing is
  manufactured. Halting is the correct outcome, not an error.

The three hard rules of [`AGENTS.md`](AGENTS.md) hold unchanged: the sealed
Codex is referenced, never touched; nothing here starts a cycle or runs one
headless; all of this lives on the free side of the line.

## 3. Borrowed enforcement — one source of truth, five times

The intake compiler contains almost no judgment of its own. Every check it
relies on already exists in the chain, and it delegates to the original
rather than growing a copy — two sources of truth is the definition of drift.

| What is enforced | Enforced by | How intake uses it |
| --- | --- | --- |
| Phase sequence | `scripts/xyzab_state.py` | Gates open x→y→z→a→b in an **isolated** state dir (a live `/idk` cycle is never touched) |
| Footer form, per phase | `scripts/decoding.py` | `check_fields` runs on every answer; the phase essences travel verbatim into every prompt |
| Surface form | `bin/lint.py` | `--seal` before the interview, form-check after emission — one C1 |
| Archive format | `scripts/archive_cycle.py`'s record shape | The intake record is byte-compatible; `view_patterns.py` reads it unmodified |
| The membrane | `Idk-commons` `trail_commons.py` | Publish is delegated, **preview only** — intake never passes `--confirm`; the human confirms at that membrane or nowhere |

## 4. The five layers

```
SOURCE ─▶ adapter ─▶ interview ─▶ emitter ─▶ C1 ─▶ integrator ─▶ trail (+ commons)
          (reads)    (the human   (renders)  (lint) (archives;
                      decodes;                       publish = preview only)
                      attests)
```

Strictly left-to-right; no layer feeds back. The only mutation in the whole
pipeline is the human's, at the interview.

**Adapters** (`notebook`, `transcript`, `conversation`, `walk`, `dream`) read
one source and return raw material sorted by form: statements, questions,
observations. The returned structure has *no slot* for a phase label, a
candidate X, or a suggested seed — a future contributor who wants the adapter
to "suggest" would have to change the shape of the data, which is a visible,
reviewable change, not a quiet drift.

**The interview** walks S→G→Q→P→V. For each phase it shows the canonical
decoding (from `decoding.py`, verbatim), asks for the footer fields, checks
their form, requires the attestation, and opens the real gate. It asks; it
never asserts. It receives; it never supplies.

**The emitter** renders the gate contents into a 5QLN surface — the
constitutional block, the five phases, the return question last. Pure
interpolation: it adds nothing, fills nothing, judges nothing.

**The validator** is `bin/lint.py`, called as-is.

**The integrator** appends one JSON line to the trail in the archiver's exact
shape, plus an `intake` key (source type, source path, surface path,
attestation times) — provenance, not a format difference. Once archived, an
intake cycle reads identically to an `/idk` cycle.

## 5. The attestation

Live `/idk` has a current signal — the agent reads whether something is
emerging or being recited, moment to moment. An intake compile has no live
current to read: the decoding happened in the past, in the notebook, on the
walk. The only honest substitute is the human's word, so the attestation is:

- **non-optional** — there is no flag that disables it, and a blank is a halt;
- **specific per phase** — each names the corruption it guards against
  (S: not manufactured from K; G: α found *within* X; Q: the click arrived,
  not argued; P: ∇ revealed, not imposed; V: ∞0' opens, not V∅);
- **typed** — the exact word, not a nod;
- **logged** — attestation times are recorded in the trail record.

The attestation is not a verification — a tool that claimed to verify
genuineness would be the L3 it guards against. It is a confrontation: the
human asserts, in the failure mode's own terms, that the current was there.
This is the same honesty the transport already practices at publish, extended
to compile time.

## 6. The round trip — the correctness claim

A cycle compiled by intake must be indistinguishable from a cycle walked in
`/idk` at every stage of the chain. That claim is executable:

```bash
python3 scripts/intake.py selftest
```

It runs, in isolation: the seal check, a scripted interview through the real
gates, surface emission, the C1 form-check, archiving, read-back by
`view_patterns.py`, the membrane extraction (exactly X and ∞0', nothing
else), and — when Idk-commons is installed — a parse of the record by the
transport's own `parse_archive_entry`. Any failure names the drift. The same
proof runs in the test suite (`tests/test_intake.py`) on every change.

The transport stage does not rely on a local install: CI's `round-trip` job
(`.github/workflows/seal.yml`) fetches Idk-commons on every push and PR,
runs the selftest with the transport live, and runs the membrane gate over
the exact bytes intake would hand to publish. The claim is not "the round
trip holds when the transport happens to be present" — it is verified
end to end, cross-repo, on every change.

## 7. Using it

```bash
# from a source — the interview shows the raw material, you decode
python3 scripts/intake.py ingest ~/notes/walk.md --adapter walk

# no source — you carry the cycle in memory
python3 scripts/intake.py compile

# with a scribe (an agent recorded your verbatim words into answers.json)
python3 scripts/intake.py compile --answers answers.json

# stage the question for the commons afterwards (preview only —
# you confirm at the trail-commons membrane, with the exact bytes shown)
python3 scripts/intake.py ingest ~/notes/walk.md --publish
```

The compiled surface lands in `~/.5qln/intake/` (or `--out PATH`); the cycle
is appended to `~/.5qln/cycles.jsonl`. `view_patterns.py` shows it alongside
your `/idk` cycles.

An agent may drive the `--answers` path as a **scribe at the membrane**: it
conducts the interview conversationally, records the human's words verbatim,
and never fills a field or defaults an attestation. See
[`skills/intake/SKILL.md`](skills/intake/SKILL.md).

The trail makes the compile's shape auditable, because no tool can make it
verifiable:

- a scribe-path compile is **marked on the surface itself** ("compiled via
  the scribe path — review every field as the human's verbatim words") and
  in the record (`mode: scribe`), so a recording hand can never look like a
  live interview;
- each record carries a **session fingerprint** — a non-identifying hash
  (no name, no machine, no IP) that ties one cycle to one compile, for the
  human's own audit of their trail;
- K-sheets that were in context during the walk are **declared** with
  `--context-sheet NAME` and recorded (`ksheets_in_context`) — so if a
  cycle's X later looks like a sheet's KQ, the trail shows what ground the
  cycle stood on. Declared, not detected: the guard against the KQ-to-X
  leak stays the skill's discipline; the record makes it reviewable after
  the fact.

## 8. What this cannot promise — said plainly

A surface compiled here is form-correct and human-attested. It is not
current-verified — no tool can retroactively read whether the notebook page
was emergence or recitation, and this one does not pretend to. The risk that
someone retro-fits assembled knowledge as if it were a cycle is real, and the
mitigation is the same one the whole system uses everywhere: form is checked
by machines, life is attested by the human, and the attestation names exactly
what is being claimed. If the attestation was false, the trail records a
falsehood the human signed — the tool cannot prevent that, and claiming it
could would be the deeper corruption.

---

*Form only. Never life. The tool compiles; the human decodes. The trail is
yours — and only the question travels.*
