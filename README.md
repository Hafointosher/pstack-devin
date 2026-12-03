# pstack-devin

Devin-native port of [Lauren Tan's pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT), upstream version 0.15.50. The pin is pstack commit `eb55343ae3a4756eb49fee9367d1e870992414b4`, not GitHub main. On 2026-12-02 that pstack tree matched `cursor/plugins` main at `398a4386fc`.

pstack is a disciplined agent workflow system: **poteto-mode** orchestrates 22 playbooks, 24 engineering principles, and workflow skills with deliberate, model-routed subagent delegation. This port runs natively on [Devin](https://devin.ai) CLI/Desktop, with first-class Windows support — every helper verified by real test runs, not claims.

## Install

```bash
devin plugins install Hafointosher/pstack-devin
```

Skills invoke as `/pstack-devin:<skill>`:

```
/pstack-devin:poteto-mode <your task>
/pstack-devin:setup-pstack      # configure per-role models + budget, generates .devin/agents/ overrides
/pstack-devin:poteto-help       # guided tour
```

## What ships

- **59 skills** (24 principles, 35 workflow), **22 playbooks**, **8 custom subagent profiles** with upstream-pinned model slugs
- `watch-pr` — zero-dependency Node port of the PR watcher (no Bun, no npm installs, no bootstrap)
- `worktree-audit.mjs` — worktree audit. It runs `gh pr list` and can `git fetch` for an `origin/*` base. `deletionAuthorized` stays false
- `log.mjs` — canonical decision logger for show-me-your-work. `log.sh` is only an optional POSIX wrapper
- `statechart` — checks a TLA+ model or a Lean 4 proof, draws it as Mermaid, marks each rule break or unproven gap, and gives the shortest path to each one. If Java or TLC is missing, the command exits 2 and writes no output directory. It does not parse or render a graph in that case. On Windows, a missing Lean v4.34.1 exits 2 with the pin or toolchain message, prints no stack trace, and writes no chart. Linux and macOS mise behavior is documented in `docs/WINDOWS.md` and was not measured

## Verification evidence

Measured on this branch on 2026-12-03, Windows, Node v26.14.0. Java and Lean were not installed. See `docs/VALIDATION.md`.

| Suite | Result |
|---|---|
| packaging validator (`tools/validate_repo.py`) | exit 0. 0 errors, 0 warnings, 0 host leftovers |
| helpers smoke (`tests/test_helpers.py`) | 25 pass, 0 fail |
| watch-pr node:test suite | 53 pass, 0 fail, 1 skipped |
| statechart `differential.test.ts` | measured earlier on 2026-12-03, before this upgrade: exit 0. 8 skipped because `TLA2TOOLS` is unset. No `ERR_MODULE_NOT_FOUND`. Not re-run here. `fast-check` 4.5.3 stays declared and no lockfile was added |
| missing Lean v4.34.1, tiny `.lean`, no toolchain | exit 2. `Cannot find Lean v4.34.1.` No output directory. No stack trace |
| missing TLA tools, tiny `.tla`, no `TLA2TOOLS` | exit 2. `No tools were installed; set TLA2TOOLS to an existing TLC 1.7.4 jar and JAVA to an existing Java 17+ binary.` No output directory |

Historical, not current evidence: an earlier run on Windows 11 with Node 24, Eclipse Temurin JDK 17, and TLC 2.19 recorded statechart `cli.test.ts` at 145 pass, 0 fail, 14 skipped, the 33-spec corpus matrix at 66/66, and config-fuzz at 4000 configs. That Java/TLC suite was not re-run on 2026-12-03. This upgrade did not install Java or Lean and did not run a live Lean corpus.

That historical 145/0 result was itself produced by dogfooding this plugin's own bug-fix playbook: the investigation root-caused a test harness defect that had silently masked ~46 tests on Windows (a POSIX `ps` dependency zeroing out into `process.kill(0)` — which terminates the caller itself on Windows) plus four real product bugs in `--out` handling and cleanup. The full evidence chain is in `docs/VALIDATION.md` and the commit history. `/loop` and cloud agents are unverified on this host.

## Requirements

- Devin exec on the measured Windows machine is Git Bash. Agent commands stay bash. PowerShell and `.cmd` wrappers are manual paste alternatives
- Node.js 22.18+ for the helpers. The 2026-12-03 run used Node v26.14.0. Python 3.x is only for repo validation tooling
- Optional: Java 17+ and `tla2tools.jar` for statechart model checking (set `JAVA`/`TLA2TOOLS`). Without them the command exits 2 and writes no output directory. `gh` is required for watch-pr and for worktree-audit's PR list
- Nothing is auto-installed. Ever. Missing prerequisites fail closed with a clear message.

## Documentation

- `docs/CAPABILITIES.md` — what is Ported / Adapted / Degraded / Unavailable, honestly
- `docs/WINDOWS.md` — Windows support matrix
- `docs/MODELS.md` — model routing architecture and fallback chain
- `docs/VALIDATION.md` — test evidence, including the root-cause writeup
- `docs/PARITY.md` — upstream feature mapping
- `MIRRORING.md` — how to sync with upstream
- `UPSTREAM.json` — provenance (upstream commit, license, adaptations)

## License

MIT — copyright Lauren Tan, upstream pstack. See `LICENSE`. Adaptations carry the same license with attribution preserved per-file.
