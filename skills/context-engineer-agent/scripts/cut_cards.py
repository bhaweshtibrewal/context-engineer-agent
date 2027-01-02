#!/usr/bin/env python3
"""Cut verbatim task cards from a long file. Standard library only.

  cut_cards.py SOURCE RANGES_FILE OUT_DIR [--max-lines 150]

RANGES_FILE has one card per line:  card-name: 1-40, 210-230
Blank lines and lines starting with # are skipped. Name the shared card 00-shared so it sorts first.
Writes OUT_DIR/<card-name>.md with [source lines a-b] markers and OUT_DIR/README.md as the index.
Goal and done-when stay as placeholders: copy them from the plan by hand, word for word.
A card or index that is already there and would change is first moved to OUT_DIR-before-<date and time>, so goals you filled in
by hand are not lost. Nothing is written when any line of the ranges file is wrong.
It does not judge whether the ranges make sense. Run coverage_check.py after it.
Exit 0 when written, 1 when a card is over the line cap (files are still written), 2 on bad input.
"""
import argparse
import datetime
import hashlib
import pathlib
import re
import sys

LINE = re.compile(r"^\s*([A-Za-z0-9._-]+)\s*:\s*(.+)$")


def split_lines(text):
    """Lines as an editor numbers them. splitlines() would also break at a form feed or a U+2028 inside a line."""
    return text[:-1].split("\n") if text.endswith("\n") else text.split("\n")


def parse_ranges(text):
    cards, used = [], {}
    for no, raw in enumerate(text.splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m = LINE.match(raw)
        if not m:
            raise ValueError(f"ranges line {no}: expected 'name: a-b, c-d'")
        spans = []
        for part in m.group(2).split(","):
            a, _, b = part.strip().partition("-")
            if not (a.isdigit() and b.isdigit()) or int(a) > int(b):
                raise ValueError(f"ranges line {no}: bad range '{part.strip()}'")
            spans.append((int(a), int(b)))
        name = m.group(1)
        low = name.lower()  # two names that differ only in capitals are one file on many machines
        if low in used:
            raise ValueError(f"ranges line {no}: card name '{name}' is used twice (first on line {used[low]}). Put all its ranges on one line")
        if low == "readme":
            raise ValueError(f"ranges line {no}: the name README is taken by the index")
        used[low] = no
        cards.append((name, spans))
    if not cards:
        raise ValueError("the ranges file has no card, so nothing was cut")
    return cards


def put(out, name, text, backup):
    """Write a file. A different file with that name is moved to the backup folder first, never overwritten. A link that leads
    nowhere is moved too, or the card would land where it points."""
    p = out / name
    if p.exists() or p.is_symlink():
        if p.exists() and p.read_bytes() == text.encode("utf-8"):
            return False
        backup.mkdir(parents=True, exist_ok=True)
        p.replace(backup / name)
        p.write_text(text, encoding="utf-8")
        return True
    p.write_text(text, encoding="utf-8")
    return False


def cut(source, ranges_text, out_dir, max_lines=150, notes=None):
    src = pathlib.Path(source)
    lines = split_lines(src.read_text(encoding="utf-8"))
    cards = parse_ranges(ranges_text)
    for name, spans in cards:
        for a, b in spans:
            if a < 1 or b > len(lines):
                raise ValueError(f"{name}: range {a}-{b} is outside the file (1 to {len(lines)})")
    sha = hashlib.sha256(src.read_bytes()).hexdigest()
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    base = out if out.name else out.resolve()  # "." has no name of its own
    backup = base.with_name(base.name + "-before-" + datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S"))
    over, index, moved = [], [], 0
    for name, spans in cards:
        label = ", ".join(f"{a}-{b}" for a, b in spans)
        body = [f"# Card: {name}", f"Source: `{src.name}` (sha256 `{sha[:12]}`), lines {label}", "",
                "## Goal (from the plan)", "<copy word for word from the plan>", "",
                "## Done when (from the plan)", "<copy word for word from the plan>", "",
                "## Paths to touch", "- <path>", "", "## Source, verbatim"]
        for a, b in spans:
            body.append(f"[source lines {a}-{b}]")
            body.extend(lines[a - 1:b])
        text = "\n".join(body) + "\n"
        moved += put(out, f"{name}.md", text, backup)
        if len(body) > max_lines:
            over.append(f"{name}: {len(body)} lines, over the cap of {max_lines}")
        index.append(f"| {name}.md | <task> | {label} |")
    readme = [f"# Cards for `{src.name}`", f"Source sha256: `{sha}` · {len(lines)} lines · accepted by <owner> on <date>",
              "", "| Card | Task | Source lines |", "|---|---|---|"] + index
    moved += put(out, "README.md", "\n".join(readme) + "\n", backup)
    keep = {name.lower() + ".md" for name, _ in cards} | {"readme.md"}
    said = [f"moved {moved} earlier files to {backup}: copy filled-in goals back by hand"] if moved else []
    said += [f"left from an earlier cut and not in this ranges file: {p.name}" for p in sorted(out.glob("*.md")) if p.name.lower() not in keep]
    if notes is not None:
        notes += said
    return sha, over


# Self-setup: project facts from .crew/ (a flag you type wins, then the saved key, then the built-in default).
CREW_SLUG = "context-engineer-agent"
CREW_KEYS = {'card_max_lines': ('--max-lines', None)}


def _read_crew_keys(path):
    """Read `key: value` lines above the first `## ` heading of a .crew/ file. Missing file: no keys."""
    import re as _re
    keys = {}
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return keys
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = _re.match(r"^\s*(?:[-*]\s+)?([A-Za-z0-9_]+):\s*(.+?)\s*$", line)
        if m:
            keys[m.group(1).lower()] = m.group(2)
    return keys


def _with_crew_profile(argv):
    """Take out --profile PATH (default .crew/profile.md) and fill flags the user did not type from the saved keys."""
    import os as _os
    path, rest, i = _os.path.join(".crew", "profile.md"), [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--profile" and i + 1 < len(argv):
            path, i = argv[i + 1], i + 2
            continue
        if a.startswith("--profile="):
            path, i = a.split("=", 1)[1], i + 1
            continue
        rest.append(a)
        i += 1
    keys = _read_crew_keys(path)
    keys.update(_read_crew_keys(_os.path.join(_os.path.dirname(path) or ".", CREW_SLUG + ".md")))
    for key, (flag, sub) in CREW_KEYS.items():
        if key not in keys or (sub and sub not in rest) or "-h" in rest or "--help" in rest:
            continue
        if any(x == flag or x.startswith(flag + "=") for x in rest):
            continue
        rest += [flag, keys[key]]
    return rest


def main(argv=None):
    argv = _with_crew_profile(sys.argv[1:] if argv is None else list(argv))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("ranges_file")
    ap.add_argument("out_dir")
    ap.add_argument("--max-lines", type=int, default=150)
    a = ap.parse_args(argv)
    notes = []
    try:
        sha, over = cut(a.source, pathlib.Path(a.ranges_file).read_text(encoding="utf-8-sig"), a.out_dir, a.max_lines, notes)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"cards written to {a.out_dir}; source sha256 {sha}")
    for o in over + notes:
        print(o)
    print("next: python3 coverage_check.py SOURCE OUT_DIR --sha " + sha)
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
