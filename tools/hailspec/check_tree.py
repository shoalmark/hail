"""Check the fifth part of rules-1.toml (the tree of a record) and its cases.

    python3 -I tools/hailspec/check_tree.py --cases <hail-vectors/hail-2> --unicode <Assigned.txt of Unicode 13.0.0>

T1 the entries of the part are of known kinds, with their fields. T2 every fact of a check is a define of the part; every code is
declared and used. T3 every case gives what it expects. T4 every fact is the first not to hold in a case, every code is met, each
check is not judged in a case, and every other define is the entry of a case. T5 the roster cases that this part owes a row. T6
the lines of revision 4 on this area (with --rev4 <the text of revision 4>). T7 the generated text. T8 plain files.
"""
import argparse
import hashlib
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.parts import code_part, parts, tree_part  # noqa: E402
from hailspec.tree import Tree  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
ap.add_argument("--cases", required=True)
ap.add_argument("--unicode", required=True)
ap.add_argument("--rev4")
a = ap.parse_args()
SPEC, SUITE, CASES = pathlib.Path(a.spec), pathlib.Path(a.cases), pathlib.Path(a.cases) / "tree"
fails = []


def check(name, bad, show=8):
    bad = list(bad)
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else ": " + "; ".join(map(str, bad[:show])) + (" ... (%d in all)" % len(bad) if len(bad) > show else "")))
    if bad:
        fails.append(name)


load = lambda p: tomllib.loads(pathlib.Path(p).read_text(encoding="utf-8"))
kinds, part = load(SPEC / "contract.toml")["kind"], tree_part(SPEC)
bad = []
for kind, entries in part.items():
    if kind not in ("check", "define", "code", "limit", "moved", "dropped") or kind not in kinds:
        bad.append("this part holds no entries of the kind %s" % kind)
        continue
    fields = kinds[kind]["fields"]
    for name, e in (enumerate(entries) if isinstance(entries, list) else entries.items()):
        bad += ["%s.%s: unknown field %s" % (kind, name, f) for f in e if f not in fields]
        bad += ["%s.%s: no %s" % (kind, name, f) for f, m in fields.items() if m.get("required") and f not in e]
bad += ["define.%s is proven %s" % (n, e.get("proven")) for n, e in part.get("define", {}).items() if e.get("proven") != "hail-2/tree"]
check("T1 every entry of this part is of a known kind, with its required fields and no unknown field, and is proven by this suite", bad)

bad, facts, used = [], [], set()
earlier = set().union(*(set(p.get("code", {})) for p in parts(SPEC) + (code_part(SPEC),))) | set(load(SPEC / "envelope.toml")["code"]) | set(load(SPEC / "vocabulary.toml")["code"])
for n, k in part["check"].items():
    bad += ["check.%s reads %s" % (n, x) for x in k["reads"] if x != "replay" and x not in part["check"]]
    for row in k["holds"]:
        facts.append((n, row["fact"]))
        used.add(row["code"])
        bad += ["check.%s names the fact %s, which is no define of this part" % (n, row["fact"])] if row["fact"] not in part["define"] else []
used |= {e["code"] for e in part.get("limit", {}).values()} | {c for k in part["check"].values() for c in re.findall("h-[a-z]+(?:-[a-z]+)*", k["text"])}
bad += ["the fact %s stands twice" % f for f in sorted({f for _, f in facts if [g for _, g in facts].count(f) > 1})]
bad += ["code %s is not declared" % c for c in sorted(used - earlier - set(part["code"]))]
bad += ["code %s is declared and used by no check" % c for c in sorted(set(part["code"]) - used)]
everything = parts(SPEC) + (code_part(SPEC), part)
for kind, entries in part.items():
    for name, e in (entries.items() if isinstance(entries, dict) else []):
        for k2, n2 in re.findall(r"[(, ](define|check|rule|limit|pass)[.]([a-z0-9-]+)", e.get("text", "") + " " + e.get("why", "")):
            bad += ["%s.%s names %s.%s, which no part defines" % (kind, name, k2, n2)] if not any(n2 in p.get(k2, {}) for p in everything) else []
check("T2 every fact of a check is a define of this part and stands once; every code is declared and used; every entry that a text names is defined", bad)

try:
    K = Tree(str(SPEC), a.unicode, 1)                  # the reader of the cases that say no rules-held: it holds rules 1 alone
except AssertionError as err:                                              # the reference holds the facts of each check in their order: a file that has them otherwise is not its file
    check("T3 the reference check holds the facts of the file", ["%s" % err])
    print("\nFAILED: " + "; ".join(fails))
    sys.exit(1)
