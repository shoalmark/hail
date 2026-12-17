"""The generator of the readable text of the vocabulary: spec/hail-2-draft-vocabulary.md.

The text it gives binds nobody; the files and the cases do (contract.toml, binds).

Run from the hail repository:
  python3 -I tools/hailspec/render_vocabulary.py --cases <hail-vectors>/hail-2 > spec/hail-2-draft-vocabulary.md
"""
import pathlib
import sys
import tomllib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from hailspec.parts import halves  # noqa: E402

PARTS = [
    ("1. How the two files are applied", ["define.checked", "define.place", "REPORTS", "define.hail-rules", "define.barred"]),
    ("2. Markers", ["MARKERS", "define.unknown-marker", "define.never", "define.marker-ask", "define.receipt", "define.governance-frame",
                    "define.rules-version", "define.reserved-marker", "define.answers", "define.record-marker", "define.to-word", "define.needed"]),
    ("3. Keys", ["KEYS", "define.unknown-key-refused", "define.option-name", "define.once", "define.value", "define.retired", "define.allowed",
                 "define.words", "define.retired-kind", "SETS", "PATTERNS"]),
    ("4. Rules that tie keys together, in the order in which they bar a key",
     ["define.decision-ask", "define.gate", "define.options", "define.clarify-order", "define.verdict-tier", "define.redaction-target",
      "define.original-after", "define.disclosure", "define.take-up", "define.outcome", "define.stop-subject", "define.session-distinct",
      "define.decision-reason"]),
    ("5. Codes of the two files", ["CODES"]),
    ("6. What revision 4 held here and these files do not", ["MOVED", "DROPPED"]),
]


def code(s):
    return "`%s`" % s


