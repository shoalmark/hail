"""The parts of rules-1.toml: the rules of one hail, the body of a hail to the record, the rules of a record, and what
is read off a code repository, and the tree of a record.

The file holds them one after the other, with one banner line before the second, the third, the fourth and the fifth. Each
part has its checker, its cases and its generated text; the readers read the file whole. This module tells the
tools where one part ends.
"""
import pathlib
import tomllib

BANNER = "# The body of a governing hail. Every entry names the lines of revision 4 it restates (was).\n"
BANNER_RECORD = "# The rules of a record. Every entry names the lines of revision 4 it restates (was).\n"
BANNER_CODE = "# What is read off a code repository. Every entry names the lines of revision 4 it restates (was).\n"
BANNER_TREE = "# The tree of a record. Every entry names the lines of revision 4 it restates (was).\n"


def parts(spec_dir):
    """(the rules of one hail, the body of a governing hail, the rules of a record), each as the table its text parses to."""
    text = (pathlib.Path(spec_dir) / "rules-1.toml").read_text(encoding="utf-8")
    assert text.count(BANNER) == 1 and text.count(BANNER_RECORD) == 1, "rules-1.toml holds the banner of its second and of its third part once"
    assert text.count(BANNER_CODE) <= 1, "rules-1.toml holds the banner of its fourth part once at most"
    first, rest = text.split(BANNER)
    body, record = rest.split(BANNER_RECORD)
    record = record.split(BANNER_CODE)[0]
    return tomllib.loads(first), tomllib.loads(body), tomllib.loads(record)


def code_part(spec_dir):
    """What is read off a code repository: the fourth part, as the table its text parses to; empty where the file has none."""
    text = (pathlib.Path(spec_dir) / "rules-1.toml").read_text(encoding="utf-8")
    return tomllib.loads(text.split(BANNER_CODE)[1].split(BANNER_TREE)[0]) if BANNER_CODE in text else {}


def tree_part(spec_dir):
    """The tree of a record: the fifth part, as the table its text parses to; empty where the file has none."""
    text = (pathlib.Path(spec_dir) / "rules-1.toml").read_text(encoding="utf-8")
    assert text.count(BANNER_TREE) <= 1, "rules-1.toml holds the banner of its fifth part once at most"
    return tomllib.loads(text.split(BANNER_TREE)[1]) if BANNER_TREE in text else {}


def halves(spec_dir):
    """(the rules of one hail, the body of a governing hail)."""
    return parts(spec_dir)[:2]


def joined(spec_dir):
    """What is wrong with the parts as one file: a name in two of them, or a whole that is not the parts together."""
    whole = tomllib.loads((pathlib.Path(spec_dir) / "rules-1.toml").read_text(encoding="utf-8"))
    three = parts(spec_dir) + (code_part(spec_dir), tree_part(spec_dir))
    bad = []
    for kind in sorted(set().union(*three)):
        tables = [p.get(kind, {} if isinstance(whole.get(kind), dict) else []) for p in three]
        if isinstance(whole.get(kind), dict):
            both = {}
            for t in tables:
                bad += ["%s.%s stands in two parts of rules-1.toml" % (kind, n) for n in t if n in both and kind != "meta"]
                both.update(t)
        else:
            both = [x for t in tables for x in t]
        bad += ["the kind %s of rules-1.toml is not its parts together" % kind] if whole.get(kind) != both else []
    return bad
