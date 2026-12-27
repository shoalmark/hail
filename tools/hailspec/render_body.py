"""The generator of the readable text of the part of rules-1.toml that reads a body: hail-2-draft-governance.md.

    python3 -I tools/hailspec/render_body.py --cases <hail-vectors/hail-2> > spec/hail-2-draft-governance.md
"""
import pathlib
import sys
import tomllib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from hailspec.parts import halves  # noqa: E402


def code(s):
    return "`%s`" % s


def render(spec, suite):
    d = halves(spec)[1]
    held = {}
    for c in sorted((pathlib.Path(suite) / "governance").iterdir()):
        t = tomllib.loads((c / "case.toml").read_text(encoding="utf-8"))
        if t.get("rules-held", 1) == 1:                # this text is that of rules-1.toml and lists its cases
            held.setdefault(t["rule"], []).append(c.name)
    out = []
    w = out.append
    w("# hail/2 draft: the body of a governing hail")
    w("")
    w("Generated from the second part of `rules-1.toml` by `render_body.py`. Not edited by hand: a copy that differs from the generation is refused.")
    w("")
    w("**Status.** Draft, not locked, not in force; the rules file, Layer 2, version 1. This text says what the body of one "
      "GOVERNANCE, SELF-GOVERNANCE, PROFILE or USAGE hail holds. It compares no two hails and reads no record.")
    w("")

    def define(name):
        e = d["define"][name]
        w("- **%s.** %s" % (code("define." + name), e["text"]))
        if "code" in e:
            w("  - Code: %s." % code(e["code"]))
        for c, t in e.get("codes", {}).items():
            w("  - Code %s: %s." % (code(c), t))
        if "why" in e:
            w("  - Why: %s" % e["why"])
        if held.get("define." + name):
            w("  - Cases (%d): %s" % (len(held["define." + name]), ", ".join(code(n) for n in held["define." + name])))

    def fields(which, title):
        w("### " + title)
        w("")
        w("| Field | Type | Record | Stands on | Needed | Value |")
        w("|---|---|---|---|---|---|")
        for f in d["field"]:
            if f["in"] != which:
                continue
            value = ("a word of " + code(f["set"])) if "set" in f else (("pattern " + code(f["pattern"])) if "pattern" in f else
                                                                      (("an entry of " + code(f["names"])) if "names" in f else ""))
            value += (", at least %d" % f["min"]) if "min" in f else ""
            value += (" (name: pattern %s)" % code(f["key"])) if "key" in f else ""
            on = ", ".join(f.get("standing", [])) or {"special": "the organisation's team, the audit team", "plain": "every other team"}.get(f.get("team"), "")
            on = ", ".join(x for x in (on, "with root keys" if "with" in f else "") if x)
            need = {"always": "always", "enforced": "where signing is enforced"}.get(f.get("need"), "") or ("there" if "team" in f else "")
            w("| %s | %s | %s | %s | %s | %s |" % (code(f["path"]), f["type"], ", ".join(f.get("records", [])) or "every", on, need, value))
        w("")

    parts = [("1. How a body is read", ["define.body-checked", "define.body-place", "define.first-step", "define.second-step", "define.body-toml", "LIMITS", "define.usage",
                                       "define.usage-counters"]),
             ("2. The table of fields", ["FIELDS"]),
             ("3. The first step: each key by itself", ["define.boundary", "define.schema", "define.names", "define.values", "define.collaborator",
                                                         "define.team-head", "define.public-key", "define.skills", "define.sandbox", "define.urls",
                                                         "define.paths", "define.hash", "define.role-name", "define.grants", "define.holders", "ACTS",
                                                         "define.usage-models"]),
             ("4. The second step: keys together", ["define.homes", "define.roles", "define.keys", "define.key-unique", "define.identities",
                                                     "define.retired-identities", "define.teams", "define.lead-acts", "define.filer", "define.kinds",
                                                     "define.member-scope", "define.grant-scope", "define.origins", "define.attachments", "define.picture",
                                                     "define.usage-window"]),
             ("5. Sets and patterns", ["SETS", "PATTERNS"]),
             ("6. Codes of this part", ["CODES"]),
             ("7. What revision 4 held here and this part does not", ["MOVED"])]
    for title, items in parts:
        w("## " + title)
        w("")
        for item in items:
            if item.startswith("define."):
                define(item.split(".", 1)[1])
            elif item == "LIMITS":
                for n, l in d["limit"].items():
                    w("- **%s.** At most %d %s: %s. Code %s.%s" % (code("limit." + n), l["max"], l["unit"], l["of"], code(l["code"]),
                                                                (" Cases: " + ", ".join(code(x) for x in held["limit." + n])) if held.get("limit." + n) else ""))
            elif item == "FIELDS":
                fields("governance", "The body of a GOVERNANCE hail")
                fields("self", "The body of a SELF-GOVERNANCE hail")
                fields("profile", "The body of a PROFILE hail")
                fields("usage", "The body of a USAGE hail")
            elif item == "ACTS":
                w("")
                w("| Act | Keys | Needed | Held by | Record | Decided by |")
                w("|---|---|---|---|---|---|")
                for n, act in d["act"].items():
                    w("| %s | %s | %s | %s | %s | %s |" % (code(n), ", ".join(code(k) for k in act["keys"]), ", ".join(code(k) for k in act["need"]),
                                                          " or ".join(act["holders"]) or "rule alone", ", ".join(act.get("records", [])) or "every",
                                                          act.get("by", "")))
                w("")
                for n, k in d["grant-key"].items():
                    w("- Grant key %s: %s." % (code(n), k["form"]))
            elif item == "SETS":
                for n, s in d["set"].items():
                    w("- **Set %s:** %s." % (code(n), ", ".join(code(x) for x in s["values"])))
            elif item == "PATTERNS":
                w("")
                w("| Pattern | Form | Takes | Refuses |")
                w("|---|---|---|---|")
                for n, p in d["pattern"].items():
                    w("| %s | %s | %s | %s |" % (code(n), code(p["re"].replace("|", "\\|")), "; ".join(code(x) for x in p.get("ok", [])),
                                                "; ".join(code(x) for x in p.get("bad", []))))
            elif item == "CODES":
                w("| Code | Exit | Meaning | Since |")
                w("|---|---|---|---|")
                for n, c in d["code"].items():
                    w("| %s | %d | %s | %s |" % (code(n), c["exit"], c["text"], c["since"]))
            elif item == "MOVED":
                for m in d.get("dropped", []):
                    w("- Lines %s of revision 4, dropped: %s" % (", ".join(m["was"]), m["why"]))
                for m in d.get("moved", []):
                    w("- Lines %s of revision 4, to %s: %s" % (", ".join(m["was"]), m["to"], m["why"]))
        w("")
    return "\n".join(out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(pathlib.Path(__file__).resolve().parent.parent.parent / "spec"))
    ap.add_argument("--cases", required=True)
    a = ap.parse_args()
    sys.stdout.write(render(a.spec, a.cases))
