"""The checker of the hail/2 contract. It reads; it writes nothing.

Run from the hail repository:
  python3 -I tools/hailspec/check.py --cases <hail-vectors>/hail-2
      [--unicode <Assigned.txt of Unicode 13.0.0>] [--rev4 <hail-2-draft-rev4.md>] [--hail1 <hail-vectors clone>]

Exit 0 when no check fails. The last lines say what the run does not prove.
"""
import argparse
import itertools
import pathlib
import re
import sys
import tomllib
import unicodedata

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.frame import Envelope, _Out  # noqa: E402
from hailspec import render  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
ap.add_argument("--cases", required=True)
ap.add_argument("--unicode")
ap.add_argument("--rev4")
ap.add_argument("--hail1")
a = ap.parse_args()
spec, suite = pathlib.Path(a.spec), pathlib.Path(a.cases)
fails, notes = [], []


def check(name, bad, show=8):
    bad = list(bad)
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else ": " + "; ".join(map(str, bad[:show]))
                                                    + (" \u2026 (%d in all)" % len(bad) if len(bad) > show else "")))
    if bad:
        fails.append(name)


contract = tomllib.loads((spec / "contract.toml").read_text(encoding="utf-8"))
env = tomllib.loads((spec / "envelope.toml").read_text(encoding="utf-8"))
kinds = contract["kind"]

# 1. every entry is of a known kind, with its required fields and no unknown field -------------
bad = []
for kind, entries in env.items():
    if kind == "meta":
        continue
    if kind not in kinds:
        bad.append("unknown kind %s" % kind)
        continue
    fields = kinds[kind]["fields"]
    rows = entries if isinstance(entries, list) else list(entries.items())
    for row in rows:
        name, e = (row if isinstance(row, tuple) else (row.get("key") or row.get("name") or "?", row))
        bad += ["%s.%s: unknown field %s" % (kind, name, f) for f in e if f not in fields]
        bad += ["%s.%s: no %s" % (kind, name, f) for f, d in fields.items() if d.get("required") and f not in e]
check("1 every entry of envelope.toml is of a known kind, with its required fields and no unknown field", bad)

# 2. every name an entry uses is defined; every code and report is used ------------------------
try:
    E = Envelope(str(spec / "envelope.toml"), a.unicode)
except Exception as err:                             # the reader cannot read the file: nothing below can be tried
    check("0 the reference reader reads envelope.toml", ["%s: %s" % (type(err).__name__, err)])
    print("\nFAILED: " + "; ".join(fails))
    sys.exit(1)
bad, used_patterns, used_codes = [], set(), set()


def refs(text):
    return re.findall(r"<([a-z][a-z0-9-]*)>", text)


for n, p in env["pattern"].items():
    for r in refs(p["re"]):
        used_patterns.add(r)
        if r not in env["pattern"]:
            bad.append("pattern.%s names <%s>" % (n, r))
for s in env["source"] + env["source-fault"]:
    for r in refs(s["re"]):
        used_patterns.add(r)
        if r not in env["pattern"]:
            bad.append("source names <%s>" % r)
for s in env["slot"]:
    if "value" in s:
        used_patterns.add(s["value"])
        if s["value"] not in env["pattern"]:
            bad.append("slot %s names pattern %s" % (s["key"], s["value"]))
used_patterns |= {env["form"]["named"]["word"], env["block"]["signature"]["line"], "armor-line", "frame-line", "opening-line", "key", "digit"}
for n, e in env["block"].items():                    # kind block: a name of the first line stands in the last line too
    held = [re.findall(r"<([a-z][a-z0-9-]*)>", e[f]) for f in ("begin", "end")]
    used_patterns |= set(held[0])
    bad += ["block.%s names <%s>" % (n, r) for r in held[0] if r not in env["pattern"]]
    if sorted(held[0]) != sorted(held[1]) or len(set(held[0])) != len(held[0]):
        bad.append("block.%s: its two lines do not hold the same names, each once" % n)
