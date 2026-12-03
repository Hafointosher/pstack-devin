---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget. Detects your available models and writes an always-applied rule that overrides the skill defaults. Use for /pstack-devin:setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

Write `.devin/rules/pstack-models.md`, a project-local always-on Devin rule that sets pstack's model per role, and optionally generate project-local `.devin/agents/` profile overrides after explicit user confirmation. Never write outside the project without confirmation, never edit plugin files in place.

Project overrides keep the names `pstack-agent`, `pstack-worker`, `pstack-runner-1`, `pstack-reviewer-1`, and the other numbered seats. Those names stay project overrides. Do not rename them to plugin ids. Plugin profiles shipped under `agents/` spawn as `pstack-devin:<name>`. `subagent_explore` and `subagent_general` stay bare. Reviewers (`pstack-devin:poteto-reviewer-opus` and `pstack-devin:poteto-reviewer-gemini`, and their project overrides) are project-read-only and scratch-write. They write repro artifacts in the scratch area the kickoff assigns. They are not fully read-only. A role value of `inherit-parent` or `auto` selects `subagent_general` when no project override file exists for that seat. Fallback order when a slug or profile is unavailable: project override → plugin pinned default → nearest validated same-family slug → `agent.subagent_model` → `subagent_general`. Disclose every fallback.

## Steps

### 1. Detect available models

Run `devin models list --format json` and read the model `uid` values. That is the dependable source. If the command fails, ask the user to paste the slugs they have access to. Never write a real slug you have not confirmed is available. The aliases `inherit-parent` and `auto` are always valid even though they are not detected slugs.

### 2. Load current state

The default role-to-model mapping is the rule shape shown in step 5 below. If `.devin/rules/pstack-models.md` already exists, read it and treat its `# budget` line and its role values as the current choices. Otherwise start from those defaults. A line whose role is not in step 5, such as `hardest tasks`, `architect runners`, `reflect tooling`, or `why investigators`, is from a retired role. Drop it.

Older defaults put another Gemini model, then `gemini-4-neon-high`, in the panel seat. So in any rule, a `gemini-4-neon-high` entry, or a `gemini-4-*` entry other than `gemini-4-neon-*`, in a panel role (`arena runners`, `arena cross-judge pool`, `interrogate reviewers`) is an old default. Each one becomes `gemini-4-neon-xhigh`. A Gemini 4 Neon entry at any other level is the user's choice and stays. Tell the user which entries you replaced.

A rule without the `# defaults: 3` line comes from an older setup. That setup wrote a line for every role, so some of its values are old defaults, not choices. Before step 3, replace these values:

