# Validation evidence

## Measured on the 0.15.50 upgrade

Windows, Node v26.14.0. Java, Lean, elan, and mise were not installed. `TLA2TOOLS`, `JAVA`, and `LEAN_SYSROOT` were unset. `where.exe` found no `lean`, `lake`, `java`, `mise`, or `elan`.

| Command | Result |
|---|---|
| `git hash-object` of every file under `skills/statechart/scripts/lean/` and the Lean corpus and Lean tests, versus GitHub blob SHAs at `eb55343ae3a4756eb49fee9367d1e870992414b4` | 22 Lean compiler files and 66 Lean test and corpus files, 0 mismatches |
| `git hash-object skills/statechart/scripts/worker.ts` | `1d5a1a66ae7080f9ebf81b0f84718c654f4b6061`, equal to the 0.15.50 blob. The file contains no `/bin/sh`, `shell`, `sh -c`, `cmd.exe`, `spawn`, or `exec` |
| `git hash-object skills/statechart/scripts/test/pipeline.test.ts` | `01a76e3b39c9d29e86198a45bbf370290b523631`, equal to the 0.15.50 blob |
| `git hash-object skills/statechart/references/render.md` | `e7174ac7f68659caa1a0934010e4185d2f8af257`, equal to the 0.15.50 blob |
| `skills/statechart/scripts/statechart.ts` | `33a53db9736c3aaee7ab8fc5004e309a34a98966`. Differs from the 0.15.50 blob only by the two Windows hunks: `rmdirSync` of an empty destination before `renameSync` on win32, with `EPERM` treated like `ENOTEMPTY` and `EEXIST`, and both `fs.rmSync` cleanups use `maxRetries: 5` and `retryDelay: 100` |
| `python tools/validate_repo.py` | exit 0. skills=59, principles=24, playbooks=22, agents=8. errors=0, warnings=0, files-with-host-leftovers=0 |
| `python tests/test_helpers.py` | exit 0. 25 passed, 0 failed |
| `node --disable-warning=ExperimentalWarning skills/statechart/scripts/statechart.ts Tiny.lean tiny --out lean-out` | exit 2. stderr: `Cannot find Lean v4.34.1.` and `Install elan (https://github.com/leanprover/elan) or set LEAN_SYSROOT.` stdout empty. `lean-out` was not created. No stack trace |
| `node --disable-warning=ExperimentalWarning skills/statechart/scripts/statechart.ts Tiny.tla --out tla-out` with `Tiny.cfg` present and `TLA2TOOLS` unset | exit 2. stderr: `No tools were installed; set TLA2TOOLS to an existing TLC 1.7.4 jar and JAVA to an existing Java 17+ binary.` `tla-out` was not created |

`skills/statechart/scripts/package.json` still declares `fast-check` 4.5.3. No lockfile was added. `differential.test.ts` was not re-run on this upgrade. Linux and macOS mise behavior is documented in `docs/WINDOWS.md` and was not measured. A live Lean corpus was not run.

## Measured 2026-12-03, before this upgrade

Windows, Node v26.14.0. Java and Lean were not installed. `TLA2TOOLS` was unset. Commands were run from the repo root after the host-text and fast-check edits.

| Command | Result |
|---|---|
| `python tools/validate_repo.py` | exit 0. skills=59, principles=24, playbooks=22, agents=8. errors=0, warnings=0, files-with-host-leftovers=0 |
| `python tests/test_helpers.py` | exit 0. 25 passed, 0 failed |
| `node --disable-warning=ExperimentalWarning --test` on `skills/poteto-mode/scripts/watch-pr/cli.test.ts`, `github.test.ts`, and `policy.test.ts` | 54 tests, 53 pass, 0 fail, 1 skipped. The skip is the POSIX fake-`gh` case |
| `node --disable-warning=ExperimentalWarning --test skills/statechart/scripts/test/differential.test.ts` | exit 0. tests 8, pass 0, fail 0, skipped 8. Skip text: `set TLA2TOOLS to the path of tla2tools.jar to run TLC`. No `ERR_MODULE_NOT_FOUND` |