for kind in ("form", "define", "block", "charset", "set", "limit"):
    for n, e in env.get(kind, {}).items():
        used_codes |= ({e["code"]} if "code" in e else set()) | set(e.get("codes", {}))
used_codes |= {s["code"] for s in env["slot"] if "code" in s} | {s["code"] for s in env["source-fault"]}
bad += ["code %s is not declared" % c for c in sorted(used_codes - set(env["code"]))]
bad += ["code %s is declared and used by no entry" % c for c in sorted(set(env["code"]) - used_codes)]
bad += ["pattern.%s is used by no entry" % p for p in sorted(set(env["pattern"]) - used_patterns)]
check("2 every name an entry uses is defined, and every pattern and code is used", bad)

# 3. the envelope names nothing of another layer ------------------------------------------------
OTHER = ("INFORMATION ADVICE WARNING QUESTION ANSWER REQUEST STOP RECEIVED WILCO DONE DECLINED GOVERNANCE PROFILE REDACTION "
         "DECISION VERDICT EXPIRE AWAY BACK INSTRUCTION START CLAIM RELEASE USAGE supersedes repositories events/ hail.toml "
         "rules-version tombstone owner record").split()
bad = []
for n, e in env["define"].items():
    bad += ["define.%s names %s" % (n, w) for w in OTHER if re.search(r"(?<![A-Za-z-])%s(?![A-Za-z-])" % re.escape(w), e["text"])]
check("3 no binding sentence of the envelope names a marker, a vocabulary key or a governance table", bad)

# 4. patterns hold their own examples ------------------------------------------------------------
bad = []
for n, p in env["pattern"].items():
    bad += ["pattern.%s refuses its example %r" % (n, x) for x in p.get("ok", []) if not E.pat[n].fullmatch(x)]
    bad += ["pattern.%s takes its counter-example %r" % (n, x) for x in p.get("bad", []) if E.pat[n].fullmatch(x)]
# define.body bars an armor line from the body, so that no body line can be taken for a line of a block:
# every first and last line of a block, with any label, must be an armor line. Tried with every text of
# up to five characters over a small alphabet that fits the label's pattern, and with the pattern's examples.
tried = 0
for n, e in env["block"].items():
    names = re.findall(r"<([a-z][a-z0-9-]*)>", e["begin"])
    if len(names) > 1 or any(r not in env["pattern"] for r in names):
        continue                                     # check 2 names it
    texts = [""]
    if names:
        short = ["".join(t) for k in range(0, 6) for t in itertools.product("AZ09 a-", repeat=k)]
        texts = [t for t in short + env["pattern"][names[0]].get("ok", []) if E.pat[names[0]].fullmatch(t)]
    for t in texts:
        for f in ("begin", "end"):
            line = e[f].replace("<%s>" % names[0], t) if names else e[f]
            tried += 1
            if not E.pat["armor-line"].fullmatch(line):
                bad.append("block.%s: its line %r is no armor line" % (n, line))
check("4 every pattern takes its examples and refuses its counter-examples (%d patterns, %d examples); every line that begins or ends a block is an armor line (%d lines tried)" % (
    len(env["pattern"]), sum(len(p.get("ok", [])) + len(p.get("bad", [])) for p in env["pattern"].values()), tried), bad[:12])

