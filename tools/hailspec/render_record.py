"""The generator of the readable text of the part of rules-1.toml that reads a record: hail-2-draft-record.md.

    python3 -I tools/hailspec/render_record.py --cases <hail-vectors/hail-2> > spec/hail-2-draft-record.md
"""
import pathlib
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.parts import parts  # noqa: E402


def code(s):
    return "`%s`" % s


def render(spec, suite):
    d = parts(spec)[2]
    held = {}
    for c in sorted((pathlib.Path(suite) / "record").iterdir()):
        t = tomllib.loads((c / "case.toml").read_text(encoding="utf-8"))
        if t.get("rules-held", 1) > 1:                 # this text is that of rules-1.toml and lists its cases
            continue
        held.setdefault(t["rule"] if "fact" not in t else "define." + t["fact"], []).append(c.name)
        if "fact" in t:
            held.setdefault(t["rule"], []).append(c.name)
    out = []
    w = out.append
    w("# hail/2 draft: the rules of a record. So far: the governing chain and the keys; signing and vouching; matters; asks, decisions and who "
      "holds an act of hailing; sessions and usage; submissions, verdicts and merge claims")
    w("")
    w("Generated from the part of `rules-1.toml` that reads a record. Never edited by hand. It binds nobody: the cases bind, then the entries.")
    w("")
    w("**Status.** Draft, not locked, not in force; the rules file, Layer 2, version 1. This text says which GOVERNANCE and SELF-GOVERNANCE hails of a "
      "record stand, which keys are in force, and of every other hail whether its sender is of the record and a signature covers it; what a hail "
      "does to a matter; how asks are decided, claimed, expired and withdrawn, what is owed, and who holds an act of hailing; which sessions run "
      "and which checkpoints of usage count; which submissions, verdicts and merge claims stand; where the file of a hail lies; "
      "what a commit with two parents and a file that changes are worth; what a REDACTION takes and what a tombstone is; which profile a "
      "subject has; and when a reader halts for a branch that was rewritten. It does not judge the tier of a change or a merge commit: the "
      "part on what is read off a code repository does. It does not judge the checkpoints in a tree, a filing or the sources of a hail: the "
      "part on the tree of a record does, by checks that replay never asks.")
    w("")

    def define(name):
        e = d["define"][name]
        w("- **%s.** %s" % (code("define." + name), e["text"]))
        if "code" in e:
            w("  - Code: %s." % code(e["code"]))
        if "why" in e:
            w("  - Why: %s" % e["why"])
        if held.get("define." + name):
            w("  - Cases (%d): %s" % (len(held["define." + name]), ", ".join(code(n) for n in held["define." + name])))

    def rule(name):
        e = d["rule"][name]
        w("### The rule %s" % code(name))
        w("")
        w("Applied to %s, in the pass %s. Where a fact does not hold: %s. The facts, in the order in which they are tried:" % (
            e["of"], code(e["pass"]), "the hail is void" if e["else"] == "void" else "nothing of the record is judged"))
        w("")
        w("| | Fact | Code where it is the first not to hold |")
        w("|---|---|---|")
        for i, row in enumerate(e["holds"], 1):
            w("| %d | %s | %s |" % (i, code(row["fact"]), code(row["code"])))
        w("")
        if "why" in e:
            w("Why: %s" % e["why"])
            w("")
        for row in e["holds"]:
            define(row["fact"])
        w("")

    facts = {row["fact"] for r in d["rule"].values() for row in r["holds"]}
    plain = [n for n in d["define"] if n not in facts]
    w("## 1. How a record is read, signatures, and the keys in force")
    w("")
    for n in plain:
        define(n)
    w("")
    w("## 2. The passes and their rules")
    w("")
    for n, p in d["pass"].items():
        w("- **Pass %s.** Walks %s. Reads: %s. %s" % (code(n), p["walks"], ", ".join(code(x) for x in p["reads"]) or "no other pass", p["text"]))
    w("")
    for n in d["rule"]:
        rule(n)
    w("## 3. Codes of this part")
    w("")
    w("| Code | Exit | Meaning | Since |")
    w("|---|---|---|---|")
    for n, c in d["code"].items():
        w("| %s | %d | %s | %s |" % (code(n), c["exit"], c["text"], c["since"]))
    w("")
    w("## 4. Sets of this part")
    w("")
    w("| Set | Holds |")
    w("|---|---|")
    for n, e in d.get("set", {}).items():
        w("| %s | %s |" % (code(n), ", ".join(code(v) for v in e["values"])))
    w("")
    w("## 5. What revision 4 held here and this part does not")
    w("")
    for m in d.get("dropped", []):
        w("- Lines %s of revision 4, dropped: %s" % (", ".join(m["was"]), m["why"]))
    for m in d.get("moved", []):
        w("- Lines %s of revision 4, to %s: %s" % (", ".join(m["was"]), m["to"], m["why"]))
    w("")
    return "\n".join(out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    sys.stdout.write(render(a.spec, a.cases))
