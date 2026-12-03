# Model routing architecture

Upstream Cursor spawns subagents with a per-call `model` argument. Devin's `run_subagent` selects a **profile**, not a model. This port therefore encodes routing in custom subagent profiles, each pinned to an upstream default model:

| Profile | Model | Role |
|---|---|---|
| poteto-agent | claude-opus-5-5-xhigh-fast | code/prose/judgment delegates |
| poteto-worker | claude-opus-5-5-high-fast | mechanical swarm workers + verification |
| poteto-runner-fable | claude-fable-5-2-high | panel seat |
| poteto-runner-opus | claude-opus-5-5-high-fast | panel seat |
| poteto-runner-gemini | gemini-4-neon-xhigh | panel seat |
| poteto-reviewer-opus | claude-opus-5-5-high-fast | project-read-only, scratch-write reviewer |
| poteto-reviewer-gemini | gemini-4-neon-xhigh | project-read-only, scratch-write reviewer |
| comment-sicko | (unpinned) | comment reviewer |

Spawn a plugin profile as `pstack-devin:<name>` (`pstack-devin:poteto-agent`, `pstack-devin:poteto-worker`, `pstack-devin:poteto-runner-fable`, `pstack-devin:poteto-runner-opus`, `pstack-devin:poteto-runner-gemini`, `pstack-devin:poteto-reviewer-opus`, `pstack-devin:poteto-reviewer-gemini`, `pstack-devin:comment-sicko`). The `name:` field in `agents/*.md` stays bare. `subagent_explore` and `subagent_general` stay bare. Project overrides under `.devin/agents/` stay `pstack-agent`, `pstack-worker`, `pstack-runner-1`, `pstack-reviewer-1`, and the other numbered seats. Do not rename those to plugin ids. Reviewers are project-read-only and scratch-write. They write repro artifacts in the scratch area the kickoff assigns. They are not fully read-only. A role value of `inherit-parent` or `auto` selects `subagent_general` when no project override file exists for that seat.

The default pins are the high-fidelity, high-cost upstream posture. `/pstack-devin:setup-pstack` is the cost-control mechanism: it validates slugs against `devin models list --format json`, takes the user's budget (`large`/`medium`/`small`), writes `.devin/rules/pstack-models.md`, and with explicit confirmation generates project-local `.devin/agents/` overrides. Plugin files are never edited in place.

Fallback order when a slug or profile is unavailable: project override → plugin pinned default → nearest validated same-family slug → `agent.subagent_model` → `subagent_general`. Disclose every fallback.

Known imperfect edge: a read-only subagent at exactly the parent's model. `subagent_explore` is read-only but uses the router default, not the parent model; `subagent_general` inherits the parent but is write-capable. Choose per task and disclose.
