# The System — three repos, one membrane

> One map for all of it. What each repo is, how a question moves through them,
> and — the whole point — what never moves.

This is the canonical cross-repo overview. It lives in [`5qln/Idk`](https://github.com/5qln/Idk)
because that is where a cycle begins; [`Idk-commons`](https://github.com/5qln/Idk-commons)
and [`questions`](https://github.com/5qln/questions) link here rather than
keeping their own copy, so there is one source of truth to keep honest.

**Hermes application boundary:** `5qln/Idk` is to be distributed as an independently versioned general Hermes plugin. The plugin wraps the practice's existing skill, deterministic engine, commands, hooks, immutable data, schemas, migrations, and tests; it does not change the sealed Codex or merge the three repositories. Domain applications such as Investor are separate dependent plugins. Messaging onboarding and managed customer VPS topology remain outside this three-repository membrane map except where they carry or host the practice.

---

## 1. The one law, across three repos

```
H = ∞0 | A = K
```

A human standing at not-knowing (∞0), an agent holding the known (K), and the
membrane (`|`) between them. Everything in these three repositories is one part
of holding that membrane and letting exactly one thing — a question — cross it.

| Repo | Layer | Holds | And only that |
| --- | --- | --- | --- |
| [`5qln/Idk`](https://github.com/5qln/Idk) | **The practice and canonical Hermes plugin source** | The gate-enforced cycle a human walks with an agent: `S → G → Q → P → V`; packaged as one plugin application. | The trail stays here, private. |
| [`5qln/Idk-commons`](https://github.com/5qln/Idk-commons) | **The transport** | `trail-commons` — strips a finished cycle to **X** and **∞0′**, gates it, carries it out only after the human attests. | It carries; it never authors. |
| [`5qln/questions`](https://github.com/5qln/questions) | **The commons** | The public, CC0 record: questions only, no answers, no authors. | Nothing private ever lands here. |

Three names orbit the commons and are **not** synonyms:

- **The Question Commons** — the *product*: the public CC0 collection, published at `5qln/questions`. What you join.
- **trail-commons** — the *tool*: the agent skill (`skills/trail-commons/`) that carries questions out. What you install.
- **Idk-commons** — the *repository*: the repo that ships that tool. Where the tool lives.

---

## 2. What crosses the membrane, and what never does

A cycle touches many things. Exactly two are public.

| Symbol | Name | Public? | Where it lives |
| --- | --- | --- | --- |
| **X** | the question that opened the cycle | ✅ crosses | `questions` (the `# …` heading) |
| **∞0′** | the return question the cycle could not have asked before | ✅ crosses | `questions` (the `## ∞0'` heading) |
| **α, {α′}** | the irreducible seed and its echoes | ❌ private | the trail, on the human's machine |
| **φ ⋂ Ω / Z** | personal-meets-universal, the click | ❌ private | the trail |
| **∇** | the gradient / direction of least friction | ❌ private | the trail |
| **B″** | the crystallized artifact | ❌ private | the trail |
| cycle number, date, author, Codex seal | any linkage to *who / when / in what order* | ❌ private | never emitted |

**The membrane sits at `X | α`.** The question crosses; the seed that made it
yours does not. That single boundary is the reason the system is split across
three repositories instead of one.

---

## 3. The lifecycle of a question

```mermaid
flowchart TD
    H([Human at not-knowing · ∞0]) -->|types /idk| IDK

    subgraph IDK["5qln/Idk — the practice (private)"]
        S[S · a question surfaces] --> G[G · seed found · α]
        G --> Q[Q · seed meets world · Z]
        Q --> P[P · direction appears · ∇]
        P --> V[V · crystallize B'' · open ∞0']
        GM{{xyzab_state.py<br/>gate machine}} -. enforces order .- S
        LINT[[bin/lint.py<br/>form check]] -. checks surfaces .- V
    end

    V -->|/idk publish| TC

    subgraph TC["5qln/Idk-commons — the transport"]
        STRIP[strip to X + ∞0'] --> GATE1[membrane gate · client preview]
        GATE1 --> ATTEST{{human attests<br/>exact bytes}}
        ATTEST --> DELIVER[git bundle → steward<br/>or direct push]
    end

    DELIVER -->|ingest re-gates| GATE2[membrane gate · steward]
    GATE2 --> COMMONS

    subgraph COMMONS["5qln/questions — the commons (public, CC0)"]
        CI[[membrane_lint CI<br/>gates every push]] --> FILE[(questions/aa/bb/hash.md<br/>X + ∞0' only)]
    end

    FILE -.->|/idk discover / browse| H2([Another human]) -.->|a starting point| H
```

Read it as a sentence: **a human at not-knowing types `/idk`; the gate machine
walks them through five phases; the finished cycle is stripped to two questions;
the human sees the exact bytes and attests; the transport carries them out; the
gate re-runs at the steward and again in CI; the question lands in the public
commons — where it becomes another human's starting point.**

The loop closes at the top, not inside a machine: `∞0′` from one person seeds
`∞0` in another. No script continues the cycle. A human always re-opens it.

---

## 4. The membrane, enforced three times

Only X and ∞0′ are public. This is never left to good intentions — it is
checked in three separate trust domains, and a private marker must defeat **all
three** to reach the commons:

1. **Client preview** — `publish` gates the exact bytes locally; the human reads
   and attests before anything leaves the machine. *(Idk-commons)*
2. **Steward ingest** — a submitted bundle is never trusted; the gate re-runs on
   everything it carries. *(Idk-commons)*
3. **Commons CI** — `membrane_lint.py` runs on every push and PR, so even a
   direct write is gated. *(questions)*

The rules are one file — `membrane-spec.json` — kept **byte-identical** between
`Idk-commons` and `questions`, with a pinned-SHA sync test so the gates can
never silently disagree. The gate judges **form only**: it can tell whether the
bytes are clean, never whether the question is alive. That is why the human
preview (step 1) exists and is never skipped.

**What the gate honestly cannot do:** launder a *voice*. Stylometry can
correlate several published questions to one author with no name attached.
trail-commons *discloses* this on every preview rather than pretend otherwise —
see [`Idk-commons/ARCHITECTURE.md`](https://github.com/5qln/Idk-commons/blob/main/ARCHITECTURE.md) §2.

---

## 5. Sealed vs. free — the line that governs change

The most important thing to know before editing anything here:

- **Sealed** — byte-identical, never edited: the nine invariant lines
  (`codex.md`), the equations, the seal hash, and `membrane-spec.json`. The seal
  hash `feaa46b4…` is computed over the 217-byte Nine-Lines block; editing even
  the wording breaks it. **Nothing in this system may rewrite the sealed layer.**
- **Free** — refined as the work teaches: the skills' behavior, the linters, the
  READMEs, the architecture docs, this file. These are *how we stand on* the
  ground, not the ground.

Confusing the two — editing the ground to fit the standing — is how a living
language quietly becomes a dead one. Every self-calibrating loop in this system
runs *inside* the sealed ground and never rewrites it. That is the first
invariant of [`ROADMAP.md`](ROADMAP.md), which lays out the fractal —
self-evolving direction — the 25 commutations run as a loop with a widening
human-input window.

---

## 6. Artifact index — every moving part, one table

**`5qln/Idk` (the practice)**

| Path | Role |
| --- | --- |
| `codex.md` | **L1 — Language.** Nine invariant lines. Sealed, byte-identical. |
| `skills/idk/SKILL.md` | **D1 — Decoder.** The one skill that operates the cycle. |
| `skills/idk/references/` | Symbol precision, the 25 commutations, trail format, the two intake events, install host. |
| `bin/lint.py` | **C1 — Compiler.** Thin form-check on any surface carrying the grammar. |
| `scripts/xyzab_state.py` | Gate machine — enforces `x→y→z→a→b`, persists state, auto-archives on reset. |
| `scripts/decoding.py` | Canonical decoder — phase-essence decoding, footer validation. |
| `scripts/idk_state.py` / `idk_tick.py` | Void engine + watchdog (watches Void timers; never starts `S`). |
| `scripts/archive_cycle.py` / `view_patterns.py` | Trail storage + read-only pattern viewer. |
| `scripts/intake.py` + `skills/intake/` | Intake — compiles an externally-walked cycle into the same trail, attested per phase (see `INTAKE.md`). |
| `scripts/ksheet.py` + `skills/ksheet/` | K-sheets — any material compiled into in-language *context*; K-register, never a cycle, never the trail (see `KSHEETS.md`). |
| `config.yaml` | Void posture settings. |
| `README · USER-GUIDE · ARCHITECTURE · TROUBLESHOOTING · HERMES` | Human-facing docs. |

**`5qln/Idk-commons` (the transport)**

| Path | Role |
| --- | --- |
| `skills/trail-commons/` | The one skill — `publish` / `discover` / `browse`, plus steward `ingest` / `selftest`. |
| `membrane-spec.json` | Single source of truth for the gate. Byte-identical with `questions`. |
| `README · ARCHITECTURE` | Transport design, privacy posture, the five answered questions. |

**`5qln/questions` (the commons)**

| Path | Role |
| --- | --- |
| `questions/<aa>/<bb>/<hash>.md` | One published question each: X + ∞0′, CC0. |
| `membrane-spec.json` | Byte-identical copy; the gate's source of truth on the commons side. |
| `bin/membrane_lint.py` | CI gate — runs on every push/PR. |

---

## 7. Where to go next

- **You are a human who wants to walk a cycle** → [`USER-GUIDE.md`](USER-GUIDE.md), then type `/idk`.
- **You are an agent working *on* one of these repos** → the `AGENTS.md` in that repo. (Operating the cycle is a different job — that is `skills/idk/SKILL.md`.)
- **You want the reasoning behind the shape** → each repo's `ARCHITECTURE.md`.
- **You want the direction of travel** — the fractal run as a self-calibrating loop → [`ROADMAP.md`](ROADMAP.md).

---

*Form only. Never life. Only the question travels. The trail is yours.*
