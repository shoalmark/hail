"""The checker of the vocabulary and of the rules of one hail of the hail/2 contract. It reads; it writes nothing.

Run from the hail repository:
  python3 -I tools/hailspec/check_vocabulary.py --cases <hail-vectors>/hail-2
      [--unicode <Assigned.txt of Unicode 13.0.0>] [--rev4 <hail-2-draft-rev4.md>] [--hail1 <hail-vectors clone>]

Exit 0 when no check fails. check.py checks the envelope; this file checks vocabulary.toml and the part of
rules-1.toml that reads one hail, on top of it.
"""
import argparse
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.vocab import Vocabulary  # noqa: E402
from hailspec import render_vocabulary  # noqa: E402
from hailspec.parts import halves  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
ap.add_argument("--cases", required=True)
ap.add_argument("--unicode")
ap.add_argument("--rev4")
ap.add_argument("--hail1")
a = ap.parse_args()
spec, suite = pathlib.Path(a.spec), pathlib.Path(a.cases)
fails, notes = [], []
FAMILIES = ("key-not-allowed missing-key keyword-form options retired reserved-marker time-form answer-form name-form reason-required "
            "session-distinct model-form written-against-form brief-form clarify-order decision-form options-only body-lines time-offset "
            "stop-subject id-form").split()


def check(name, bad, show=8):
    bad = list(bad)
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else ": " + "; ".join(map(str, bad[:show]))
                                                    + (" ... (%d in all)" % len(bad) if len(bad) > show else "")))
    if bad:
        fails.append(name)


contract = tomllib.loads((spec / "contract.toml").read_text(encoding="utf-8"))
env = tomllib.loads((spec / "envelope.toml").read_text(encoding="utf-8"))
voc = tomllib.loads((spec / "vocabulary.toml").read_text(encoding="utf-8"))
rul = halves(spec)[0]                                      # the rules of one hail; the part on the body has its own checker
kinds = contract["kind"]
FILES = (("vocabulary", voc), ("rules-1", rul))

# V1 kinds and fields ------------------------------------------------------------------------------
bad = []
HOLDS = {"vocabulary": {"define", "report", "marker", "key", "pattern", "set", "code", "moved", "dropped"},
         "rules-1": {"define", "hail", "use", "pattern", "set", "code", "moved", "dropped"}}
for fname, doc in FILES:
    for kind, entries in doc.items():
        if kind == "meta":
            continue
        if kind not in kinds or kind not in HOLDS[fname]:
            bad.append("%s: kind %s does not belong here" % (fname, kind))
            continue
        fields = kinds[kind]["fields"]
        rows = [("?", e) for e in entries] if isinstance(entries, list) else list(entries.items())
        for name, e in rows:
            bad += ["%s.%s: unknown field %s" % (kind, name, f) for f in e if f not in fields]
            bad += ["%s.%s: no %s" % (kind, name, f) for f, d in fields.items() if d.get("required") and f not in e]
check("V1 every entry of vocabulary.toml and rules-1.toml is of a kind its file holds, with its required fields and no unknown field", bad)

# V2 names -----------------------------------------------------------------------------------------
try:
    V = Vocabulary(str(spec), a.unicode, 1)        # the cases are those of a reader of rules 1
except Exception as err:                             # the reader cannot read the files: nothing below can be tried
    check("V0 the reference reader reads the contract files", ["%s: %s" % (type(err).__name__, err)])
    print("\nFAILED: " + "; ".join(fails))
    sys.exit(1)
bad = []
docs = (("envelope", env),) + FILES
for kind in ("define", "pattern", "set", "code", "report"):
    seen = {}
    for fname, doc in docs:
        for n in doc.get(kind, {}):
            if n in seen:
                bad.append("%s.%s stands in %s and in %s" % (kind, n, seen[n], fname))
            seen[n] = fname
own_patterns = dict(voc["pattern"])
own_patterns.update(rul["pattern"])
own_sets = dict(voc["set"])
own_sets.update(rul["set"])
own_codes = list(voc["code"]) + list(rul["code"])
patterns = set(env["pattern"]) | set(own_patterns)
for n, p in own_patterns.items():
    bad += ["pattern.%s names <%s>" % (n, r) for r in re.findall(r"<([a-z][a-z0-9-]*)>", p["re"]) if r not in patterns]
