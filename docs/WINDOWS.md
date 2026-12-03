# Windows support matrix

| Surface | Status |
|---|---|
| Pure Markdown skills (most of the 59) | Work everywhere; no runtime needed |
| Agent exec on this Windows machine | Git Bash. Agent commands stay bash |
| PowerShell and `.cmd` wrappers | Manual paste alternatives only |
| watch-pr | Node, zero dependencies. Run `node` on `watch-pr` from bash |
| worktree-audit.mjs | Node. Runs `gh pr list`. `git fetch` when the base is `origin/*`. Not local-only and not no-network |
| log.mjs | Canonical decision logger. `log.sh` is only an optional POSIX wrapper. Paths with spaces are safe |
| statechart | Node invocation from bash. If Java or TLC is missing, the command exits 2 and writes no output directory. On Windows, a missing Lean v4.34.1 exits 2 with the pin or toolchain message, prints no stack trace, and writes no chart |
| Python | Validation tooling only (`tools/`, `tests/`), not an end-user dependency |

## Windows-specific notes

- `gh` on Windows is `gh.exe`; Node's spawn resolves it through CreateProcess `.exe` suffix search, so no shell is needed. `gh` authenticated with `gh auth login` is required for watch-pr.
- TypeScript helpers run through Node type stripping (`node --disable-warning=ExperimentalWarning`); the `.cmd` wrappers pass that flag.
- watch-pr upstream tests had three Unix-isms, fixed in this port: `import.meta.dir` (Bun-only) → `import.meta.dirname`; `node -e` inline ESM needs `--input-type=module`; absolute-path ESM imports need `pathToFileURL`. One test that fakes `gh` as a POSIX shell script is skipped on Windows (in-process fake-reader tests cover the same parsing).
- CRLF line endings: helpers read/write with explicit `\n` and tolerate `\r\n` on input.

## Lean mise matrix

`skills/statechart/scripts/lean/toolchain.ts` at pstack 0.15.50 defines mise assets only for these platform keys. Windows has no platform key, so there is no mise fallback and this port does not add one. The darwin and linux fallback stays in that file. Linux and macOS mise behavior is documented here and was not measured.

| Platform key | mise asset |
|---|---|
| `darwin_aarch64` | `lean-4.34.1-darwin_aarch64.zip` |
| `darwin_x86_64` | `lean-4.34.1-darwin.zip` |
| `linux_x86_64` | `lean-4.34.1-linux.zip` |
| `linux_aarch64` | `lean-4.34.1-linux_aarch64.zip` |

Windows lookup is `LEAN_SYSROOT`, then `lean` and `lake` on `PATH`. A missing Lean v4.34.1 exits 2 with the pin or toolchain message, prints no stack trace, and writes no chart or output directory.

## Three-OS checklist

Measured on this Windows machine on 2026-12-03. Node v26.14.0. Python 3.15.2. Java, Lean, elan, and mise were not on `PATH`. `LEAN_SYSROOT`, `JAVA`, and `TLA2TOOLS` were unset. `where.exe` found no `lean`, `lake`, `java`, `mise`, or `elan`.

A Windows box is filled only from a command run on this machine, or from a fact already written on `origin/master` at `873c486`. Linux and macOS list the same checks and stay unchecked. The helper-smoke and watch-pr wall-clock seconds are the baseline. No earlier audit saved those seconds.

| Check | Windows | Linux | macOS |
|---|---|---|---|
| Helper smoke, `python tests/test_helpers.py` | [x] exit 0. 25 passed, 0 failed. Wall clock 2.052 s | [ ] not measured | [ ] not measured |
| watch-pr, `node --disable-warning=ExperimentalWarning --test` on `cli.test.ts`, `github.test.ts`, and `policy.test.ts` | [x] exit 0. 54 tests, 53 pass, 0 fail, 1 skipped. Wall clock 1.022 s. Node `duration_ms` 235.5428 | [ ] not measured | [ ] not measured |
| `statechart.ts` on one `.lean` file while Lean is absent | [x] exit 2. Toolchain message on stderr. Stdout empty. No stack trace. No chart and no output directory | [ ] not measured | [ ] not measured |
| Bash present | [x] `C:\Program Files\Git\bin\bash.exe` exists. GNU bash 5.3.20(1)-release (x86_64-pc-cygwin) | [ ] not measured | [ ] not measured |
| Agent shell when bash is on the machine | [x] Recorded fact, not a new measurement. The agent shell is Git Bash. Agent commands stay bash. PowerShell and `.cmd` are manual-paste alternatives | [ ] not measured | [ ] not measured |
| Plugin cache | [x] Windows path is `%APPDATA%\devin\cli\plugins_cache`. The directory exists. This run did not install the plugin and did not create the directory | [ ] not measured | [ ] not measured |
| Lean mise fallback | [x] No Windows platform key. This port adds no mise asset. The matrix above is the recorded fact | [ ] not measured | [ ] not measured |
| `python tools/validate_repo.py` | [x] exit 0. skills=59, principles=24, playbooks=22, agents=8. errors=0, warnings=0, files-with-host-leftovers=0 | [ ] not measured | [ ] not measured |

### Windows command log

`python tests/test_helpers.py` exited 0 in 2.052 s. The last line was `25 passed, 0 failed`.

`node --disable-warning=ExperimentalWarning --test skills/poteto-mode/scripts/watch-pr/cli.test.ts skills/poteto-mode/scripts/watch-pr/github.test.ts skills/poteto-mode/scripts/watch-pr/policy.test.ts` exited 0 in 1.022 s. The reporter printed `tests 54`, `pass 53`, `fail 0`, `skipped 1`. The skip text is `POSIX shell shim; gh on Windows is gh.exe, parsing covered by in-process tests`. Node printed `duration_ms 235.5428`.

`node --disable-warning=ExperimentalWarning skills/statechart/scripts/statechart.ts skills/statechart/scripts/test/lean-corpus/Clean/Clean.lean main --out %TEMP%\pstack-os-checklist-lean-out` exited 2 in 1.016 s. Stderr was `Cannot find Lean v4.34.1.` and `Install elan (https://github.com/leanprover/elan) or set LEAN_SYSROOT.` Stdout was empty. `%TEMP%\pstack-os-checklist-lean-out` was not created. `skills/statechart/scripts/test/lean-corpus/Clean/main-proof` was not created.

`C:\Program Files\Git\bin\bash.exe --version` exited 0 and printed `GNU bash, version 5.3.20(1)-release (x86_64-pc-cygwin)`. `Get-Command bash` also resolves `bash.exe` under WindowsApps. That PATH entry is a different file. This run did not measure Devin's exec shell again.

`Test-Path` of `%APPDATA%\devin\cli\plugins_cache` was true, and the item is a directory.
