"""The checker of the part of rules-1.toml that reads a record.

    python3 -I tools/hailspec/check_record.py --cases <hail-vectors/hail-2> --unicode <Assigned.txt> --rev4 <revision 4>
        --sealanes <clone of sealanes-tests>

It reads the contract files of spec/, and the cases and the ledger of the suite.
"""
import argparse
import hashlib
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec import render_record  # noqa: E402
from hailspec.parts import code_part, joined, parts, tree_part  # noqa: E402
from hailspec.record import Record  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--spec", default=str(HERE.parent.parent / "spec"))
ap.add_argument("--cases", required=True)
ap.add_argument("--unicode")
ap.add_argument("--rev4")
ap.add_argument("--sealanes")
a = ap.parse_args()
SPEC, SUITE = pathlib.Path(a.spec), pathlib.Path(a.cases)
CASES = SUITE / "record"
fails, notes = [], []


def check(name, bad, show=8):
    bad = list(bad)
    print(("PASS " if not bad else "FAIL ") + name + ("" if not bad else ": " + "; ".join(map(str, bad[:show])) + (" ... (%d in all)" % len(bad) if len(bad) > show else "")))
    if bad:
        fails.append(name)


def load(p):
    return tomllib.loads(pathlib.Path(p).read_text(encoding="utf-8"))


contract, env, voc = (load(SPEC / (n + ".toml")) for n in ("contract", "envelope", "vocabulary"))
one, body, part = parts(SPEC)                             # the rules of one hail, of a body, and the part this checker holds
kinds = contract["kind"]
try:
    R = Record(str(SPEC), a.unicode, 1)            # the reader of the cases that say no rules-held: it holds rules 1 alone
except Exception as err:
    check("R0 the reference replay reads the contract files", ["%s: %s" % (type(err).__name__, err)])
    print("\nFAILED: " + "; ".join(fails))
    sys.exit(1)

# R1 kinds ---------------------------------------------------------------------------------------------
bad = joined(SPEC)
HOLDS = {"define", "set", "pass", "rule", "code", "moved", "dropped"}
for kind, entries in part.items():
    if kind not in HOLDS or kind not in kinds:
        bad.append("this part holds no entries of the kind %s" % kind)
        continue
    fields = kinds[kind]["fields"]
    for name, e in (enumerate(entries) if isinstance(entries, list) else entries.items()):
        bad += ["%s.%s: unknown field %s" % (kind, name, f) for f in e if f not in fields]
        bad += ["%s.%s: no %s" % (kind, name, f) for f, m in fields.items() if m.get("required") and f not in e]
for n, r in part["rule"].items():
    bad += ["rule.%s: else is %r" % (n, r["else"])] if r["else"] not in ("void", "halt") else []
    bad += ["rule.%s: a fact row holds %s" % (n, sorted(row))] if any(sorted(row) != ["code", "fact"] for row in r["holds"]) else []
check("R1 rules-1.toml is its parts together, and every entry of this part is of a known kind, with its required fields and no unknown field", bad)

# R2 names, codes, passes ----------------------------------------------------------------------------
bad = []
others = {}
for fname, doc in (("envelope", env), ("vocabulary", voc), ("the rules of one hail", one), ("the rules of a body", body)):
    for kind, entries in doc.items():
        if isinstance(entries, dict) and kind != "meta":
            for n in entries:
                others["%s.%s" % (kind, n)] = fname
bad += ["%s.%s stands in %s too" % (k, n, others["%s.%s" % (k, n)]) for k in ("define", "set", "pass", "rule", "code") for n in part.get(k, {})
        if "%s.%s" % (k, n) in others]
earlier_codes = set(env["code"]) | set(voc["code"]) | set(one["code"]) | set(body["code"])
used_codes, facts = set(), []
for n, r in part["rule"].items():
    bad += ["rule.%s names the pass %s" % (n, r["pass"])] if r["pass"] not in part["pass"] else []
    for row in r["holds"]:
        facts.append(row["fact"])
        used_codes.add(row["code"])
        bad += ["rule.%s names the fact %s, which is no define of this part" % (n, row["fact"])] if row["fact"] not in part["define"] else []
bad += ["the fact %s stands in two rules, or twice in one" % f for f in sorted({f for f in facts if facts.count(f) > 1})]
used_codes |= {e["code"] for e in part["define"].values() if "code" in e} | {c for e in part["define"].values() for c in e.get("codes", {})}
bad += ["code %s is not declared" % c for c in sorted(used_codes - earlier_codes - set(part["code"]))]
bad += ["code %s is declared and used by no entry" % c for c in sorted(set(part["code"]) - used_codes)]
bad += ["define.%s gives a code and is a fact of a rule: the rule gives the code" % n for n, e in part["define"].items() if "code" in e and n in facts]
order = list(part["pass"])
for i, (n, p) in enumerate(part["pass"].items()):
    bad += ["pass.%s reads %s, which is no pass before it" % (n, x) for x in p["reads"] if x not in order[:i]]
    bad += ["pass.%s has no rule" % n] if not any(r["pass"] == n for r in part["rule"].values()) else []
