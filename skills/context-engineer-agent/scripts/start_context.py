#!/usr/bin/env python3
"""What Claude Code loads before you type a word, by size, with a decision for each. Reads only, changes nothing.

  python3 start_context.py                     the project you are in
  python3 start_context.py --project DIR --home DIR     another project or settings folder (default ~/.claude)

It lists instruction files, their @imports, rules, memory notes, skill descriptions and connected tool servers, says keep,
move or fix for each and finds what a reader misses: notes past the loading limit, imports that point nowhere, the same line in
two files, an AGENTS.md nobody loads.
It prints file names, headings and counts. It never prints other text, and of a tool server only its name.
Limits: tokens are estimated at 4 characters each. It cannot see the built-in instructions, plugins, servers you
connected on the web or managed policies outside the usual folder. An @name without a
file ending, in a folder that does not exist, is taken for a package name. Run /context in a session for the real total.
Loading rules: https://code.claude.com/docs/en/memory, /skills and /mcp, read 31 Dec 2026.
Exit codes: 0 printed, 2 nothing was found or an option is wrong. Python 3.9 or newer, standard library only.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

LINES_MAX = 200                         # Claude Code's own target for one CLAUDE.md
MEM_LINES, MEM_BYTES = 200, 25 * 1024   # what loads of MEMORY.md
SKILL_CAP = 1536                        # characters of one description
MANAGED = ("/Library/Application Support/ClaudeCode/CLAUDE.md", "/etc/claude-code/CLAUDE.md", r"C:\Program Files\ClaudeCode\CLAUDE.md")
IMPORT = re.compile(r"(?:^|(?<=[\s(]))@((?:~/|\.{0,2}/)?[\w.\-/]*[\w\-/](?:\.[\w\-]+)*)")


def tokens(text):
    return (len(text) + 3) // 4


def fmt(n):
    return f"{n:,}"


def front(text):
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    return (m[1], text[m.end():]) if m else ("", text)


def field(head, name):
    """A frontmatter value, also when it is folded over several lines."""
    m = re.search(rf"^{name}:[ \t]*(.*(?:\n[ \t]+.*|\n(?=\n))*)", head, re.M)
    return " ".join(re.sub(r"^[>|][+-]?", "", m[1].strip()).split()).strip("\"'") if m else ""


def outside_code(text):
    text = re.sub(r"^[ \t]*(`{3,}|~{3,})(?![`~])[^`\n]*\n.*?^[ \t]*\1[^\n]*$", "", text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


def strip_comments(text):
    """Block comments never reach the model, so they do not count."""
    return re.sub(r"^[ \t]*<!--.*?-->[ \t]*\n?", "", text, flags=re.S | re.M)


class Study:
    def __init__(self, project, home):
        self.project, self.home = project, home
        self.items, self.fix, self.unread, self.seen = [], [], [], set()
        self.texts = {}

    def short(self, p):
        for base, mark in ((self.project, "."), (self.home, "~settings")):
            try:
                return mark + "/" + p.relative_to(base).as_posix()
            except ValueError:
                continue
        for up, d in enumerate(self.project.parents, 1):
            if p.parent in (d, d / ".claude"):
                return "../" * up + p.relative_to(d).as_posix()
        return p.name

    def read(self, p):
        try:
            return p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            self.unread.append(self.short(p))
            return None

    def add(self, kind, p, depth=0, by=""):
        """One always-loaded file with everything it imports, up to four hops."""
        real = p.resolve()
        if real in self.seen or not p.is_file():
            return False
        self.seen.add(real)
        text = self.read(p)
        if text is None:
            return False
        text = strip_comments(text)
        self.texts[self.short(p)] = text
        self.items.append({"kind": kind, "name": self.short(p) + (f" (imported by {by})" if by else ""), "tokens": tokens(text),
                           "lines": len(text.splitlines()), "text": text})
        for ref in dict.fromkeys(IMPORT.findall(outside_code(text))):
            target = Path(os.path.expanduser(ref)) if ref.startswith("~") else p.parent / ref
            if target.is_file():
                if depth < 4:
                    self.add("import", target, depth + 1, self.short(p))
                else:
                    self.fix.append(f"{self.short(p)} imports @{ref}, but imports stop after four hops: it never loads")
            elif target.exists():
                continue  # a folder
            elif (re.search(r"\.(md|txt|json|ya?ml)$", ref) or ref.startswith(("./", "../", "~/"))
                  or "/" in ref.strip("/") and ref[0] != "/" and target.parent.is_dir()):  # not @scope/package, not @/alias
                self.fix.append(f"{self.short(p)} imports @{ref}, which does not exist")
        return True

    def rules(self, folder):
        for p in sorted(folder.rglob("*.md")) if folder.is_dir() else []:
            head, _ = front(self.read(p) or "")
            if re.search(r"^paths:", head, re.M):
                self.items.append({"kind": "on demand", "name": self.short(p), "tokens": 0, "lines": 0, "text": ""})
            else:
                self.add("rule", p)

    def instructions(self):
        for p in MANAGED:
            self.add("policy", Path(p))
        self.add("yours, every project", self.home / "CLAUDE.md")
        self.rules(self.home / "rules")
        chain = [d for d in (self.project, *self.project.parents) if d != Path(d.anchor)][::-1]
        found = [self.add("project", d / name) for d in chain for name in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md")
                 if (d / name).resolve() not in ((self.home / "CLAUDE.md").resolve(), (Path.home() / ".claude" / "CLAUDE.md").resolve())]
        for d in chain:
            for name in ("AGENTS.md", ".claude/AGENTS.md"):
                p = d / name
                if p.is_file() and p.resolve() not in self.seen:
                    if any(found):
                        self.fix.append(f"{self.short(p)} does not load, because a CLAUDE.md exists. Import it there with @AGENTS.md or delete one of the two")
                    else:
                        self.add("project", p)
        self.rules(self.project / ".claude" / "rules")

    def memory(self):
        root = next((d for d in (self.project, *self.project.parents) if (d / ".git").exists()), self.project)
        p = self.home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root)) / "memory" / "MEMORY.md"
        text = self.read(p) if p.is_file() else None
        if text is None:
            return
        lines, kept, size = text.splitlines(keepends=True), 0, 0
        for line in lines[:MEM_LINES]:
            size += len(line.encode())
            if size > MEM_BYTES:
                break
            kept += 1
        loaded = "".join(lines[:kept])
        self.items.append({"kind": "memory", "name": "MEMORY.md", "tokens": tokens(loaded), "lines": kept, "text": loaded})
        if kept < len(lines):
            self.fix.append(f"MEMORY.md has {len(lines)} lines and only the first {kept} load: the last {len(lines) - kept} are never seen. Move detail to topic files, one line per note")

    def skills(self, window):
        shown, total, cut = [], 0, 0
        for base in (self.home / "skills", self.project / ".claude" / "skills"):
            for p in sorted(base.glob("*/SKILL.md")) if base.is_dir() else []:
                head, _ = front(self.read(p) or "")
                if re.search(r"^disable-model-invocation:\s*true", head, re.M | re.I):
                    continue
                desc = (field(head, "description") + " " + field(head, "when_to_use")).strip()
                cut += len(desc) > SKILL_CAP
                n = tokens(p.parent.name + ": " + desc[:SKILL_CAP])
                shown.append((n, p.parent.name))
                total += n
        if not shown:
            return
        budget = window // 100
        self.items.append({"kind": "skills", "name": f"{len(shown)} skill descriptions", "tokens": min(total, budget), "lines": 0, "text": ""})
        if total > budget:
            self.fix.append(f"{len(shown)} skill descriptions need about {fmt(total)} tokens and the list gets {fmt(budget)} (1% of a {fmt(window)} window): some skills lose their description and are not found. Set the ones you start by name to disable-model-invocation: true. Longest: " + ", ".join(n for _, n in sorted(shown, reverse=True)[:3]))
        if cut:
            self.fix.append(f"{cut} skill descriptions are longer than {fmt(SKILL_CAP)} characters: the end is cut off")

    def servers(self):
        found = {}
        for p, where in ((self.project / ".mcp.json", "project"), (self.home.parent / ".claude.json", "you"), (self.home / ".claude.json", "you")):
            if not p.is_file():
                continue
            try:
                data = json.loads(self.read(p) or "{}")
                if not isinstance(data, dict):
                    raise ValueError
            except ValueError:
                self.unread.append(p.name)
                continue
            blocks = [(data.get("mcpServers"), where)]
            projects = data.get("projects") if isinstance(data.get("projects"), dict) else {}
            if isinstance(projects.get(str(self.project)), dict):
                blocks.append((projects[str(self.project)].get("mcpServers"), "you, this project"))
            for block, scope in blocks:
                for name, conf in (block.items() if isinstance(block, dict) else ()):
                    found[re.sub(r"[^\w .-]", "?", str(name))[:40]] = (scope, isinstance(conf, dict) and conf.get("alwaysLoad") is True)
        return found


def sections(text):
    """(tokens, heading) of each second-level section, largest first."""
    out, name, buf = [], None, []
    for line in text.splitlines() + ["## "]:
        if line.startswith("## "):
            if name:
                out.append((tokens("\n".join(buf)), name))
            name, buf = line[3:].strip()[:60], []
        buf.append(line)
    return sorted(out, reverse=True)


def repeated(texts):
    where = defaultdict(set)
    for name, text in texts.items():
        for line in text.splitlines():
            line = " ".join(line.split())
            if len(line) >= 40:
                where[line].add(name)
    pairs = defaultdict(int)
    for names in where.values():
        if len(names) > 1:
            pairs[tuple(sorted(names))] += 1
    return pairs


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--home", default=os.environ.get("CLAUDE_CONFIG_DIR", "~/.claude"), help="Claude Code's settings folder")
    ap.add_argument("--window", type=int, default=200_000, help="context window of your model, for the skill list")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    project, home = Path(a.project).expanduser().resolve(), Path(a.home).expanduser().resolve()
    if not project.is_dir():
        print(f"start_context: no folder {a.project}", file=sys.stderr)
        return 2
    s = Study(project, home)
    s.instructions()
    s.memory()
    s.skills(a.window)
    servers = s.servers()
    demand = [i for i in s.items if i["kind"] == "on demand"]
    items = sorted((i for i in s.items if i["kind"] != "on demand"), key=lambda i: -i["tokens"])
    if not items and not servers:
        print(f"start_context: nothing found that loads at the start. Looked in {project.name} and the folders above it and in {home}" + (f". Not readable: {', '.join(s.unread)}" if s.unread else ""), file=sys.stderr)
        return 2
    for pair, n in repeated(s.texts).items():
        s.fix.append(f"{n} identical {'line' if n == 1 else 'lines'} in {' and '.join(pair)}: keep them in one place")
    total = sum(i["tokens"] for i in items)
    for i in items:
        big = i["lines"] > LINES_MAX and i["kind"] not in ("memory", "skills")
        i["decision"] = "move" if big or (i["tokens"] > 5000 and i["kind"] not in ("memory", "skills")) else "keep"
        i["sections"] = sections(i.pop("text"))[:3] if i["decision"] == "move" else (i.pop("text"), [])[1]
    if a.json:
        print(json.dumps({"tokens": total, "items": items, "servers": {k: v[0] for k, v in servers.items()}, "fix": s.fix,
                          "on_demand": len(demand), "not_readable": s.unread}, indent=1))
        return 0
    print(f"BEFORE YOU TYPE: about {fmt(total)} tokens of your own text, in {len(items)} places. Every call carries it again.")
    print(f"{'tokens':>8}{'lines':>7}  decision  what")
    for i in items:
        print(f"{fmt(i['tokens']):>8}{i['lines'] or '':>7}  {i['decision']:8}  {i['name']} [{i['kind']}]")
        for n, name in i["sections"] or []:
            print(f"{'':17}  {fmt(n)} tokens in \"{name}\"")
    if demand:
        print(f"Loads only when needed: {len(demand)} rules with paths")
    if servers:
        full = [n for n, (_, always) in servers.items() if always]
        print(f"Tool servers: {len(servers)} ({', '.join(sorted(servers))}). Only their tool names and instructions load at the start"
              + (f", except {', '.join(full)}, set to load in full" if full else "") + ". Switch off what you do not use in /mcp")
    print("\nFIX FIRST" if s.fix else "\nNothing broken found.")
    for n, x in enumerate(s.fix, 1):
        print(f"{n}. {x}")
    moves = [i for i in items if i["decision"] == "move"]
    if moves:
        print("\nMOVE, word for word: text for one kind of file into .claude/rules/<name>.md with a paths: line, a procedure into a skill. Imports do not save anything, because they load too.")
    if s.unread:
        print("NOT READ: " + ", ".join(s.unread))
    print("\nNOT SEEN: built-in instructions, plugins and servers connected on the web. /context shows the real total.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
