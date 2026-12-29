# Card template

```markdown
# Card <n>: <task name>
Source: `<path>` (sha256 `<first 12 chars>`), lines <a>-<b>, <c>-<d>
Shared card: `cards/00-shared.md` (read it first)

## Goal (from the plan)
<copied word for word from the plan>

## Done when (from the plan)
<copied word for word from the plan>

## Paths to touch
- `<path>`

## Source, verbatim
[source lines <a>-<b>]
<exact source lines, unchanged>
[source lines <c>-<d>]
<exact source lines, unchanged>
```

## Index (`cards/README.md`)

```markdown
# Cards for `<path>`
Source sha256: `<hash>` · <n> lines · cut on <date> · accepted by <owner> on <date>

| Card | Task | Source lines |
|---|---|---|
| 00-shared.md | every task | 1-40, 210-230 |
| 01-auth.md | Auth screens | 41-120 |
| 02-billing.md | Billing page | 121-209 |
```

## Rules
- At most 150 lines a card by default. Change the cap to fit your agents.
- `scripts/cut_cards.py` writes this shape for you.
- Quote, never paraphrase.
- Keep the source line numbers on every quoted block.
