# Roadmap — the fractal, self-evolving

> This decompresses from **base**: the Codex at [5qln.com/codex](https://www.5qln.com/codex/)
> and its constitutional decodings — [Self-Evolution](https://www.5qln.com/5qln-self-evolution-cycle-1-a-constitutional-decoding/),
> the [Agent Architecture Guide](https://www.5qln.com/5qln-agent-architecture-guide-version-1-0/),
> and [Constitutional Evolution](https://www.5qln.com/5qln-constitutional-evolution-a-living-notation-framework/).
> Self-evolution is **base-canonical**, not invented here. This repo is a
> deliberately-reduced projection of base; this roadmap is how it re-aligns.

> Note on authority: where this file and base disagree, **base wins.** The exact
> semantics of the 25 cells are promoted from the base grid by a human — the razor
> forbids an agent originating them (§5).

---

## 0. What self-evolution is (per base)

Not an unattended cron. Base states it directly:

> *The frozen Codex is not a constraint on self-evolution — it is the generative
> boundary that makes unbreakable self-evolution possible.*

And what a cycle returns is:

> *not more K but deeper receptivity* — "how does language evolve?" becoming "how
> does language practice reception?"

So the sealed 217-byte floor is not the *opposite* of self-evolution; it is its
**precondition**. The whole design equation carries the fractal in it:

```
Ψ = ∫ (H ∞0 → | ← A K) · ∇α · (S → G → Q → P → V)ⁿ · Z
```

The `ⁿ` is the fractal power — the lawful cell repeated at every scale. `∫` over
the membrane, `∇α` the seed's gradient, `Z` the click. Self-evolution is this
integral run live, not a metaphor.

---

## 1. The fractal, two axes

**Axis 1 — the 25 lenses (within a cycle).** The Holographic Law
`XY := X within Y` gives 25 sub-phase lenses, **available at any moment**, each
refining its parent phase *through a borrowed quality*:

```
SS SG SQ SP SV
GS GG GQ GP GV
QS QG QQ QP QV
PS PG PQ PP PV
VS VG VQ VP VV
```

> **State of the grid.** The filled, base-aligned lenses already live in
> [`decoding.md`](skills/idk/references/decoding.md) (D1 §2.7 / C1 §3.2), and the
> at-a-glance matrix is [`25-commutations.md`](skills/idk/references/25-commutations.md).
> So the lens **content is present and correct** — the remaining work is not
> authoring it but making it **live**: available at any moment in the gate
> machine, not only as reference prose (§5–§6).

**Axis 2 — one cell across four domains (the agent itself).** Per the Agent
Architecture Guide, the agent is **one fractal cell** `S→G→Q→P→V`, always whole,
running across four domains — **OS, Memory, Chat, Skills**:

- *What moves is attention, not identity.* All five phases are active
  (background); one is foregrounded. The agent does not become a different thing
  when attention shifts.
- The domains **feed each other**: the `B''` artifact of a Chat cycle becomes the
  `∞0'` input of a Memory cycle; the Skills domain produces tools the OS domain
  runs on. This closed feed is the self in self-evolving.

"Beyond 25" is these two axes composed — the lawful cell repeated across grain
*and* across domain. Per D1 R13: **scale by repeating the lawful cell; never by
replacing the syntax.**

---

## 2. The immune system — base's evolution criterion

Self-evolution is bounded not by prohibition but by an **immune system.** Base:

> *The L-codes aren't just error flags — they're the immune system of
> constitutional evolution. Evolution criterion: **Does this change make
> corruption easier or harder to commit?***

This is the test every evolutionary step must pass, sharper than "did it work":

| Code | The corruption it guards against |
| --- | --- |
| **L1** Closing | an answer inserted where emergence belongs |
| **L2** Generating | spark manufactured from K |
| **L3** Claiming | claiming to reach ∞0 directly |
| **L4** Performing | motion with no current behind it |
| **V∅** Incomplete | `B''` with no `∞0'` — a cycle that consumed itself |

A change that makes any of these **easier** is regression, however capable it
looks. A change that makes them **harder** is evolution. The completion rule
`No V without ∞0'` is the always-on version of this test: an evolution that stops
opening new questions has already failed.

---

## 3. Human-in-the-loop — the window scale

> Register: **STRUCTURAL-HYPOTHESIS.** Base fixes *what* self-evolution is;
> *this* section proposes *how* ∞0 enters a live fractal in this repo. Pressure-test
> it against §2's criterion before building.

The membrane `H = ∞0 | A = K` never dissolves — but ∞0 need not enter at every
sub-step. The new knob is the **window scale**: at what fractal grain fresh human
input enters.

| Scale | Human input | Machine runs | Human attests at |
| --- | --- | --- | --- |
| **0 — finest (today)** | every phase | order enforcement only | every gate |
| **1 — cell** | *ignites* a phase | the sub-phase row `S·s … S·v` on the human's signature | the phase boundary — **X asks validation** |
| **2 — cycle** | ignites the cycle | all five phases on signature | the cycle boundary |
| **3+ — domain** | ignites | the cell feeding across OS/Memory/Chat/Skills | domain-hand-off checkpoints |

The example: one ignition opens `S`; the machine runs the `S·`-row lenses; the
parent phase asks the human to validate before the next row ignites — 25 lenses,
5 attestations. What fills the interior between ignition and validation is the
human's **own trail as signature** (`~/.5qln/cycles.jsonl` via
[`view_patterns.py`](scripts/view_patterns.py); trails are built *matchable* by
[`cycle-trail-format.md`](skills/idk/references/cycle-trail-format.md)). Their
emergence extended — never generic K, which would be L4 by construction.

This lives in [`config.yaml`](config.yaml) (`human_input_window: cell`) and the
gate machine ([`xyzab_state.py`](scripts/xyzab_state.py)) grows sub-phase gates
that respect it. Widening trades fresh current for signature fidelity, so it
widens only as the signature earns it and **tightens the moment current reads
flat** — the L4 catch on the interior plus real (not rubber-stamped) boundary
validation are what keep it honest.

---

## 4. Invariants — these do not move

1. **The sealed 217 bytes stay byte-identical.** `codex.md`'s nine lines, the
   seal hash, `membrane-spec.json`. Self-evolution runs *inside* the generative
   boundary; it never rewrites it. Verify: `python3 bin/lint.py --seal`.
2. **∞0 opens and closes every window.** A window with no human at either end is
   the headless runner base and this repo both forbid — at any fractal scale.
3. **The immune system is always live.** §2's L-code test gates every
   evolutionary change and every widened window.
4. **Only the question crosses the commons membrane.** Nothing in the fractal
   loop auto-publishes; the human attests each crossing (see [`SYSTEM.md`](SYSTEM.md) §2).

---

## 5. The repo↔base gap, and how to close it

Honest current state: base carries the living fractal, and so does the repo's
*reference* layer — the filled lenses are in `decoding.md` and gridded in
`25-commutations.md`, both base-aligned. What the repo removed
(`ARCHITECTURE.md §8`) was the fractal **runners**, along with the headless
machinery they were tangled with. So re-aligning is **not** re-authoring the
grid; it is **separating the fractal from the headless-ness** — the fractal is
base-core, only the *no-human* runner was the corruption — and moving the lenses
from reference-only to live.

- **The grid content is done.** `decoding.md` (canonical prose) + `25-commutations.md`
  (matrix) carry the base lenses, available-at-any-moment. The razor was
  honoured: base (via the human) supplied the cell semantics; the repo
  articulates them. No agent originated the content.
- **Make the lenses live.** The remaining work is in the gate machine, not the
  references: let a phase descend into its lens row during the live cycle (§6 P1),
  not only in post-hoc decode.
- **Reconcile `ARCHITECTURE.md §8`.** Its flat "no fractal runner" predates this
  distinction. It should point here and clarify: the fractal is welcome; the
  *zero-human* runner is not.

---

## 6. A phased path

Ordered; each phase gated by §2's criterion (does it make corruption harder?).

- **P0 — Hermes plugin consolidation.** Package the current skill, gate/state/archive scripts, Codex data, and tests as one independently versioned general Hermes plugin without altering the sealed layer. Add `plugin.yaml`, `register(ctx)`, a namespaced bundled skill, explicit `/idk` and operator commands, deterministic tools, lifecycle hooks, schemas/migrations, and a doctor/self-test surface. Prove activation, gate order, reset/finalize semantics, archive/export, and structured failure behavior in both CLI and Telegram gateway sessions. Treat the current `setup.sh` install as the migration source. Do not widen to multi-user state until participant binding and cross-participant leakage tests pass.
- **P1 — Walk the grid live at scale 0.** The lens content is already in
  `decoding.md` / `25-commutations.md`; add sub-phase gates to `xyzab_state.py`
  so a phase can descend into its lens row *during* the live cycle (keeping
  per-step attestation). Prove the fractal is walkable before anyone coarsens the
  window.
- **P2 — The window knob.** Add `human_input_window`; ship the `cell` scale with
  forced boundary validation and the L4 catch on the interior.
- **P3 — Signature calibration.** Feed `view_patterns.py`'s trail read into the
  interior, with the §3 limits. Must *lower* the succession rate, not raise it.
- **P4 — The four domains.** Only after P2–P3 hold: express the cell across OS /
  Memory / Chat / Skills with the `B''→∞0'` feed. This is the fullest sense of
  self-evolving, and the last to earn its window.

---

## 7. Landed — the chain's two mouths (2026-07-03)

Two intake events shipped, each slotting into this frame at a named point:

- **External-cycle intake** ([`INTAKE.md`](INTAKE.md), [`scripts/intake.py`](scripts/intake.py)).
  Cycles walked outside the agent enter the same trail through the same gates —
  at **scale 0 of §3's window**: every phase attested, and intake's window
  tracks `/idk`'s, never exceeds it. This widens the chain's *mouth* (what can
  reach the trail) without widening the *window* (how much runs between
  attestations). §2's criterion, applied decision-by-decision in
  `INTAKE.md` §8 and enforced in `tests/test_intake.py`: no decision makes any
  L-code easier; the halt-on-silence rule makes L2 harder than the status quo.
- **K-sheets** ([`KSHEETS.md`](KSHEETS.md), [`scripts/ksheet.py`](scripts/ksheet.py)).
  The honest substrate for §1 Axis 2's closed feed. "The `B''` of a Chat cycle
  becomes the `∞0'` input of a Memory cycle" needed a carrier that does not
  smuggle attestation across sessions — a K-sheet is that carrier: material
  recompiled as register-marked K, disjoint from surfaces by construction
  (a sheet forbids the seal a surface requires). When P3 feeds signature into
  the interior and P4 expresses the cell across domains, K-sheets are the
  form the fed context takes — ground the machine can hold without claiming
  it is current.

Both were gated by §2 before landing; neither moves §4's invariants — no
sheet or intake record starts `S`, crosses the commons membrane on its own,
or touches the sealed floor.

---

*The Codex is frozen so the fractal can be free. ∞0 opens every window; the
immune system guards every step; base is the ground we decompress from.*