texts = " ".join(e["text"] for e in part["define"].values())
bad += ["%s names define.%s, which no file holds" % ("a text", m) for m in sorted(set(re.findall(r"define\.([a-z][a-z0-9-]*)", texts)))
        if m not in part["define"] and "define." + m not in others]
texts += " " + " ".join(p["text"] for p in part["pass"].values())
said = set(re.findall(r"the set ([a-z][a-z0-9-]*)", texts))
bad += ["a text names the set %s, which no file holds" % m for m in sorted(said) if m not in part.get("set", {}) and "set." + m not in others]
bad += ["set.%s is named by no text of this part" % m for m in part.get("set", {}) if m not in said]
markers = set(voc["marker"])
bad += ["set.%s holds %s, which is no marker" % (n, v) for n, e in part.get("set", {}).items() for v in e["values"] if v not in markers]
check("R2 every name an entry uses is defined, none stands in another file, every code is declared and used, every set holds markers and is named, "
      "and no pass reads a later one", bad)

# R3 the cases ----------------------------------------------------------------------------------------
entries = {"%s.%s" % (k, n) for k in ("define", "rule", "pass") for n in part[k]}
MATTER_FACTS = {row["fact"] for row in part["rule"]["matter"]["holds"]}
MATTER_ENTRIES = {"define.matter", "define.matters-there", "define.matter-does", "define.grant-in-force", "rule.matter", "pass.matters"} | {"define." + f for f in MATTER_FACTS}
GOVERNING = ("GOVERNANCE", "SELF-GOVERNANCE")
given = {"top": set(), "hail": set(), "ask": set(), "owed": set(), "stop": set(), "session": set(), "usage": set(), "submission": set(), "changed": set(), "redaction": set()}
MERGE_FACTS = {row["fact"] for n in ("submission", "verdict", "merge-claim") for row in part["rule"][n]["holds"]} - {"merge-claim-no-tie"}
MERGE_ENTRIES = {"rule.submission", "rule.verdict", "rule.merge-claim", "define.pins-a-head", "define.submission-does", "define.verdict-on",
                 "define.verdict-in-force", "define.merge-claim", "define.merge-claim-no-tie", "define.names-void"}
SESSION_FACTS = {row["fact"] for n in ("start", "session", "forced-end") for row in part["rule"][n]["holds"]}
SESSION_ENTRIES = {"rule.start", "rule.session", "rule.forced-end", "define.sessions-there", "define.session-does", "define.session-ends-with"}
USAGE_FACTS = {row["fact"] for row in part["rule"]["usage"]["holds"]}
USAGE_ENTRIES = {"rule.usage", "define.usage-does", "define.usage-adds"}     # the names of what the reference replay gives, as met in the cases
def held(d):
    """The newest rules file the reader of a case holds: rules-held of its case.toml, 1 where it says none."""
    return load(d / "case.toml").get("rules-held", 1)


