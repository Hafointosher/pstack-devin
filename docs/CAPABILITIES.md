# Devin capability mapping

This document is the expected-behavior reference for the Devin port. For each upstream Cursor behavior it records the Devin equivalent, the adaptation used, and the residual risk. It is normative but does not assert runtime verification: each row says what the implementation should do, not what a live Devin session has already proven.

| Upstream capability | Devin equivalent | How adapted | Residual risk |
|---|---|---|---|
| Custom modes `.cursor/rules/*.mdc` | Devin skills `skills/<name>/SKILL.md` with `triggers: [user]` | Invoke via `/pstack-devin:<name>` | skill namespace documented in Devin CLI reference |
| Workflows `.cursor/workflows/*.md` | Devin skills (user-triggered) | Same mechanism as modes | none identified |
| Agent `.cursor/agents/*.md` | Custom subagent profile `.devin/agents/*.md` with `model:` frontmatter | Canonical plugin profiles are `pstack-devin:poteto-*`; project overrides are unprefixed `pstack-*` | spawn-time resolution of namespaced plugin profiles not yet end-to-end verified |
| `run_subagent(model=...)` | `run_subagent(profile=...)` | Model routing encoded in profiles; setup validates and materializes project overrides | aliases must use `subagent_general`; unpinned custom profiles do not inherit the parent model |
| `inherit-parent`/`auto` parent routing | `subagent_general` | Alias entries select `subagent_general` before any override or plugin default | a read-only parent-inheriting scratch-write profile does not exist; reviewer aliases need prompt-scoped scratch limits |
| `parallel` / `serial` | Devin `is_background` + DAG admission discipline | Structured concurrency in the orchestrator | Devin does not enforce the DAG statically; doctrine discipline required |
| `devin models list` | `devin models list --format json` | Setup validates exact `model_uid` values and materializes explicit slugs before use | live catalog shape is environment-dependent; setup must fail closed when parsing fails |
| Terminal `/cursor` CLI | Devin CLI terminal | Same interactive terminal model | none identified |
| Web/cloud agents | Devin cloud sessions | Plugin subagent profiles are local-only in Devin; cloud sessions use `subagent_general` with disclosure | model diversity is lost in cloud fallback unless project-local overrides are available |
| PR / review integration | Devin Review / DeepWiki | Native Devin equivalents, no port needed | none identified |

## Reviewer write boundary

Reviewer seats are reproducing reviewers rather than purely read-only agents. They may write reproduction artifacts only inside the isolated worktree or scratch area assigned by their kickoff; they must not edit other project files, commit, or push. Devin offers `subagent_explore` for read-only research and `subagent_general` for parent-model write-capable work, but a read-only parent-inheriting scratch-write profile does not exist. Alias reviewer seats therefore use `subagent_general` plus prompt-scoped scratch limits; pinned reviewer seats use the reproducing `pstack-devin:poteto-reviewer-*` profiles.

## Setup contract

`/pstack-devin:setup-pstack` is the supported validation and materialization path. It parses exact `model_uid` values from `devin models list --format json`, writes `.devin/rules/pstack-models.md`, and generates one `.devin/agents/pstack-<role-or-seat>.md` override for each independently configurable real-slug role or seat. `inherit-parent` and `auto` entries do not get unpinned override files. Spawn-time selection is deterministic: alias first, project override second, plugin default third, with missing or mismatched explicit-slug overrides failing closed to a rerun-setup instruction.
