---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /pstack-devin:swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
triggers:
  - user
---

# Swarm

## Start

Open a todolist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker model from the `swarm workers` line in `.devin/rules/pstack-models.md`. If the rule or that line is missing, use `claude-opus-5-5-high-fast`. For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. Validate the slug with `devin models list --format json` before spawning; if it is missing, use the default and say so, and if the default is missing too, use the closest valid slug of the same family. For a model race, name each arm's model up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers with `run_subagent` (profile `pstack-devin:poteto-worker`, or the project override `pstack-worker` when `.devin/agents/pstack-worker.md` exists, or `subagent_general` for `auto`/`inherit-parent`), `is_background: true`, and the step 3 model as encoded in the profile. Devin has no local/cloud environment switch on this spawn call. Whether a cloud session can load `pstack-devin:poteto-worker` is unverified. If the profile fails to start, fall back to `subagent_general` and disclose it. Fallback order when a slug or profile is unavailable: project override → plugin pinned default → nearest validated same-family slug → `agent.subagent_model` → `subagent_general`. Disclose every fallback.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