def run(R, dirs, entries):
    """R3 over the cases of one reader: what is wrong, and what the cases met."""
    bad, first_to_fail, named, stood, met_codes, cases, covers, every, matter_cases = [], set(), set(), set(), set(), [], set(), 0, 0
    for d in dirs:
        c, x, rec = load(d / "case.toml"), load(d / "expect.toml"), load(d / "record.toml")
        cases.append(d.name)
        if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", d.name):
            bad.append("%s: a case is named in small letters, digits and hyphens" % d.name)
        if c["rule"] not in entries:
            bad.append("%s: rule %s is no entry of this part" % (d.name, c["rule"]))
        named.add(c["rule"])
        seen = hashlib.sha256((d / "record.toml").read_bytes())
        for commit in rec.get("commit", []):
            for add in commit.get("adds", []):
                seen.update((d / add["file"]).read_bytes())
        for commit in rec.get("commit", []):
            for change in commit.get("changes", []):
                seen.update((d / change["file"]).read_bytes())
        if seen.hexdigest() != x["inputs-sha256"]:
            bad.append("%s: its inputs are not the inputs its expected result was written for" % d.name)
            continue
        try:
            r = R.replay(d)
        except Exception as err:
            bad.append("%s: the reference replay fails: %s: %s" % (d.name, type(err).__name__, err))
            continue
        spoken = {h.get("id") or h["path"] for h in x.get("hail", [])}
        rows = [h for h in r.get("hails", []) if (h["id"] or h["path"]) in spoken]              # a reader's result agrees on every hail a case names
        plain = [h for h in rows if h["marker"] not in GOVERNING and h["fact"] != "later-version"]
        if plain:
            every += 1
            if len(rows) != len(r["hails"]):
                bad.append("%s: a case on a hail that is no governing hail names every hail of its record" % d.name)
            bad += ["%s: a row states a cover and its hail is no standing hail of the pass hails" % d.name for h, w in zip(rows, x.get("hail", []))
                    if "cover" in w and (h["marker"] in GOVERNING or w["result"] != "stands")]
        else:
            bad += ["%s: names no hail but governing hails, and states a cover" % d.name] if any("cover" in w for w in x.get("hail", [])) else []
        want = (x["verdict"], x.get("halt"), x.get("record-id"), x.get("head"),
                [(h.get("id") or h["path"], h["sha256"], h["result"], h.get("code"), h.get("by"), h.get("cover"), h.get("signer"), h.get("keys")) for h in x.get("hail", [])])
        got = (r["verdict"], r.get("halt"), r.get("record-id"), r.get("head"),
               [(h["id"] or h["path"], h["sha256"], h["result"], h["code"], h["by"], h["cover"], h["signer"], h["keys"] or None) for h in rows])
        if want != got:
            short = lambda t: [(i[9:13] + i[-7:], s[:6], res, co, by and by[9:13] + by[-7:], cov, who, ks and [k[-6:] for k in ks])
                               for i, s, res, co, by, cov, who, ks in t] if isinstance(t, list) else t
            bad.append("%s: expected %s, replay gives %s" % (d.name, [short(w) for w, g in zip(want, got) if w != g][:1], [short(g) for w, g in zip(want, got) if w != g][:1]))
            continue
        given["top"] |= set(r) if r["verdict"] == "read" else set()
        for kind, key in (("hail", "hails"), ("ask", "asks"), ("owed", "owed"), ("stop", "stops"), ("session", "sessions"), ("usage", "usage"), ("submission", "submissions"),
                          ("changed", "changed"), ("redaction", "redactions")):
            given[kind] |= {k for row in r.get(key, []) for k in row}
        if r["verdict"] == "read" and x.get("merge") != r["merge"]:                               # stated by every case whose reading stops at a merge, and by no other
            bad.append("%s: the commit before which the reading stopped differs: expected %s, replay gives %s" % (d.name, x.get("merge"), r["merge"]))
        if r["verdict"] == "read" and (x.get("redactions", 0) != len(r["redactions"]) or x.get("redaction", []) != r["redactions"]):
            bad.append("%s: the redactions differ: expected %s, replay gives %s" % (d.name, [(v["id"][-6:], v["takes"][:30]) for v in x.get("redaction", [])],
                                                                                   [(v["id"][-6:], v["takes"][:30]) for v in r["redactions"]]))
        if r["verdict"] == "read" and (x.get("changed", 0) != len(r["changed"]) or x.get("mutated", []) != r["changed"]):
            bad.append("%s: the paths that were changed differ: expected %s, replay gives %s" % (d.name, x.get("mutated", []), r["changed"]))
        if "profiles" in x and x["profiles"] != r["profiles"]:
            bad.append("%s: the profiles differ: expected %s, replay gives %s" % (d.name, sorted(x["profiles"]), sorted(r["profiles"])))
        elif "profiles" not in x and r["verdict"] == "read" and (c["rule"] in ("rule.profile", "define.profile-does") or c.get("fact", "").startswith("profile-")):
            bad.append("%s: a case on a profile states the profiles of its record" % d.name)
        if "own" in x and x["own"] != r["own"]:
            bad.append("%s: the standing own hails differ" % d.name)
        if "key" in x and x["key"] != r["keys"]:
            bad.append("%s: the keys in force differ" % d.name)
        of_matters = c["rule"] in MATTER_ENTRIES or c.get("fact") in MATTER_FACTS
        if "matters" in x:
            want_m = [(m["id"], m["sha256"], m["name"], m["title"], m.get("team"), m.get("parent"), m.get("serves", []), m.get("tags", []), m["status"]) for m in x.get("matter", [])]
            got_m = [(m["id"], m["sha256"], m["name"], m["title"], m["team"], m["parent"], m["serves"], m["tags"], m["status"]) for m in r.get("matters", [])]
            if x["matters"] != len(want_m) or want_m != got_m:
                bad.append("%s: the matters differ: expected %s, replay gives %s" % (d.name, [(m[2], m[4], m[8], m[7]) for m in want_m], [(m[2], m[4], m[8], m[7]) for m in got_m]))
            matter_cases += 1
        elif of_matters and r["verdict"] == "read":
            bad.append("%s: a case on a matter states the matters of its record" % d.name)
        if "asks" in x:
            want_a = [(a["id"], a["sha256"], a["state"], a.get("decision"), a.get("claim"), a.get("lapsed", False), a.get("taker")) for a in x.get("ask", [])]
            got_a = [(a["id"], a["sha256"], a["state"], a["decision"], a["claim"], a["lapsed"], a["taker"]) for a in r.get("asks", [])]
            if x["asks"] != len(want_a) or want_a != got_a:
                bad.append("%s: the asks differ: expected %s, replay gives %s" % (d.name, [(a[0][-6:], a[2], (a[3] or "-")[9:22], (a[4] or "-")[9:22], a[5], a[6]) for a in want_a],
                                                                                   [(a[0][-6:], a[2], (a[3] or "-")[9:22], (a[4] or "-")[9:22], a[5], a[6]) for a in got_a]))
        elif (c["rule"].split(".")[1].split("-")[0] in ("decision", "expire", "expires", "claim", "close", "withdrawal", "withdraws", "take", "taken", "ask") or c["rule"] in ("define.decider", "define.asks-there")) and r["verdict"] == "read":
            bad.append("%s: a case on a decision states the asks of its record" % d.name)
        if "stops" in x:
            want_s, got_s = [(s["id"], s["sha256"]) for s in x.get("stop", [])], [(s["id"], s["sha256"]) for s in r.get("stops", [])]
            if x["stops"] != len(want_s) or want_s != got_s:
                bad.append("%s: the stops in force differ: expected %s, replay gives %s" % (d.name, [s[0][-6:] for s in want_s], [s[0][-6:] for s in got_s]))
        elif (c["rule"].split(".")[1].split("-")[0] == "stop" or c["rule"] in ("define.holds-stop", "define.grant-reach")) and r["verdict"] == "read":
            bad.append("%s: a case on a STOP states the stops in force" % d.name)
        if "owed" in x:
            want_o, got_o = [(o["id"], o["sha256"], o["by"], o["what"]) for o in x.get("due", [])], [(o["id"], o["sha256"], o["by"], o["what"]) for o in r.get("owed", [])]
            if x["owed"] != len(want_o) or want_o != got_o:
                bad.append("%s: what is owed differs: expected %s, replay gives %s" % (d.name, [(o[0][-6:], o[2], o[3]) for o in want_o], [(o[0][-6:], o[2], o[3]) for o in got_o]))
        elif c["rule"].startswith("define.owed") and r["verdict"] == "read":
            bad.append("%s: a case on what is owed states it" % d.name)
        if "sessions" in x:
            want_n = [(s["bot"], s["session"], s["id"], s["sha256"], s.get("holds", [])) for s in x.get("session", [])]
            got_n = [(s["bot"], s["session"], s["id"], s["sha256"], s["holds"]) for s in r.get("sessions", [])]
            if x["sessions"] != len(want_n) or want_n != got_n:
                bad.append("%s: the running sessions differ: expected %s, replay gives %s" % (d.name, [(s[0], s[1], len(s[4])) for s in want_n], [(s[0], s[1], len(s[4])) for s in got_n]))
        elif (c["rule"] in SESSION_ENTRIES or c.get("fact") in SESSION_FACTS) and r["verdict"] == "read":
            bad.append("%s: a case on a session states the running sessions" % d.name)
        if "checkpoints" in x:
            want_u = [(u["id"], u["sha256"], u["bot"], u["session"], u["by"], u["mode"], u.get("matter"), u.get("re", []), u["at"], u["adds"], u.get("marks", [])) for u in x.get("checkpoint", [])]
            got_u = [(u["id"], u["sha256"], u["bot"], u["session"], u["by"], u["mode"], u["matter"], u["re"], u["at"], u["adds"], u["marks"]) for u in r.get("usage", [])]
            if x["checkpoints"] != len(want_u) or want_u != got_u:
                bad.append("%s: the checkpoints of usage differ: expected %s, replay gives %s" % (d.name, [(u[0][-6:], u[5], u[9], u[10]) for u in want_u], [(u[0][-6:], u[5], u[9], u[10]) for u in got_u]))
        elif (c["rule"] in USAGE_ENTRIES or c.get("fact") in USAGE_FACTS) and r["verdict"] == "read":
            bad.append("%s: a case on usage states the checkpoints that count" % d.name)
        if "submissions" in x:
            want_b = [(b["id"], b["sha256"], b["head"], b["matter"], b.get("withdrawn", False), b.get("ready", []), b.get("claim")) for b in x.get("submission", [])]
            got_b = [(b["id"], b["sha256"], b["head"], b["matter"], b["withdrawn"], b["ready"], b["claim"]) for b in r.get("submissions", [])]
            if x["submissions"] != len(want_b) or want_b != got_b:
                brief = lambda t: [(b[0][-6:], b[4], [v[9:22] for v in b[5]], (b[6] or "-")[9:22]) for b in t]
                bad.append("%s: the submissions differ: expected %s, replay gives %s" % (d.name, brief(want_b), brief(got_b)))
        elif (c["rule"] in MERGE_ENTRIES or c.get("fact") in MERGE_FACTS) and r["verdict"] == "read":
            bad.append("%s: a case on a submission, a verdict or a merge claim states the submissions of its record" % d.name)
        for row in x.get("holds", []):
            got = R.holds(row["who"], row["act"], row["to"], row.get("marker"), row.get("re"))
            if got is not row["holds"]:
                bad.append("%s: %s holds %s toward %s: expected %s, the reference gives %s" % (d.name, row["who"], row["act"], row["to"], row["holds"], got))
        if (c["rule"].startswith("define.holds") or c["rule"] == "define.wake") and c["rule"] != "define.holds-stop" and not x.get("holds") and r["verdict"] == "read":
            bad.append("%s: a case on who holds an act asks it in rows" % d.name)
        if "away" in x:
            bad += [] if x["away"] == r.get("away") else ["%s: the principal is away: expected %s, replay gives %s" % (d.name, x["away"], r.get("away"))]
        elif c["rule"].split(".")[1].split("-")[0] == "presence" and r["verdict"] == "read":
            bad.append("%s: a case on AWAY and BACK states whether the principal is away" % d.name)
        why = [(h["fact"], h["code"]) for h in rows if h["result"] != "stands"] + ([(r["fact"], r["halt"])] if r["verdict"] == "halt" else [])
        covers |= {h["cover"] for h in rows if h["cover"]}
        met_codes |= {co for f, co in why}
        met_codes |= {part["define"]["never-changes"]["code"]} if r.get("changed") else set()   # the code of a path that was changed: no hail bears it
        if "fact" in c:
            owner = next((rn for rn, rr in part["rule"].items() if any(row["fact"] == c["fact"] for row in rr["holds"])), None)
            if owner and (part["rule"][owner]["else"] == "halt") != (x["verdict"] == "halt"):
                bad.append("%s: the rule of its fact says %s, and the case expects the verdict %s" % (d.name, part["rule"][owner]["else"], x["verdict"]))
            if c["fact"] not in [f for f, co in why]:
                bad.append("%s: names the fact %s, and the replay finds %s" % (d.name, c["fact"], [f for f, co in why]))
            else:
                first_to_fail.add(c["fact"])
        elif c["rule"].startswith("rule.") and any(f not in ("own-reading", "later-version", "falls", "cover-falls") for f, co in why):
            bad.append("%s: a case of a rule with a void hail names no fact" % d.name)
        rules_met = {"rule.genesis"} if r["verdict"] == "read" else set()
        for h in rows[1:]:
            if h["result"] == "stands":
                rules_met.add("rule.self" if h["marker"] == "SELF-GOVERNANCE" else "rule.governance" if h["marker"] == "GOVERNANCE" else "rule.cover")
                rules_met |= {"rule." + n for n in h.get("rules", [])}
        if r.get("matters"):
            rules_met.add("rule.matter")
        stood |= rules_met
    return bad, first_to_fail, named, stood, met_codes, cases, covers, every, matter_cases