used_codes, used_sets, used_patterns = set(), {"retired-key", "retired-kind", "to-word", "to-all-marker", "copy-word", "signature-label"}, {"person-address", "keyword", "version-line"}
slot_keys = {s["key"] for s in env["slot"]}
for n, k in voc["key"].items():
    if k["value"] != "text":
        bad += ["key.%s names pattern %s" % (n, k["value"])] if k["value"] not in patterns else []
        used_patterns.add(k["value"])
    if "not" in k:
        bad += ["key.%s names pattern %s" % (n, k["not"])] if k["not"] not in patterns else []
        used_patterns.add(k["not"])
    bad += ["key.%s takes a form and has no code" % n] if (k["value"] != "text") != ("code" in k) else []
    bad += ["key.%s: a pattern it must not fit, and no form" % n] if "not" in k and k["value"] == "text" else []
    bad += ["key.%s is also a key of the envelope" % n] if n in slot_keys else []
    if "code" in k:
        used_codes.add(k["code"])
for n, u in rul["use"].items():
    bad += ["use.%s names no key of the vocabulary" % n] if n not in voc["key"] else []
    names = ([u["set"]] if "set" in u else []) + list(u.get("sets", {}).values())
    bad += ["use.%s names set %s" % (n, s) for s in names if s not in rul["set"]]
    bad += ["use.%s: sets names marker %s" % (n, m) for m in u.get("sets", {}) if m not in voc["marker"]]
    bad += ["use.%s names marker %s" % (n, m) for m in u.get("on", []) + u.get("off", []) if m not in voc["marker"]]
    bad += ["use.%s names pattern %s" % (n, u["pattern"])] if "pattern" in u and u["pattern"] not in patterns else []
    bad += ["use.%s names pattern %s" % (n, u["not"])] if "not" in u and u["not"] not in patterns else []
    bad += ["use.%s: a code where no value is judged, or none where one is" % n] if bool(names or set(u) & {"pattern", "not"}) != ("code" in u) else []
    bad += ["use.%s says nothing" % n] if not (names or set(u) & {"on", "off", "pattern", "not"}) else []
    used_sets |= set(names)
    used_patterns |= {u[k] for k in ("pattern", "not") if k in u}
    used_codes |= {u["code"]} if "code" in u else set()
for n, h in rul["hail"].items():
    bad += ["hail.%s names no marker of the vocabulary" % n] if n not in voc["marker"] else []
    bad += ["hail.%s needs %s, which no file names" % (n, key) for key in h.get("need", []) if key not in voc["key"] and key not in slot_keys]
    bad += ["hail.%s says nothing" % n] if not set(h) & {"re", "to", "sources", "from", "need", "unknown-keys"} else []
    bad += ["hail.%s says again what the vocabulary fixes: %s" % (n, k) for k in ("to", "sources") if k in h and k in voc["marker"].get(n, {})]
for _, doc in FILES:
    for e in doc["define"].values():
        used_codes |= ({e["code"]} if "code" in e else set()) | set(e.get("codes", {}))
all_codes = set(env["code"]) | set(own_codes)
bad += ["code %s is not declared" % c for c in sorted(used_codes - all_codes)]
bad += ["code %s is declared and used by no entry" % c for c in sorted(set(own_codes) - used_codes)]
bad += ["set.%s is used by no entry" % s for s in sorted(set(own_sets) - used_sets)]
for p in own_patterns.values():
    used_patterns |= set(re.findall(r"<([a-z][a-z0-9-]*)>", p["re"]))
bad += ["pattern.%s is used by no entry" % p for p in sorted(set(own_patterns) - used_patterns)]
check("V2 every name an entry uses is defined, no name stands in two files, and every code, set and pattern is used", bad)

# V3 patterns ----------------------------------------------------------------------------------------
bad = []
for n, p in own_patterns.items():
    bad += ["pattern.%s refuses its example %r" % (n, x) for x in p.get("ok", []) if not V.pat[n].fullmatch(x)]
    bad += ["pattern.%s takes its counter-example %r" % (n, x) for x in p.get("bad", []) if V.pat[n].fullmatch(x)]
    bad += ["pattern.%s has no example and no counter-example" % n] if not p.get("ok") or not p.get("bad") else []
