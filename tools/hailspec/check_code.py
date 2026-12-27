"""Check the fourth part of rules-1.toml (what is read off a code repository) and its cases.

    python3 -I tools/hailspec/check_code.py --cases <hail-vectors/hail-2> --unicode <Assigned.txt of Unicode 13.0.0>
                                            [--rev4 <revision 4>] [--sealanes <a clone of sealanes-tests>]

K1 the entries of the part are of known kinds, with their fields. K2 every fact of a check is a define of the part; every code is
declared and used. K3 every case gives what it expects. K4 every fact is the first not to hold in a case, every code is met, and
every other define is the entry of a case. K5 the lines of revision 4 that the parts before this one send to it. K6 the roster
cases. K7 a refusal that no record can reach. K8 the generated text. K9 plain files.
"""
import argparse
import hashlib
import pathlib
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec import render_code  # noqa: E402
from hailspec.code import Code  # noqa: E402
from hailspec.parts import code_part, parts  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
ap.add_argument("--cases", required=True)
ap.add_argument("--unicode", required=True)
ap.add_argument("--rev4")
ap.add_argument("--sealanes")
a = ap.parse_args()
SPEC, SUITE, CASES = pathlib.Path(a.spec), pathlib.Path(a.cases), pathlib.Path(a.cases) / "code"
fails, notes = [], []


def check(name, bad, show=8):
    bad = list(bad)
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else ": " + "; ".join(map(str, bad[:show])) + (" ... (%d in all)" % len(bad) if len(bad) > show else "")))
    if bad:
        fails.append(name)


load = lambda p: tomllib.loads(pathlib.Path(p).read_text(encoding="utf-8"))
kinds, part = load(SPEC / "contract.toml")["kind"], code_part(SPEC)
bad = []
for kind, entries in part.items():
    if kind not in ("check", "define", "code", "moved", "dropped") or kind not in kinds:
        bad.append("this part holds no entries of the kind %s" % kind)
        continue
    fields = kinds[kind]["fields"]
    for name, e in (enumerate(entries) if isinstance(entries, list) else entries.items()):
        bad += ["%s.%s: unknown field %s" % (kind, name, f) for f in e if f not in fields]
        bad += ["%s.%s: no %s" % (kind, name, f) for f, m in fields.items() if m.get("required") and f not in e]
bad += ["define.%s is proven %s" % (n, e.get("proven")) for n, e in part.get("define", {}).items() if e.get("proven") != "hail-2/code"]
check("K1 every entry of this part is of a known kind, with its required fields and no unknown field, and is proven by this suite", bad)

bad, facts, used = [], [], set()
earlier = set().union(*(set(p.get("code", {})) for p in parts(SPEC))) | set(load(SPEC / "envelope.toml")["code"]) | set(load(SPEC / "vocabulary.toml")["code"])
for n, k in part["check"].items():
    bad += ["check.%s reads %s" % (n, x) for x in k["reads"] if x != "replay" and x not in part["check"]]
    for row in k["holds"]:
        facts.append((n, row["fact"]))
        used.add(row["code"])
        bad += ["check.%s names the fact %s, which is no define of this part" % (n, row["fact"])] if row["fact"] not in part["define"] else []
bad += ["the fact %s stands twice" % f for f in sorted({f for _, f in facts if [g for _, g in facts].count(f) > 1})]
bad += ["code %s is not declared" % c for c in sorted(used - earlier - set(part["code"]))]
bad += ["code %s is declared and used by no check" % c for c in sorted(set(part["code"]) - used)]
check("K2 every fact of a check is a define of this part and stands once; every code is declared and used", bad)

K = Code(str(SPEC), a.unicode, 1)                  # the cases are those of a reader of rules 1
bad, first_to_fail, met, n, entries = [], set(), set(), 0, set()
for d in sorted(x for x in CASES.iterdir() if x.is_dir()) if CASES.is_dir() else []:
    n += 1
    x, c = load(d / "expect.toml"), load(d / "case.toml")
    said = set(x) - {"format", "inputs-sha256", "verdict"}
    if x.get("format") != "code-1" or not (x.get("verdict") == "allowed" and not said or x.get("verdict") == "refused" and said == {"check", "fact", "code"}
                                           or x.get("verdict") == "told" and said in ({"tier"}, {"holds"})):
        bad.append("%s: the expected answer is of no form" % d.name)
        continue
    entries.add(c["entry"])
    bad += ["%s: the case is about %s, which is no entry of this part" % (d.name, c["entry"])] if c["entry"].split(".")[1] not in part.get(c["entry"].split(".")[0], {}) else []
    seen = hashlib.sha256()
    for name in ("record.toml", "code.toml", "ask.toml"):
        seen.update((d / name).read_bytes())
    for commit in load(d / "record.toml").get("commit", []):
        for add in commit.get("adds", []):
            seen.update((d / add["file"]).read_bytes())
    if x.get("inputs-sha256") != seen.hexdigest():
        bad.append("%s: the inputs are not those the expected result was written for" % d.name)
    try:
        got = K.ask(d)
    except Exception as err:                                               # a crash of the reference is a fault of the reference
        bad.append("%s: the reference check fails: %s: %s" % (d.name, type(err).__name__, err))
        continue
    want = {k: x[k] for k in ("verdict", "check", "fact", "code", "tier", "holds") if k in x}
    if got != want:
        bad.append("%s: expected %s, the check gives %s" % (d.name, want, got))
    if x["verdict"] == "refused":
        first_to_fail.add(x["fact"])
        met.add(x["code"])
        bad += ["%s: the case names the fact %s and expects %s" % (d.name, c.get("fact"), x["fact"])] if c.get("fact") != x["fact"] else []