bad, first_to_fail, named, stood, met_codes, cases, covers, every, matter_cases = run(R, [d for d in sorted(CASES.iterdir()) if held(d) == 1], entries)
check("R3 the reference replay gives the expected verdict, head, results, covers, own hails, keys and matters on every case, for the inputs the case was "
      "written for (%d cases, %d of them on every hail of their record, %d that state the matters)" % (len(cases), every, matter_cases), bad, show=6)

# R4 coverage ------------------------------------------------------------------------------------------
bad = []
for n, r in part["rule"].items():
    bad += ["rule.%s: no case where the fact %s is the first not to hold" % (n, row["fact"]) for row in r["holds"] if row["fact"] not in first_to_fail]
    bad += ["rule.%s: no case in which a hail stands by it" % n] if "rule." + n not in stood else []
bad += ["code %s is met in no case" % c for c in sorted(set(part["code"]) - met_codes)]
plain = [n for n in part["define"] if n not in facts]
structural = {"record", "replay-result"}
bad += ["define.%s is the rule of no case" % n for n in plain if "define." + n not in named and n not in structural]
bad += ["no case in which a hail is %s" % k for k in ("signed", "vouched", "unsigned") if k not in covers]
check("R4 every fact of every rule has a case where it is the first not to hold; every rule has a hail that stands by it; every code is met; "
      "every other define is the rule of a case; a hail is signed, vouched for and unsigned in some case (%d facts, %d codes)" % (len(facts), len(part["code"])), bad)

