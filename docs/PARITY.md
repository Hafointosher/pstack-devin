# Upstream parity map

All 59 upstream skills and 22 poteto-mode playbooks are present under their original names (Devin namespaces invocations as `/pstack-devin:<name>`). Inventory verified by `tools/validate_repo.py`.

## Transformation classes applied

1. **Frontmatter** (all skills): `disable-model-invocation: true` → `triggers: [user]`; `icon`/`color` dropped (Devin ignores them).
2. **Slash references**: `/skill` → `/pstack-devin:skill` for pstack skills.
3. **Model config path**: `~/.cursor/rules/pstack-models.mdc` → `.devin/rules/pstack-models.md`.
4. **Subagent mechanics**: Cursor `Task`/`subagent_type`/`generalPurpose`/`environment:"cloud"` → Devin `run_subagent` + named profiles (see docs/MODELS.md).
5. **Cursor-only features**: UI drivers and a mode that stays on are unavailable. `/loop` and cloud agents are unverified. History mining reads only logs the user names, or the current conversation.
6. **Helper ports**: watch-pr (Bun+commander → zero-dep Node), `log.mjs` is the canonical decision logger and `log.sh` is only an optional POSIX wrapper that execs it, worktree-audit.sh → worktree-audit.mjs, bootstrap.ts removed entirely. The orphan `skills/poteto-mode/scripts/bun.lock` is deleted. Nothing referenced it.
7. **Dormant**: `automations/benny/` copied as reference, not active.

## Files intentionally absent vs upstream

- `watch-pr` `package.json`/`bun.lock`/`bootstrap.ts` — no dependencies remain to install. There is no `bun.lock` left in the tree.
- `watch-pr` `types.compile.ts` compile-time type assertions — dropped with the Bun/typecheck harness; runtime behavior is covered by the node:test suite (54 tests, 53 pass, 1 POSIX skip on the 2026-12-03 run).
- worktree-audit transcript scan — there is no transcript tool. Recency is not evidence. Destructive deletion needs one user confirmation of the exact path list. The script runs `gh pr list` and can `git fetch` when the base is `origin/*`. It is not local-only.
- `plugin.json` (Cursor format) — replaced by `.devin-plugin/plugin.json`.
- Root-level Cursor marketplace metadata.

## Source provenance

`worktree-audit.mjs` and the statechart `kill.ts`/Windows hardening derive from `hoangnb24/pstack-codex` (itself an MIT adaptation of upstream); everything else derives from upstream cursor/plugins pstack commit `eb55343ae3a4756eb49fee9367d1e870992414b4`, pstack 0.15.50. On 2026-12-02 that pstack tree matched cursor/plugins main at `398a4386fc`. The pin is the pstack commit, not main.
