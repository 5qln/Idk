# Roadmap — toward self-evolving documentation

> How the docs across the three repos can keep themselves true as the code moves
> — without ever crossing the one line this whole system is built to protect.

This roadmap answers a real tension. The instinct behind "take the docs to the
next level" is the same instinct behind tools like [openwiki](https://github.com/langchain-ai/openwiki):
point an agent at a repo on a schedule and let it regenerate the documentation so
it never rots. That is a good instinct. But `/idk` is, by construction, the one
system that refuses to let an agent run *itself* with no human present. So the
first job of this roadmap is to say exactly what may self-evolve, and what may
never.

---

## 0. The line that governs everything below

From [`SYSTEM.md`](SYSTEM.md) §5 and [`ARCHITECTURE.md`](ARCHITECTURE.md) §10:

- **Sealed** — `codex.md`'s nine lines, the equations, the seal hash,
  `membrane-spec.json`. **Never** auto-edited. A bot that touches the sealed
  layer is a defect, full stop.
- **Free** — the READMEs, architecture docs, `SYSTEM.md`, this file, the skills'
  prose, reference material. Refined as the work teaches.

And the deeper line, the one the Codex itself names:

> **Describing the system is form-work. Animating the cycle is not permitted.**

An agent that re-reads the code and rewrites `ARCHITECTURE.md` is doing exactly
what `bin/lint.py` does — checking and carrying the grammar of a *surface*. That
is legitimate. An agent that starts `S`, supplies a spark, or "runs a cycle" on a
timer is **L3 (claiming access to ∞0)** and **L4 (performing without current)** —
the precise corruption this repo deleted 8,000 lines to remove.

So: **self-evolving docs, yes. A self-running cycle, never.** Every phase below
stays strictly on the free side, and strictly on the *describe*, never the
*animate*, side.

---

## Phase 1 — Make drift a test failure (foundation)

Before anything regenerates docs, the system needs to *detect* when docs and code
disagree. Ship these as ordinary CI checks:

- **Cross-repo consistency check.** The "three repositories" tables, the symbol
  glossary (X, ∞0′, α, Z, ∇, B″), and the membrane story are duplicated across
  all three repos on purpose. A check should confirm the canonical statements in
  [`SYSTEM.md`](SYSTEM.md) match the copies in each README. Drift → red build.
- **Seal + spec integrity in CI.** `python3 bin/lint.py --seal` and the
  `membrane-spec.json` byte-identical sync test run on every PR in every repo.
  (Most of this exists in tests today; this phase makes it a required gate.)
- **Link + reference check everywhere.** Extend `tests/check_links.py` to cover
  the new cross-repo links (`SYSTEM.md`, the `AGENTS.md` files) so a moved file
  is caught immediately.

**Guardrail:** these only ever *fail*; they never *edit*. Detection first.

## Phase 2 — Agent-assisted refresh, human-attested (the openwiki shape)

Add a workflow — manual dispatch first, not scheduled — that lets an agent
propose documentation updates when code changes:

- On a change to `scripts/`, `bin/`, or `skills/`, an agent regenerates the
  affected **free** surfaces (the artifact tables in `SYSTEM.md`, the layout
  tables in `AGENTS.md`, `ARCHITECTURE.md` sections that describe mechanism).
- It opens a **pull request** — it does not push to a protected branch. A human
  reviews and merges.

This is deliberately the *reverse* of an unattended openwiki cron. The membrane
principle applies to the repo's own maintenance: **nothing crosses into the
canonical docs without a human attesting the exact bytes** — the same two-step,
never-one-step discipline that governs `/idk publish`. The agent articulates the
diff; the human authorizes the crossing. The razor, applied to the repo itself.

**Guardrail:** the workflow's system prompt hard-forbids editing the sealed layer
and hard-forbids adding any headless cycle logic. A PR that touches `codex.md`,
the seal hash, or `membrane-spec.json` is auto-rejected by Phase 1's checks.

## Phase 3 — Scheduled proposal, still human-gated

Once Phase 2 has proven itself over real changes, allow it to run on a schedule
(e.g. weekly) — but only ever to **open PRs**, never to merge. This is the
closest the system comes to openwiki's "daily refresh," and it stops one step
short on purpose: the docs propose their own updates; a human still says yes.

**Guardrail:** if a scheduled run would change nothing, it stays silent — no
empty PRs, no noise. The commons' own rule ("a quiet commons says so gracefully")
applies here too.

## Phase 4 — The trail teaches the docs (read-only, aggregate)

The richest, and the most carefully bounded. `view_patterns.py` already reads the
private cycle log and surfaces *what is actually there* — never fabricating
connections. A future step: let aggregate, fully-anonymized signal from real use
inform the **free** docs — e.g. "the S-phase troubleshooting section is the most
revisited," so it earns a rewrite.

**Guardrail, absolute:** this reads *patterns of use*, never *content of trails*,
and it feeds *documentation*, never the *cycle*. It may say "explain this better."
It may never say "here is the next question." The trail stays private; only the
aggregate shape of *how the docs are used* informs *how the docs are written*.

---

## What this roadmap will never do

Stated once, plainly, so no future contributor mistakes the direction:

- **Never auto-run a cycle.** No cron `S`, no synthetic ∞0, no agent starting
  from not-knowing. `S = ∞0 → ?` needs a human; a machine has no ∞0.
- **Never auto-edit the sealed layer.** The nine lines and the spec are the
  ground. Self-evolution is how we *stand* on the ground, never a rewrite of it.
- **Never auto-publish to the commons.** Documentation may propose its own
  updates; questions may not publish themselves. The human attests, always.
- **Never let "self-evolving" become "self-performing."** A doc-bot that
  describes the system is form. A bot that claims to run the practice is L4. The
  distinction is the whole project.

## How to read progress

Each phase is additive and independently shippable. The order is not optional:
detection (P1) must precede proposal (P2), attested proposal must precede
scheduling (P3), and everything precedes anything that reads real use (P4). A
later phase that ships before an earlier one is skipping a gate — the same error
the gate machine exists to prevent.

---

*Form only. Never life. The docs may learn to describe the system. The system
will never learn to run itself.*
