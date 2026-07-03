# Changelog

All notable changes to this repository are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); this project does
not (yet) use SemVer — the Codex seal is the identity, not a version number.

## [Unreleased]

### Added
- **External-cycle intake** (`scripts/intake.py`, `INTAKE.md`,
  `skills/intake/SKILL.md`, `tests/test_intake.py`): compiles a cycle walked
  outside the agent (notebook, walk, conversation, dream, transcript) into
  the same trail, surface form, and membrane as `/idk`-walked cycles. The
  tool compiles; the human decodes — every phase output is typed and attested
  by the human, form is checked by the existing `decoding.py`, sequence by
  the existing gate machine (in an isolated state dir), the surface by the
  existing `bin/lint.py`, and publish is delegated to Idk-commons
  preview-only. `intake.py selftest` is the executable round-trip proof.
- **K-sheets** (`scripts/ksheet.py`, `KSHEETS.md`, `skills/ksheet/SKILL.md`,
  `tests/test_ksheet.py`): the second intake event — arbitrary material
  compiled into in-language *context* (K-side, register-marked, unverified,
  never a cycle). Structurally disjoint from compiled surfaces: a sheet
  forbids the Codex seal a surface requires, refuses all cycle footer
  fields and the ∞0 symbol, and lives outside the trail. Serves the other
  half of the One Law: `A = K` — the agent's ground, prepared in the
  language's own shapes.
- Intake provenance, from external review inputs (IDK-Repo-Review v1.0):
  scribe-path compiles are marked on the surface and in the record
  (`mode: scribe`), each record carries a non-identifying session
  fingerprint, and K-sheets in context are declared via `--context-sheet`
  and recorded (`ksheets_in_context`) — the KQ-to-X leak becomes auditable.
  A `round-trip` CI job runs the intake selftest with the transport stage
  live against Idk-commons and the membrane gate over the exact publish
  bytes (closes the review's Input 5). The review's Input 1 (adapter
  key-set guard) was already covered by `test_adapter_output_has_no_phase_fields`.
- The two intake events woven into the documentation system: a reference page
  for operating agents (`skills/idk/references/intake-and-ksheets.md`), rows
  in `SYSTEM.md`'s artifact index, and `ROADMAP.md` §7 placing them in the
  fractal frame (intake at window scale 0; K-sheets as the honest carrier for
  the Axis-2 `B''→∞0'` feed).

### Fixed
- Off-by-one in the L4 detector: the cron watchdog now uses `>=`, matching the
  inline check (previously `>`).
- `.gitignore` ignored the local state dir as `~/.5qln/`, which git never
  expands; anchored to `.5qln/`.
- Broken markdown code fence in `SKILL.md` (G-phase gate command).
- Five `SKILL.md` reference links pointed at non-existent files; added scaffolds.
- Obsidian wikilinks in `references/` converted to standard markdown.

### Changed
- Config loading + the simple YAML parser extracted to `scripts/config.py`
  (was duplicated across `idk_state.py` and `idk_tick.py`); parser now handles
  YAML booleans, inline comments, and quoted scalars.
- State writes are now atomic (`tempfile` + `os.replace`).
- `corruption_checks` config key is now live (gates the L4 detector).
- License renamed "Open Source" → "Source-Available" (the invariant clause does
  not meet the OSI definition).
- `ARCHITECTURE.md` aligned to four moods (was "three modes").

### Removed
- Dead code: `import time` (idk_state), `footer_instruction()` (decoding);
  `DECODING_VERSION` is now exported as `__version__`.

### Added
- Test suite (`tests/`), reference link-checker, multi-version CI, SHA-pinned
  GitHub Actions, `SECURITY.md`, `CONTRIBUTING.md`, and standard community files.