# what replay gives, name by name, is said in define.replay-result. Three names of a hail's row are aids of this checker and no part of
# what replay gives: its marker, the fact that did not hold, and the rules of the pass asks that judged it (for R4).
SAID = {
    "top": {"verdict": "one verdict for the record", "record-id": "the id of the record", "head": "the head of the governing chain",
            "hails": "for every file that is read", "own": "the standing SELF-GOVERNANCE hail of each person", "keys": "the active keys of every holder",
            "matters": "the matters of the record", "asks": "the asks for a decision of the record", "stops": "the stops in force",
            "away": "whether the principal of the organisation's team is away", "owed": "what is owed", "sessions": "the sessions that are running",
            "usage": "the checkpoints of usage that count", "submissions": "the submissions of the record",
            "merge": "the commit before which the reading stopped", "changed": "the paths under events that a later commit changed or took away",
            "redactions": "the redactions that stand", "profiles": "the profiles of the record"},
    "changed": {"path": "the paths under events that a later commit changed or took away", "commit": "each with its commit",
                "what": "whether it was changed or taken away"},
    "redaction": {"id": "each REDACTION named by id and hash", "sha256": "each REDACTION named by id and hash", "takes": "with what it takes"},
    "hail": {"id": "named by its id and the hash of its file", "path": "by its path and that hash", "sha256": "the hash of its file", "marker": None,
             "result": "whether it stands, is void with one code, or is not judged", "code": "void with one code", "fact": None,
             "by": "the hail that made it void", "cover": "how it is covered", "signer": "who covers it", "keys": "the keys whose signatures on it count",
             "rules": None},
    "ask": {"id": "each named by the id and the hash of its hail", "sha256": "each named by the id and the hash of its hail",
            "state": "as open, closed, expired or withdrawn", "decision": "the decision in force for it", "claim": "the WILCO that has claimed that decision",
            "lapsed": "whether that decision has lapsed", "taker": "the member who has taken the ask up"},
    "owed": {"id": "hail by hail in the order of landing", "sha256": "hail by hail in the order of landing", "by": "those it is to in the order of its to",
             "what": "in the words received, then answer, wilco or done"},
    "stop": {"id": "each named so", "sha256": "each named so"},
    "session": {"bot": "each with its bot", "session": "its value of session", "id": "its START, named by id and hash", "sha256": "its START, named by id and hash",
                "holds": "the matters it holds"},
    "usage": {"id": "each named by id and hash, with its bot and its session", "sha256": "each named by id and hash, with its bot and its session",
              "bot": "each named by id and hash, with its bot and its session", "session": "each named by id and hash, with its bot and its session",
              "by": "the sender who declared it", "mode": "its mode", "matter": "its matter and what it names in re", "re": "its matter and what it names in re",
              "at": "its time", "adds": "what it adds, model by model and counter by counter", "marks": "its marks"},
    "submission": {"id": "each submission named by id and hash", "sha256": "each submission named by id and hash", "head": "the head it pins",
                   "matter": "the matter it names", "withdrawn": "whether it is withdrawn",
                   "ready": "the verdicts on it that are in force and say ready", "claim": "the merge claim on it"},
}
said = part["define"]["replay-result"]["text"]
bad = ["what replay gives holds %s.%s, which the checker has no words for" % (kind, k) for kind in given for k in sorted(given[kind] - set(SAID[kind]) - {"halt"})]
bad += ["define.replay-result does not say: %s (%s.%s)" % (words, kind, k) for kind in SAID for k, words in SAID[kind].items() if words and words not in said]
bad += ["the word decision, for what an open ask is owed, is not in define.replay-result"] if "the word decision" not in said else []
check("R3b define.replay-result says every part of what the reference replay gives: the verdict, the hails, the keys, the matters, the asks, the "
      "stops, the presence of the principal and what is owed, each with its parts (%d names)" % sum(len(v) for v in SAID.values()), bad)

