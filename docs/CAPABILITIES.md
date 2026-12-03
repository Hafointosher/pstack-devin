# Capability matrix

Legend: **Ported** = works as upstream · **Adapted** = works, mechanism changed · **Degraded** = partial · **Unavailable** = cannot work on this host.

## Core orchestration

| Feature | Status | Notes |
|---|---|---|
| poteto-mode + 22 playbooks | Adapted | subagent spawning via Devin `run_subagent` profiles |
| 24 principle skills | Ported | pure doctrine, frontmatter converted to Devin format |
| worker.md contract | Ported | unchanged, shipped verbatim |
| Explicit-only invocation | Adapted | `disable-model-invocation` → `triggers: [user]` |
| poteto-agent persona | Adapted | Spawn as `pstack-devin:poteto-agent`. Parent path is authoritative. Windows cache fallback is `%APPDATA%\devin\cli\plugins_cache`. Linux and macOS cache paths are not measured |
| comment-sicko persona | Ported | Spawn as `pstack-devin:comment-sicko` |

## Model routing

| Feature | Status | Notes |
|---|---|---|
| Per-role models | Adapted | Devin has no per-spawn model argument; encoded in pinned profiles |
| Upstream default slugs | Ported | `claude-opus-5-5-xhigh-fast`, `claude-opus-5-5-high-fast`, `claude-fable-5-2-high`, `gemini-4-neon-xhigh` validated in Devin catalog |
| setup-pstack budget config | Adapted | writes `.devin/rules/pstack-models.md` (project-local, `trigger: always_on`) instead of `~/.cursor/rules/*.mdc`; validates against `devin models list --format json` |
| `inherit-parent`/`auto` | Adapted | `subagent_general` for write-capable; read-only exact-parent-model has no perfect equivalent |
| Panel diversity (arena/interrogate) | Ported | pinned runner/reviewer profiles per vendor seat |

## Helpers

| Feature | Status | Notes |
|---|---|---|
| watch-pr | Ported | zero-dependency Node port; commander replaced by local shim; 53/54 upstream tests pass on Windows (1 POSIX-only skip) |
| worktree-audit | Adapted | Node `.mjs`. Runs `gh pr list` and can `git fetch` for an `origin/*` base. Not local-only. `deletionAuthorized: false`. No transcript scan |
| show-me-your-work logging | Ported | `log.mjs` is canonical. `log.sh` is only an optional POSIX wrapper |
| statechart | Adapted | no auto-install. Missing Java or TLC exits 2 and writes no output directory. It does not render a graph in that case. Lean 4 charts are in the tree for v4.34.1. On Windows a missing Lean toolchain exits 2 and writes no chart. A live Lean corpus was not run and is unverified. Linux and macOS mise fallback is documented, not measured |

## Degraded / Unavailable

| Feature | Status | Notes |
|---|---|---|
| Cursor UI and prose drivers | Unavailable | Use an unslop pass for prose. Browser and desktop tools are not guaranteed. A project verification skill uses launch, doctor, drive, evidence, and cleanup |
| `/loop` | Unverified | No measured Devin replacement. Do not treat a scheduled session as the adaptation |
| Cursor transcripts | Unavailable | History mining reads only logs the user names, or the current conversation |
| A mode that stays on | Unavailable | Start each task with `/pstack-devin:poteto-mode` |
| Cloud agents | Unverified | Not measured on this host. Do not treat background subagents as that feature |
| Benny automation | Degraded | shipped as dormant reference in `automations/benny/`, not a live automation |
