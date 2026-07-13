# Troubleshooting

The only documentation here, and deliberately so. It covers failures of the install and the agent — not the experience. There is no troubleshooting for the experience; the experience is yours to have.

## Packaging status

Canonical `/idk` is being consolidated into an independently versioned Hermes plugin containing its bundled skill, commands, deterministic gate/state/archive tools, hooks, immutable Codex data, schemas, migrations, and tests. Until that release passes CLI and gateway acceptance tests, `setup.sh` and `~/.hermes/skills/idk/` remain the compatibility path—not the final application boundary.

For a plugin release, diagnose in this order: confirm the plugin is installed and enabled with `hermes plugins list`; start a fresh Hermes process/session; confirm it appears through `/plugins`; run the release's documented doctor/self-test command; then verify `/idk` command-to-bundled-skill activation. Also inspect seal, schema, migration, participant-scope, and dependency compatibility errors. Do not bypass a fail-closed constitutional or migration error by editing state manually.

Plugin installation alone does not establish participant isolation. A shared profile may still share memory, files, credentials, and state; use the deployment's participant-binding and leakage tests or an isolated customer data plane.

---

**The agent answers instead of listening.**
It isn't in the stance. In the current compatibility install: `/reset`, then `Load the idk skill`, then `/idk`. If it still answers, remind it directly: `/idk` means listen, not answer — you help a question surface, you don't supply one. If it keeps producing, the skill didn't load; re-run `bash setup.sh` and confirm `~/.hermes/skills/idk/SKILL.md` exists. In a plugin release, verify command-to-bundled-skill activation instead of copying the skill globally.

**`/idk` does nothing.**
For the current compatibility install, check that `~/.hermes/skills/idk/` exists. If not, run `bash setup.sh` from the repo. If your Hermes uses a different skills path, set it: `HERMES_SKILLS=/your/path bash setup.sh`. For a plugin release, check install, explicit enablement, fresh-session loading, command registration, and bundled-skill activation; do not treat presence in the ordinary skills index as the test because plugin-bundled skills are namespaced.

**Setup says the seal did not verify.**
The sealed 217-byte Codex must hash to `feaa46b4147d4e023cdd3fd59c051d063e8ec654ee7b38a481dcd5e4c781859b`. If it doesn't, `codex.md` was altered or the clone is corrupt. Re-clone the repo. Do not "fix" codex.md by editing it — the seal is its identity, not a setting. Report a genuine mismatch to security@5qln.com.

**Setup says python3 not found.**
The seal check and the linter need Python 3.8+. Install it, then re-run. This is an environment issue, never a tamper signal.

**The agent supplies the question, names the seed, or fills silence.**
That's the skill failing its own razor. Reload it. If it persists, it may be overridden by another loaded skill or a system instruction telling it to be maximally helpful/proactive — unload competing skills and try `/idk` in a clean session.

**Where things install.**
Compatibility path: `~/.hermes/skills/idk/` (override with `HERMES_SKILLS`). The sealed `codex.md` and scripts are copied beside the skill by `setup.sh`. Target path: plugin-managed immutable assets plus profile-/participant-scoped mutable data resolved through the plugin API. Never write mutable trails into the installed plugin package.

**Checking a surface.**
`python3 bin/lint.py path/to/surface.md` checks that a surface carries the grammar and opens a return question. It checks form only. It cannot tell you whether anything was alive — that was always yours to know.