check("K3 every case gives what it expects (%d cases)" % n, bad)
GIVEN = ("code-repository",)                                                 # says what a check is given: no case is about it alone
check("K4 every fact of a check is the first not to hold in a case, and every code is met; every check, and every define that is no fact "
      "and does not only say what a check is given, is the entry of a case",
      ["no case for the fact %s of check.%s" % (f, k) for k, f in facts if f not in first_to_fail] + ["code %s is met by no case" % c for c in sorted(used - met)]
      + ["no case is about check.%s" % k for k in part["check"] if "check." + k not in entries]
      + ["no case is about define.%s" % n for n in part["define"] if n not in [f for _, f in facts] and n not in GIVEN and "define." + n not in entries], show=40)

# K5 revision 4 ------------------------------------------------------------------------------------------
SENT_TO = "the rules of the merge commit and of tiers"                      # how the rows of the parts before this one name it
BESIDE = {528: "how a path is folded", 529: "when a pattern fits", 584: "the grant of forge.push"}      # restated here beside the part that first held them


def nums(was):
    out = set()
    for w in was:
        x, _, y = w.partition("-")
        out |= set(range(int(x), int(y or x) + 1))
    return out


def walk(x, into, want):
    if isinstance(x, dict):
        if isinstance(x.get("was"), list) and want(x):
            into.update(nums(x["was"]))
        for v in x.values():
            walk(v, into, want)
    elif isinstance(x, list):
        for v in x:
            walk(v, into, want)


sent, held = set(), set()
for doc in (load(SPEC / "envelope.toml"), load(SPEC / "vocabulary.toml")) + tuple(parts(SPEC)):
    walk(doc, sent, lambda x: str(x.get("to", "")).startswith(SENT_TO))
walk(part, held, lambda x: True)
if a.rev4:
    text = pathlib.Path(a.rev4).read_text(encoding="utf-8").split("\n")
    bad = ["line %d was sent to this part, and no entry of it names it: %s" % (n, text[n - 1][:60]) for n in sorted(sent - held)
           if text[n - 1].strip() and not text[n - 1].startswith("#")]
    bad += ["line %d is named by an entry of this part; no row sends it here, and it is none of the lines this part restates beside another" % n
            for n in sorted(held - sent - set(BESIDE))]
    check("K5 every line of revision 4 that a row of the parts before this one sends to the rules of the merge commit and of tiers is named by an "
          "entry of this part, restated or moved on; this part names no other line but those it restates beside the part that first held them "
          "(%d lines sent; beside: %s)" % (len(sent), ", ".join("%d %s" % kv for kv in sorted(BESIDE.items()))), bad)
else:
    notes.append("Not checked: revision 4's lines (no --rev4).")

# K6 the roster cases ------------------------------------------------------------------------------------
HOMES = ("forge-push", "tier", "independence", "check-source", "skills-integrity", "q-definition-mismatch", "q-pointer-file", "q-default-branch")
POINTS_HERE = ("where the merge commit is checked", "where merges are judged", "the fourth area")
MINE = SUITE / "ledger" / "sealanes-1-stage-3-code-cases.toml"
want = [c["case"] for c in load(SUITE / "ledger" / "sealanes-1-cases.toml")["case"] if c["home"] in HOMES]
left = 0
for f in sorted((SUITE / "ledger").glob("sealanes-1-stage-3-*-cases.toml")):
    if f != MINE:
        more = [k for k, v in load(f)["case"].items() if v["status"] == "later" and any(p in v["why"] for p in POINTS_HERE)]
        want, left = want + more, left + len(more)
