# Knowledge layout: one core, task spokes, one home per fact

Agents give mixed answers when the same fact lives in three files. This layout stops that.

## The shape

- **Core:** a short file that always loads. It holds only what must work before any other file is read: safety
  rules, "never" rules, trigger words and the pointers to each spoke. Keep it small (default: under about 4,000
  characters; change to fit your context size).
- **Spokes:** one file or folder per task area (brand voice, product facts, a tool, a project). Each loads only when
  its task comes up. The core says when.
- **One home per fact:** a price, a name, a limit or a rule is written once. Everywhere else links to it.

## Precedence

Write the order of layers once, in the core. A common order, most binding first:

1. Safety and legal rules.
2. The owner's direct decisions, with their dates.
3. Team-wide rules.
4. Area spokes.
5. Task notes and briefs.

A later or narrower layer may add detail. It may not overturn a more binding layer. When two layers disagree, the
agent stops and asks. It never quietly picks one.

## Conflict list

| Fact | Home A says | Home B says | Owner | Decision | Date |
|---|---|---|---|---|---|

Every row stays open until the owner decides. The losing text then becomes a pointer, or moves to an archive.

## Steps

1. Inventory every file that holds facts or rules, with its size and how often it loads.
2. Tag each fact with its area. Mark facts that appear in more than one file.
3. Draft the core, the spokes and the precedence order.
4. Fill the conflict list. Send it to the owners.
5. Hand the approved layout to the person or agent that moves text word for word.

Who does what: you design. The librarian moves text without changing a word and proves nothing was lost.

## The steps

You design the layout. Context Librarian Agent carries out the word-for-word
splits and moves old rules to an archive.

1. List where facts and rules live today and how often each file loads.
2. Draw one small core that always loads and the spokes that load per task.
3. Give every fact one home. Every other mention becomes a pointer.
4. Write the order of precedence between layers, so an agent knows which wins.
5. List every conflict you found. Never pick a winner yourself: send each to the fact's owner.
6. For a team with no shared facts yet, start from `references/company-brain-template.md`.
