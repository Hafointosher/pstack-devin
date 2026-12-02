---
name: setup-pstack
description: "Use for \"setup-pstack\", \"setup pstack\", \"set up pstack\", \"generate my profiles\", \"configure my models\", or when a pstack session reports missing model slugs or missing project agents. Optional: configures the pstack model routing contract for this project — validates model slugs, writes .devin/rules/pstack-models.md, and materializes per-role and per-seat .devin/agents/ overrides on explicit confirmation."
triggers:
  - user
---

# Setup pstack

pstack ships pinned defaults for quality. This skill validates and materializes the project's routing contract: setup-time validation first, deterministic spawn-time selection second. It never edits plugin profiles in place, never substitutes a model silently, and never treats `inherit-parent`/`auto` as an unpinned custom profile.

## 1. Confirm the real model slugs

Run `devin models list --format json` in the project and parse the JSON. Treat a slug as detected only when an entry's `model_uid` exactly equals it. If the payload nests model entries under keys such as `families`, recursively collect every object with a string `model_uid`; do not match labels, aliases, family names, or human-readable text. If the JSON shape has no usable `model_uid` values, stop and ask the user to paste the JSON or a corrected slug list. If the command fails, stop and report the failure.

The shipped defaults are `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, `claude-opus-5-5-xhigh-fast`, `claude-opus-5-5-low-fast`, and `gemini-4-neon-xhigh`. Note which are missing. If `claude-opus-5-5-xhigh-fast` is missing, note `claude-opus-5-5-high-fast` as a possible explicit user choice, not an automatic replacement.

## 2. Check for an existing configuration

Read `.devin/rules/pstack-models.md` and list `.devin/agents/`. Report what exists. Treat old generated names such as `pstack-agent`, `pstack-worker`, `pstack-runner-*`, and `pstack-reviewer-*` as retired inputs: report them, but do not silently reuse them as the current per-role mapping. If any exist, tell the user they may remove them manually; do not delete them without explicit confirmation.

## 3. Default-slug substitution with explicit consent

If every default slug is detected, go to step 4.

If any default slug is missing, do not silently use another model. For each missing slug, propose one detected same-family slug if one exists, or `inherit-parent` otherwise. Family prefixes: `claude-fable-*`, `claude-*`, `gemini-*`, after dropping a leading `cursor-`; longest match wins. Show the mapping, explain that setup will write exactly the accepted slugs into the rule and materialize matching project overrides, and wait for explicit user confirmation. A rejected substitution leaves the entry `inherit-parent`.

## 4. Ask the user's budget

Ask once, with concrete meaning:

- **large**: the shipped posture. Opus 5.5 xhigh for code and prose, Opus 5.5 high for mechanical and panel work, Fable high and Gemini xhigh in the panel.
- **medium**: same roles at high. All Opus and Fable seats run high; Gemini stays xhigh.
- **small**: judgment and prose work drops to low. Mechanical and panel seats stay high.

Default to **large** when the user does not care. Hierarchical reasoning levels (low/medium/high/xhigh) are model-variant slugs, not effort overrides in this port.

## 5. Write the model rule

Write `.devin/rules/pstack-models.md` in exactly this shape, replacing `<XHIGH>`, `<HIGH>`, `<LOW>`, `<FABLE>`, and `<GEMINI>` with the validated slugs or `inherit-parent`, then adjusting levels for the chosen budget. Keep the comments — spawn-time routing depends on the documented alias semantics.

```markdown
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (use the `subagent_general` profile, which inherits the parent model). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: <XHIGH>
bug-fix: <XHIGH>
perf-issue: <XHIGH>
hillclimb: <XHIGH>
judgment and prose: <XHIGH>
arena runners: <FABLE>, <HIGH>, <GEMINI>
arena cross-judge pool: <HIGH>, <GEMINI>
swarm workers: <HIGH>
interrogate reviewers: <FABLE>, <HIGH>, <GEMINI>
```

`feature, refactoring` is one line: the feature and refactoring playbooks both read it. `bug-fix`, `perf-issue`, and `hillclimb` have their own lines so the user can route each separately. For **medium**, replace `<XHIGH>` with `<HIGH>` throughout. For **small**, also use `<LOW>` for `judgment and prose`.

Offer one-sentence examples after writing: routing `hillclimb` to `inherit-parent`, or sending `judgment and prose` to a cheaper validated slug.

## 6. Generate project agent profiles on confirmation

Explain that Devin selects subagent profiles, not per-call models, so each real custom slug needs an exact project profile. Ask: **Generate per-role and per-seat profiles under `.devin/agents/` now?** Wait for confirmation. If the user declines or the line already uses a default slug with no custom behavior needed, still write the rule; spawn-time routing then uses the plugin defaults.

On confirmation, write exactly one profile per independently configurable role or seat whose value is a real slug. Do not collapse distinct roles into a shared profile. `inherit-parent` and `auto` entries do not get project override files: those aliases resolve directly to `subagent_general` because unpinned custom profiles do not inherit the parent model.

| Rule role or seat | Override file | Behavioral source |
|---|---|---|
| `feature, refactoring` | `.devin/agents/pstack-feature-refactoring.md` | `agents/poteto-agent.md` |
| `bug-fix` | `.devin/agents/pstack-bug-fix.md` | `agents/poteto-agent.md` |
| `perf-issue` | `.devin/agents/pstack-perf-issue.md` | `agents/poteto-agent.md` |
| `hillclimb` | `.devin/agents/pstack-hillclimb.md` | `agents/poteto-agent.md` |
| `judgment and prose` | `.devin/agents/pstack-judgment-prose.md` | `agents/poteto-agent.md` |
| `swarm workers` | `.devin/agents/pstack-swarm-worker.md` | `agents/poteto-worker.md` |
| `arena runners` entry N | `.devin/agents/pstack-arena-runner-N.md` | positional runner template |
| `arena cross-judge pool` entry N | `.devin/agents/pstack-arena-cross-judge-N.md` | reproducing reviewer template |
| `interrogate reviewers` entry N | `.devin/agents/pstack-interrogate-reviewer-N.md` | reproducing reviewer template |

For each file:

1. Copy the behavioral body from the matching plugin profile template. For panel positions beyond the three shipped templates, reuse the generic runner or reviewer body and update its heading.
2. Set frontmatter `name` to the unprefixed override name (`pstack-feature-refactoring`, `pstack-bug-fix`, `pstack-perf-issue`, `pstack-hillclimb`, `pstack-judgment-prose`, `pstack-swarm-worker`, `pstack-arena-runner-N`, `pstack-arena-cross-judge-N`, or `pstack-interrogate-reviewer-N`).
3. Set frontmatter `model` to exactly the validated slug in that role or seat's rule entry. Do not use the name of another model that merely looks compatible.
4. Keep reviewer bodies reproducing: they may write only in the isolated worktree or scratch area their kickoff assigns, never other project files.

Validate the materialization before finishing: every real slug has its expected file, every file's `model:` exactly matches the rule entry, and no alias entry has an override file. If a later read finds a missing or mismatched override, spawn-time routing must stop and tell the user to rerun this skill rather than choosing another model. If setup itself cannot write a needed file, report the exact path and leave the rule unchanged or clearly mark that seat `inherit-parent` only with user consent.

## 7. Report

Summarize the validated model slugs, the exact rule path, each generated override path, every `inherit-parent`/`auto` alias, and any missing or rejected substitutions. Remind the user that profile changes apply to newly spawned subagents, not necessarily to ones already running.

## 8. Optional: verification skills

`/pstack-devin:poteto-mode` has a standing bar: claims backed by a runnable command must be verified. For most projects that is enough.

Offer `/pstack-devin:create-verification-skill` when the project already has serious verification infrastructure, its own specialized tooling, or the user asks for one. Offer `/pstack-devin:create-formal-verification-skill` only when formal methods are present or the user asks. Do not offer either for a small project with a lean test setup.

## 9. Optional: project skills

Offer `/pstack-devin:create-project-skills` when the project has installable skills the user wants, especially skills that use shell commands. There is no need to duplicate standard hooks, standard verification, or behavior already covered by the plugin's principles and workflow skills.
