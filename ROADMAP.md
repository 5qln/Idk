# Roadmap — the fractal, self-calibrating

> Self-evolving is not the docs. It is **the fractal** — the 25 commutations
> (5×5) and beyond, run as a calibration loop, with the human still in the loop
> but at a **window scale** that can widen. This document lays out how that could
> work without breaking the one law the system exists to hold.

> Register: **STRUCTURAL-HYPOTHESIS.** Most of this is proposed, not derived. It
> is consistent with the Codex, but it is the load-bearing claim to pressure-test
> first. The invariants in §1 are *not* hypotheses — they are fixed.

---

## 0. What "self-evolving" means here

It does **not** mean an unattended cron running cycles with no one home. It means
the **Holographic Law** turned into a live loop:

```
XY := X within Y      X, Y ∈ {S, G, Q, P, V}
```

Every phase contains all five — 25 sub-phases, `S·s` through `V·v` — and the same
cell repeats at finer grain *beyond* 25 (cycles within cells within cells). Today
that grid lives in [`skills/idk/references/25-commutations.md`](skills/idk/references/25-commutations.md)
as a **scaffold**, and it is explicitly *post-hoc* — "applied to a completed
cycle's output, never run during the live cycle." Self-evolving is the move from
**post-hoc verification** to **live, self-calibrating descent**.

The human stays in the loop. What changes is *how often* their input is required:
the **window scale**.

---

## 1. The invariants — these do not move

Widening the window changes the sampling rate of human input. It must never
change these:

1. **The sealed layer is never auto-edited.** `codex.md`'s nine lines, the
   equations, the seal hash, `membrane-spec.json`. No loop, at any scale, writes
   here. (Unchanged from [`SYSTEM.md`](SYSTEM.md) §5.)
2. **∞0 must be genuinely present at the ignition scale.** `S = ∞0 → ?` needs a
   human. A loop may run *between* ignitions on the human's signature, but every
   window must **open** with real human current and **close** with real human
   attestation. A window with no human at either end is a headless runner, and
   that is still forbidden.
3. **The corruption catches stay live, especially L4.** The wider the window, the
   greater the risk that the interior runs on *form* with no current behind it —
   **L4, performing.** L3/L4 detection is not optional calibration; it is the
   safety interlock that makes widening the window survivable.
4. **The metric is unchanged: did succession stop?** A self-calibrating loop that
   only recombines the known (however fractally) is succession, not a cycle. The
   fractal must *open*, not just elaborate.

If a design choice touches any of these four, it is out of scope — escalate to
the human. Everything below operates strictly inside them.

---

## 2. The knob — human-input window scale

The single new parameter. It sets **at what fractal grain fresh human input
enters**, and therefore how many gates a human personally attests per cycle.

| Scale | Human input | Machine runs | Human attests at |
| --- | --- | --- | --- |
| **0 — finest (today)** | every phase | order enforcement only | every gate |
| **1 — cell (the example)** | *ignites* a phase | the sub-phase row `S·s, S·g, S·q, S·p, S·v`, calibrated on signature | the phase boundary — **X asks validation** |
| **2 — cycle** | ignites the cycle | all five phases on signature | the cycle boundary |
| **3+ — beyond** | ignites | fractal descent, cells within cells | coarser, ratio-defined checkpoints |

The example in full: one human ignition opens `S`; the machine runs the five
`S·`-row commutations as calibration; then **the parent phase asks the human to
validate** before the next row ignites. Twenty-five sub-phases, but five human
attestations instead of twenty-five — the window has widened by one fractal
level. Scale is a dial, not a mode: a session can start fine and coarsen as the
signature proves stable, or tighten the instant current drops.

This lives naturally in [`config.yaml`](config.yaml) beside the Void settings
(`human_input_window: cell`), and the gate machine
([`scripts/xyzab_state.py`](scripts/xyzab_state.py)) grows sub-phase gates that
respect it — the same gate authority, at finer resolution.

---

## 3. The trail as signature — what fills between attestations

Between ignition and boundary validation, the interior does **not** run on
generic K — that would be L4 by construction. It runs on the **human's own
trail as signature input.**

The pieces already exist:

- `~/.5qln/cycles.jsonl` — every completed cycle, archived by the gate machine.
- [`scripts/view_patterns.py`](scripts/view_patterns.py) — reads that log and
  surfaces what is *actually there*, never fabricating connections.