# R5 revision 4 ------------------------------------------------------------------------------------------
RANGES = ["337-342", "346-352", "356-364", "374-381", "393-395", "417", "425-444", "513-515", "541-562", "564-566", "594-596", "598-601", "603-666", "680-693", "697-704", "706-716", "718-773", "778-783", "785-790",
          "826-832", "842-853", "888-905"]


def nums(was):
    out = set()
    for w in was:
        x, _, y = w.partition("-")
        out |= set(range(int(x), int(y or x) + 1))
    return out


# No part of the file is left to be written: the layout of a record and what a redaction takes are written since the fifth area, in
# this part and in the fifth. Every line that a row sends to another part of the file must be held there (R5a), by an entry of this
# part, of the fourth or of the fifth; check_code.py and check_tree.py hold the lines of their parts once more.
LATER_OPEN = ()

if a.rev4:
    text = pathlib.Path(a.rev4).read_text(encoding="utf-8").split("\n")
    covered, promised, waits = set(), {}, set()

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("was"), list):
                to = x.get("to", "") if isinstance(x.get("to"), str) else ""
                if not to.endswith(("later in this file", "earlier in this file")):
                    covered.update(nums(x["was"]))                                  # restated by an entry, dropped, or moved out of this file
                elif to.startswith(LATER_OPEN):
                    waits.update(nums(x["was"]))                                    # sent to a part that is not written yet
                else:
                    for n in nums(x["was"]):                                        # sent to a part that is written: the part itself must hold it
                        promised[n] = to
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for doc in (env, voc, one, body, part, code_part(SPEC), tree_part(SPEC)):
        walk(doc)
    owed_lines = sorted(n for n in promised if n not in covered and n not in waits and text[n - 1].strip() and not text[n - 1].startswith("#"))
    check("R5a every line of revision 4 that a row of this file sends to a part that is written is restated, moved on or dropped by that part: a row "
          "that points to another part of the file, later or earlier, covers nothing by itself (%d lines sent so)" % len(promised),
          ["line %d was sent to %s, and nothing there holds it: %s" % (n, promised[n], text[n - 1][:60]) for n in owed_lines])
    covered |= waits
    assert not waits and not LATER_OPEN, "no part of the file is left to be written"
    here, sent = set(), {}

    def names(x, into):
        if isinstance(x, dict):
            if isinstance(x.get("was"), list):
                into(x)
            for v in x.values():
                names(v, into)
        elif isinstance(x, list):
            for v in x:
                names(v, into)
    for doc in (one, body, part, code_part(SPEC), tree_part(SPEC)):
        names(doc, lambda x: here.update(nums(x["was"])))
    for doc in (env, voc):
        names(doc, lambda x: sent.update({n: x["to"] for n in nums(x["was"])}) if "rules-1" in str(x.get("to", "")) else None)
    loose = sorted(n for n in sent if n not in here and text[n - 1].strip())
    check("R5b every line of revision 4 that a row of envelope.toml or vocabulary.toml sends to this file is named by an entry or a row of this file "
          "(%d lines sent so)" % len(sent),
          ["line %d was sent to this file, and nothing here names it: %s" % (n, text[n - 1][:60]) for n in loose])
    mine = sorted(n for n in nums(RANGES) if text[n - 1].strip())
    check("R5 every line of revision 4 on the record, the one path of an id, the two governing parts, the signature, the keys, who signs, the replay of "
          "the chain and of every other hail's signature, the scope of a collaborator and matters is restated, moved or dropped (%d lines)"
          % len(mine), ["line %d: %s" % (n, text[n - 1][:60]) for n in mine if n not in covered])
