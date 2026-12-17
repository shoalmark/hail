"""The generator of the readable text. It turns the contract files into spec/hail-2-draft.md.

The text it gives binds nobody; the files and the cases do (contract.toml, binds).

Run from the hail repository:
  python3 -I tools/hailspec/render.py --cases <hail-vectors>/hail-2 > spec/hail-2-draft.md
"""
import pathlib
import re
import tomllib

SECTIONS = [
    ("1. The file and its first line", ["form.plain", "form.named", "define.first-line", "define.dispatch", "define.file",
                                         "block.signature", "define.signed-bytes", "define.whole-file-hash"]),
    ("2. Bytes", ["define.utf8", "charset.frame-text", "define.canonical"]),
    ("3. The header", ["define.header", "define.order", "define.required", "define.repeat", "define.none", "define.unknown-key", "SLOTS"]),
    ("4. Values", ["define.id", "define.calendar", "define.time", "define.address", "set.reserved-name", "define.reserved", "define.scope", "PATTERNS"]),
    ("5. Sources and citations", ["define.sources", "define.source-value", "set.reserved-repo-name", "SOURCES", "charset.label", "define.citation"]),
    ("6. Body and ask", ["define.body", "define.ask"]),
    ("7. Limits", ["LIMITS"]),
    ("8. Codes, locations and notices", ["CODES", "LOCATIONS", "REPORTS"]),
    ("9. What revision 4 held in its frozen sections and this layer does not", ["MOVED"]),
    ("10. What revision 4 held in its frozen sections and no file takes", ["DROPPED"]),
]


def code(s):
    return "`%s`" % s


def ranges(rs):
    return ", ".join("U+%04X" % a if a == b else "U+%04X to U+%04X" % (a, b) for a, b in rs)


