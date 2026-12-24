"""The checker of the part of rules-1.toml that reads the body of a governing hail. It reads; it writes nothing.

    python3 -I tools/hailspec/check_body.py --cases <hail-vectors/hail-2> [--unicode <Assigned.txt>] [--rev4 <hail-2-draft-rev4.md>]
                                             [--sealanes <clone of sealanes-tests>]
"""
import argparse
import hashlib
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.body import BODY, Body  # noqa: E402
from hailspec import render_body  # noqa: E402
from hailspec.parts import halves, joined  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
ap.add_argument("--cases", required=True)
ap.add_argument("--unicode")
ap.add_argument("--rev4")
ap.add_argument("--sealanes")
a = ap.parse_args()
SPEC, SUITE = pathlib.Path(a.spec), pathlib.Path(a.cases)
fails, notes = [], []


def check(name, bad, show=8):
    bad = list(bad)
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else ": " + "; ".join(map(str, bad[:show]))
                                                    + (" ... (%d in all)" % len(bad) if len(bad) > show else "")))
    if bad:
        fails.append(name)


def load(p):
    return tomllib.loads(pathlib.Path(p).read_text(encoding="utf-8"))


contract, env, voc = (load(SPEC / (n + ".toml")) for n in ("contract", "envelope", "vocabulary"))
rul, data = halves(SPEC)                                   # the rules of one hail, and the part this checker holds
kinds = contract["kind"]
try:
    B = Body(str(SPEC), a.unicode, 1)                  # the reader of the cases that say no rules-held: it holds rules 1 alone
except Exception as err:                             # the reader cannot read the files: nothing below can be tried
    check("B0 the reference reader reads the contract files", ["%s: %s" % (type(err).__name__, err)])
    print("\nFAILED: " + "; ".join(fails))
    sys.exit(1)

# B1 kinds and fields ------------------------------------------------------------------------------
bad = joined(SPEC)
for kind, entries in data.items():
    if kind not in kinds:
        bad.append("unknown kind %s" % kind)
        continue
    fields = kinds[kind]["fields"]
    rows = [(e.get("path", "?"), e) for e in entries] if isinstance(entries, list) else list(entries.items())
    for name, e in rows:
        bad += ["%s.%s: unknown field %s" % (kind, name, f) for f in e if f not in fields]
        bad += ["%s.%s: no %s" % (kind, name, f) for f, d in fields.items() if d.get("required") and f not in e]
check("B1 rules-1.toml is its two parts together, and every entry of the body part is of a known kind, with its required fields and no unknown field", bad)

# B2 names -----------------------------------------------------------------------------------------
bad = []
for kind in ("define", "pattern", "set", "code", "limit"):
    for n in data.get(kind, {}):
        bad += ["%s.%s also stands in %s" % (kind, n, f) for f, doc in (("envelope", env), ("vocabulary", voc), ("rules-1", rul)) if n in doc.get(kind, {})]
patterns = set(B.raw)
for n, p in data["pattern"].items():
    bad += ["pattern.%s names <%s>" % (n, r) for r in re.findall(r"<([a-z][a-z0-9-]*)>", p["re"]) if r not in patterns]
used_codes, used_sets, used_patterns = set(), {"key-type", "isolation", "writes", "network", "escape", "held-by", "secrets"}, {"host", "port", "bot-pattern", "glob"}
paths, tables = set(), {"people", "teams", "kinds", "bots", "repositories"}
for f in data["field"]:
    key = (f["in"], f["path"])
    bad += ["field %s stands twice" % f["path"]] if key in paths else []
    paths.add(key)
    parent = f["path"].rsplit("/", 1)[0] if "/" in f["path"] else None
    bad += ["field %s has no table above it" % f["path"]] if parent and (f["in"], parent) not in paths else []
    bad += ["field %s names set %s" % (f["path"], f["set"])] if "set" in f and f["set"] not in data["set"] else []
    bad += ["field %s names pattern %s" % (f["path"], f[k]) for k in ("pattern", "key") if k in f and f[k] not in patterns]
    bad += ["field %s names table %s" % (f["path"], f["names"])] if "names" in f and f["names"] not in tables else []
    bad += ["field %s names standing %s" % (f["path"], s) for s in f.get("standing", []) if s not in data["set"]["standing"]["values"]]
    bad += ["field %s: team is %s" % (f["path"], f["team"])] if f.get("team", "plain") not in ("special", "plain") else []
    bad += ["field %s: need is %s" % (f["path"], f["need"])] if f.get("need", "always") not in ["always"] + data["set"]["signing"]["values"] else []
    bad += ["field %s: with is %s" % (f["path"], f["with"])] if f.get("with", "root-keys") != "root-keys" else []
    bad += ["field %s: a name in angle brackets and no key" % f["path"]] if f["path"].rsplit("/", 1)[-1].startswith("<") and f["type"] == "table" and "key" not in f and "identity" not in f["path"] else []
    used_sets |= {f["set"]} if "set" in f else set()
    used_patterns |= {f[k] for k in ("pattern", "key") if k in f}
    used_codes |= {f["code"]} if "code" in f else set()