# 5. every case gives the expected result --------------------------------------------------------
entries = {"%s.%s" % (k, n) for k in ("form", "define", "block", "charset", "set", "limit", "pattern") for n in env.get(k, {})}
entries |= {"slot.%s" % s["key"] for s in env["slot"]}
cases, bad, proven, seen_codes, seen_reports, rules_named = [], [], set(), set(), set(), set()
for d in sorted((suite / "envelope").iterdir()):
    c = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))
    x = tomllib.loads((d / "expect.toml").read_text(encoding="utf-8"))
    cases.append((d.name, c, x))
    if c["rule"] not in entries:
        bad.append("%s: rule %s is no entry" % (d.name, c["rule"]))
    rules_named.add(c["rule"])
    r = E.read((d / "input.hail").read_bytes())
    want_f = [(f["code"], f["location"]) for f in x.get("faults", [])]
    want_n = [(f["code"], f["location"]) for f in x.get("not-judged", [])]
    got_f = [(f["code"], f["location"]) for f in r["faults"]]
    got_n = [(f["code"], f["location"]) for f in r["not-judged"]]
    if (r["verdict"], got_f, got_n, r["reports"], r["file-sha256"], len(got_f)) != (
            x["verdict"], want_f, want_n, x["reports"], x["file-sha256"], x["fault-count"]):
        bad.append("%s: expected %s %s %s %s, the reference reader gives %s %s %s %s" % (
            d.name, x["verdict"], want_f, want_n, x["reports"], r["verdict"], got_f, got_n, r["reports"]))
        continue
    given = r["faults"] + r["not-judged"]
    if given and c["rule"] not in {f["entry"] for f in given}:
        bad.append("%s: names rule %s, and its faults come from %s" % (d.name, c["rule"], sorted({f["entry"] for f in given})))
    proven |= {(f["entry"], f["code"]) for f in given}
    seen_codes |= {f[0] for f in want_f + want_n}
    seen_reports |= set(x["reports"])
check("5 the reference reader gives the expected verdict, faults in order, notices and hash on every case (%d cases)" % len(cases), bad, show=6)

# 6. every entry that carries a code is held by a case; every code and report is met -----------
bad = ["%s with %s has no case" % pair for pair in sorted(E.declared() - proven)]
bad += ["code %s is expected by no case" % c for c in sorted(set(env["code"]) - seen_codes)]
bad += ["report %s is expected by no case" % c for c in sorted(set(env["report"]) - seen_reports)]
owed = sorted("define.%s" % n for n, e in env["define"].items() if e["proven"] != "hail-2/envelope")
bad += ["define.%s is proven in this suite and named by no case" % n for n, e in env["define"].items()
        if e["proven"] == "hail-2/envelope" and "define.%s" % n not in rules_named and not any(p[0] == "define.%s" % n for p in proven)]
check("6 every entry with a code has a failing case, and every code and report is met (%d entry-code pairs)" % len(E.declared()), bad)
if owed:
    notes.append("Proof owed by a later file: %s." % ", ".join(owed))
if not any(x["verdict"] == "pass" for _, _, x in cases):
    fails.append("no passing case")

# 7. the lines of revision 4's frozen sections are all accounted for ----------------------------
if a.rev4:
    lines = pathlib.Path(a.rev4).read_text(encoding="utf-8").split("\n")
    need = set()
    for lo, hi in ((53, 101), (137, 166), (220, 293)):
        for n in range(lo, hi + 1):
            l = lines[n - 1]
            if l.strip() and not l.startswith("#") and not l.startswith("```"):
                need.add(n)
    have = set()
    for kind, es in env.items():
        rows = es if isinstance(es, list) else (es.values() if isinstance(es, dict) and kind != "meta" else [])
        for e in rows:
            for w in e.get("was", []) if isinstance(e, dict) else []:
                lo, _, hi = w.partition("-")
                have |= set(range(int(lo), int(hi or lo) + 1))
    missing = sorted(need - have)
    check("7 every line of revision 4's frozen sections is restated or moved, with its reason (%d lines)" % len(need),
          ["line %d: %s" % (n, lines[n - 1][:60]) for n in missing])
else:
    notes.append("Check 7 (lines of revision 4) was not run: no --rev4.")

# 8. the ledger of hail/1 cases -----------------------------------------------------------------
ledger = tomllib.loads((suite / "ledger" / "hail-1-frame-cases.toml").read_text(encoding="utf-8"))["case"]
names = {n for n, _, _ in cases}
carries = {old for _, c, _ in cases for old in c.get("carries", [])}
bad = []
for old, row in ledger.items():
    if row["status"] == "carried":
        bad += ["%s: %s is no case" % (old, t) for t in row["to"] if t.split("/", 1)[1] not in names]
    elif row["status"] == "later" and row.get("stage") not in (2, 3, 4):
        bad.append("%s: no stage" % old)
