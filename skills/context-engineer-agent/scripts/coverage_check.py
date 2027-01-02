#!/usr/bin/env python3
"""Prove a card set lost no source line. Standard library only.

  coverage_check.py SOURCE CARDS_DIR [--sha SHA256] [--max-lines 150]

Checks: the source hash is unchanged (when --sha is given), every non-blank source line sits in at least one card,
every [source lines a-b] block is quoted verbatim and no card is over the line cap.
Exit 0 when the set is safe, 1 when any problem is found, 2 on bad input.
"""
import argparse
import hashlib
import pathlib
import re
import sys

MARK = re.compile(r"^\[source lines (\d+)-(\d+)\]$", re.M)


def split_lines(text):
    """Lines as an editor numbers them. splitlines() would also break at a form feed or a U+2028 inside a line."""
    return text[:-1].split("\n") if text.endswith("\n") else text.split("\n")


def check(source, cards_dir, sha=None, max_lines=150):
    src, cards = pathlib.Path(source), pathlib.Path(cards_dir)
    lines = split_lines(src.read_text(encoding="utf-8"))
    if not any(line.strip() for line in lines):
        raise ValueError(f"{src.name} has no text, so there is nothing to check")
    if not cards.is_dir() or not [c for c in cards.glob("*.md") if c.name != "README.md"]:
        raise ValueError(f"no card found in {cards}")
    covered, problems = set(), []
    if sha and hashlib.sha256(src.read_bytes()).hexdigest() != sha:
        problems.append("source changed since the cut (hash differs)")
    for card in sorted(cards.glob("*.md")):
        if card.name == "README.md":
            continue
        text = card.read_text(encoding="utf-8")
        n = len(split_lines(text))
        if n > max_lines:
            problems.append(f"{card.name}: {n} lines, over the cap of {max_lines}")
        for m in MARK.finditer(text):
            a, b = int(m[1]), int(m[2])
            if not 1 <= a <= b <= len(lines):
                problems.append(f"{card.name}: range {a}-{b} is outside 1..{len(lines)}")
                continue
            block = "\n" + "\n".join(lines[a - 1:b])
            end = m.end() + len(block)  # the last line must end here too, or "300" would pass for "30"
            if not text.startswith(block, m.end()) or text[end:end + 1] not in ("", "\n"):
                problems.append(f"{card.name}: lines {a}-{b} not quoted verbatim")
            covered.update(range(a, b + 1))
    missing = [k for k in range(1, len(lines) + 1) if k not in covered and lines[k - 1].strip()]
    if missing:
        problems.append(f"{len(missing)} non-blank lines in no card, first: {missing[:10]}")
    return problems, len(lines)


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
    ap.add_argument("cards_dir")
    ap.add_argument("--sha", help="sha256 recorded at the cut")
    ap.add_argument("--max-lines", type=int, default=150, help="line cap per card (default 150)")
    a = ap.parse_args(argv)
    try:
        problems, n = check(a.source, a.cards_dir, a.sha, a.max_lines)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print("\n".join(problems) or f"OK: {n} lines covered" + (", hash unchanged" if a.sha else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
