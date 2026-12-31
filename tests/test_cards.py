import hashlib
import importlib.util
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "context-engineer-agent" / "scripts"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cc = load("coverage_check")
cut = load("cut_cards")
SOURCE = "\n".join(f"Rule {n}: the step number {n} stays exactly as written." for n in range(1, 11)) + "\n"


def setup():
    d = pathlib.Path(tempfile.mkdtemp())
    src = d / "spec.md"
    src.write_text(SOURCE, encoding="utf-8")
    return d, src, hashlib.sha256(src.read_bytes()).hexdigest()


def test_full_cover_passes():
    d, src, sha = setup()
    _, over = cut.cut(src, "00-shared: 1-3\n01-auth: 4-10\n", d / "cards")
    assert over == []
    problems, n = cc.check(src, d / "cards", sha)
    assert problems == [] and n == 10


def test_missed_line_is_reported():
    d, src, sha = setup()
    cut.cut(src, "00-shared: 1-3\n01-auth: 5-10\n", d / "cards")
    problems, _ = cc.check(src, d / "cards", sha)
    assert any("1 non-blank lines in no card, first: [4]" in p for p in problems)


def test_paraphrased_line_is_reported():
    d, src, sha = setup()
    cut.cut(src, "00-shared: 1-10\n", d / "cards")
    card = d / "cards" / "00-shared.md"
    card.write_text(card.read_text().replace("Rule 6: the step number 6 stays exactly", "Rule 6: step 6 stays"))
    problems, _ = cc.check(src, d / "cards", sha)
    assert any("lines 1-10 not quoted verbatim" in p for p in problems)


def test_card_over_cap_is_reported():
    d, src, sha = setup()
    _, over = cut.cut(src, "00-shared: 1-10\n", d / "cards", max_lines=12)
    assert over and "over the cap of 12" in over[0]
    problems, _ = cc.check(src, d / "cards", sha, max_lines=12)
    assert any("over the cap of 12" in p for p in problems)


def test_changed_source_fails_hash():
    d, src, sha = setup()
    cut.cut(src, "00-shared: 1-10\n", d / "cards")
    src.write_text(SOURCE + "Rule 11: added later.\n", encoding="utf-8")
    problems, _ = cc.check(src, d / "cards", sha)
    assert any("hash differs" in p for p in problems)


def test_bad_ranges_line_is_rejected():
    try:
        cut.parse_ranges("00-shared 1-3\n")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_index_lists_every_card():
    d, src, _ = setup()
    cut.cut(src, "# comment\n00-shared: 1-2, 9-10\n01-auth: 3-8\n", d / "cards")
    index = (d / "cards" / "README.md").read_text()
    assert "| 00-shared.md | <task> | 1-2, 9-10 |" in index and "01-auth.md" in index


# Independent review of 2026-12-31.
def test_a_link_with_the_name_of_a_card_is_not_written_through():
    d, src, _ = setup()
    (d / "cards").mkdir()
    (d / "real.md").write_text("mine\n", encoding="utf-8")
    (d / "cards" / "00-shared.md").symlink_to(d / "outside.md")
    (d / "cards" / "01-auth.md").symlink_to(d / "real.md")
    notes = []
    cut.cut(src, "00-shared: 1-3\n01-auth: 4-10\n", d / "cards", notes=notes)
    assert not (d / "outside.md").exists() and (d / "real.md").read_text(encoding="utf-8") == "mine\n"
    for name in ("00-shared.md", "01-auth.md"):
        assert not (d / "cards" / name).is_symlink() and "Rule" in (d / "cards" / name).read_text(encoding="utf-8")
    assert notes and "moved 2 earlier files" in notes[0], notes