bad += ["%s is carried by a case and has no row" % o for o in sorted(carries - set(ledger))]
if a.hail1:
    root = pathlib.Path(a.hail1)
    fam = re.compile(r"^(canonical|control|frame|header|id|time|re|receipt|body|ask|marker|signature|to|from|missing)-")
    universe = {p.name for p in root.iterdir() if p.is_dir() and fam.match(p.name)}
    universe |= {"edition-3/" + p.name for p in (root / "edition-3").iterdir() if p.is_dir()}
    bad += ["%s has no row" % o for o in sorted(universe - set(ledger))]
    bad += ["%s is in the ledger and not in hail-vectors" % o for o in sorted(ledger) if not (root / o).is_dir()]
    notes.append("Ledger: %d hail/1 cases have a row (%d of the frame families and edition-3 were required)." % (len(ledger), len(universe)))
else:
    notes.append("The ledger was not compared with a clone of hail-vectors: no --hail1.")
by = {}
for row in ledger.values():
    by[row["status"]] = by.get(row["status"], 0) + 1
check("8 every hail/1 case on frames has its row: %s" % ", ".join("%s %d" % kv for kv in sorted(by.items())), bad)

# 9. the readable text is the generated one ------------------------------------------------------
path = spec / "hail-2-draft.md"
try:
    text = render.render(spec, suite)
    bad = [] if path.exists() and path.read_text(encoding="utf-8") == text else ["the file differs from the generation, or is missing"]
    bad += ["%s.%s is not in the readable text" % (k, n) for k in ("define", "set", "form", "block", "charset") for n in env.get(k, {})
            if "`%s.%s`" % (k, n) not in text]
except Exception as error:                                 # a contract the generator cannot read is a failed check, not a crash
    bad = ["the generator cannot read the contract: %r" % (error,)]
check("9 spec/hail-2-draft.md equals what the generator gives, and names every entry", bad)

# 10. what a case states is defined by the contract ---------------------------------------------
bad = ["contract.toml, result, lacks %s" % k for k in ("verdict", "exit", "once", "order") if k not in contract.get("result", {})]
forms = []
for loc in env["location"].values():
    rx = re.escape(loc["form"]).replace("<key>", "(?:%s)" % E.expand("<key>")).replace("<n>", "[1-9][0-9]*")
    forms.append(re.compile(rx))
for name, _, x in cases:
    for f in x.get("faults", []) + x.get("not-judged", []):
        if not any(rx.fullmatch(f["location"]) for rx in forms):
            bad.append("%s: location %r has no declared form" % (name, f["location"]))
        if f["code"] not in env["code"]:
            bad.append("%s: code %s is not declared" % (name, f["code"]))
    listed = [(f["code"], f["location"]) for f in x.get("faults", [])]
    if len(set(listed)) != len(listed):
        bad.append("%s: a code stands twice at one location" % name)
    bad += ["%s: notice %s is not declared" % (name, r) for r in x["reports"] if r not in env["report"]]
check("10 the contract states verdict, count and order of faults; every location and notice a case names is declared (%d location forms)" % len(forms), bad)

# 11. bytes of the contract files ----------------------------------------------------------------
bad = []
files = [spec / "contract.toml", spec / "envelope.toml"] + sorted(HERE.glob("*.py")) + sorted((suite / "tools").glob("*.py"))
for f in files:
    raw = f.read_bytes()
    t = raw.decode("utf-8")
    if any(ord(ch) > 126 or (ord(ch) < 32 and ch != "\n") for ch in t) or any(l != l.rstrip() for l in t.split("\n")) or not t.endswith("\n"):
        bad.append(f.name)
check("11 the contract files and the tools are plain ASCII with line feeds and no trailing space (%d files)" % len(files), bad)