bad, first_to_fail, met, n, entries, unjudged = [], set(), set(), 0, set(), set()
for d in sorted(x for x in CASES.iterdir() if x.is_dir()) if CASES.is_dir() else []:
    x, c = load(d / "expect.toml"), load(d / "case.toml")
    if c.get("rules-held", 1) > 1:                          # T9
        continue
    n += 1
    said = set(x) - {"format", "inputs-sha256", "verdict"}
    if x.get("format") != "tree-1" or not (x.get("verdict") == "allowed" and not said
                                           or x.get("verdict") == "refused" and said == ({"check", "fact", "code", "source"} if x.get("check") == "sources" else {"check", "fact", "code"})
                                           or x.get("verdict") == "not-judged" and said == {"code"}):
        bad.append("%s: the expected answer is of no form" % d.name)
        continue
    entries.add(c["entry"])
    bad += ["%s: the case is about %s, which is no entry of this part" % (d.name, c["entry"])] if c["entry"].split(".")[1] not in part.get(c["entry"].split(".")[0], {}) else []
    seen = hashlib.sha256()
    for name in sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and p.name not in ("expect.toml", "case.toml")):
        seen.update(name.encode("utf-8") + b"\0" + (d / name).read_bytes())
    if x.get("inputs-sha256") != seen.hexdigest():
        bad.append("%s: the inputs are not those the expected result was written for" % d.name)
    try:
        got = K.ask(d)
    except Exception as err:                                               # a crash of the reference is a fault of the reference
        bad.append("%s: the reference check fails: %s: %s" % (d.name, type(err).__name__, err))
        continue
    want = {k: x[k] for k in ("verdict", "check", "fact", "code", "source") if k in x}
    if got != want:
        bad.append("%s: expected %s, the check gives %s" % (d.name, want, got))
    if x["verdict"] == "refused":
        first_to_fail.add(x["fact"])
        met.add(x["code"])
        bad += ["%s: the case names the fact %s and expects %s" % (d.name, c.get("fact"), x["fact"])] if c.get("fact") != x["fact"] else []
    if x["verdict"] == "not-judged":
        unjudged.add(load(d / "ask.toml")["check"])
check("T3 every case gives what it expects (%d cases)" % n, bad)
GIVEN = ()
# T5 the roster cases ------------------------------------------------------------------------------------
HOMES = ("landing", "events-tree", "events-path", "events-add-only", "rewrites", "filing-adds-hails-only", "start-skills")
POINTS_HERE = ("is a rule of the layout of a record", "the layout of a record, the fifth area", "is asked by the tool that files")
LEDGER = SUITE / "ledger" / "sealanes-1-stage-3-layout-cases.toml"
want = [c["case"] for c in load(SUITE / "ledger" / "sealanes-1-cases.toml")["case"] if c["home"] in HOMES]
for f in sorted((SUITE / "ledger").glob("sealanes-1-stage-3-*-cases.toml")):
    if f != LEDGER:
        want += [k for k, v in load(f)["case"].items() if v["status"] == "later" and any(p in v["why"] for p in POINTS_HERE)]
rows = load(LEDGER)["case"] if LEDGER.exists() else {}
bad5 = ["no row for the roster case %s" % k for k in sorted(set(want) - set(rows))] + ["a row for %s, which this part does not owe" % k for k in sorted(set(rows) - set(want))]
for k, v in rows.items():
    if v.get("status") == "carried":
        bad5 += ["%s is carried by %s, which is no case" % (k, t) for t in v.get("to", []) if not (t.split("/")[0] in ("tree", "record") and (SUITE / t / "expect.toml").exists())]
        bad5 += ["%s is carried by no case" % k] if not v.get("to") else []
    elif v.get("status") == "later":
        bad5 += ["%s waits and says no reason" % k] if not v.get("why") else []
    else:
        bad5.append("%s has no status this ledger knows" % k)
check("T5 every roster case on landing, the tree under events, its paths, that it only grows, the rewrites, what a filing adds and what a starter "
      "reads, and every case that an earlier ledger left for this part, has one row: carried by cases that are there, or waiting with its reason "
      "(%d rows)" % len(rows), bad5)
# T6 revision 4 ------------------------------------------------------------------------------------------
AREA = ["184", "209", "263-269", "272-278", "293", "399-421", "518-523", "535-539", "590-597", "623", "710", "776", "783", "790", "794-816", "828-829", "833-840",
        "857-866", "870", "874-878"]


def nums(was):
    out = set()
    for w in was:
        x, _, y = w.partition("-")
        out |= set(range(int(x), int(y or x) + 1))
    return out