for n, act in data["act"].items():
    bad += ["act %s: key %s is no grant key" % (n, k) for k in act["keys"] if k not in data["grant-key"]]
    bad += ["act %s needs %s, which it may not carry" % (n, k) for k in act["need"] if k not in act["keys"]]
    bad += ["act %s: holder %s" % (n, h) for h in act["holders"] if h not in ("bot", "person")]
    bad += ["act %s: record kind %s" % (n, r) for r in act.get("records", []) if r not in data["set"]["record-kind"]["values"]]
for kind in ("define", "limit"):
    for e in data[kind].values():
        used_codes |= ({e["code"]} if "code" in e else set()) | set(e.get("codes", {}))
steps = {}
for n in ("first-step", "second-step"):                # every rule that gives a code stands in one of the two steps
    listed = re.search(r"Its rules are ([^.]*)\.", data["define"].get(n, {}).get("text", ""))
    names = re.split(", | and ", listed.group(1)) if listed else []
    bad += ["define.%s names no rules" % n] if not names else []
    for x in names:
        bad += ["define.%s names %s, which is no rule" % (n, x)] if x not in data["define"] else []
        bad += ["define.%s stands in both steps, or twice in one" % x] if x in steps else []
        steps[x] = n
coded = {n for n, e in data["define"].items() if "code" in e or "codes" in e}
bad += ["define.%s gives a code and stands in neither step" % n for n in sorted(coded - set(steps) - {"body-toml"})]
bad += ["define.%s stands in a step and gives no code" % n for n in sorted(set(steps) - coded)]
all_codes = set(B.codes)
bad += ["code %s is not declared" % c for c in sorted(used_codes - all_codes)]
bad += ["code %s is declared and used by no entry" % c for c in sorted(set(data["code"]) - used_codes)]
bad += ["set.%s is used by no entry" % s for s in sorted(set(data["set"]) - used_sets)]
for p in data["pattern"].values():
    used_patterns |= set(re.findall(r"<([a-z][a-z0-9-]*)>", p["re"]))
bad += ["pattern.%s is used by no entry" % p for p in sorted(set(data["pattern"]) - used_patterns)]
check("B2 every name an entry uses is defined, none stands in another file, and every code, set and pattern is used", bad)

# B3 patterns ----------------------------------------------------------------------------------------


def dialect(r):
    """What a pattern holds that the kind pattern of contract.toml does not name: it names literals, classes, groups,
    alternation and repetition; a class that is not negated names ASCII characters alone."""
    out, i, quant = [], 0, False
    while i < len(r):
        ch = r[i]
        if ch == "\\":
            if r[i + 1:i + 2].isalnum():
                out.append("the escape \\" + r[i + 1:i + 2])
            i, quant = i + 2, False
            continue
        if ch == "[":
            j = i + 1 + (r[i + 1:i + 2] == "^")
            j += r[j:j + 1] == "]"
            while j < len(r) and r[j] != "]":
                if r[j] == "\\":
                    if r[j + 1:j + 2].isalnum() and not (r[j + 1:j + 2] == "n" and r[i + 1:i + 2] == "^"):
                        out.append("the escape \\%s in a class" % r[j + 1:j + 2])
                    j += 1
                j += 1
            i, quant = j + 1, False
            continue
        if ch == "(" and r[i + 1:i + 2] == "?":
            out += [] if r[i + 1:i + 3] == "?:" else ["a group that is more than a group"]
            i, quant = i + 3, False
            continue
        out += ["a full stop that stands for any character"] if ch == "." else []
        out += ["an anchor"] if ch in "^$" else []
        out += ["a repetition upon a repetition"] if ch in "*+?" and quant else []
        quant = ch in "*+?}"
        i += 1
    return out


