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