check("V3 every pattern takes its examples and refuses its counter-examples (%d patterns, %d examples)" % (
    len(own_patterns), sum(len(p.get("ok", [])) + len(p.get("bad", [])) for p in own_patterns.values())), bad)

# V4 cases -------------------------------------------------------------------------------------------
entries = {"%s.%s" % (k, n) for f in (env, voc, rul) for k in ("form", "define", "block", "charset", "set", "limit", "pattern", "marker", "key",
                                                                   "hail", "use")
           for n in f.get(k, {})} | {"slot.%s" % s["key"] for s in env["slot"]}
cases, bad, proven, passing_rules, keys_passed = [], [], set(), set(), set()
for d in sorted((suite / "vocabulary").iterdir()):
    c = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))
    x = tomllib.loads((d / "expect.toml").read_text(encoding="utf-8"))
    cases.append((d.name, c, x))
    if c["rule"] not in entries:
        bad.append("%s: rule %s is no entry" % (d.name, c["rule"]))
    data = (d / "input.hail").read_bytes()
    r = V.read(data)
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
    for f in x.get("faults", []) + x.get("not-judged", []):
        bad += ["%s: code %s is not declared" % (d.name, f["code"])] if f["code"] not in all_codes else []
    if x["verdict"] == "pass":
        passing_rules.add(c["rule"])
        keys_passed |= {l.split(": ")[0] for l in data.decode("utf-8").split("\n") if ": " in l}
check("V4 the reference reader gives the expected verdict, faults in order, notices and hash on every case (%d cases)" % len(cases), bad, show=6)

# V5 proof -------------------------------------------------------------------------------------------
bad = ["%s with %s has no failing case" % pair for pair in sorted(V.declared() - proven)]
bad += ["marker.%s has no passing case that names it" % m for m in voc["marker"] if not voc["marker"][m].get("never") and "marker." + m not in passing_rules]
nowhere = {k for k, u in rul["use"].items() if u.get("on") == []}                 # a key that stands on no marker passes in no case; a case refuses it
bad += ["key.%s stands in no passing case" % k for k in voc["key"] if k not in keys_passed and k not in nowhere]
bad += ["key.%s stands on no marker and no case refuses it" % k for k in sorted(nowhere)
        if not any(x["verdict"] == "refuse" and any(f["location"] == "header " + k for f in x.get("faults", [])) for _, _, x in cases)]
check("V5 every entry with a code has a failing case; every marker and every key stands in a passing case (%d entry-code pairs)" % len(V.declared()), bad)

# V6 the lines of revision 4 -------------------------------------------------------------------------
if a.rev4:
    lines = pathlib.Path(a.rev4).read_text(encoding="utf-8").split("\n")
    need = {n for lo, hi in ((167, 218), (295, 343)) for n in range(lo, hi + 1)
            if lines[n - 1].strip() and not lines[n - 1].startswith("#") and not lines[n - 1].startswith("```")}
    have = set()
    for _, doc in FILES:
        for kind, es in doc.items():
            for e in (es if isinstance(es, list) else es.values() if kind != "meta" else []):
                for w in e.get("was", []):
                    lo, _, hi = w.partition("-")
                    have |= set(range(int(lo), int(hi or lo) + 1))
    check("V6 every line of revision 4's sections on keys and markers is restated, moved or dropped (%d lines)" % len(need),
          ["line %d: %s" % (n, lines[n - 1][:60]) for n in sorted(need - have)])
else:
    notes.append("V6 (lines of revision 4) was not run: no --rev4.")

# V7 the ledger of hail/1 cases ----------------------------------------------------------------------
ledger = tomllib.loads((suite / "ledger" / "hail-1-vocabulary-cases.toml").read_text(encoding="utf-8"))["case"]
frame = tomllib.loads((suite / "ledger" / "hail-1-frame-cases.toml").read_text(encoding="utf-8"))["case"]
names = {n for n, _, _ in cases}
bad = []
for old, row in ledger.items():
    if row["status"] == "carried":
        bad += ["%s: %s is no case" % (old, t) for t in row["to"] if t.split("/", 1)[1] not in names]
    elif row["status"] == "later" and row.get("stage") not in (3, 4):
        bad.append("%s: no later stage" % old)
    elif row["status"] == "retired" and not row.get("why"):
        bad.append("%s: retired without a reason" % old)
