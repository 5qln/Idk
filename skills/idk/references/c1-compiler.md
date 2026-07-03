# C1 — The Compiler (full base reference)

> Convenience reference for the complete **C1** layer of the 5QLN Codex — the
> enforcement and validation protocol. Base Part III, transcribed so the repo
> carries it in full.
>
> **Authority:** base — [5qln.com/codex](https://www.5qln.com/codex/), Part III.
> Where this and base differ, base wins. In this repo C1 is *implemented* by
> [`../../../bin/lint.py`](../../../bin/lint.py) (the seal + a deliberately thin
> surface form-check) and by [`../../../scripts/decoding.py`](../../../scripts/decoding.py)
> (the per-phase footer validator). This reference is the full protocol those two
> implement a subset of — see "Implementation note" at the end.

L1 is the vocabulary ([`l1-language.md`](l1-language.md)). D1 is the decoding
grammar ([`decoding.md`](decoding.md)). C1 enforces both in any output.

---

## 3.1 Constitutional Block

Every compiled surface carries this block exactly:

```
LAW:         H = ∞0 | A = K
CYCLE:       S → G → Q → P → V
EQUATIONS:
  S = ∞0 → ?
  G = α ≡ {α'}
  Q = φ ⋂ Ω
  P = δE/δV → ∇
  V = (L ∩ G → B'') → ∞0'
OUTPUTS:     S→X  G→Y  Q→Z  P→A  V→B+B''+∞0'
HOLOGRAPHIC: XY := X within Y  |  X, Y ∈ {S, G, Q, P, V}
COMPLETION:  No V without ∞0'
CORRUPTION:  L1 L2 L3 L4 V∅
CENTER:      not a sixth phase — coherence only
```

## 3.2 Compiled Phases

Each phase compiles to its equation + output + context-in/out + the decoding
operation + its corruption codes + its five lenses. The full per-phase compiled
forms live in [`decoding.md`](decoding.md) (operations) and
[`25-commutations.md`](25-commutations.md) (the lens grid); they are not repeated
here to keep one source of truth. The base ordering is S, G, Q, P, V.

## 3.3 Adaptive Context Chain

```
S decodes with:  ∅ (or ∞0' from prior cycle)         → produces X
G decodes with:  X                                     → produces α + Y
Q decodes with:  X + α + Y                            → produces φ⋂Ω + Z
P decodes with:  X + α + Y + Z                        → produces ∇ + A
V decodes with:  X + α + Y + Z + ∇ + A (full trace)   → produces B + B'' + ∞0'
```

Every decoding is grounded in what has actually formed. No phase decodes in the
abstract.

## 3.4 Decoder Rules (checkable form)

D1's thirteen rules, expressed as checks. Implementations cite them as *D1 Rule N*.

```
R1   Each phase decodes one equation to form one output
R2   B = decoded output (fulfillment + propagation), B'' = artifact, ∞0' = return with question
R3   Sub-phases refine the decoding through borrowed qualities — they never replace the output
R4   25 lenses: each applies one equation's quality to another equation's decoding
R5   Cycle trace maps creative-line positions to actual content as it forms
R6   Formation trail: per-output ordered record, lens-tagged — what B'' reads
R7   Crystallization at V only — two passes (analysis of trail → composition of artifact)
R8   No V without ∞0'. ∞0' carries a question. No question = not ∞0'
R9   Five corruption codes: L1 L2 L3 L4 V∅. Each names a specific decoding failure
R10  H = ∞0 | A = K defines the asymmetry
R11  Attestation: provenance travels with B'', fingerprint hashes invariant only
R12  Center is coherence only — where the five decodings cohere as one field
R13  Scale by repeating the lawful cell — decoding operations do not change at scale
```

## 3.5 Validation Protocol

**Syntax check**
```
□ Every symbol resolves to the symbol table (l1-language.md §1.9)
□ Every phase carries its exact equation
□ Every decoding operation follows D1 symbol-by-symbol
□ All five phases present, all 25 sub-phases available
□ Five corruption codes exactly
□ No V without ∞0' enforceable
```

**Semantic check**
```
□ Each phase's decoding receives the correct adaptive context
□ Context chain unbroken: S→G→Q→P→V, each receiving prior outputs
□ B, B'', ∞0' are three distinct things with distinct decoding steps
□ Sub-phase lenses refine the parent equation's decoding (not replace)
□ Crystallization reads the formation trail (not generated from nothing)
□ ∞0' carries a question
```

**Drift check**
```
□ No symbol renamed without source name present
□ No equation paraphrased — symbolic form is exact
□ No decoding step omitted or reordered
□ No corruption code added beyond five
□ Adaptive context chain preserved
□ Lens questions target parent output
```

## 3.6 Surface Emission Rules

Every emitted surface must carry: the constitutional block (§3.1); the active
phase's compiled form with its decoding operation; the adaptive context chain
(§3.3); the decoder rules (§3.4); resolved symbols for every symbol used
(§1.9). Surfaces may add behavioral, interface, and domain layers — visibly
separate from the decoding.

---

## Implementation note — what this repo enforces vs. the full protocol

`bin/lint.py` deliberately implements a **thin subset** of §3.5: it verifies the
seal (byte-identical Codex) and that a surface *carries* the ground (the law, the
cycle, the completion rule, the five corruption codes, the seal hash, and an
`∞0'` followed by a real question). It does **not** mechanically check every
syntax/semantic/drift line above — by design (see `ARCHITECTURE.md` §3: "a thin
form-check, and nothing more… It checks the surface, never the life"). The
`decoding.py` footer validator covers the per-phase semantic form (fields
present, the forced-Z twist, the degenerate gradient, ∞0'-alive-in-form). The
remaining checklist items are human-side or not yet mechanized; this reference is
the target if fuller enforcement is ever wanted.

## Attested refinements (F4 — Conductor-attested 2026-07-03)

`scripts/decoding.py` runs **ahead of the compiled base Codex** in two ways, both
now **attested by the Conductor and canonical in this repo's D1/C1.** They remain
consistent with the live pages; provenance is recorded here (per R11) so the
promotion is never silent:

- **G gains a step — "NAME WHAT α SEEKS."** The essence carries a direction; its
  seeking is the handoff Q aligns. Grounded in /quality/'s φ "begins to seek its
  place." Honest note retained: base **/growth/ does not yet use
  interest-language**, so this repo's D1/C1 is now *ahead* of that page — the
  page (and the compiled Codex §2.2) are the surfaces to update to match, not the
  repo.
- **Footer fields** — `SEEKS`, `ALIGNMENT`, `EXTENT`, `VALUE_MAX`, `LIVENESS` —
  canonical. They operationalize the φ-with-extent and ∇-as-max-value readings
  (both base-primary per /quality/ and /power/) plus a recorded-not-judged
  liveness attestation.

**Attestation of record:** the Conductor promoted these to canonical on
2026-07-03. What remains is upstream: base `5qln.com/growth/` and the compiled
Codex §2.2 should be updated to carry the α-seeking step so the source of record
matches the repo.