bad = []
for doc in (env, voc, rul, data):                          # every pattern of the four contract files
    for n, p in doc.get("pattern", {}).items():
        bad += ["pattern.%s holds %s" % (n, x) for x in dialect(p["re"])]
for n, p in data["pattern"].items():
    bad += ["pattern.%s refuses its example %r" % (n, x) for x in p.get("ok", []) if not B.pat[n].fullmatch(x)]
    bad += ["pattern.%s takes its counter-example %r" % (n, x) for x in p.get("bad", []) if B.pat[n].fullmatch(x)]
    bad += ["pattern.%s has no example and no counter-example" % n] if not p.get("ok") or not p.get("bad") else []
check("B3 every pattern is of the contract's kind of pattern, takes its examples and refuses its counter-examples (%d patterns, %d examples)" % (
    len(data["pattern"]), sum(len(p.get("ok", [])) + len(p.get("bad", [])) for p in data["pattern"].values())), bad)

# B4 cases -------------------------------------------------------------------------------------------
entries = {"%s.%s" % (k, n) for doc in (env, voc, rul, data) for k in ("form", "define", "block", "charset", "set", "limit", "pattern", "marker", "key",
                                                                         "hail", "use") if isinstance(doc.get(k), dict) for n in doc[k]}
cases, bad, proven, passed = [], [], set(), []
for d in sorted((SUITE / "governance").iterdir()):
    c, x = load(d / "case.toml"), load(d / "expect.toml")
    if c.get("rules-held", 1) > 1:                          # B11
        continue
    cases.append((d.name, c, x))
    bad += ["%s: rule %s is no entry" % (d.name, c["rule"])] if c["rule"] not in entries else []
    bad += ["%s: the name of a case holds only a to z, digits and hyphens" % d.name] if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", d.name) else []
    raw = (d / "input.hail").read_bytes()
    try:
        r = B.read(raw)
    except Exception as error:
        bad.append("%s: the reference reader fails: %r" % (d.name, error))
        continue
    want = (x["verdict"], [(f["code"], f["location"]) for f in x.get("faults", [])], [(f["code"], f["location"]) for f in x.get("not-judged", [])],
            x["reports"], x["file-sha256"], x["fault-count"])
    got = (r["verdict"], [(f["code"], f["location"]) for f in r["faults"]], [(f["code"], f["location"]) for f in r["not-judged"]],
           r["reports"], r["file-sha256"], len(r["faults"]))
    if want != got:
        bad.append("%s: expected %s, the reference reader gives %s" % (d.name, want[:4], got[:4]))
        continue
    given = r["faults"] + r["not-judged"]
    if given and c["rule"] not in {f["entry"] for f in given}:
        bad.append("%s: names rule %s, and its faults come from %s" % (d.name, c["rule"], sorted({f["entry"] for f in given})))
    proven |= {(f["entry"], f["code"]) for f in given}
    bad += ["%s: code %s is not declared" % (d.name, f["code"]) for f in x.get("faults", []) + x.get("not-judged", []) if f["code"] not in all_codes]
    listed = [f["location"] for f in x.get("faults", [])]
    bad += ["%s: the faults are not in the order of their locations" % d.name] if listed != sorted(listed, key=lambda s: s.encode()) else []
    if x["verdict"] == "pass":
        passed.append(raw)
check("B4 the reference reader gives the expected verdict, faults in order and hash on every case (%d cases)" % len(cases), bad, show=6)

# B5 proof -------------------------------------------------------------------------------------------
bad = ["%s with %s has no failing case" % pair for pair in sorted(B.declared() - proven)]
seen_paths, seen_acts = set(), set()


def walk(node, table, path, into):
    for k, v in table.items():
        kid = node["kids"].get(k) or node["kids"].get("*")
        if kid is None:
            continue
        into.add(kid["field"]["path"])
        if isinstance(v, dict):
            walk(kid, v, kid["field"]["path"], into)
        if kid["field"]["type"] == "grants" and isinstance(v, list):
            seen_acts.update(g.get("act") for g in v if isinstance(g, dict))


for raw in passed:
    lines = raw.decode("utf-8").split("\n")[:-1]
    s = next(i for i, l in enumerate(lines) if l.startswith("sources:"))
    marker = next(l for l in lines if l.startswith("marker: "))[8:]
    if marker not in BODY:                                                     # a plain hail: it stands in this suite for the cap of its file
        continue
    kind = BODY[marker]
    into = set()
    walk(B.tree[kind], tomllib.loads("\n".join(lines[s + 1:-1]) + "\n"), "", into)
    seen_paths |= {(kind, p) for p in into}