Helper smoke is 25 checks, not 25 node tests:

| Check group | Result |
|---|---|
| log.mjs: exit 0, header and row, path with spaces, six TSV columns, formula escaping, bad arity, tab/newline normalization | 7/7 |
| worktree-audit.mjs: exit 0, valid JSON, `deletionAuthorized` false, hold-main, schema v2, `chatActivity` `not-available-on-devin`, dirty column, remote column | 8/8 |
| watch-pr argument parsing: help, bad PR, duplicate stack, `--queued-stack` required, negative interval, unknown option | 7/7 |
| watch-pr node:test suite assertion | 1/1 (53 pass, 0 fail) |
| statechart usage: nonzero exit, usage text contains `SPEC` | 2/2 |

The worktree-audit checks do not treat the script as no-network. The script runs `gh pr list` and can `git fetch` when the base is `origin/*`.

Baseline recorded on the same machine before these edits:

| Command | Result |
|---|---|
| `python tools/validate_repo.py` | exit 0, files-with-host-leftovers=5 |
| `python tests/test_helpers.py` | exit 1. 24 passed, 1 failed. Node 26 wraps the pass count in ANSI, so the counter read pass=0 |
| `node --test skills/statechart/scripts/test/differential.test.ts` | exit 1. `ERR_MODULE_NOT_FOUND` for `fast-check` |

`skills/statechart/scripts/package.json` now declares `fast-check` 4.5.3. `npm install --no-package-lock` in that directory added the package and wrote no lockfile. `node_modules/` stays untracked.

## Earlier evidence, not re-run on 2026-12-03

The rows below were recorded on Windows 11, Node v24.20.0, Python 3.14, and, for TLC, Eclipse Temurin JDK 17.0.21 with `tla2tools.jar` 1.7.4 (TLC 2.19). This branch did not re-run those Java or TLC suites and did not install Java or Lean.

| Suite | Result |
|---|---|
| statechart chart.test.ts | **52/52 pass** (after corpus LF normalization; see below) |
| statechart usage/error surface | correct usage message, nonzero exit. Re-checked on 2026-12-03 as the two usage checks above |

## Windows bugs found and fixed during the port

1. watch-pr tests used `import.meta.dir` (Bun-only) → `import.meta.dirname`.
2. Inline ESM subprocess tests needed `--input-type=module` (Bun auto-detects).
3. Absolute-path ESM imports on Windows need `pathToFileURL`.
4. statechart corpus `.out` fixtures are committed upstream with CRLF and the wrap-reassembly assertions are byte-length sensitive → corpus normalized to LF + `.gitattributes` (`text=lf`) added. Runtime input parsing (`splitLines`) is CRLF-tolerant already.

## TLC end-to-end evidence (historical, unverified on this upgrade)

Not re-run on 2026-12-03. These rows are historical, not current evidence. Recorded earlier with Eclipse Temurin JDK 17.0.21 and `tla2tools.jar` v1.7.4 (TLC 2.19), `TLA2TOOLS`/`JAVA` env vars. This upgrade did not install Java or Lean and did not run a live Lean corpus:

| Evidence | Result |
|---|---|
| Live TLC run on `Counter.tla` via direct Node | PASS — real model check, chart + report written |
| Live TLC run on `CounterDeadlock.tla` | PASS — correctly reports `NotThree`/`NoDeadlock` breaking with shortest counterexample paths |
| `statechart.cmd` through real `cmd.exe` | PASS — Windows-native path verified end-to-end |
| cli.test.ts corpus matrix: all 33 specs × (LF + Windows-line-end variants), replaying recorded TLC output byte-identical against committed charts/reports | **historical, unverified: 66/66 pass** |
| config-fuzz.test.ts: 4000 fuzzed configs parsed identically by the skill and by real TLC (`ConfigOracle.java` compiled and run live) | **historical, unverified: PASS** |
| chart.test.ts parser unit tests | 52/52 pass |
| SIGKILL cleanup: temp folders removed, no partial writes, process tree killed | 2/2 pass |
| POSIX shell launcher tests (shebang/symlink/exit-127 semantics) | 6 skipped on win32 — they test the optional Unix wrapper, not the Windows path |

