# K-Sheets — the known, compiled into the language

Why there are two intake events, not one — and what the second one is.

---

## 1. The insight this answers

The pure inquiry through the phases is pure but narrow: a human at the
membrane works in a few words at a time, and real work always demanded
context. The problem was never the demand — it was the shape of what
arrived. Context added *outside* the language sits in a session as a rough,
far-away cloud of atmosphere: present, but not digestible. The agent holds
it the way a room holds weather.

The fix is not to verify the cloud. It is to compile it.

## 2. Two events, each in its own right

The word *chainable* once collapsed these into one. Entering the chain
demands attestation — so everything was forced through the attested path,
and the abundant, unattested need was left unserved. They are separate:

| | Cycle intake (`intake.py`) | K-sheet (`ksheet.py`) |
| --- | --- | --- |
| A cycle happened | yes — outside the agent | no claim of any kind |
| Origin | ∞0 — the human decoded | K — any material at all |
| Who classifies | the human only; the tool may not | the agent may — K-work on K-material |
| Verification | attested per phase, typed, logged | none, and none implied — *unverified is the register* |
| Destination | the trail → the chain → maybe the commons | the agent's context for future sessions |
| Frequency | rare — as often as cycles genuinely happen | abundant — as often as material exists |
| Form | compiled surface; **requires** the Codex seal | K-sheet; **forbids** the Codex seal |

Complementary, not in conflict: the sheet prepares the ground the agent
stands on (`A = K`); the cycle is what the human brings across the membrane
(`H = ∞0`). Both sides of the One Law, each finally served by its own tool.

## 3. Why the razor inverts here — and why that is lawful

In cycle intake, the tool may never classify: naming a human's X or α from
their raw material would be manufacturing spark from K (**L2**) or claiming
to decode ∞0 (**L3**). In K-sheet compilation the agent reads an article and
names the pattern it carries — and that is not a loophole. The One Law
assigns the Known to the agent. Organizing K in the language's own
categories is the agent's legitimate domain, and the corruption codes all
concern the *decoding operation* — which a K-sheet never performs and never
claims to have performed.

The entire lawfulness lives in the register, so the register is enforced,
not trusted:

- the register line, verbatim, or the sheet is refused;
- K vocabulary only (`KA:`, `KSEEKS:`, `KQ:` …) — any cycle footer field
  (`X:`, `ALPHA:`, `INF0P:` …) is refused;
- the Codex seal is **forbidden** in a sheet and **required** on a surface,
  so the two forms are disjoint by construction — `lint.py` rejects every
  K-sheet, `ksheet.py` rejects every surface, both ways, structurally;
- the symbol `∞0` may not appear — the K register never speaks for the
  other side of the membrane;
- attestation may not be mentioned — none exists here, and implying one
  would be the masquerade this design exists to prevent;
- sheets live in `~/.5qln/ksheets/`, never in `cycles.jsonl` — the
  transport reads only the trail, so a K-sheet is unpublishable by
  construction.

The immune-system test: does this make corruption easier or harder? Before,
context entered sessions as untagged prose — nothing marked it as K, and
nothing stopped it from being echoed back as if it were the human's. Now
the K register is visible in every line, and the masquerade (a K-artifact
passing as cycle output) is refused by two validators instead of caught by
none. Harder. Evolution.

## 4. The loop, kept honest

A session begins. The agent loads the relevant sheets — the context already
speaks the language. The human brings not-knowing; a cycle runs (live
`/idk`, or later through `intake.py` if it happened elsewhere). What
crystallizes may itself be compiled into a new K-sheet for future sessions
— *as material, in the K register, with no inherited attestation*. The
ground grows richer; the membrane never moves.

One rule keeps the loop honest, and it is the skill's hardest instruction:
a `KQ` — a question found in material — is text, not spark. The agent never
offers one as the human's X. If the human's own question later resembles a
sheet's KQ, that resonance is theirs to notice.

The rule is behavioral, so the trail makes it auditable: sheets that were
in context during a walk are declared to the intake compile
(`--context-sheet NAME`) and recorded in the cycle's trail entry
(`ksheets_in_context`). If a cycle's X later reads like a sheet's KQ, the
record shows what ground the cycle stood on — declared, not detected; the
guard stays the discipline, the record makes it reviewable.

## 5. Using it

```bash
python3 scripts/ksheet.py template "Title"    # skeleton
python3 scripts/ksheet.py add SHEET.md        # validate + store
python3 scripts/ksheet.py list                # what ground is prepared
python3 scripts/ksheet.py show NAME           # print one sheet
```

An agent compiles sheets from the human's material via
[`skills/ksheet/SKILL.md`](skills/ksheet/SKILL.md) — reading is permitted,
the register is not negotiable. For cycles that actually happened, see
[`INTAKE.md`](INTAKE.md).

---

*The known, shaped so the unknown has somewhere to land.*
