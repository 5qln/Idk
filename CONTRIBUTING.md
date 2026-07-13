# Contributing to /idk

Thank you for reading before opening a PR. This project has a few conventions
that are load-bearing and not obvious.

## The sealed Codex is immutable

`codex.md` contains nine invariant lines whose SHA-256 (`feaa46b4…c781859b`) is
the project's identity. CI (`verify-seal`) rejects any push that changes those
bytes. **Do not edit the sealed block.** Everything else — scripts, references,
docs — is open to extension. See `LICENSE` (Source-Available) for the terms.

## Running the checks locally

```bash
python -m pip install pytest
python -m pytest                 # the test suite
python tests/check_links.py      # no dangling references/ links
python bin/lint.py --seal        # the Codex seal is intact
python -m py_compile scripts/*.py bin/*.py
```

## Hermes plugin consolidation

The target application boundary is a full, independently versioned Hermes plugin—not a copied skill with unrelated host scripts. Contributions to that migration should preserve the existing decomposition while adding `plugin.yaml`, `register(ctx)`, a namespaced bundled skill, explicit commands, deterministic JSON-returning tools, lifecycle hooks, immutable data, schemas/migrations, and package-level tests.

- Keep the sealed Codex byte-identical.
- Keep the skill as the conversational/posture component; do not replace it with a headless Python runner.
- Put mechanically enforceable gate, seal, state, archive, export, migration, and participant-binding rules in deterministic code.
- Make tool handlers return JSON strings, accept `**kwargs`, and report structured failures. Hooks accept `**kwargs`, but constitutional fail-closed rules must not depend on hooks alone.
- Test explicit enablement and `/idk` command-to-bundled-skill activation in both CLI and Telegram gateway sessions.
- Treat the present `setup.sh` install as compatibility and migration source until release acceptance passes.
- Domain plugins depend on canonical `/idk`; no Investor or other domain retuning belongs in this repository.
- Plugin packaging is not tenancy. Multi-participant claims require participant binding and cross-participant leakage tests or isolated customer data planes.

## Dating convention

Dates in comments and version strings (e.g. `2026-06-12.2`) are **ISO-8601 dates
of authorship on the project's working timeline**, not placeholders. When you add
a dated note, use ISO-8601 (`YYYY-MM-DD`) and the date you wrote it.

## The four moods

The single skill holds four moods of one cycle (`S→G→Q→P→V`): **Step-by-step**,
**Flow**, **Decode**, and **Commutation** (the fractal mood). See
`ARCHITECTURE.md §4` and `SKILL.md`. A PR that adds a fifth mode should explain
why the lawful cell cannot already express it.

## Scope

`scripts/` and `bin/` carry the runtime; changes there must keep tests green and
preserve JSON CLI output. SKILL.md is the agent contract — keep it
general-purpose (no single-user personalizations).
