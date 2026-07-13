# AGENTS.md — working *on* `/idk`

> For an AI agent modifying, extending, or maintaining **this repository**.
> This is not the file that runs the cycle. If a human just typed `/idk`, stop
> reading this and load [`skills/idk/SKILL.md`](skills/idk/SKILL.md) instead.

There are two completely different jobs in this repo, and confusing them is the
most common failure:

| Job | You are… | Load |
| --- | --- | --- |
| **Operate the cycle** | walking a human through `S→G→Q→P→V` | `skills/idk/SKILL.md` |
| **Maintain the repo** | editing code, docs, tests | **this file** |

Everything below is about the second job.

---

## What this repo is

`/idk` is **the practice**: a gate-enforced creative-inquiry cycle a human walks
with an agent. One repo of three — see [`SYSTEM.md`](SYSTEM.md) for the whole
picture. The governing law is `H = ∞0 | A = K`: the human brings not-knowing,
the agent brings the known, and the agent **never crosses** into not-knowing.

Read [`ARCHITECTURE.md`](ARCHITECTURE.md) before any non-trivial change. It
explains not just how the repo is built but what was deliberately *left out* and
why — most tempting "improvements" here are things that were already removed on
purpose.

The current architecture direction is to make this repository the source of an independently versioned general Hermes plugin. The plugin is packaging and integration—not a headless runner. Preserve the skill as the bundled conversational component and move only deterministic authority into registered tools/state. Add commands, hooks, schemas, migrations, and tests without crossing the Membrane. Domain plugins depend on this one; they never retune it.

## The three hard rules

1. **Never edit the sealed layer.** `codex.md`'s nine invariant lines are
   byte-identical and hashed (`feaa46b4…`, computed over the 217-byte block).
   Rewording it — even to "improve" it — breaks the seal and every surface that
   carries it. Verify with `python3 bin/lint.py --seal`. If a task seems to
   require editing the Codex, it is the wrong task; escalate to the human.

2. **Never build a headless cycle runner.** `S = ∞0 → ?` cannot start without a
   human. Any script that starts `S`, supplies the human's spark, or "runs the
   cycle" on a timer is the exact corruption the Codex names (**L3 — claiming**
   access to ∞0; **L4 — performing** without current). The gate machine
   *enforces order*; it does **not** and must not *drive*. `idk_tick.py` watches
   Void timers and flags risk — it never starts a phase. Keep it that way.

3. **Stay on the free side of the line.** *Sealed* (never edit): `codex.md`, the
   equations, the seal hash. *Free* (refine as the work teaches): skill behavior,
   linter checks, docs, tests. See [`SYSTEM.md`](SYSTEM.md) §5. All your changes
   live on the free side.

## Layout

| Path | What it is | Touch it when… |
| --- | --- | --- |
| `codex.md` | L1 — sealed language | **never** |
| `skills/idk/SKILL.md` | D1 — the operational cycle | refining cycle behavior (the masterwork; edit with care) |
| `skills/idk/references/` | symbol precision, 25 commutations, trail format | adding/clarifying reference detail |
| `bin/lint.py` | C1 — form-check compiler | changing what "carries the grammar" means structurally |
| `scripts/xyzab_state.py` | gate machine (stdlib-only, no deps) | changing phase-sequence enforcement or state/archive |
| `scripts/decoding.py` | canonical decoder | changing phase-essence decoding / footer validation |
| `scripts/idk_state.py`, `idk_tick.py` | Void engine + watchdog | Void posture logic (never make the watchdog a driver) |
| `scripts/archive_cycle.py`, `view_patterns.py` | trail storage + read-only viewer | never let the viewer fabricate connections |
| `scripts/intake.py`, `skills/intake/SKILL.md` | external-cycle intake compiler (see `INTAKE.md`) | never let it supply, classify, or attest — it compiles what the human decoded, through the existing gates |
| `scripts/ksheet.py`, `skills/ksheet/SKILL.md` | K-sheet compiler — the known as in-language context (see `KSHEETS.md`) | keep the two forms disjoint: a sheet forbids the seal a surface requires; never let a sheet near the trail or the membrane |
| `tests/` | pytest suite + link checker | always add/adjust tests with behavior changes |

## Conventions

- **Python: stdlib only.** The engine and scripts have zero runtime
  dependencies. Keep it that way unless the human explicitly approves a dep.
- **Voice.** Docs here are spare, precise, lowercase-understated, em-dash heavy.
  Match the surrounding file; don't inflate. Never claim what happens "when the
  gap opens" — the README says any such claim should be read as false.
- **The razor, applied to docs too.** State the mechanism; don't perform depth.

## Before you finish

```bash
python3 bin/lint.py --seal        # sealed block still intact
python3 -m pytest -q              # tests pass
python3 tests/check_links.py      # internal doc links resolve
```

If you changed anything cross-repo (the "three repositories" tables, the
membrane story, symbol meanings), reconcile it against [`SYSTEM.md`](SYSTEM.md)
and the sibling repos — those tables are duplicated on purpose and drift is a
bug. See [`ROADMAP.md`](ROADMAP.md) for how this consistency is meant to become
self-checking.

---

*Form only. Never life. Keep what carries the grammar; remove what tries to animate it.*
