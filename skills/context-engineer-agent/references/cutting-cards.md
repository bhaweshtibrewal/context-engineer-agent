# Cutting cards from a long file

The numbers (150 lines a card, a source over about 400 lines) are starting settings, not rules. Both scripts take
`--max-lines`.

## When not to split

Cutting cards costs time and adds files to keep in step. Skip it when:

- only one task reads the file;
- the file is read fewer than about three times a week;
- the file changes daily (cards would go stale faster than they save).

## The procedure

Trigger: a plan names a file over about 400 lines as input to two or more tasks, or a usage report shows one file read
whole by three or more runs.

1. **Check it is safe.** Confirm no running agent is editing the file. Record its hash (`shasum -a 256 <file>`).
2. **Map it.** List the tasks that use the file. For each, note the source line ranges it needs. Ranges every task
   needs go in one shared card.
3. **Write the cards** in the task's own `cards/` folder. Write the ranges in a file and run
   `python3 scripts/cut_cards.py <source> <ranges file> <cards dir>`, then fill each goal and done-when from the plan.
   Each card is at most 150 lines (the default) and holds:
   - goal and done-when, taken from the plan, not invented;
   - the paths to touch;
   - its source lines quoted verbatim, with source line numbers.
   Use `references/card-template.md`.
4. **Write `cards/README.md`:** an index mapping each card to its source lines and its task, shared card first.
5. **Run the coverage check:** `python3 scripts/coverage_check.py <source> <cards dir> --sha <hash>`
   (see `references/coverage-check.md`). It proves every source line is in at least one card, no
   card is over 150 lines and the source hash is unchanged. A line in no card is added to a card, never dropped.
6. **Get owner acceptance.** Nothing uses the set until the file's owner accepts it. A dropped requirement, test step
   or review is a reject.
7. **Measure the saving.** Tokens read per task before (the whole file) and after (shared card plus the task card).
   Estimate tokens as characters divided by about 4. Write both numbers in the hand-off so the saving is shown.
8. **Hand over** the card paths to whoever dispatches the agents, for each task's inputs.

If you own the file yourself, step 6 is your own look at the index and the check.

A second cut moves changed cards to `<cards folder>-before-<date and time>`, so goals filled in by hand are not lost. Copy them
back.

## Re-cut when the source changes

1. The coverage check fails on the hash. Do not use the old cards.
2. Diff the old and new source (`git diff <old>..<new> -- <file>`). List the changed line ranges.
3. Shift the ranges file for inserted or deleted lines. Re-cut only the cards that hold a changed range.
4. Re-run the coverage check with the new hash.
5. Ask the owner to accept the changed cards. Untouched cards keep their acceptance.
