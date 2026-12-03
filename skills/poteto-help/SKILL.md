---
name: poteto-help
description: Guides users through pstack setup, /pstack-devin:poteto-mode, and picking the skill, playbook, or principle for a task. Type /pstack-devin:poteto-help with a question.
triggers:
  - user
---

# Poteto help

Answer the user's question about pstack, hand them a prompt they can send, and link the file the answer came from. For a help question, don't start the work. The user asked how, and a pstack run spends real tokens, so let them send the prompt.

A message that asks for work, such as "use pstack to fix this bug", is not a help question. Read [`poteto-mode`](../poteto-mode/SKILL.md), do the work under it, and mention once that each new task starts with `/pstack-devin:poteto-mode`.

This file maps questions to the skills and guide pages that hold the answers. Those files own the details. Read the file you route to before you quote it. When `docs/upstream/guide/` disagrees with this Devin port, follow this port. The links here point into the installed plugin, which the user may not be able to open, so give the user the file's public copy: `https://github.com/cursor/plugins/blob/main/pstack/` followed by its path. That public copy is the upstream Cursor tree. Devin answers use `/pstack-devin:<skill>`.

## Find out what they need

Infer the need from the message and the conversation. A named situation, such as "which skill reviews a PR?", goes straight to its section. If the need is still unclear, call `ask_user_question` with these options (`multi_select: false`), then answer only the section they pick:

- Get set up
- Start a task with `/pstack-devin:poteto-mode`
- Pick a skill for a situation
- Fix a run that went wrong
- Make pstack my own

Check the state that changes the answer, and mention it only when it does:

- No `.devin/rules/pstack-models.md` means `/pstack-devin:setup-pstack` hasn't run for this user, so every role uses its default model.
- No `verify-*` skill or other app harness in the project means agents have no scripted way to drive the app. Mention `/pstack-devin:create-verification-skill` when the question is about proving a change works.
- No formal verification skill in the project means no property is checked past what tests reach. Mention `/pstack-devin:create-formal-verification-skill` when the question is about a race, an invariant, or another case tests rarely hit. When one exists and the code it covers changed after the commit it records as last in sync, mention `/pstack-devin:maintain-formal-verification-skill` if the question touches that code.

When the model rule is missing and it matters, ask whether the user wants to pick a model for each role and a reasoning budget now. It matters when the user is new, the question is about setup or cost, or the answer depends on which models run. Ask at most once per chat. If the need is also unclear, ask both questions together. Offer two choices:

- Now: give them `/pstack-devin:setup-pstack` to type, and answer their question too.
- Later: answer their question, and add one line saying every role keeps its default model until they run `/pstack-devin:setup-pstack`.

## Get set up

1. Tell the user the install command is `devin plugins install Hafointosher/pstack-devin`. `devin plugins` also has `list`, `info`, `update`, `remove`, and `prune`. Do not run the install yourself.
2. Run [`/pstack-devin:setup-pstack`](../setup-pstack/SKILL.md). It asks for a reasoning budget, maps a model to each role, and writes a rule. The rule applies to new chats. Then it offers once each to generate a verification skill and a formal verification skill for the project, unless the project already has one.
3. Start a real task with `/pstack-devin:poteto-mode`, a goal, and a check that can pass or fail.

Installing changes nothing until the user invokes a skill. Only `/pstack-devin:setup-pstack` loads from the user's words. The [README](../../README.md) and [guide page 1](../../docs/upstream/guide/01-setup.md) have the details. The pages under `docs/upstream/guide/` are the upstream Cursor guide. Quote them as upstream. On Devin, invoke skills as `/pstack-devin:<skill>`. Offer to word their first prompt with them, per [`references/prompting.md`](references/prompting.md).

If cost is the worry, say where the tokens go and how to spend fewer. pstack spends extra tokens on subagents and review panels. Rerun `/pstack-devin:setup-pstack` and pick a smaller budget or cheaper models. A role set to `auto` or `inherit-parent` runs on the chat's model, which saves tokens when the chat runs on Auto or a cheaper model. A shorter panel list runs fewer subagents, one for each entry. Save `/pstack-devin:poteto-mode` for work that needs rigor.