bad += ["field %s stands in no passing case" % p for k, p in sorted(paths - seen_paths)]
bad += ["act %s stands in no passing case" % n for n, act in data["act"].items() if act["holders"] and n not in seen_acts]
check("B5 every entry with a code has a failing case; every field and every act a grant may name stands in a passing case (%d entry-code pairs, "
      "%d fields, %d acts)" % (len(B.declared()), len(paths), len(data["act"])), bad, show=40)

# B6 the lines of revision 4 -------------------------------------------------------------------------
RANGES = ((448, 449), (451, 451), (453, 511), (513, 515), (526, 531), (537, 537), (572, 588), (591, 593), (682, 682), (686, 690))
if a.rev4:
    lines = pathlib.Path(a.rev4).read_text(encoding="utf-8").split("\n")
    need = {n for lo, hi in RANGES for n in range(lo, hi + 1) if lines[n - 1].strip() and not lines[n - 1].startswith("#")}
    have = set()
    for kind, es in data.items():
        for e in (es if isinstance(es, list) else es.values()):
            for w in e.get("was", []):
                lo, _, hi = w.partition("-")
                have |= set(range(int(lo), int(hi or lo) + 1))
    check("B6 every line of revision 4's tables of the governance body, its primitives, the acts and the key types is restated, moved or dropped (%d lines)"
          % len(need), ["line %d: %s" % (n, lines[n - 1][:70]) for n in sorted(need - have)], show=30)
else:
    notes.append("B6 (lines of revision 4) was not run: no --rev4.")

# B7 the ledger of the roster cases ------------------------------------------------------------------
ledger = load(SUITE / "ledger" / "sealanes-1-stage-2-cases.toml")["case"]
whole = load(SUITE / "ledger" / "sealanes-1-cases.toml")
owed = {c["case"]: c for c in whole["case"] if whole["home"][c["home"]]["kind"] == "rewrite" and whole["home"][c["home"]].get("stage") == 2}
names = {n for n, _, _ in cases}
bad = ["%s has no row" % n for n in sorted(set(owed) - set(ledger))] + ["%s is no roster case of this stage" % n for n in sorted(set(ledger) - set(owed))]
for n, row in ledger.items():
    if row["status"] == "carried":
        bad += ["%s: %s is no case" % (n, t) for t in row["to"] if t.split("/", 1)[1] not in names]
    elif row.get("stage") not in (3, 4) or not row.get("why"):
        bad.append("%s: left to a later stage without stage or reason" % n)
bad += ["%s is carried by a case and has no row" % o for _, c, _ in cases for o in c.get("carries", []) if o not in ledger]
if a.sealanes:
    root = pathlib.Path(a.sealanes) / "cases"
    bad += ["%s: the manifest of the roster case is missing or has another sum" % n for n, row in ledger.items()
            if not (root / n / "manifest.toml").is_file()
            or hashlib.sha256((root / n / "manifest.toml").read_bytes()).hexdigest() != row["manifest-sha256"]]
else:
    notes.append("The ledger was not compared with a clone of sealanes-tests: no --sealanes.")
by = {}
for row in ledger.values():
    by[row["status"]] = by.get(row["status"], 0) + 1
changed = sum(1 for row in ledger.values() if row.get("changed"))
check("B7 every roster case sorted to stage 2 has its row: %s; %d of them with a result that differs, each with its reason" % (
    ", ".join("%s %d" % kv for kv in sorted(by.items())), changed), bad)

# B8 the rows lifted from revision 4 -----------------------------------------------------------------
lifted = load(HERE / "rev4-rows" / "lifted-rows.toml")
have = set()
for kind, es in data.items():
    for e in (es if isinstance(es, list) else es.values()):
        for w in e.get("was", []):
            lo, _, hi = w.partition("-")
            have |= set(range(int(lo), int(hi or lo) + 1))
bad = ["row of line %d (%s) is restated by no entry" % (r["was"], next(iter(r.values())) if False else list(r.values())[1][:40])
       for kind in ("field", "act", "namespace", "limit") for r in lifted[kind] if r["was"] not in have and "held-by" not in r]
