# Worked example: cards for a 620-line spec at Company A

Invented company, invented numbers. It shows one cut from trigger to accepted cards.

## Trigger

The plan gives `docs/billing-spec.md` (620 lines, 41,000 characters) to three builder tasks: invoices, refunds and
the admin screen. Each would read it whole.

## Map

| Task | Lines it needs |
|---|---|
| every task | 1-55 (glossary, rules), 600-620 (open questions) |
| invoices | 56-260 |
| refunds | 261-410 |
| admin screen | 411-599 |

Invoices needs 205 lines, over the 150 default. It splits into 01-invoices-create (56-170) and 02-invoices-send
(171-260).

## Cut and check

```text
$ cat tasks/billing/ranges.txt
00-shared: 1-55, 600-620
01-invoices-create: 56-170
02-invoices-send: 171-260
03-refunds: 261-410
04-admin: 411-599

$ python3 scripts/cut_cards.py docs/billing-spec.md tasks/billing/ranges.txt tasks/billing/cards
cards written to tasks/billing/cards; source sha256 9c1e...
04-admin: 202 lines, over the cap of 150
```

The admin card was split into 04-admin-list (411-500) and 05-admin-detail (501-599). Re-cut, then:

```text
$ python3 scripts/coverage_check.py docs/billing-spec.md tasks/billing/cards --sha 9c1e...
OK: 620 lines covered, hash unchanged
```

## Saving

- Before: each of 3 tasks reads 41,000 characters, about 10,250 tokens each, 30,750 in all.
- After: shared card about 5,300 characters plus one task card about 9,000 characters, about 3,600 tokens per run.
  The 5 task cards in all: about 18,000 tokens.
- Saving: about 41 percent per plan run, more when a task is retried.

## Acceptance

The spec owner read the index and the coverage output and accepted the set. The card paths went to the dispatcher
and the brief writer.