bad += ["%s is carried by a case and has no row" % o for _, c, _ in cases for o in c.get("carries", []) if o not in ledger]
bad += ["%s was left to stage 2 and has no row here" % o for o, row in frame.items() if row["status"] == "later" and row.get("stage") == 2 and o not in ledger]
bad += ["%s has a row in both ledgers and was not left to this stage" % o for o in ledger if o in frame and frame[o]["status"] != "later"]
if a.hail1:
    root = pathlib.Path(a.hail1)
    owed = set()
    for e in root.glob("*/expect.toml"):
        if tomllib.loads(e.read_text(encoding="utf-8")).get("rule") in FAMILIES and e.parent.name not in frame:
            owed.add(e.parent.name)
    bad += ["%s has no row" % o for o in sorted(owed - set(ledger))]
    bad += ["%s is in the ledger and not in hail-vectors" % o for o in sorted(ledger) if not (root / o).is_dir()]
    notes.append("Ledger: %d hail/1 cases have a row here (%d of the families of keys and markers were required)." % (len(ledger), len(owed)))
else:
    notes.append("The ledger was not compared with a clone of hail-vectors: no --hail1.")
by = {}
for row in ledger.values():
    by[row["status"]] = by.get(row["status"], 0) + 1
check("V7 every hail/1 case on keys and markers has its row: %s" % ", ".join("%s %d" % kv for kv in sorted(by.items())), bad)

# V8 the envelope's cases under the vocabulary -------------------------------------------------------
bad, told = [], 0
for d in sorted((suite / "envelope").iterdir()):
    x = tomllib.loads((d / "expect.toml").read_text(encoding="utf-8"))
    r = V.read((d / "input.hail").read_bytes())
    causes = [(f["code"], f["location"]) for f in x.get("not-judged", [])]
    said = tomllib.loads((d / "case.toml").read_text(encoding="utf-8")).get("under-rules-1", [])
    adds = [(f["code"], f["location"]) for f in said]              # what the case says the rules of version 1 add
    if x.get("faults") or x["reports"]:
        if r["verdict"] != x["verdict"] or r["reports"] != x["reports"] + ["vocabulary-not-checked"] or adds:
            bad.append("%s: the envelope's result is not kept" % d.name)
    elif [(f["code"], f["location"]) for f in r["faults"]] != adds or r["reports"] or [(f["code"], f["location"]) for f in r["not-judged"]] != causes:
        bad.append("%s: the envelope gives no fault and no notice, its case says the rules add %s, and this reading adds %s" % (
            d.name, adds, [(f["code"], f["location"]) for f in r["faults"] + r["not-judged"]]))
    told += bool(adds)
check("V8 every case of the envelope without fault and notice reads the same here, but for what its case says the rules of version 1 add (%d cases say so); every other keeps its result with the notice" % told, bad)

# V9 the readable text -------------------------------------------------------------------------------
path = spec / "hail-2-draft-vocabulary.md"
try:
    text = render_vocabulary.render(spec, suite)
    bad = [] if path.exists() and path.read_text(encoding="utf-8") == text else ["the file differs from the generation, or is missing"]
except Exception as error:
    bad = ["the generator cannot read the file: %r" % (error,)]
check("V9 spec/hail-2-draft-vocabulary.md equals what the generator gives", bad)

# V10 bytes ------------------------------------------------------------------------------------------
bad = []
files = [spec / "vocabulary.toml", spec / "rules-1.toml", spec / "contract.toml"] + sorted(HERE.glob("*.py")) + sorted((suite / "tools").glob("*.py"))
for f in files:
    t = f.read_bytes().decode("utf-8")
    if any(ord(ch) > 126 or (ord(ch) < 32 and ch != "\n") for ch in t) or any(l != l.rstrip() for l in t.split("\n")) or not t.endswith("\n"):
        bad.append(f.name)
check("V10 the contract files and the tools are plain ASCII with line feeds and no trailing space (%d files)" % len(files), bad)

print()
for n in notes:
    print("NOTE " + n)
print("NOT PROVEN by this run: that the rules are the right rules; that the reference reader is right where no case looks; "
      "anything that depends on more than one hail.")
print("\n" + ("ALL CHECKS PASS" if not fails else "FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
