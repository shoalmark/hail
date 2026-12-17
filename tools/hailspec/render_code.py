"""The generator of the readable text of the part of rules-1.toml on what is read off a code repository: hail-2-draft-code.md.

    python3 -I tools/hailspec/render_code.py --cases <hail-vectors/hail-2> > spec/hail-2-draft-code.md
"""
import pathlib
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.parts import code_part  # noqa: E402


def code(s):
    return "`%s`" % s


def render(spec, suite):
    d = code_part(spec)
    held = {}
    for c in sorted((pathlib.Path(suite) / "code").iterdir()):
        t = tomllib.loads((c / "case.toml").read_text(encoding="utf-8"))
        held.setdefault(t["entry"], []).append(c.name)
        if "fact" in t and "define." + t["fact"] != t["entry"]:
            held.setdefault("define." + t["fact"], []).append(c.name)
    out = []
    w = out.append
    w("# hail/2 draft: what is read off a code repository. How it names its record, who may push to it, the tier of a change, the merge "
      "commit and its check")
    w("")
    w("Generated from the fourth part of `rules-1.toml`. Never edited by hand. It binds nobody: the cases bind, then the entries.")
    w("")
    w("**Status.** Draft, not locked, not in force; the rules file, Layer 2, version 1. This text says how a code repository names the record "
      "that governs it; who may push to a branch of it; how the tier of a change is worked out; and when a move of its default branch is the "
      "merge that a merge claim of the record allows. Replay asks none of this and leans on none of it: a check is asked by a guard of the "
      "repository, by the tool that pushes or merges, and by anybody later. It knows no tier for a change to the files of a record: the "
      "branch of a record moves by filings, which the part on the tree of a record says. It does not say how a tool reads a repository off git, how a forge is told to run a guard, or how a guard knows who pushes.")
    w("")

    def cases(name):
        if held.get(name):
            w("  - Cases (%d): %s" % (len(held[name]), ", ".join(code(n) for n in held[name])))

    def define(name):
        e = d["define"][name]
        w("- **%s.** %s" % (code("define." + name), e["text"]))
        if "why" in e:
            w("  - Why: %s" % e["why"])
        cases("define." + name)

    w("## 1. The checks")
    w("")
    for name, e in d["check"].items():
        w("### The check %s" % code("check." + name))
        w("")
        w("Given: %s. It may read beside that: %s." % (e["given"], ", ".join(code(x) for x in e["reads"])))
        w("")
        w(e["text"])
        w("")
        w("The facts, in the order in which they are tried; the first that does not hold gives its code, and what was asked about is refused:")
        w("")
        w("| | Fact | Code where it is the first not to hold |")
        w("|---|---|---|")
        for i, row in enumerate(e["holds"], 1):
            w("| %d | %s | %s |" % (i, code(row["fact"]), code(row["code"])))
        w("")
        if "why" in e:
            w("Why: %s" % e["why"])
            w("")
        if held.get("check." + name):
            w("Cases of the check as a whole (%d): %s" % (len(held["check." + name]), ", ".join(code(n) for n in held["check." + name])))
            w("")
        for row in e["holds"]:
            define(row["fact"])
        w("")
    facts = {row["fact"] for e in d["check"].values() for row in e["holds"]}
    w("## 2. What the checks read: the repository, its commits, the change, its tier, who started a reviewer, who may push, a guard")
    w("")
    for n in d["define"]:
        if n not in facts:
            define(n)
    w("")
    w("## 3. Codes of this part")
    w("")
    w("| Code | Exit | Meaning | Since |")
    w("|---|---|---|---|")
    for n, c in d["code"].items():
        w("| %s | %d | %s | %s |" % (code("code." + n), c["exit"], c["text"], c["since"]))
    w("")
    w("## 4. What revision 4 held here and this part does not")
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