- An `arena cross-judge pool` list of exactly one `claude-fable-*` entry, one `claude-opus-*` entry, and one `gemini-*` entry, in any order, takes the role's step 5 list. Fable and Opus are one vendor, so the Fable entry could judge only where the Opus entry also could.
- A `# budget: unlimited` line becomes `large`, because no role runs above `xhigh`.
- If the rule has no `# defaults: 2` line either, an old slug is one that matches `grok-*`. An old slug in `feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, or `swarm workers` takes the role's step 5 default. In a panel role (`arena runners`, `arena cross-judge pool`, `interrogate reviewers`), a list of exactly one `claude-opus-*` entry and one old slug, in either order, takes the role's step 5 list. In any other list, each old slug becomes `claude-opus-5-5-high-fast`.

Every other value is the user's choice and stays, including an old slug in any other role and every `inherit-parent` or `auto` value. Tell the user which values you replaced.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Prefer a direct question in your reply over free text. Offer these three options with these exact labels, and name the current budget when the rule records one. With no rule, say that `large` matches the skill defaults.

- `large — xhigh reasoning`
- `medium — high reasoning`
- `small — medium reasoning`

**(b) Apply it.** Build the working table from the skill defaults, and on a re-run keep any role you changed by family, list, or alias (`inherit-parent`, `auto`). Families are the ones Phase A of the **arena** skill defines, so Fable is its own family. Each role has a target effort, which is its default's effort moved by the budget. `large` keeps it, `medium` lowers it one step, and `small` lowers it two steps, on the ladder `xhigh` > `high` > `medium` > `low`. No role runs above `xhigh` except the SWE-2.1 code, prose, and judgment roles at `large`. A target at the bottom of the ladder stays there. Most defaults are at `xhigh`, and each budget label names where those land. Set the effort token of every real slug in the role, panel entries included, to the role's target. The effort token is the last token, or the one before a trailing `fast`. If the result is not a detected slug, use the same family's detected slug with the highest effort at or below the target, else mark the role as needing a choice. `inherit-parent` and `auto` do not change. So `medium` turns `claude-opus-5-5-xhigh-fast` into `claude-opus-5-5-high-fast` and `claude-opus-5-5-high-fast` into `claude-opus-5-5-medium-fast`, and `small` turns them into `claude-opus-5-5-medium-fast` and `claude-opus-5-5-low-fast`. Opus 5.5 always runs its `-fast` slug, so every Opus 5.5 value ends in `-fast`. Fable 5.2 and Gemini have no fast slug, so never write one. Gemini 4 Neon slugs run from `low` to `xhigh` with no `max` or `fast` slug, so its seat runs at `gemini-4-neon-xhigh`, its top slug. A Gemini 4 Neon entry in a panel role takes its own target, `xhigh` moved by the budget, so `large` keeps `gemini-4-neon-xhigh`, `medium` writes `gemini-4-neon-high`, and `small` writes `gemini-4-neon-medium`. For the SWE-2.1 roles only (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, and `judgment and prose`), `large` stays `swe-2-1-max`, `medium` writes `swe-2-1-xhigh`, and `small` writes `swe-2-1-high`.

**(c) Show the roles and confirm.** Show every role with its model, marking any real slug not in the detected set as needing a choice. Also list each line step 2 dropped. Ask whether to accept as-is or change specific roles, offering the detected models at `xhigh` or below plus `inherit-parent` and `auto` (both mean: this role runs on the parent chat model, which is how Auto users stay on Auto) as the options. Prefer a direct question in your reply over free text. For panel roles (arena runners, interrogate reviewers) the value is a list, and one subagent runs per entry, alias entries included, so the list length sets the count. `arena cross-judge pool` is also a list, but Arena runs one judge. It tries only values from a vendor other than the parent's, in list order, so order it by preference. Fable and the other Claude models are one vendor. An `inherit-parent` or `auto` value never judges. `swarm workers` is the default model for every worker unless a race or comparison assigns another model per arm.

### 4. Validate

Every real slug written must be in the detected set and at `xhigh` or below. `swe-2-1-max` is allowed on the SWE-2.1 roles at `large`. `inherit-parent` and `auto` always pass. If a chosen real slug is not available, stop and ask again.

### 5. Write the rule

Write `.devin/rules/pstack-models.md` with `trigger: always_on` in its frontmatter, the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels poteto-mode uses. Overwrite the whole file so re-runs stay idempotent. Shape:

```
---
description: pstack per-role model choices (overrides skill defaults)
trigger: always_on
---
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (use the `subagent_general` profile, which inherits the parent model). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: swe-2-1-max
bug-fix: swe-2-1-max
perf-issue: swe-2-1-max
hillclimb: swe-2-1-max
judgment and prose: swe-2-1-max
arena runners: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh
swarm workers: claude-opus-5-5-high-fast
interrogate reviewers: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
```

### 6. Generate profile overrides (offer, then write on yes)

Devin spawns subagents by profile, not by per-call model, so the rule alone cannot change what a pinned plugin profile runs. Offer once: "generate project-local profiles in `.devin/agents/` so these choices take effect mechanically?" On yes, write one profile per role group, copying the behavioral instructions from the plugin's `agents/` files and setting only the `model:` frontmatter to the validated value:

- `pstack-agent` — the code/judgment roles (`feature, refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `judgment and prose`); body copied from the plugin's `poteto-agent`.
- `pstack-worker` — the `swarm workers` role; body copied from `poteto-worker`.
- `pstack-runner-1`, `pstack-runner-2`, `pstack-runner-3` — the panel seats in list order (`arena runners` and `interrogate reviewers` share the order); bodies copied from `poteto-runner-fable`/`poteto-runner-opus`/`poteto-runner-gemini` respectively. Fewer entries than seats means fewer seats run; write only as many as the list holds.
- `pstack-reviewer-1`, `pstack-reviewer-2` — the cross-judge/reviewer seats in list order; bodies copied from the reviewer profiles. Keep them project-read-only and scratch-write: repro artifacts go in the assigned scratch area, and they are not fully read-only. A seat whose value is `inherit-parent` or `auto` gets no `model:` frontmatter line at all, so the profile runs on the parent model.

Never write a profile whose `model:` slug failed validation in step 4. Never overwrite a `.devin/agents/pstack-*.md` file the user edited by hand without saying so first; compare with what this skill would generate and report the drift instead. Plugin files are never edited.

### 7. Confirm

Tell the user the rule was written, which profiles were generated or why none were, and that both apply to new sessions. Re-running this skill updates them.

### 8. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /pstack-devin:create-verification-skill." On yes, invoke `/pstack-devin:create-verification-skill` (resolves wherever pstack is installed: workspace, user, or plugin). On no, move on without pushing.

### 9. Offer a formal verification skill (optional)

Check whether the project already has a formal verification skill (a project skill that runs a model checker, a proof, or another verifier against the code). If not, offer once: "want a formal verification skill, so agents can prove a key property of your code holds in every case in scope, not only the cases tests reach? I can generate one with /pstack-devin:create-formal-verification-skill." On yes, invoke `/pstack-devin:create-formal-verification-skill` (resolves wherever pstack is installed: workspace, user, or plugin). On no, move on without pushing.