check("B8 every row lifted from revision 4's tables is restated, moved or dropped (%d rows)" % sum(len(lifted[k]) for k in ("field", "act", "namespace", "limit")), bad)

# B9 the readable text -------------------------------------------------------------------------------
path = SPEC / "hail-2-draft-governance.md"
try:
    text = render_body.render(SPEC, SUITE)
    bad = [] if path.exists() and path.read_text(encoding="utf-8") == text else ["the file differs from the generation, or is missing"]
    bad += ["define.%s is not in the readable text" % n for n in data["define"] if "`define.%s`" % n not in text]
    bad += ["%s.%s is not in the readable text" % (k, n) for k in ("set", "pattern", "limit", "act", "code") for n in data[k]
            if "`%s`" % (("limit." + n) if k == "limit" else n) not in text]
except Exception as error:
    bad = ["the generator cannot read the data: %r" % (error,)]
check("B9 hail-2-draft-governance.md equals what the generator gives", bad)

# B10 bytes ------------------------------------------------------------------------------------------
bad = []
files = [SPEC / "rules-1.toml", SPEC / "contract.toml"] + sorted(HERE.glob("*.py")) + sorted((SUITE / "tools").glob("*.py"))
for f in files:
    t = f.read_bytes().decode("utf-8")
    if any(ord(ch) > 126 or (ord(ch) < 32 and ch != "\n") for ch in t) or any(l != l.rstrip() for l in t.split("\n")) or not t.endswith("\n"):
        bad.append(f.name)
check("B10 the data and the tools are plain ASCII with line feeds and no trailing space (%d files)" % len(files), bad)

# B11 rules 2: the cases whose reader holds rules-2.toml too ------------------------------------------
B2 = Body(str(SPEC), a.unicode, 2)
two_data = halves(SPEC, 2)[1]
two, bad, held_acts = 0, [], set()
for d in sorted((SUITE / "governance").iterdir()):
    c, x = load(d / "case.toml"), load(d / "expect.toml")
    if c.get("rules-held", 1) == 1:
        continue
    two += 1
    bad += ["%s: rule %s is no entry" % (d.name, c["rule"])] if c["rule"] not in entries else []
    bad += ["%s: the name of a case of rules 2 begins rules-2-" % d.name] if not re.fullmatch("rules-2(-[a-z0-9]+)+", d.name) else []
    raw = (d / "input.hail").read_bytes()
    r = B2.read(raw)
    want = (x["verdict"], [(f["code"], f["location"]) for f in x.get("faults", [])], [(f["code"], f["location"]) for f in x.get("not-judged", [])],
            x["reports"], x["file-sha256"], x["fault-count"])
    got = (r["verdict"], [(f["code"], f["location"]) for f in r["faults"]], [(f["code"], f["location"]) for f in r["not-judged"]],
           r["reports"], r["file-sha256"], len(r["faults"]))
    if want != got:
        bad.append("%s: expected %s, the reference reader gives %s" % (d.name, want[:4], got[:4]))
        continue
    given = r["faults"] + r["not-judged"]
    if given and c["rule"] not in {f["entry"] for f in given}:
        bad.append("%s: names rule %s, and its faults come from %s" % (d.name, c["rule"], sorted({f["entry"] for f in given})))
    stated = re.search(rb"\nrules-version = ([0-9]+)\n", raw)
    if x["verdict"] == "pass" and stated and stated.group(1) == b"2":
        doc = tomllib.loads(raw.decode("utf-8").split("\nsources: 0\n")[1].rsplit("\n" + B2.env.plain["end"], 1)[0])
        held_acts |= {g["act"] for t in ("bots", "people") for e in doc.get(t, {}).values() for g in e.get("grants", [])}
bad += ["act %s, which rules 2 opens to a grant, stands in no passing case of rules 2" % n for n, act in two_data["act"].items()
        if act["holders"] and not data["act"].get(n, {}).get("holders") and n not in held_acts]
check("B11 rules 2: a reader that holds rules-2.toml gives the expected verdict, faults and hash on every case of it, and every act that rules 2 "
      "opens to a grant stands in a passing case (%d cases)" % two, bad, show=6)

print()
for n in notes:
    print("NOTE " + n)
print("NOT PROVEN by this run: that the rules are the right rules; that the reference reader is right where no case looks; "
      "anything that compares two governing hails or reads a record.")
print("\n" + ("ALL CHECKS PASS" if not fails else "FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