if a.rev4:
    text, held = pathlib.Path(a.rev4).read_text(encoding="utf-8").split("\n"), set()

    def walk(x):
        if isinstance(x, dict):
            to = x.get("to", "") if isinstance(x.get("to"), str) else ""
            if isinstance(x.get("was"), list) and not to.endswith(("later in this file", "earlier in this file")) and to != "rules-1":
                held.update(nums(x["was"]))                                         # restated by an entry, dropped, or moved out of this file
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for doc in (load(SPEC / "envelope.toml"), load(SPEC / "vocabulary.toml")) + everything:
        walk(doc)
    lines = sorted(n for n in nums(AREA) if text[n - 1].strip())
    check("T6 every line of revision 4 on the tree of a record, pictures, the guard of a filing, redaction, the rewrites, the checkpoints and the "
          "check of sources is restated by an entry, moved out of this file or dropped: a row that points to another part of the file holds "
          "nothing by itself (%d lines)" % len(lines), ["line %d: %s" % (n, text[n - 1][:70]) for n in lines if n not in held])
else:
    print("NOT CHECKED: revision 4's lines (no --rev4).")
check("T4 every fact of a check is the first not to hold in a case, and every code of a fact is met; each check is not judged in a case; every "
      "check, and every define that is no fact, is the entry of a case",
      ["no case for the fact %s of check.%s" % (f, k) for k, f in facts if f not in first_to_fail]
      + ["code %s is met by no case" % c for c in sorted({row["code"] for k in part["check"].values() for row in k["holds"]} - met)]
      + ["check.%s is not judged in no case" % k for k in part["check"] if k not in unjudged]
      + ["no case is about check.%s" % k for k in part["check"] if "check." + k not in entries]
      + ["no case is about define.%s" % name for name in part["define"] if name not in [f for _, f in facts] and name not in GIVEN and "define." + name not in entries], show=40)
from hailspec.render_tree import render  # noqa: E402
TEXT = SPEC / "hail-2-draft-tree.md"
check("T7 hail-2-draft-tree.md equals what the generator gives, and names every entry of this part",
      (["the text is not what the generator gives"] if not TEXT.exists() or TEXT.read_text(encoding="utf-8") != render(str(SPEC), str(SUITE)) else [])
      + ["the text does not name %s.%s" % (k, n) for k in ("check", "define", "code", "limit") for n in part.get(k, {})
         if TEXT.exists() and ("`%s.%s`" % (k, n)) not in TEXT.read_text(encoding="utf-8")])
bad8 = []
for f in [SPEC / "rules-1.toml", SPEC / "contract.toml", HERE / "tree.py", HERE / "check_tree.py", HERE / "render_tree.py", SUITE / "tools" / "make_tree_cases.py",
          SUITE / "tools" / "tree_cases.py", SUITE / "ledger" / "sealanes-1-stage-3-layout-cases.toml", TEXT]:
    data = f.read_bytes() if f.exists() else b""
    bad8 += ["%s is not plain ASCII with line feeds and no tab" % f.name] if any(b > 126 or (b < 32 and b != 10) for b in data) or not data.endswith(b"\n") else []
check("T8 the contract files, the tools, the ledger and the text of this part are plain ASCII with line feeds, no tab and a last line feed", bad8)
# T9 rules 2: the cases whose reader holds rules-2.toml too ----------------------------------------------
K2, two, bad = Tree(str(SPEC), a.unicode, 2), 0, []
for d in sorted(x for x in CASES.iterdir() if x.is_dir()) if CASES.is_dir() else []:
    x, c = load(d / "expect.toml"), load(d / "case.toml")
    if c.get("rules-held", 1) == 1:
        continue
    two += 1
    bad += ["%s: the case is about %s, which is no entry of this part" % (d.name, c["entry"])] if c["entry"].split(".")[1] not in part.get(c["entry"].split(".")[0], {}) else []
    seen = hashlib.sha256()
    for name in sorted(p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and p.name not in ("expect.toml", "case.toml")):
        seen.update(name.encode("utf-8") + b"\0" + (d / name).read_bytes())
    bad += ["%s: the inputs are not those the expected result was written for" % d.name] if x.get("inputs-sha256") != seen.hexdigest() else []
    got = K2.ask(d)
    want = {k: x[k] for k in ("verdict", "check", "fact", "code", "source") if k in x}
    if x.get("format") != "tree-1" or got != want:
        bad.append("%s: expected %s, the check gives %s" % (d.name, want, got))
    bad += ["%s: the case names the fact %s and expects %s" % (d.name, c.get("fact"), x["fact"])] if x["verdict"] == "refused" and c.get("fact") != x["fact"] else []
check("T9 rules 2: the reference check of a reader that holds rules-2.toml gives what every case of it expects (%d cases)" % two, bad)
print("\nNOT PROVEN by this run: that the rules are the right rules; that the reference check is right where no case looks; that a guard is "
      "there, and how it knows who brings a commit; how a tool reads a tree off git.")
print("\n" + ("ALL CHECKS PASS" if not fails else "FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