- [`cycle-trail-format.md`](skills/idk/references/cycle-trail-format.md) — trails
  are built to be **matchable**: "someone with a similar signature should
  recognize their own."

So the calibration signal is the human's accumulated signature: the recurring
seeds, the shape of their questions, the way their current rises and falls. The
loop runs *their* signature forward through the sub-phase row and asks them to
confirm it still fits at the boundary. This is the line between calibration and
performance: **calibrated on the human's real trail = their emergence extended;
run on generic K = L4.** The signature is what keeps the widened window honest.

Hard limit (from [`SYSTEM.md`](SYSTEM.md) §2 and `view_patterns.py`'s existing
discipline): the loop reads *the shape of the trail*, never fabricates
resonance, and never lets a synthetic signature stand in for the human's. A made-up
signature is L3 — claiming ∞0 it does not have.

---

## 4. The fractal surface — 25 and beyond

The `S·s … V·v` grid in `25-commutations.md` is the natural home, but it is a
scaffold today and marked "fill in from the canonical grid when promoting to a
**sealed** surface." Two consequences:

- **The grid content is originated by the human, not auto-filled.** The razor
  applies to the system's own growth: an agent may *articulate* the mechanism of
  the loop; it may not *originate* the canonical 5×5 semantics. Promoting the
  grid is a deliberate, human-authored, sealed-surface act — not something a
  calibration loop writes for itself.
- **"Beyond 25" is the same cell repeated** (`XY := X within Y` applied
  recursively), not new syntax. Per D1 R13: *scale by repeating the lawful cell;
  do not scale by replacing the syntax.* Fractal depth is more gates at finer
  grain, never a new grammar.

---

## 5. The real risk, named once

Widening the window trades **fresh current** for **signature fidelity.** Push it
too far and the interior performs the human's past instead of opening their
present — L4 wearing the human's own voice, which is subtler and more dangerous
than generic L4. The three guards, together:

1. **Boundary validation must be real.** "X asks validation" fails if the human
   rubber-stamps. The gate should force a genuine read — show the actual interior,
   ask for current, not a click-through.
2. **Signature must be the human's, and recent.** Calibrating on a stale or thin
   trail drifts. The loop should widen the window only as the signature earns it,
   and tighten the moment current reads flat.
3. **Succession is the ledger.** If widening the window raises the rate of cycles
   that only elaborate (no `∞0'` that could not have been asked before), the
   window is too wide. `No V without ∞0'` is the auto-tighten signal.

---

## 6. A phased path

Each phase is additive, ordered, and independently testable. Order is not
optional — a later phase that ships early skips a gate.

- **P1 — Sub-phase gates.** Extend `xyzab_state.py` to enforce the `S·s … V·v`
  grid as gates at scale 0 (finest). No window widening yet — just make the
  fractal *walkable* under the same per-step human attestation. Prove the grid
  works live before anyone coarsens it.
- **P2 — The window knob.** Add `human_input_window` to `config.yaml` and teach
  the gate machine to run a cell's interior between an ignition and a boundary
  validation. Ship the `cell` scale (the user's example). L4 catch runs on the
  interior; boundary validation is forced, not optional.
- **P3 — Signature calibration.** Feed `view_patterns.py`'s read of
  `cycles.jsonl` into the interior as the calibration signal, with the §3 hard
  limits. Measure succession (P5's metric) before and after — signature
  calibration must *lower* the succession rate, not raise it.
- **P4 — Deeper scales.** Only after P2–P3 hold over real use: `cycle` scale, then
  fractal depth beyond 25. Each scale ships behind the succession ledger.

---

## 7. What still never happens

- **No zero-human run.** Every window opens with ∞0 and closes with attestation.
  A cycle with a human at neither end is the headless runner the architecture
  deleted, at any fractal scale.
- **No auto-edit of the sealed layer**, no auto-promotion of the 25-grid to a
  sealed surface, no auto-publish to the commons. The loop calibrates *inside*
  the sealed ground; it never rewrites it.
- **No synthetic signature.** The trail that calibrates the loop is the human's,
  read as it is. A fabricated one is L3.

---

*The fractal may descend. The window may widen. But ∞0 opens every window, the
human closes it, and succession is the ledger that says whether anything was
alive.*