def render(spec, suite):
    spec, suite = pathlib.Path(spec), pathlib.Path(suite)
    contract = tomllib.loads((spec / "contract.toml").read_text(encoding="utf-8"))
    env = tomllib.loads((spec / "envelope.toml").read_text(encoding="utf-8"))
    held = {}
    for d in sorted((suite / "envelope").iterdir()):
        c = tomllib.loads((d / "case.toml").read_text(encoding="utf-8"))
        held.setdefault(c["rule"], []).append(d.name)
    out = []
    w = out.append
    w("# hail/2 draft, revision %d: the envelope" % env["meta"]["revision"])
    w("")
    w("Generated from `spec/contract.toml` and `spec/envelope.toml` by `tools/hailspec/render.py`. Not edited by hand: a copy that differs from the generation is refused.")
    w("")
    w("**Status.** Draft, not locked, not in force. This text holds Layer 1 alone. The vocabulary, the record rules and the duties of tools follow; until they do, revision 4 is the draft for them.")
    w("")
    w("## How to read this")
    w("")
    w("- **What binds, in this order:** %s." % ", then ".join(contract["binds"]["order"]))
    w("  - Cases: %s" % contract["binds"]["cases"])
    w("  - Definitions: %s" % contract["binds"]["definitions"])
    w("- **What never binds:** %s." % ", ".join(contract["binds"]["never"]))
    w("- **Cases:** `%s`, suite `%s`. Under each rule stand the cases that hold it." % (contract["cases"]["repository"], contract["cases"]["suite"]))
    w("- **Ids:** every rule has an id, such as `define.header`. Cases, codes and reviews name rules by id.")
    w("- **What a reader gives for one file** (`contract.toml`, `result`):")
    w("  - Verdict: %s." % contract["result"]["verdict"].rstrip("."))
    w("  - Exit: %s." % contract["result"]["exit"])
    w("  - Count: %s" % contract["result"]["once"])
    w("  - Order: %s" % contract["result"]["order"])
    w("")
    w("| File | Layer | Changes | May name |")
    w("|---|---|---|---|")
    for name, f in contract["files"].items():
        w("| `%s.toml` | %s | %s | %s |" % (name, f["layer"], f["change"], f.get("names", "\u2014")))
    w("")

    def cases_of(eid):
        names = held.get(eid, [])
        return "Cases (%d): %s." % (len(names), ", ".join(code(n) for n in names)) if names else "Cases: none name this rule; see the rules that use it."

    def entry(eid):
        kind, _, name = eid.partition(".")
        e = env[kind][name]
        if kind == "form":
            w("- **%s** First line %s, closing line %s; at the lock %s. Read by: %s.%s" % (
                code(eid), code(e["line"]), code(e["end"]), code(e["at-lock"]), e["read"],
                " A reader that does not know the word gives %s." % code(e["code"]) if "code" in e else ""))
        elif kind == "define":
            codes = ""
            if "code" in e:
                codes = " Code: %s." % code(e["code"])
            if "codes" in e:
                codes = " Codes: %s." % "; ".join("%s for %s" % (code(k), v) for k, v in e["codes"].items())
            w("- **%s** %s%s" % (code(eid), e["text"], codes))
            if e["proven"] != "hail-2/envelope":
                w("  - Proven in the suite of `%s`, not here." % e["proven"])
        elif kind == "block":
            names = re.findall(r"<([a-z][a-z0-9-]*)>", e["begin"])
            held = "".join(" In the place of %s stands a text of the form %s, the same in both lines." % (
                code("<%s>" % n), code("pattern." + n)) for n in names)
            w("- **%s** The line %s, one or more lines of the form %s, and the line %s.%s Code: %s." % (
                code(eid), code(e["begin"]), code("pattern." + e["line"]), code(e["end"]), held, code(e["code"])))
        elif kind == "charset":
            w("- **%s** Barred: %s. Holds for: %s. Code: %s." % (code(eid), ranges(e["barred"]), e["applies"], code(e["code"])))
        elif kind == "set":
            w("- **%s** %s. Code: %s." % (code(eid), ", ".join(code(v) for v in e["values"]), code(e["code"])))
        for label, key in (("Why", "why"), ("Carried", "carried")):
            if key in e:
                w("  - %s: %s" % (label, e[key]))
        w("  - %s" % cases_of(eid))

    for title, items in SECTIONS:
        w("## %s" % title)
        w("")
        for it in items:
            if it == "SLOTS":
                w("")
                w("| # | Key | Required | Repeats | Value | Code | Cases |")
                w("|---|---|---|---|---|---|---|")
                for i, s in enumerate(env["slot"], 1):
                    w("| %d | %s | %s | %s | %s%s | %s | %d |" % (
                        i, code(s["key"]), "no" if s.get("required") is False else "yes", s.get("repeat", "no"),
                        code("pattern." + s["value"]) if "value" in s else "any text",
                        ", or `none` alone" if s.get("none") else "", code(s["code"]) if "code" in s else "-", len(held.get("slot." + s["key"], []))))
            elif it == "PATTERNS":
                w("")
                w("A pattern is anchored at both ends. `<name>` stands for the pattern of that name.")
                w("")
                w("| Pattern | Form | Fits | Does not fit |")
                w("|---|---|---|---|")
                for n, p in env["pattern"].items():
                    w("| %s | %s | %s | %s |" % (code("pattern." + n), code(p["re"].replace("|", "\\|")),
                                                 ", ".join(code(x) for x in p.get("ok", [])) or "\u2014",
                                                 ", ".join(code(x) if x else "(empty)" for x in p.get("bad", [])) or "\u2014"))
            elif it == "SOURCES":
                w("")
                w("| Form | Value | Names |")
                w("|---|---|---|")
                for s in env["source"]:
                    w("| %s | %s | %s |" % (s["name"], code(s["re"]), s["names"]))
                w("")
                w("A value that fits no form is tried against these, in order; the first that fits gives the code, and a value none fits has %s:" % code("h-source-form"))
                w("")
                for s in env["source-fault"]:
                    w("1. %s gives %s." % (code(s["re"].replace("|", "\\|")), code(s["code"])))
                w("")
            elif it == "LIMITS":
                w("| Limit | Greatest | Of | Code | Cases |")
                w("|---|---|---|---|---|")
                for n, l in env["limit"].items():
                    w("| %s | %s %s | %s | %s | %s |" % (code("limit." + n), "{:,}".format(l["max"]), l["unit"], l["of"], code(l["code"]),
                                                         ", ".join(code(x) for x in held.get("limit." + n, [])) or "\u2014"))
            elif it == "CODES":
                w("| Code | Exit | Stands for | Since |")
                w("|---|---|---|---|")
                for n, c in env["code"].items():
                    w("| %s | %d | %s | %s |" % (code(n), c["exit"], c["text"], c["since"]))
                w("")
                w("Exit 1 is a proven fault. Exit 2 means the reader cannot judge; nothing is acted on. The order of this table is the order of faults at one location.")
                w("")
            elif it == "LOCATIONS":
                w("| Location | The line it stands for |")
                w("|---|---|")
                for n, l in env["location"].items():
                    w("| %s | %s |" % (code(l["form"]), l["line"]))
                w("")
            elif it == "REPORTS":
                w("| Notice | Given when | Then | Since |")
                w("|---|---|---|---|")
                for n, r in env["report"].items():
                    w("| %s | %s | %s | %s |" % (code(n), r["when"], r["skips"], r["since"]))
            elif it == "DROPPED":
                w("| Lines of revision 4 | Why no file takes it |")
                w("|---|---|")
                for m in env.get("dropped", []):
                    w("| %s | %s |" % (", ".join(m["was"]), m["why"]))
            elif it == "MOVED":
                w("| Lines of revision 4 | Goes to | Why it cannot stand here |")
                w("|---|---|---|")
                for m in env["moved"]:
                    w("| %s | %s | %s |" % (", ".join(m["was"]), m["to"], m["why"]))
            else:
                entry(it)
        w("")
    return "\n".join(out).rstrip("\n") + "\n"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(pathlib.Path(__file__).resolve().parent.parent.parent / "spec"))
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    print(render(a.spec, a.cases), end="")