## Known limitations (honest, unverified)

- RESOLVED (root-caused 2026-11-25 via the pstack bug-fix playbook itself): cli.test.ts whole-file runs previously exited nonzero at file level with all visible tests passing. The documented hypothesis (async cleanup of worker/janitor kill chains) was wrong. Runtime evidence chain: (1) TAP diagnostics showed `failureType: testCodeFailure, exitCode: 1` with no test-level failures and no exit event — external termination; (2) the test "a check killed by a signal stops the command with exit 2" ran `process.kill(Number(ps.stdout), "SIGKILL")` where MSYS `ps.exe` rejects `-o ppid=`, making stdout empty and `Number("")` zero; (3) a direct experiment proved `process.kill(0, "SIGKILL")` on Windows terminates the calling process itself instantly (exit code 1, no output flush) — the test process was killing itself mid-file; (4) test counts corroborated exactly: the 69 passes were precisely the tests ordered before the killer test, meaning ~46 later tests had never executed on Windows. Fixes: the sleepy-java fixture now records `process.ppid` itself (no POSIX ps dependency on any platform), the SIGKILL-assertion is platform-adapted (Windows termination reports exit 1 with null signalCode, so no signal can be named), 8 graceful-signal tests skip on win32 with reasons (Windows cannot deliver SIGINT/SIGTERM to a child; hard-kill cleanup is covered by the SIGKILL tests), and four real product/test bugs the newly unmasked tests exposed were fixed: `fs.renameSync` EPERM when `--out` is an existing empty directory (Windows cannot rename over any directory), EPERM-prone `rmSync` cleanup after process kills (now retries, the standard Windows idiom), test view fixtures importing raw `C:\` paths instead of `file://` URLs, and a POSIX-sh-only test fixture rewritten as cross-platform Node. Historical, not current evidence: that run reported 145 pass, 0 fail, 14 skipped-with-reasons. It was not re-run on 2026-12-03 and is unverified on this upgrade.
- TLC's own stdout on Windows may contain CRLF; the parser handles both (`splitLines` tolerates `
`), and the corpus matrix explicitly verifies the "Windows line ends" variant byte-for-byte.
- statechart cli.test.ts / config-fuzz.test.ts require Java and a TLC jar. The 145-pass, 66/66 corpus, and 4000 config-fuzz rows above are historical and unverified on this upgrade. They were not re-run on 2026-12-03. A live Lean corpus was not run. On this branch, a missing Java or TLC exits 2 and writes no output directory. The command does not parse or render a graph in that case. On Windows, a missing Lean v4.34.1 exits 2 with the pin or toolchain message and writes no chart. `differential.test.ts` loads `fast-check` and skips when `TLA2TOOLS` is unset.
- One upstream github.test.ts case fakes `gh` as a POSIX shell script — skipped on Windows; the same parsing is covered in-process.
- `.cmd` shim resolution for `gh` is unnecessary in practice (Windows `gh` is `gh.exe`, resolved by CreateProcess). Users with shim-only installs (rare) should install the official CLI.
- Devin end-to-end skill loading (`devin doctor` in a consumer project) — validated for manifest shape and agent-profile acceptance in probes; a full installed-plugin smoke in a separate consumer project is the remaining integration step. Live `pstack-devin:poteto-agent` acceptance is still open: the plugin is not installed here and no API provider is available.
- `/loop` and cloud agents are unverified. This run did not measure a Devin replacement. Do not treat background subagents or a scheduled session as those features. `worktree-audit.mjs` is not local-only: it runs `gh pr list` and can `git fetch` for an `origin/*` base.
