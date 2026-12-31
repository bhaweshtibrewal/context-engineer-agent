# Start-context study

Goal: know what every agent carries before it reads its first task file, and shrink it without losing a word.

For Claude Code, `scripts/start_context.py` does steps 2 to 5. Use this page for other tools.

## Steps
1. Pick one agent role.
2. List every file loaded automatically for that role: global instructions, project instructions, rule folders,
   memory indexes and the agent's own definition.
3. For each, record lines and characters (`wc -l -c`). Estimate tokens as characters divided by about 4. Print no file
   text.
4. Add the typical brief size for that role.
5. Rank largest first.

## Table

| File | Loaded for | Lines | Characters | Est. tokens | Needed every task? |
|---|---|---|---|---|---|
| `<path>` | every role | 410 | 32,000 | 8,000 | partly |

## Split plan per large file
- **Stays always loaded:** the rules that must fire before any file is read.
- **Moves to a part file:** everything else, word for word, grouped by task type.
- **Pointer line:** one line in the always-loaded file per part: "Before you <task>, read `<part path>`."
- **Proof:** a script that shows every original line is in exactly one place (0 missing, 0 duplicated).

## Hand-off
Send the table and the plans to the owner of the instruction files. They apply it. Measure again after.