def render(spec, suite):
    spec, suite = pathlib.Path(spec), pathlib.Path(suite)
    v = tomllib.loads((spec / "vocabulary.toml").read_text(encoding="utf-8"))
    r = halves(spec)[0]                                    # the rules of one hail
    home = {n: "rules" for n in r["define"]}
    held = {}
    for d in sorted((suite / "vocabulary").iterdir()):
        c = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))
        held.setdefault(c["rule"], []).append(d.name)
    out = []
    w = out.append
    w("# hail/2 draft: the vocabulary and the rules of one hail")
    w("")
    w("Generated from `spec/vocabulary.toml` and `spec/rules-1.toml` by `tools/hailspec/render_vocabulary.py`. Not edited by hand: a copy that "
      "differs from the generation is refused.")
    w("")
    w("**Status.** Draft, not locked, not in force. Two files stand behind this text. The vocabulary, Layer 3, says that a marker or a key "
      "exists and what form it has; it only grows, and no entry of it changes. The rules file, Layer 2, version %d, says which words a "
      "value may be, which key stands on which marker and what a marker requires; a later version may say otherwise. Every rule below is "
      "marked with its file. What depends on more than one hail is not in this text." % r["meta"]["rules-version"])
    w("")

    def cases(entry):
        names = held.get(entry, [])
        if names:
            w("  - Cases (%d): %s" % (len(names), ", ".join(code(n) for n in names)))

    def define(name):
        e = (r if name in home else v)["define"][name]
        w("- **%s** (%s). %s" % (code("define." + name), "rules" if name in home else "vocabulary", e["text"]))
        if "code" in e:
            w("  - Code: %s." % code(e["code"]))
        for c, t in e.get("codes", {}).items():
            w("  - Code %s: %s." % (code(c), t))
        if "why" in e:
            w("  - Why: %s" % e["why"])
        cases("define." + name)

    for title, items in PARTS:
        w("## " + title)
        w("")
        for item in items:
            if item.startswith("define."):
                define(item.split(".", 1)[1])
            elif item == "REPORTS":
                for n, notice in v["report"].items():
                    w("- **Notice %s.** When: %s Then left unchecked: %s" % (code(n), notice["when"], notice["skips"]))
            elif item == "MARKERS":
                w("The first three columns are the vocabulary's, and so are to and sources where they are marked frozen; the others are the rules'.")
                w("")
                w("| Marker | Class | Ask | Receipt | to | Sources | A key no file names | re | From | Always carries |")
                w("|---|---|---|---|---|---|---|---|---|---|")
                for n, m in v["marker"].items():
                    h = r["hail"].get(n, {})
                    to = (code(m["to"]) + " (frozen)") if "to" in m else (code(h["to"]) if "to" in h else "")
                    count = ("%d (frozen)" % m["sources"]) if "sources" in m else h.get("sources", "")
                    w("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                        code(n), m["class"], "never sent" if m.get("never") else m["ask"], m["receipt"], to, count,
                        "refused" if h.get("unknown-keys") == "refuse" else "skipped", h.get("re", ""), h.get("from", ""),
                        ", ".join(code(k) for k in h.get("need", []))))
                w("")
                for n in v["marker"]:
                    if held.get("marker." + n):
                        w("- %s: cases %s" % (code(n), ", ".join(code(x) for x in held["marker." + n])))
            elif item == "KEYS":
                w("The first three columns are the vocabulary's; the next two are the rules'.")
                w("")
                w("| Key | Form | Lines | Stands on | Words | Later rules add |")
                w("|---|---|---|---|---|---|")
                for n, k in v["key"].items():
                    u = r["use"].get(n, {})
                    form = k["value"] if k["value"] == "text" else "pattern " + code(k["value"]) + (", not " + code(k["not"]) if "not" in k else "")
                    form += ", a person's or a team's name" if k.get("names") else ""
                    on = (", ".join(code(m) for m in u["on"]) or "no marker") if "on" in u else ("every marker but " + ", ".join(code(m) for m in u["off"]) if "off" in u else "every marker")
                    words = code(u["set"]) if "set" in u else ", ".join("%s on %s" % (code(s), code(m)) for m, s in u.get("sets", {}).items())
                    words = words or " ".join(x for x in (("pattern " + code(u["pattern"])) if "pattern" in u else "",
                                                          ("not " + code(u["not"])) if "not" in u else "") if x)
                    w("| %s | %s | %s | %s | %s | %s |" % (code(n), form, "adjoining" if k.get("repeat") else "one", on, words, k.get("record", "")))
                w("")
                for n in v["key"]:
                    names = held.get("key." + n, []) + held.get("use." + n, [])
                    if names:
                        w("- %s: cases %s" % (code(n), ", ".join(code(x) for x in names)))
            elif item == "SETS":
                for f, where in ((v, "vocabulary"), (r, "rules")):
                    for n, s in f["set"].items():
                        w("- **Set %s** (%s): %s." % (code(n), where, ", ".join(code(x) for x in s["values"])))
            elif item == "PATTERNS":
                w("")
                w("| Pattern | Form | Takes | Refuses |")
                w("|---|---|---|---|")
                for f in (v, r):
                    for n, p in f["pattern"].items():
                        w("| %s | %s | %s | %s |" % (code(n), code(p["re"].replace("|", "\\|")), "; ".join(code(x) for x in p.get("ok", [])),
                                                    "; ".join(code(x) for x in p.get("bad", []))))
            elif item == "CODES":
                w("They follow the envelope's codes, the vocabulary's before the rules'; this order is the order of faults at one location.")
                w("")
                w("| Code | File | Exit | Meaning | Since |")
                w("|---|---|---|---|---|")
                for f, where in ((v, "vocabulary"), (r, "rules")):
                    for n, c in f["code"].items():
                        w("| %s | %s | %d | %s | %s |" % (code(n), where, c["exit"], c["text"], c["since"]))
            elif item == "MOVED":
                for m in v["moved"] + r["moved"]:
                    w("- Lines %s of revision 4, to %s: %s" % (", ".join(m["was"]), m["to"], m["why"]))
            elif item == "DROPPED":
                for m in v["dropped"]:
                    w("- Lines %s of revision 4, dropped: %s" % (", ".join(m["was"]), m["why"]))
        w("")
    return "\n".join(out)


if __name__ == "__main__":
    import argparse
    import sys
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(pathlib.Path(__file__).resolve().parent.parent.parent / "spec"))
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    sys.stdout.write(render(a.spec, a.cases))
