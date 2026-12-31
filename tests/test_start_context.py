import contextlib
import io
import json
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "context-engineer-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import coverage_check  # noqa: E402
import cut_cards  # noqa: E402
import start_context as S  # noqa: E402


def call(mod, *args):
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        code = mod.main([str(x) for x in args])
    return code, o.getvalue(), e.getvalue()


def make(**files):
    d = pathlib.Path(tempfile.mkdtemp()).resolve()
    for name, text in files.items():
        p = d / name.replace("__", "/").replace("_DOT_", ".")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    (d / "home").mkdir(exist_ok=True)
    (d / "app").mkdir(exist_ok=True)
    return d


def study(d, *more):
    return call(S, "--project", d / "app", "--home", d / "home", *more)


def test_example_matches_the_worked_example():
    d = pathlib.Path(tempfile.mkdtemp()).resolve()
    shutil.copytree(ROOT / "examples" / "start", d / "start")
    code, out, _ = call(S, "--project", d / "start" / "acme", "--home", d / "start" / "settings")
    assert code == 0 and out.strip() in (SCRIPTS.parent / "references" / "worked-example.md").read_text()


def test_nothing_found_is_not_ok():
    code, out, err = study(make())
    assert code == 2 and not out and "nothing found" in err
    assert call(S, "--project", "/no/such")[0] == 2


def test_imports_four_hops_and_not_in_code():
    d = make(**{"app__CLAUDE_DOT_md": "See @a.md and `@gone.md`\n```\n" "@gone2.md\n```\nmail me@site\n<!-- @gone3.md -->\n",
                "app__a_DOT_md": "@b.md", "app__b_DOT_md": "@c.md", "app__c_DOT_md": "@d.md", "app__d_DOT_md": "@e.md", "app__e_DOT_md": "never"})
    code, out, _ = study(d, "--json")
    doc = json.loads(out)
    names = [i["name"] for i in doc["items"]]
    assert code == 0 and len(names) == 5 and not any("e.md" in n for n in names)
    assert len(doc["fix"]) == 1 and "four hops" in doc["fix"][0]


def test_circular_import_ends():
    d = make(**{"app__CLAUDE_DOT_md": "@a.md", "app__a_DOT_md": "@CLAUDE.md"})
    assert len(json.loads(study(d, "--json")[1])["items"]) == 2


def test_agents_md_loads_only_without_claude_md():
    d = make(**{"app__AGENTS_DOT_md": "hello there"})
    assert "keep      ./AGENTS.md" in study(d)[1]
    (d / "app" / "CLAUDE.md").write_text("x")
    assert "./AGENTS.md does not load" in study(d)[1]


def test_memory_past_the_limit():
    d = make()
    m = d / "home" / "projects" / S.re.sub(r"[^A-Za-z0-9]", "-", str(d / "app")) / "memory" / "MEMORY.md"
    m.parent.mkdir(parents=True)
    m.write_text("".join(f"- note {i}\n" for i in range(250)))
    assert "only the first 200 load: the last 50 are never seen" in study(d)[1]
    m.write_text(("x" * 1000 + "\n") * 40)
    assert "only the first 25 load" in study(d)[1]


def test_skill_list_over_its_budget_and_hidden_skills():
    d = make(**{f"home__skills__s{i}__SKILL_DOT_md": f"---\nname: s{i}\ndescription: >-\n  {'word ' * 150}\n---\n" for i in range(20)})
    assert "need about" in study(d)[1] and "2,000 (1% of" in study(d)[1]
    d = make(**{"home__skills__a__SKILL_DOT_md": "---\nname: a\ndescription: x\ndisable-model-invocation: true\n---\n", "app__CLAUDE_DOT_md": "x"})
    assert "skill descriptions" not in study(d)[1]


def test_server_settings_are_never_printed():
    d = make(**{"app___DOT_mcp_DOT_json": '{"mcpServers": {"crm": {"command": "x", "env": {"KEY": "hidden-value"}}}}'})
    code, out, _ = study(d)
    assert code == 0 and "Tool servers: 1 (crm)" in out and "hidden-value" not in out and "KEY" not in out


def test_unreadable_file_is_named():
    d = make(**{"app__CLAUDE_DOT_md": "x"})
    (d / "app" / "CLAUDE.local.md").write_bytes(b"\xff\xfe\x00bad\xff")
    assert "NOT READ: ./CLAUDE.local.md" in study(d)[1]


def test_card_name_used_twice_writes_nothing():
    d = make(**{"s_DOT_md": "one\ntwo\n", "r_DOT_txt": "A: 1-1\na: 2-2\n"})
    code, _, err = call(cut_cards, d / "s.md", d / "r.txt", d / "cards")
    assert code == 2 and "used twice (first on line 1)" in err and not (d / "cards").exists()
    (d / "r.txt").write_text("a: 1-1\nb: 1-9\n")
    assert call(cut_cards, d / "s.md", d / "r.txt", d / "cards")[0] == 2 and not (d / "cards").exists()
    (d / "r.txt").write_text("# nothing\n")
    assert call(cut_cards, d / "s.md", d / "r.txt", d / "cards")[0] == 2


def test_filled_in_goals_survive_a_new_cut():
    d = make(**{"s_DOT_md": "one\ntwo\n", "r_DOT_txt": "a: 1-2\n"})
    call(cut_cards, d / "s.md", d / "r.txt", d / "cards")
    card = d / "cards" / "a.md"
    card.write_text(card.read_text().replace("<copy word for word from the plan>", "MY GOAL"))
    code, out, _ = call(cut_cards, d / "s.md", d / "r.txt", d / "cards")
    saved = list(d.glob("cards-before-*/a.md"))
    assert code == 0 and "moved 1 earlier files" in out and "MY GOAL" in saved[0].read_text()


def test_coverage_of_nothing_is_not_ok():
    d = make(**{"s_DOT_md": "\n\n", "t_DOT_md": "one\n"})
    (d / "cards").mkdir()
    assert call(coverage_check, d / "s.md", d / "cards")[0] == 2
    assert call(coverage_check, d / "t.md", d / "cards")[0] == 2