else:
    notes.append("Not checked: revision 4's lines (no --rev4).")

# R6 the roster cases ------------------------------------------------------------------------------------
AREAS = {
    "chain": ("gov-chain", "genesis-record-id", "root-keys", "root-loss", "key-retirement", "monotone-tables", "chain-incomplete", "checkpoint-exact"),
    "signing": ("signature-verify", "signing-required", "vouch", "filer-scope", "q-who-lands"),
    "matters": ("until-matter", "until-same-record"),
    "asks": ("decisions", "hail-acts", "hail-owner-rule", "brief-issuers", "send-recheck", "act-check"),
    "sessions": ("wake",),
    "merges": ("verdict-in-force", "merge", "member-merge"),
}
led = load(SUITE / "ledger" / "sealanes-1-cases.toml")
bad, rows, want = [], {}, []
for area, homes in AREAS.items():
    mine = load(SUITE / "ledger" / ("sealanes-1-stage-3-%s-cases.toml" % area))["case"]
    asked = [c["case"] for c in led["case"] if c["home"] in homes]
    bad += ["%s has no row" % c for c in asked if c not in mine] + ["%s is no roster case of the area %s" % (c, area) for c in mine if c not in asked]
    rows.update(mine)
    want += asked
for old, row in rows.items():
    if row["status"] == "carried":
        bad += ["%s is carried by %s, which is no case" % (old, t) for t in row["to"] if t.split("/", 1)[1] not in cases]
    elif row["status"] != "later" or not row.get("why"):
        bad.append("%s: a row is carried, or later with its reason" % old)
if a.sealanes:
    there = pathlib.Path(a.sealanes) / "cases"
    bad += ["%s is not in the clone of sealanes-tests" % c for c in want if not (there / c / "manifest.toml").exists()]
else:
    notes.append("Not checked: that the roster cases exist (no --sealanes).")
by = {}
for row in rows.values():
    by[row["status"]] = by.get(row["status"], 0) + 1
check("R6 every roster case on the governing chain, the keys, signing, vouching and grants that end with a matter has its row: %s; %d of them with a result that differs, each with its reason" % (
    ", ".join("%s %d" % kv for kv in sorted(by.items())), sum(1 for r in rows.values() if r.get("changed"))), bad)

# R7 the text ----------------------------------------------------------------------------------------------
path = SPEC / "hail-2-draft-record.md"
made = render_record.render(SPEC, SUITE)
bad = [] if path.exists() and path.read_text(encoding="utf-8") == made else ["hail-2-draft-record.md is not what the generator gives"]
bad += ["%s.%s is not in the readable text" % (k, n) for k in ("define", "rule", "pass", "set") for n in part[k] if "`%s%s`" % ("" if k != "define" else "define.", n) not in made
        and "`%s`" % n not in made]