# 12. the forms of a source are apart, and a reserved name is refused with one code ------------------
# A value fits one form at most, so the order in which the forms are tried decides nothing. A value that begins with
# a reserved name of a repository and a colon is of the form that begins so, or is refused; and no value that is
# taken names a repository or a store by a reserved name. Of the values that are refused: one is said to lack its
# sha256 exactly where it is taken once a sha256 is written after it; and one that is a reserved name, or begins with
# it and a colon or an at sign, has no other code than that and the code of the reserved names. Tried on values built
# from parts, right and wrong.
bad = []
reserved = env["set"]["reserved-repo-name"]["values"]
own = {w: [s["name"] for s in env["source"] if s["re"].startswith(w + ":")] for w in reserved}
c1, c2, h64 = "9" * 40, "1" * 40, "6" * 64
repos = ["workbook", "media", "a", "assets", "asset-1", "Media"] + reserved
paths = [None, "a.png", "charts/q3.png", ".x/..y", "a:b", "/a", "a/", "a/../b", "a b", ""]
tails = ["", "@" + c1, "@%s..%s" % (c2, c1), "@%s:2-3" % c1, "@%s:2-3 key" % c1, "@" + c1[:7], ":2-3", "@" + c1.upper()]
hashes = ["", " sha256 " + h64, " sha256 abc", "  sha256 " + h64, " sha256 " + h64.replace("6", "A"), " sha512 " + h64]
heads = [""] + [w + ":" for w in reserved] + [w.capitalize() + ":" for w in reserved] + ["hail:"]
values = sorted({h + r + ("" if p is None else ":" + p) + t + x for h in heads for r in repos for p in paths for t in tails for x in hashes})


def found(v):
    """(taken, the codes) of a source value."""
    o = _Out(E, b"")
    E.source(o, v, "source 1", (0, 0))
    return not o.f and not o.n, sorted(c for c, _ in list(o.f) + list(o.n))


taken = 0
lacks, form = "h-source-hash-required", env["set"]["reserved-repo-name"]["code"]
for v in values:
    fits = [name for name, p in E.sources if p.fullmatch(v)]
    if len(fits) > 1:
        bad.append("%r fits the forms %s" % (v, " and ".join(fits)))
    ok, codes = found(v)
    taken += ok
    whole = found(v + " sha256 " + h64)[0]
    if not ok and len(codes) != 1:
        bad.append("%r is refused with the codes %s" % (v, codes))
    if not ok and (codes == [lacks]) != whole:
        bad.append("%r: %s, and with a sha256 written after it the value is %s" % (v, codes, "taken" if whole else "refused"))
    if not ok and re.split("[:@]", v, maxsplit=1)[0] in reserved and (v in reserved or v[len(re.split("[:@]", v, maxsplit=1)[0])] in ":@") \
            and codes not in ([lacks], [form]):
        bad.append("%r bears a reserved name and is refused with %s" % (v, codes))
    first = re.split("[:@]", v, maxsplit=1)[0]
    if ok and not fits:
        bad.append("%r is taken and fits no form" % v)
    if ok and first in reserved and fits != own[first]:
        bad.append("%r is taken as %s" % (v, fits[0]))
    if ok and any(part in reserved for part in re.split("[:@]", v)[1:2]) and first in reserved:
        bad.append("%r names a store by a reserved name" % v)
check("12 a source value fits one form at most; one that begins with a reserved name of a repository is of the form that begins so, or is "
      "refused; no value that is taken names a repository or a store by a reserved name; a value is said to lack its sha256 exactly where it is "
      "taken with one; a reserved name is refused with that code or the code of its set (%d values tried, %d taken)" % (len(values), taken), bad)

print()
for n in notes:
    print("NOTE " + n)
print("NOT PROVEN by this run: that the rules are the right rules; that the reference reader is right where no case looks; "
      "anything a signature, a record or another file of the contract decides.")
if not a.unicode:
    print("NOT PROVEN: normalization under Unicode 13.0.0's own tables (no --unicode; the host's tables were used).")
print("\n" + ("ALL CHECKS PASS" if not fails else "FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
