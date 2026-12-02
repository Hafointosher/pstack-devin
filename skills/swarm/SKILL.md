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
3. Pick the worker profile from the `swarm workers` line in `.devin/rules/pstack-models.md` using the deterministic selection contract in the Subagents section of the **poteto-mode** skill. For `auto` or `inherit-parent`, use `subagent_general`. A real custom slug requires `.devin/agents/pstack-swarm-worker.md` with a matching `model:`; if that override is missing or mismatched, stop and tell the user to rerun `/pstack-devin:setup-pstack` instead of substituting another model. If the rule or line is missing, or the configured slug is the default and no exact override exists, use `pstack-devin:poteto-worker`. For a model race, name each arm's profile up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers with `run_subagent` using the step 3 profile (`pstack-swarm-worker` for a materialized custom slug, `pstack-devin:poteto-worker` for the plugin default, or `subagent_general` for an alias), `is_background: true`. Devin has no local/cloud environment switch on spawn; plugin subagent profiles load in local CLI/Desktop sessions. In a cloud session where the namespaced plugin profile is unavailable, use `subagent_general` and disclose that routing degraded to the parent model.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
