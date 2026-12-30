<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Context Engineer Agent: Cut long files into verbatim task cards and split agent context. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Context Engineer Agent: AI agent skill for Claude, ChatGPT and Gemini

<h3>Give each agent only its slice of a long spec, quoted word for word.</h3>

Works in Claude Code, ChatGPT, Gemini, Codex, Cursor and GitHub Copilot.

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.3.0" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/context-engineer-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of cut_cards.py and coverage_check.py: a card set that forgot one section is caught, then a full set passes." width="100%"></picture></p>

</div>

**Context Engineer Agent** is a free, open-source AI agent skill. It cuts long files into verbatim task cards with a coverage check and plans splits of always-loaded agent context. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Every card is a verbatim quote</h3>

<img align="right" src="assets/row-1.svg" alt="Every card is a verbatim quote: quoted from the worked example" width="470">

Each card marks the source lines it holds, so an agent reads the exact words and never a summary.

<br clear="all">

<h3>You choose the ranges</h3>

<img align="right" src="assets/row-2.svg" alt="You choose the ranges: a captured run" width="470">

Each card is a named list of line ranges. A shared card sorts first, so everyone reads the common rules first.

<br clear="all">

<h3>It passes only when nothing is missing</h3>

<img align="right" src="assets/row-3.svg" alt="It passes only when nothing is missing: a captured run" width="470">

Every non-blank source line must sit in a card and no card may be over the line cap.

<br clear="all">

**What it won't do:** splitting one memory file into a short loader plus parts (use the [Context Librarian Agent](https://github.com/bhaweshtibrewal/context-librarian-agent)) or rewording rules that cause mistakes (use the [AI Performance Coach Agent](https://github.com/bhaweshtibrewal/ai-performance-coach-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

The skill turns your coding agent into a context engineer for multi-agent work. It:

1. Cuts long plans, specs and instruction files into task cards of at most 150 lines that quote the source verbatim.
2. Writes an index and proves coverage with a script: every line in a card, the source hash unchanged.
3. Gets the file owner's acceptance before any agent uses the cards.
4. Studies what fills each agent's starting context and proposes split plans that keep every word.
5. Measures tokens per task before and after, so the saving is shown, not assumed.
6. Re-cuts only the touched cards when the source changes, and says when not to split at all.
7. Proposes test-command templates that cut repeated work.
8. Designs the knowledge layout: one small core, task spokes, one home per fact, a precedence order and a conflict
   list that owners decide. Ships a blank shared-facts template.
9. Plans which tool servers to keep, park or load per project, with restore steps, to shrink the starting context.

Two standard-library scripts ship with it: `cut_cards.py` writes cards from a ranges file and `coverage_check.py`
proves every line is in a card, quoted verbatim, under the line cap. The caps (150 lines a card, 40 tool calls) are
defaults you can change.

The references folder holds the card template, how to run both scripts, the start-context study method, the knowledge
layout, the blank shared-facts template, the tool server trim and a worked example.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/context-engineer-agent
cd context-engineer-agent/examples
python3 ../skills/context-engineer-agent/scripts/cut_cards.py SPEC.md ranges-short.txt cards-short
python3 ../skills/context-engineer-agent/scripts/coverage_check.py SPEC.md cards-short
python3 ../skills/context-engineer-agent/scripts/cut_cards.py SPEC.md ranges.txt cards
python3 ../skills/context-engineer-agent/scripts/coverage_check.py SPEC.md cards
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/context-engineer-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add context-engineer -- npx -y bhaweshtibrewal-crew --only context-engineer-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

On first use in a project the skill sets itself up. It reads `.crew/profile.md` (shared by every crew member) and
`.crew/context-engineer-agent.md`, or detects what it can from your project and asks at most 5 short questions with suggested
defaults. It measures what loads in every session and lists large source documents, then asks which ones to cut into cards. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/context-engineer-agent/SKILL.md` plus 7 reference files that load only when a step needs them and 2 standard-library scripts.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is plain Markdown plus two small Python scripts: no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- **Keep the source whole.** Never shorten, reword or delete a source file. A card quotes it. If a file is too
  big, split it into parts that together hold every word.
- Never change a decision or drop a requirement, test step or review in a card.
- Never write cards for a file another agent is editing right now.
- Never edit always-loaded instruction files yourself. Propose a split plan; a human applies it.
- Never put a card set into use before the file's owner accepts it.
- Print sizes and line counts, never file text, in studies.
- Never invent facts, numbers or quotes.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Cut cards for this 900-line spec. Three agents each need a different part of it."
- "This spec is read whole by four agent runs a week. Split it."
- "What makes up the context our agents start with?"
- "Propose a test-command template so builders stop running the whole suite."
- "Our CLAUDE.md is too long. Split it without losing a word."
- "The prompt is too big for the context window."

## Example prompts

```text
Cut task cards from docs/plan.md for the five builder tasks listed in docs/PLAN-tasks.md.
Study what our agents load before their first task and propose a split plan that keeps every word.
Write a test-command template so builders run only the tests for files they touched.
Our AGENTS.md is 900 lines. Propose a split plan and show the tokens saved per task.
Our agents load 25 tool servers at start. Plan which to keep, park or load per project, with restore steps.
Design a core and spoke layout for our rules so every fact has one home, and list the conflicts for owners.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Context Engineer Agent is one folder in the open Agent Skills format (`skills/context-engineer-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install context-engineer-agent@bhaweshtibrewal` or copy `skills/context-engineer-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/context-engineer-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/context-engineer-agent
mkdir -p ~/.agents/skills && cp -R context-engineer-agent/skills/context-engineer-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Context Engineer Agent?

Context Engineer Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It cuts long files into verbatim task cards with a coverage check and plans splits of always-loaded agent context.

### Is Context Engineer Agent a Claude skill?

Yes. Context Engineer Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Context Engineer Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Context Engineer Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/context-engineer-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Context Engineer Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Context Engineer Agent installed?

Run `npx skills add bhaweshtibrewal/context-engineer-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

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
cp -R context-engineer-agent/skills/context-engineer-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/context-engineer-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/context-engineer-agent/SKILL.md          the workflow (Agent Skills format)
skills/context-engineer-agent/references/playbooks, templates and checklists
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
pip install skills-ref && agentskills validate skills/context-engineer-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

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
