# Changelog

All notable changes to Context engineer are listed here. Versions follow semantic versioning.

## v0.5.5

- Fixed: `coverage_check.py` said OK when text was added to the end of the last quoted line, so a card with "300 days" passed for
  a source with "30". The last line must match to its end now. Each quote is checked at its own marker.
- Fixed: both card scripts counted a form feed or another rare separator inside a line as a new line, so a card could quote the
  wrong lines. Line numbers are now the ones your editor shows.
- Fixed: `cut_cards.py` stopped with an unclear error when the cards folder was the folder you are in.
- Fixed: `start_context.py` listed package names (`@scope/package`), code paths (`@/lib/button`) and existing folders as broken
  imports. It also read imports inside an indented code block.
- Fixed: a skill description with an empty line in it was counted only up to that line, so a text past the limit looked fine.
- Fixed: two folders above the project had the same name in the list, so lines repeated in both files were not found.
- Fixed: a `.mcp.json` that holds a list ended in a crash. It is named as not read now.

## v0.5.4

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.3

- The page has a new title: "Context Engineer: give your coding agent only what it needs to know". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.2

- Fixed: the crew's hub refused v0.5.1, because `SKILL.md` showed an empty HTML comment. The same advice stands there in words now.

## v0.5.1

- Fixed: `cut_cards.py` wrote through a link that led nowhere, so a card could land outside the output folder. Such a link is moved to the dated backup folder now and the card is written in its place.

## v0.5.0

- New: `scripts/start_context.py` lists what Claude Code loads before you type, by size, with keep, move or fix for each. It finds
  memory notes past the loading limit, broken imports, an `AGENTS.md` that never loads, dropped skill descriptions and repeated
  lines. Tests and an invented project included.
- Changed: that study is now the first thing the agent does. Card cutting moved to `references/cutting-cards.md`.
- Fixed: a card name used on two lines of the ranges file let the second card overwrite the first and still ended as fine. It is
  an error now and nothing is written.
- Fixed: cutting again overwrote goals you had filled in by hand. Changed cards are moved to a dated folder first.
- Fixed: a wrong range left half of the cards written. All ranges are checked before anything is written.
- Fixed: `coverage_check.py` said "OK: 0 lines covered" for an empty source, and an empty ranges file "cut" no card and ended as
  fine. Both are errors now.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `context-engineer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
