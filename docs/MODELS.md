# Model routing architecture

Upstream Cursor spawns subagents with a per-call `model` argument. Devin's `run_subagent` selects a **profile**, not a model. This port therefore encodes routing in custom subagent profiles. Plugin profiles are canonical only in their namespaced form, `pstack-devin:poteto-*`. Project overrides are unprefixed `pstack-*` files under `.devin/agents/`.

## Canonical plugin defaults

| Canonical plugin profile | Model | Role |
|---|---|---|
| `pstack-devin:poteto-agent` | `claude-opus-5-5-xhigh-fast` | code/prose/judgment delegates |
| `pstack-devin:poteto-worker` | `claude-opus-5-5-high-fast` | mechanical swarm workers + verification |
| `pstack-devin:poteto-runner-fable` | `claude-fable-5-2-high` | generation panel seat |
| `pstack-devin:poteto-runner-opus` | `claude-opus-5-5-high-fast` | generation panel seat |
| `pstack-devin:poteto-runner-gemini` | `gemini-4-neon-xhigh` | generation panel seat |
| `pstack-devin:poteto-reviewer-fable` | `claude-fable-5-2-high` | reproducing reviewer seat |
| `pstack-devin:poteto-reviewer-opus` | `claude-opus-5-5-high-fast` | reproducing reviewer seat |
| `pstack-devin:poteto-reviewer-gemini` | `gemini-4-neon-xhigh` | reproducing reviewer seat |
| `pstack-devin:comment-sicko` | (unpinned) | comment reviewer |

The default pins are the high-fidelity, high-cost upstream posture. `/pstack-devin:setup-pstack` is the cost-control mechanism: it validates real slugs against the `model_uid` values in `devin models list --format json`, takes the user's budget (`large`/`medium`/`small`), writes `.devin/rules/pstack-models.md`, and with explicit confirmation materializes project-local `.devin/agents/` overrides. Plugin files are never edited in place.

## Project override materialization

Setup writes one override for each independently configurable role or seat whose value is a real slug. It does not collapse distinct roles into one shared profile. The expected names are:

| Rule role or seat | Project override profile | Behavioral source |
|---|---|---|
| `feature, refactoring` | `pstack-feature-refactoring` | `poteto-agent` |
| `bug-fix` | `pstack-bug-fix` | `poteto-agent` |
| `perf-issue` | `pstack-perf-issue` | `poteto-agent` |
| `hillclimb` | `pstack-hillclimb` | `poteto-agent` |
| `judgment and prose` | `pstack-judgment-prose` | `poteto-agent` |
| `swarm workers` | `pstack-swarm-worker` | `poteto-worker` |
| `arena runners` entry N | `pstack-arena-runner-N` | positional runner template |
| `arena cross-judge pool` entry N | `pstack-arena-cross-judge-N` | reproducing reviewer template |
| `interrogate reviewers` entry N | `pstack-interrogate-reviewer-N` | reproducing reviewer template |

A real slug in an override's `model:` frontmatter must exactly equal the slug in the rule. `inherit-parent` and `auto` entries do not get project override files: those aliases resolve directly to `subagent_general`, because Devin unpinned custom profiles do not inherit the parent model. Older generated names such as `pstack-agent`, `pstack-worker`, `pstack-runner-*`, and `pstack-reviewer-*` are retired inputs, not the canonical mapping; setup reports them instead of silently reusing them.

## Deterministic spawn-time selection

For each role or seat, select the profile in this order: alias first, project override second, plugin default third.

1. `inherit-parent` or `auto` → `subagent_general`. This is the only parent-model profile for write-capable work, and it beats every project override or plugin profile.
2. A real configured slug → the exact project override for that role or seat when it exists and its `model:` matches the rule.
3. A real configured slug whose override is missing or mismatched → stop and instruct the user to rerun `/pstack-devin:setup-pstack` and generate profiles. Do not substitute another model at spawn time.
4. No rule line, or a configured slug exactly equal to the plugin default with no exact project override → the canonical `pstack-devin:poteto-*` plugin default.
5. Cloud session or unavailable namespaced plugin profile → `subagent_general`, with disclosure that routing degraded to the parent model because plugin subagents are local-only in Devin.

Every degraded selection is disclosed. There is no runtime same-family substitution, no hidden router fallback, and no serial downgrade path.

## Reviewer write boundary

Reviewer seats are reproducing reviewers, not purely read-only agents. They may write reproduction artifacts only inside the isolated worktree or scratch area assigned by their kickoff; they must not edit other project files, commit, or push. Devin has `subagent_explore` for read-only research and `subagent_general` for parent-model write-capable work, but a read-only parent-inheriting scratch-write profile does not exist. Alias reviewer seats therefore use `subagent_general` plus prompt-scoped scratch limits, while pinned seats use the reproducing reviewer profiles above.
