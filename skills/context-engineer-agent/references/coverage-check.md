# Coverage check

A card set is only safe if no source line was lost. `scripts/coverage_check.py` proves it. Python standard library
only.

## Run it

```bash
python3 scripts/coverage_check.py docs/spec.md tasks/auth/cards --sha <sha256 recorded at the cut> --max-lines 150
```

It checks four things:

1. The source hash is unchanged since the cut.
2. Every non-blank source line sits in at least one card.
3. Every `[source lines a-b]` block is quoted verbatim. A paraphrased line fails.
4. No card is over the line cap.

Output is `OK: <n> lines covered, hash unchanged` or one line per problem. Exit code 0 is safe, 1 is a problem.

## Cut the cards with a script too

Hand-copying ranges is where lines get lost. Write a ranges file and let `scripts/cut_cards.py` copy the lines:

```text
# tasks/auth/ranges.txt
00-shared: 1-40, 210-230
01-auth: 41-120
02-billing: 121-209
```

```bash
python3 scripts/cut_cards.py docs/spec.md tasks/auth/ranges.txt tasks/auth/cards
```

It writes each card with its markers and the `README.md` index, prints the source hash and the coverage command to
run next. Fill each card's goal and done-when from the plan by hand, word for word.

Attach the coverage output to the hand-off. A failing line is added to a card, never dropped.
