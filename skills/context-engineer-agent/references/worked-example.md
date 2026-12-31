# Worked examples

## A founder's start context

Invented: Acme Forms, one founder. The project is in `examples/start` of the repository. Copy the folder somewhere else first,
because the script also reads the folders above it.

```text
$ cd start/acme && python3 <skill>/scripts/start_context.py --home ../settings
BEFORE YOU TYPE: about 4,496 tokens of your own text, in 4 places. Every call carries it again.
  tokens  lines  decision  what
   4,011    218  move      ./CLAUDE.md [project]
                   2,409 tokens in "Database changes"
                   1,333 tokens in "Support replies"
                   220 tokens in "Commands"
     402     42  keep      ./docs/house-style.md (imported by ./CLAUDE.md) [import]
      46      5  keep      ~settings/CLAUDE.md [yours, every project]
      37         keep      2 skill descriptions [skills]
Loads only when needed: 1 rules with paths
Tool servers: 2 (design, tracker). Only their tool names and instructions load at the start, except design, set to load in full. Switch off what you do not use in /mcp

FIX FIRST
1. ./CLAUDE.md imports @docs/api-rules.md, which does not exist
2. ./AGENTS.md does not load, because a CLAUDE.md exists. Import it there with @AGENTS.md or delete one of the two
3. 2 identical lines in ./CLAUDE.md and ~settings/CLAUDE.md: keep them in one place

MOVE, word for word: text for one kind of file into .claude/rules/<name>.md with a paths: line, a procedure into a skill. Imports do not save anything, because they load too.

NOT SEEN: built-in instructions, plugins and servers connected on the web. /context shows the real total.
```

What the agent answers:

1. "Your own text is about 4,496 tokens before you type. `CLAUDE.md` is 4,011 of it and 218 lines long, over the 200-line target."
2. "One fault matters today: `docs/api-rules.md` does not exist, so your API rules have never loaded. Where is that file?"
3. "Move `Database changes` first: 2,409 tokens that only count when a migration is open. New file
   `.claude/rules/database.md`, with `paths: migrations/**`, word for word. `CLAUDE.md` keeps one line about it."

After the yes the script runs again. `CLAUDE.md` is about 1,600 tokens and the rule shows under "Loads only when needed".

What it does not say: that 4,496 tokens are too many. A short start with the right rules is worth its price.

## Cards for a 620-line spec at Company A

Invented company, invented numbers. It shows one cut from trigger to accepted cards.

### Trigger

The plan gives `docs/billing-spec.md` (620 lines, 41,000 characters) to three builder tasks: invoices, refunds and
the admin screen. Each would read it whole.

### Map

| Task | Lines it needs |
|---|---|
| every task | 1-55 (glossary, rules), 600-620 (open questions) |
| invoices | 56-260 |
| refunds | 261-390 |
| admin screen | 391-599 |

Invoices needs 205 lines, over the 150 default. It splits into 01-invoices-create (56-170) and 02-invoices-send
(171-260).

### Cut and check

```text
$ cat tasks/billing/ranges.txt
00-shared: 1-55, 600-620
01-invoices-create: 56-170
02-invoices-send: 171-260
03-refunds: 261-390
04-admin: 391-599

$ python3 scripts/cut_cards.py docs/billing-spec.md tasks/billing/ranges.txt tasks/billing/cards
cards written to tasks/billing/cards; source sha256 9c1e...
04-admin: 223 lines, over the cap of 150
```

The admin card was split into 04-admin-list (391-490) and 05-admin-detail (491-599). Re-cut, then:

```text
$ python3 scripts/coverage_check.py docs/billing-spec.md tasks/billing/cards --sha 9c1e...
OK: 620 lines covered, hash unchanged
```

### Saving

- Before: each of 3 tasks reads 41,000 characters, about 10,250 tokens each, 30,750 in all.
- After: shared card about 5,300 characters plus one task card about 7,500 characters, about 3,200 tokens per run.
  The 5 task cards in all: about 16,000 tokens.
- Saving: about 48 percent per plan run, more when a task is retried.

### Acceptance

The spec owner read the index and the coverage output and accepted the set. The card paths went to the dispatcher
and the brief writer.
