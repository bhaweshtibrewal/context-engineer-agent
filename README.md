<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Context Engineer Agent: See what your coding agent loads before you type a word and what to move out. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Context Engineer: give your coding agent only what it needs to know

AI agent skill for any AI assistant or agent.

<h3>See what your coding agent loads before you type a word and what to move out.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.5" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/context-engineer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of start_context.py on an invented project: about 4,500 tokens load before the first word, 4,011 of them from one CLAUDE.md marked move." width="100%"></picture></p>

</div>

**Context Engineer Agent** is a free, open-source AI agent skill. It shows what your coding agent loads before you type, with keep, move or fix for each file. It also cuts long specs into task cards that quote the source line for line. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Faults nobody sees while working</h3>

<img align="right" src="assets/row-1.svg" alt="Faults nobody sees while working: quoted from the worked example" width="470">

It finds imports that point nowhere, files that never load and lines you pay for twice.

<br clear="all">

<h3>One section to move first</h3>

<img align="right" src="assets/row-2.svg" alt="One section to move first: quoted from the worked example" width="470">

It names the section, the new file and when that file loads. The words stay the same.

<br clear="all">

<h3>A long spec, cut into cards</h3>

<img align="right" src="assets/row-3.svg" alt="A long spec, cut into cards: a captured run" width="470">

Each card is a named list of line ranges with the exact words of the spec.

<br clear="all">

<h3>No line gets lost</h3>

<img align="right" src="assets/row-4.svg" alt="No line gets lost: a captured run" width="470">

A card set that forgot a section is caught, with the lines that are missing.

<br clear="all">

**What it won't do:** splitting one memory file into a short loader plus parts (use the [Context Librarian Agent](https://github.com/bhaweshtibrewal/context-librarian-agent)) or rewording rules that cause mistakes (use the [AI Performance Coach Agent](https://github.com/bhaweshtibrewal/ai-performance-coach-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

The skill makes sure your agent carries only what its task needs. It:

1. **Lists everything that loads before you type**, by size, with keep, move or fix for each (`scripts/start_context.py`).
2. **Finds silent faults**: memory notes past the loading limit, broken imports, an `AGENTS.md` that never loads, skill
   descriptions that are dropped and repeated lines.
3. Says where each section goes: a rule for one kind of file, a skill or a card. Every word is kept.
4. Cuts long specs into task cards of at most 150 lines that quote the source verbatim (`scripts/cut_cards.py`).
5. Proves with a script that every line is in a card and nothing changed (`scripts/coverage_check.py`).
6. Designs where each fact lives, with one home per fact. Conflicts are listed for you to decide.
7. Plans which tool servers to keep, park or load per project, with the way back.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/context-engineer-agent
cd context-engineer-agent/examples/start/acme
python3 ../../../skills/context-engineer-agent/scripts/start_context.py --home ../settings | head -11
cd "$(git rev-parse --show-toplevel)/examples"
python3 ../skills/context-engineer-agent/scripts/cut_cards.py SPEC.md ranges-short.txt cards-short
python3 ../skills/context-engineer-agent/scripts/coverage_check.py SPEC.md cards-short
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/context-engineer-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only context-engineer-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get the list and the faults first, before any question. Then the skill reads `.crew/profile.md` (shared by every crew member) and
`.crew/context-engineer-agent.md` if they exist and asks at most 2 short questions with defaults: who says yes to changes in instruction
files and the card length. Skip any question, or say "reconfigure" later. No secrets are stored, only environment variable
names.

## How it works

1. The skill is one folder: `skills/context-engineer-agent/SKILL.md` plus 8 reference files that load only when a step needs them and 2 standard-library scripts.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown and three small Python scripts (standard library, no network): no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- **Keep every word.** Move or quote, never shorten or reword. Too long means split.
- Never edit an instruction file without a yes to the exact change.
- Never drop a requirement, a test step or a review.
- Never print the settings of a tool server, only its name.
- Two files disagree: show both lines and ask. Never pick a winner.
- Never invent a number. Tokens are estimated at 4 characters each. `/context` in a session shows the real total.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "What does my agent load before I type?"
- "Our CLAUDE.md is too long."
- "My AI assistant forgets rules that are in my memory file. Why?"
- "AGENTS.md is ignored. Why?"
- "This spec is read whole by four agent runs. Split it."
- "Trim the tool servers nobody uses."

## Example prompts

```text
Show me what loads at the start of this project and what to fix first.
Move the database section out of CLAUDE.md word for word and show both totals.
Cut cards for docs/billing-spec.md. Three tasks need different parts of it.
Two files say different things about refunds. Find every such pair and ask me.
```

</details>

<details>
<summary><b>What it does not do</b></summary>

## What the script does not do

`start_context.py` follows one coding agent's loading rules (see Requirements), reads only and changes nothing. It cannot see built-in instructions,
plugins or servers connected on the web: `/context` shows the real total. Tokens are estimated at 4 characters each.

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Context Engineer Agent is one folder in the open Agent Skills format (`skills/context-engineer-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/context-engineer-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install context-engineer-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/context-engineer-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only context-engineer-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/context-engineer-agent
mkdir -p ~/.agents/skills && cp -R context-engineer-agent/skills/context-engineer-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Context Engineer Agent?

Context Engineer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It cuts long files into verbatim task cards with a coverage check and plans splits of always-loaded agent context.

### Does Context Engineer Agent work with my AI assistant?

Yes. Context Engineer Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Context Engineer Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Context Engineer Agent installed?

Run `npx skills add bhaweshtibrewal/context-engineer-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Context Engineer Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install context-engineer-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/context-engineer-agent
/plugin install context-engineer-agent@context-engineer-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/context-engineer-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/context-engineer-agent
cp -R context-engineer-agent/skills/context-engineer-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/context-engineer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/context-engineer-agent/SKILL.md          the workflow (Agent Skills format)
skills/context-engineer-agent/references/playbooks, templates and checklists
skills/context-engineer-agent/scripts/   the scripts the skill runs
tests/                            plain-assert tests (python3 tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py   # the tests: standard library only, no network
pip install skills-ref && agentskills validate skills/context-engineer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Requirements

Its script reads `AGENTS.md` and one coding agent's instruction layout today: Claude Code format (`CLAUDE.md`, `.claude/rules`). Other layouts are not tested.

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/context-engineer-agent/issues/new?template=agent-got-it-wrong.yml&agent=Context%20Engineer%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/context-engineer-agent/edit/main/skills/context-engineer-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Context Engineer Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