Upstream also installs in Claude Code. That host's commands are a quotation, not Devin commands: `/plugin marketplace add cursor/plugins`, then `/plugin install pstack@cursor-plugins`, with a `pstack:` prefix such as `/pstack:poteto-mode`. The [Claude Code adapter](../../docs/upstream/harness/claude-code.md) maps those names. A step that needs a Cursor-only feature, such as Bugbot or Automations, is skipped with a one-line note.

This is the Devin-native port: workflow skills spawn Devin subagents through `run_subagent` with profiles prefixed `pstack-devin:`. See `docs/CAPABILITIES.md`. A loop command and cloud agents are unverified on this host.

## Start a task with `/pstack-devin:poteto-mode`

`/pstack-devin:poteto-mode` matches the task to a playbook, copies the playbook's steps into the todo list, and runs the other skills as the steps need them. A good prompt states the goal and how to tell it's done. It doesn't list skills, because a hand-written sequence tends to drop or reorder steps the playbook would keep. Read [`references/prompting.md`](references/prompting.md) before you help word one. [Guide page 2](../../docs/upstream/guide/02-poteto-mode.md) has examples.

On Devin the invocation applies to that turn. Start each new task with `/pstack-devin:poteto-mode`.

Mid-chat, "new task" makes the mode match a fresh playbook. `/pstack-devin:poteto-mode` spawns its playbook subagents with `run_subagent` and `profile: "pstack-devin:poteto-agent"`. To get the same style from a subagent of your own, use that same profile. `subagent_explore` and `subagent_general` stay bare. Project overrides under `.devin/agents/` stay `pstack-*`.

## Pick a skill

The default answer is `/pstack-devin:poteto-mode`, which runs most of the others when its steps need them. Name a skill directly when the user wants more or less of something than the playbook gives. Read the skill before you recommend it, and give one example prompt.