check("R7 hail-2-draft-record.md equals what the generator gives, and names every entry", bad)

# R8 plain files -----------------------------------------------------------------------------------------------
bad = []
files = [SPEC / "rules-1.toml", SPEC / "contract.toml"] + [HERE / n for n in ("parts.py", "sig.py", "record.py", "check_record.py", "render_record.py")]
files += [SUITE / "tools" / n for n in ("make_record_cases.py", "record_cases.py", "signing_cases.py", "gradual_cases.py", "matter_cases.py", "ask_cases.py", "session_cases.py", "area_cases.py", "filers_cases.py", "merge_cases.py")]
files += [SUITE / "ledger" / ("sealanes-1-stage-3-%s-cases.toml" % area) for area in AREAS]
for f in files:
    raw = f.read_bytes()
    if not raw.isascii() or b"\r" in raw or b"\t" in raw or any(line.endswith(b" ") for line in raw.split(b"\n")) or not raw.endswith(b"\n"):
        bad.append("%s is not plain ASCII with line feeds, no tab and no trailing space" % f.name)
check("R8 the contract files and the tools of this part are plain ASCII with line feeds, no tab and no trailing space (%d files)" % len(files), bad)

# R9 rules 2: the cases whose reader holds rules-2.toml too --------------------------------------------
two_part = parts(SPEC, 2)[2]
R2 = Record(str(SPEC), a.unicode, 2)
two_bad, two_first, two_named, two_stood, two_met, two_cases, _, two_every, two_matters = run(
    R2, [d for d in sorted(CASES.iterdir()) if held(d) > 1], {"%s.%s" % (k, n) for k in ("define", "rule", "pass") for n in two_part[k]})
two_bad += ["%s: the name of a case of rules 2 begins rules-2-" % n for n in two_cases if not n.startswith("rules-2-")]
kinds_met = [load(CASES / n / "expect.toml") for n in two_cases]
form = (len(two_cases), sum(1 for x in kinds_met if x["verdict"] == "read" and not any(h["result"] == "not-judged" for h in x.get("hail", []))),
        sum(1 for x in kinds_met if any(h["result"] == "not-judged" for h in x.get("hail", []))))
check("R9 rules 2: the replay of a reader that holds rules-2.toml gives the expected result on every case of it (%d cases, %d of them on every "
      "hail of their record, %d that state the matters; %d with every named hail judged, %d with one not judged)" % (form[0], two_every, two_matters,
      form[1], form[2]), two_bad, show=6)
new_entries = sorted("%s.%s" % (k, n) for k in ("define", "rule", "code", "pass", "set") for n, e in two_part.get(k, {}).items() if part.get(k, {}).get(n) != e)
new_facts = sorted({(rn, row["fact"]) for rn, r in two_part["rule"].items() for row in r["holds"]} - {(rn, row["fact"]) for rn, r in part["rule"].items() for row in r["holds"]})
bad = joined(SPEC, 2)
bad += ["rule.%s names the fact %s, which is no define" % (rn, f) for rn, f in new_facts if f not in two_part["define"]]
bad += ["rule.%s: no case of rules 2 where the fact %s is the first not to hold" % (rn, f) for rn, f in new_facts if f not in two_first]
bad += ["code %s is met in no case of rules 2" % c for c in sorted(set(two_part["code"]) - set(part["code"])) if c not in two_met]
bad += ["%s differs from rules 1 and is the rule of no case of rules 2" % e for e in new_entries
        if e.startswith("define.holds") and e not in two_named]
for f in [SPEC / "rules-2.toml"]:
    raw = f.read_bytes()
    if not raw.isascii() or b"\r" in raw or b"\t" in raw or any(line.endswith(b" ") for line in raw.split(b"\n")) or not raw.endswith(b"\n"):
        bad.append("%s is not plain ASCII with line feeds, no tab and no trailing space" % f.name)
check("R10 rules 2: rules-2.toml is its parts together and plain ASCII; every fact and code it adds has a case where it is met, and every entry on who "
      "holds an act that it changes is the rule of a case (entries of this part that differ: %s)" % ", ".join(new_entries), bad)

print()
for n in notes:
    print("NOTE " + n)
print("NOT PROVEN by this run: that the rules are the right rules; that the reference replay is right where no case looks; what a marker asks "
      "of a hail beyond its sender, its signature and its matter; the three checks beside replay (the checkpoints, a filing, the sources), which check_tree.py "
      "holds to cases of their own; that an implementation of Ed25519 other than this one agrees.")
print("\n" + ("ALL CHECKS PASS" if not fails else "FAILED: " + "; ".join(fails)))
sys.exit(1 if fails else 0)