rows = load(MINE)["case"]
bad = ["%s has no row" % c for c in want if c not in rows] + ["%s is no roster case that this part owes a row" % c for c in rows if c not in want]
bad += ["%s is owed a row twice" % c for c in sorted({c for c in want if want.count(c) > 1})]
for old, row in rows.items():
    if row["status"] == "carried":
        bad += ["%s is carried by %s, which is no case" % (old, t) for t in row["to"] if not (SUITE / t / "expect.toml").exists()]
    elif row["status"] != "later" or not row.get("why"):
        bad.append("%s: a row is carried, or later with its reason" % old)
if a.sealanes:
    bad += ["%s is not in the clone of sealanes-tests" % c for c in want if not (pathlib.Path(a.sealanes) / "cases" / c / "manifest.toml").exists()]
else:
    notes.append("Not checked: that the roster cases exist (no --sealanes).")
by = {}
for row in rows.values():
    by[row["status"]] = by.get(row["status"], 0) + 1
check("K6 every roster case on who may push, the tier, independence, where a check comes from, skill folders, the pinned definition, the pointer "
      "file and the default branch, and every one that a ledger of an earlier part left for where merges are checked (%d), has its row: %s; "
      "%d of them with a result that differs, each with its reason" % (left, ", ".join("%s %d" % kv for kv in sorted(by.items())),
                                                                       sum(1 for r in rows.values() if r.get("changed"))), bad)

# K7 a refusal that no record can reach ------------------------------------------------------------------
# define.identities lets no governing hail stand that gives one identity to two holders, so no case can build it. The fact asks it of the
# state it reads all the same (the Owner's word of 12 Dec 2026); it is tried here on states written by hand.
change = {"commits": {"h": {"parents": []}, "w": {"parents": ["h"], "author": "one@example.org", "committer": "two@example.org"}}, "H": "h", "W": "w"}
other = {"commits": {"h": {"parents": []}, "w": {"parents": ["h"], "author": "two@example.org", "committer": "one@example.org"}}, "H": "h", "W": "w"}
state = lambda bot, **more: {"st": dict({"people": {"a": {"role": "member", "identities": ["one@example.org"]}}, "bots": {"t.b": {"identities": [bot]}}}, **more),
                             "out": {"keys": []}, "own": {}}
tried = [("the author's identity on a person and on a bot", change, state("one@example.org"), False),
         ("the committer's identity on a person and on a bot", other, state("one@example.org"), False),
         ("the author's identity live on a person and retired from a bot", change, state("three@example.org", **{"retired-identities": {"one@example.org": {"bot": "t.b"}}}), False),
         ("each identity on one holder alone", change, state("three@example.org"), True)]
check("K7 the fact merge-commits-tied refuses a state that gives an identity of a commit to two holders, live or retired, and lets one pass "
      "that gives it to one: no record that replays reaches the refusal, so it is tried on states written here (%d trials)" % len(tried),
      ["%s: the fact gives %s" % (name, K.f_merge_commits_tied(ch, v)) for name, ch, v, want_ in tried if K.f_merge_commits_tied(ch, v) is not want_])

# K8 the text --------------------------------------------------------------------------------------------
path = SPEC / "hail-2-draft-code.md"
made = render_code.render(SPEC, SUITE)
bad = [] if path.exists() and path.read_text(encoding="utf-8") == made else ["hail-2-draft-code.md is not what the generator gives"]
bad += ["%s.%s is not in the readable text" % (k, n) for k in ("check", "define", "code") for n in part.get(k, {}) if "`%s%s`" % ("" if k == "code" else k + ".", n) not in made]
check("K8 hail-2-draft-code.md equals what the generator gives, and names every entry", bad)

# K9 plain files -----------------------------------------------------------------------------------------
bad = []
files = [SPEC / "rules-1.toml", SPEC / "contract.toml"] + [HERE / n for n in ("parts.py", "code.py", "check_code.py", "render_code.py")]
files += [SUITE / "tools" / n for n in ("make_code_cases.py", "code_cases.py")] + [MINE]
for f in files:
    raw = f.read_bytes()
    if not raw.isascii() or b"\r" in raw or b"\t" in raw or any(line.endswith(b" ") for line in raw.split(b"\n")) or not raw.endswith(b"\n"):
        bad.append("%s is not plain ASCII with line feeds, no tab and no trailing space" % f.name)
check("K9 the contract files and the tools of this part are plain ASCII with line feeds, no tab and no trailing space (%d files)" % len(files), bad)

print()
for n_ in notes:
    print("NOTE " + n_)
print("NOT PROVEN by this run: that the rules are the right rules; that the reference check is right where no case looks; how a tool reads "
      "a code repository off git, and that it verifies the signature of a commit rightly; that a guard is there, and how it knows who pushes; "
      "the tier records.")
print("\n" + ("ALL CHECKS PASS" if not fails else "FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