| The user wants to | Skill |
|---|---|
| Do any non-trivial task with rigor | [`/pstack-devin:poteto-mode`](../poteto-mode/SKILL.md) |
| Check that the agent understood their goal and the problem before it starts | [`/pstack-devin:in-your-own-words`](../in-your-own-words/SKILL.md) |
| Get a prompt rewritten deeper, not bigger, before sending it: what a top professional would add, their raw material and methods, and an outside check. It returns the prompt and doesn't do the task | [`/pstack-devin:sharpen`](../sharpen/SKILL.md) |
| Learn the expert words for what they're building, including words borrowed from neighboring fields, with every cited source checked, and get their description rewritten with them | [`/pstack-devin:reframe`](../reframe/SKILL.md) |
| Know how code works now, or where new code should live | [`/pstack-devin:how`](../how/SKILL.md) |
| Know why code is shaped this way, or where a number came from | [`/pstack-devin:why`](../why/SKILL.md) |
| Understand a change or subsystem, explained plainly | [`/pstack-devin:teach`](../teach/SKILL.md) |
| Catch up on their own recent work on a topic | [`/pstack-devin:recall`](../recall/SKILL.md) |
| Catch up on what changed in this chat since their last message, in plain words and small visuals, with every item waiting on them listed and decidable from the reply alone | [`/pstack-devin:ketchup`](../ketchup/SKILL.md) |
| Catch up like `/pstack-devin:ketchup`, in a short subtitled video of slides, with the waiting calls as text under it | [`/pstack-devin:ketchup-video`](../ketchup-video/SKILL.md) |
| Know what a small diff could break outside itself | [`/pstack-devin:blast-radius`](../blast-radius/SKILL.md) |
| Settle types and module shape before code that crosses a function boundary | [`/pstack-devin:architect`](../architect/SKILL.md) |
| Get several attempts at one brief, merged into the best one | [`/pstack-devin:arena`](../arena/SKILL.md) |
| Run parallel checks over slices, or race workers | [`/pstack-devin:swarm`](../swarm/SKILL.md) |
| Have different models review a diff and try to break it | [`/pstack-devin:interrogate`](../interrogate/SKILL.md) |
| Fix a bug test-first when a cheap local test exists | [`/pstack-devin:tdd`](../tdd/SKILL.md) |
| Apply TypeScript rules to `.ts` or `.tsx` work | [`/pstack-devin:typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| Strip comments before review, using a reviewer that didn't write them | [`/pstack-devin:no-comments`](../no-comments/SKILL.md) |
| Clean AI tells out of prose | [`/pstack-devin:unslop`](../unslop/SKILL.md) |
| Write docs, an RFC, a README, a PR description, or a commit message to a standard | [`/pstack-devin:technical-writing`](../technical-writing/SKILL.md) |
| Hear the last reply again in plain words | [`/pstack-devin:bro`](../bro/SKILL.md) |
| Give agents a scripted way to drive the app and prove behavior | [`/pstack-devin:create-verification-skill`](../create-verification-skill/SKILL.md) |
| Bring a verification skill and its feature map back in line with the app | [`/pstack-devin:maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| Formally verify a race, invariant, or other property that tests rarely reach | [`/pstack-devin:create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| Bring a formal verification back in line after the code it covers changed, and learn whether a failure is drift or a bug | [`/pstack-devin:maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| Show a PM or designer what the user sees as a chart checked by a TLA+ model, with the shortest path to each state that breaks a rule | [`/pstack-devin:statechart`](../statechart/SKILL.md) |
| Vet a performance number before reporting or acting on it | [`/pstack-devin:benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| Run a large or cross-cutting change, or one to review after stepping away | [`/pstack-devin:figure-it-out`](../figure-it-out/SKILL.md) |
| Keep a decision log during a run, and review it afterward | [`/pstack-devin:show-me-your-work`](../show-me-your-work/SKILL.md) |
| Pick a model for each role and a reasoning budget | [`/pstack-devin:setup-pstack`](../setup-pstack/SKILL.md) |
| Turn their own working habits into a personal mode skill | [`/pstack-devin:automate-me`](../automate-me/SKILL.md) |
| Turn what a finished task taught into skill edits | [`/pstack-devin:reflect`](../reflect/SKILL.md) |
| Stop agents from repeating the same mistakes in this repo | [`/pstack-devin:correct`](../correct/SKILL.md) |
| Build a page whose buttons wake a Grok Bot over a webhook | [`/pstack-devin:make-bot-ui`](../make-bot-ui/SKILL.md) |
| Find their way around pstack | `/pstack-devin:poteto-help` |

If a skill directory next to this one is missing from the table, read its frontmatter and route by its description. The `principle-*` directories are covered under principles below.

Close calls:

- `/pstack-devin:how` explains what the code does. `/pstack-devin:why` explains the reasons. `/pstack-devin:teach` runs one or both and explains the result plainly.
- `/pstack-devin:arena` gives every worker the same brief and merges the best parts. `/pstack-devin:swarm` splits work into slices or a race and returns one report.
- `/pstack-devin:interrogate` reviews the diff. `/pstack-devin:blast-radius` looks for breakage outside the diff and proves the one fact that makes the change safe.
- `/pstack-devin:recall` rebuilds context from logs the user names, or from this conversation. `/pstack-devin:ketchup` covers only this chat since the user's last message. Resuming one specific chat or branch is the Session pickup playbook.
- `/pstack-devin:figure-it-out` designs one rigorous run. The Autonomous run playbook drives one task to a finish condition.

Not on this host:

- Cursor's deslop command and its UI drivers are not here. Use an **unslop** pass for prose. Browser and desktop tools are not guaranteed. When the project has a verification skill, follow its launch, doctor, drive, evidence, and cleanup.
- A loop command and a skill-authoring command are not here. Do not call either. Author a skill by writing `.devin/skills/<name>/SKILL.md`. A wake inside this session is an in-session poll. A loop command and cloud agents are unverified.
- pstack has no orchestrate skill. If the slash menu shows one, another plugin provides it.

## Playbooks and principles

Playbooks are step lists inside `/pstack-devin:poteto-mode`, not skills, so they have no slash command. Inside `/pstack-devin:poteto-mode`, describing the task picks one, and these phrases name one directly:

- "babysit this pr" or "check on pr 123" runs Babysit. It drives the PR to merge-ready and stops there. It doesn't merge unless the user asks to merge, land, or ship.
- "land the stack" runs Shipping.
- "take over this branch" runs Session pickup.
- "pause safely" runs Pause safely.
- "full autopilot on this queue" runs Autopilot-full. "autopilot, don't merge" runs Autopilot-stack.
- "run the eval playbook" runs Eval.

Without `/pstack-devin:poteto-mode`, a phrase such as "babysit this pr" is not this playbook. The Playbooks section of [`poteto-mode`](../poteto-mode/SKILL.md) lists every playbook. [Guide page 6](../../docs/upstream/guide/06-verify-and-ship.md) covers opening, babysitting, and landing a PR.

pstack has no planning skill. For work that spans phases or stacked PRs, asking `/pstack-devin:poteto-mode` for a plan runs the [Multi-phase plan playbook](../poteto-mode/playbooks/multi-phase-plan.md), which writes the plan and doesn't implement it. For a design question, the Prototype playbook or `/pstack-devin:architect` settles it in code first.

Principles are one-rule skills that `/pstack-devin:poteto-mode` reads and cites in its replies. The user rarely invokes one. They steer with the names instead, as in "apply prove it works. show me the real output." Typing `/pstack-devin:principle-<name>` still loads one on demand. [Guide page 8](../../docs/upstream/guide/08-principles.md) lists them.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| The mode stopped applying after a few turns | Start each task with `/pstack-devin:poteto-mode`. |
| A question got treated as the next step of the last task | Say "new task", or say the turn doesn't need the mode. |
| A new model choice had no effect | The rule from `/pstack-devin:setup-pstack` applies to new chats. Start one. |
| Runs cost more than expected | See the cost paragraph under Get set up. |
| A skill didn't load on its own | Only `/pstack-devin:setup-pstack` loads from the user's words. The others load when the user types them or when `/pstack-devin:poteto-mode` runs them, and it doesn't run every skill. |
| Parallel agents overwrote each other | Give each agent its own worktree. Cloud agents are unverified on this host. |
| An overnight run moved but finished nothing | the wake loop needs a check that can pass or fail, not a duration. See [guide page 7](../../docs/upstream/guide/07-overnight.md). |
| The reply claims success from a green build | Ask for the real command, flow, stored value, or profile. That's the prove-it-works principle. |

For a run that drifts, [`references/prompting.md`](references/prompting.md) has one-line steers. [Guide page 10](../../docs/upstream/guide/10-recipes-and-pitfalls.md) has more pitfalls and the recipes worth copying.

## Make pstack my own

- [`/pstack-devin:automate-me`](../automate-me/SKILL.md) drafts a personal mode skill from logs the user names, or from this conversation, to use alongside `/pstack-devin:poteto-mode`.
- [`/pstack-devin:reflect`](../reflect/SKILL.md) after a session turns its lessons into skill edits the user approves.
- `/pstack-devin:poteto-mode write a skill for <workflow>` runs the authoring playbook. The eval playbook tests a skill change blind.
- Fix a misbehaving skill in its own PR, not inside the feature work where it went wrong.

[Guide page 9](../../docs/upstream/guide/09-make-it-yours.md) covers each of these.

## Reply

Lead with the answer. Give at most one example prompt in a code block, adapted from [`references/recipes.md`](references/recipes.md) when one fits, then the link to that file. Keep it short unless the user asked for the whole map.
