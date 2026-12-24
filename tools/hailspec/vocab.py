"""Reference reader for one hail above the envelope: the vocabulary, then the rules of one hail of the rules file.

It binds nobody (contract.toml, binds.never). It holds no marker, key, set or pattern of its own: all
of them come from vocabulary.toml, rules-1.toml and envelope.toml. Each fault names the entry it enforces
and may only carry a code that entry declares.
"""
import pathlib
import re
import tomllib

from hailspec.frame import Envelope
from hailspec.parts import newest, rules_file


class _Out:
    def __init__(self, voc):
        self.voc, self.f, self.n = voc, {}, {}

    def fault(self, code, location, entry, pos):
        assert code in self.voc.codes_of(entry) and self.voc.codes[code]["exit"] == 1, (code, entry)
        self.f.setdefault((code, location), (pos, entry))

    def cause(self, code, location, entry, pos):
        assert code in self.voc.codes_of(entry) and self.voc.codes[code]["exit"] == 2, (code, entry)
        self.n.setdefault((code, location), (pos, entry))


class Vocabulary:
    def __init__(self, spec_dir, assigned_path=None, held=None, version=1):
        spec = pathlib.Path(spec_dir)
        self.env = Envelope(str(spec / "envelope.toml"), assigned_path)
        self.v = v = tomllib.loads((spec / "vocabulary.toml").read_text(encoding="utf-8"))
        self.r = r = tomllib.loads(rules_file(spec, version).read_text(encoding="utf-8"))
        self.raw = dict(self.env.c["pattern"])
        self.raw.update(v["pattern"])
        self.raw.update(r["pattern"])
        self.pat = {n: re.compile(self.expand(self.raw[n]["re"])) for n in self.raw}
        self.keys = list(v["key"])
        self.slot_keys = [s["key"] for s in self.env.slots]
        self.codes = dict(self.env.c["code"])
        self.codes.update(v["code"])
        self.codes.update(r["code"])
        self.code_order = {c: i for i, c in enumerate(self.codes)}
        self.sets = {n: set(s["values"]) for f in (v, r) for n, s in f["set"].items()}
        self.options = [k for k in self.keys if k.startswith("option-")]
        self.ask_keys = ["kind", "why", "clarify", "decide-by"]
        self.versions = set(range(1, (held or newest(spec)) + 1))         # the rules files this reader holds: held is the newest of them

    def expand(self, text, depth=0):
        assert depth < 12, "pattern loop"
        return re.sub(r"<([a-z][a-z0-9-]*)>", lambda m: "(?:" + self.expand(self.raw[m.group(1)]["re"], depth + 1) + ")", text)

    def entry(self, name):
        kind, _, n = name.partition(".")
        for f in (self.v, self.r):
            if kind in ("define", "key", "use") and n in f.get(kind, {}):
                return f[kind][n]
        return None

    def codes_of(self, name):
        e = self.entry(name)
        if e is None:
            return self.env.codes_of(name)
        return ({e["code"]} if "code" in e else set()) | set(e.get("codes", {}))

    def declared(self):
        out = set()
        for f in (self.v, self.r):
            for kind in ("define", "key", "use"):
                for n in f.get(kind, {}):
                    if f[kind][n].get("proven") != "hail-2/vocabulary":
                        continue                           # proven by the cases of another part of the rules file
                    out |= {("%s.%s" % (kind, n), c) for c in self.codes_of("%s.%s" % (kind, n))}
        return out

    # ---- the reader ---------------------------------------------------------------------------
    def read(self, data):
        res = self.env.read(data)
        if res["faults"] or res["reports"]:                # define.checked
            res["reports"] = res["reports"] + ["vocabulary-not-checked"]
            return res
        o = _Out(self)
        lines = data.decode("utf-8").split("\n")[:-1]
        end = lines.index(self.env.plain["end"], 1)
        s = next(i for i in range(1, end) if lines[i].startswith("sources:"))
        vals, at = {}, {}
        for i in range(1, s):
            key, _, value = lines[i].partition(": ")
            vals.setdefault(key, []).append(value)
            at.setdefault(key, (i + 1, 0))
        n = int(lines[s].partition(": ")[2])
        for c in res["not-judged"]:                        # the envelope's causes stay
            kind, _, what = c["location"].partition(" ")
            o.n[(c["code"], c["location"])] = (at[what] if kind == "header" else (s + 1 + int(what), 0), c["entry"])
        body = [i for i in range(s + n + 1, end) if not lines[i].startswith("ask:")]
        ask_at = next((i for i in range(s + n + 1, end) if lines[i].startswith("ask:")), None)
        marker, to, frm = vals["marker"][0], vals["to"][0], vals["from"][0]
        name = marker if marker in self.v["marker"] else "INFORMATION"        # define.unknown-marker
        frame = self.v["marker"][name]
        rules = True
        if name == "GOVERNANCE":                           # define.rules-version: read before any rule of a rules file
            b = lines[s + n + 1:end]
            if len(b) < 3 or b[0] != "[record]" or b[1] != 'spec = "%s"' % lines[0] or not self.pat["version-line"].fullmatch(b[2]):
                o.fault("h-rules-version-form", "header marker", "define.rules-version", at["marker"])
                rules = False
            elif int(b[2].rpartition(" ")[2]) not in self.versions:
                o.cause("h-rules-version-unknown", "header marker", "define.rules-version", at["marker"])
                rules = False
        m = dict(frame)
        m.update(self.r["hail"].get(name, {}) if rules else {})
        use = self.r["use"] if rules else {}
        person = bool(self.pat["person-address"].fullmatch(frm))
        refs = [] if vals["re"] == ["none"] else vals["re"]
        barred, fits = {}, {}

        def loc(key):
            return "header %s" % key

        def missing(key):
            return (s + 1, 1 + self.slot_keys.index(key)) if key in self.slot_keys else (s + 1, 1000 + self.keys.index(key))

        def present(key):
            return key in vals and key not in barred

        def one(key):                                      # define.once: a value is read where the key stands on one line
            return vals[key][0] if present(key) and len(vals[key]) == 1 else None

        def ban(key, entry, code="h-key-not-allowed"):     # define.barred: the first rule that bars a key gives the fault
            if present(key):
                barred[key] = (code, entry)

        def need(key, entry, code="h-key-missing"):
            if not present(key):
                o.fault(code, loc(key), entry, missing(key))

        # ---- which keys are barred, in the order of the files ---------------------------------------
        if m["receipt"] == "never":
            ban("receipt", "define.receipt", "h-receipt-loop")
        if rules:
            if to == "all" and "to" not in m and name in self.sets["to-all-marker"]:      # define.to-all: nobody owes a receipt to a hail to everybody
                ban("receipt", "define.to-all")
            for key in vals:
                u = use.get(key, {})
                if key in self.v["key"] and (("on" in u and name not in u["on"]) or name in u.get("off", [])):
                    ban(key, "define.allowed")
            is_ask = name == "QUESTION" and (to == "owner" or (present("kind") and bool(self.pat["person-address"].fullmatch(to))))
            tied = rules                                       # the rules that tie keys together are rules of the rules file
            if name == "QUESTION" and not is_ask:
                for key in self.ask_keys + ["for-team"] + self.options:
                    ban(key, "define.decision-ask")
            if is_ask and not person:
                ban("for-team", "define.decision-ask")
            if name == "QUESTION":
                if person or to == "owner":
                    ban("for", "define.gate")
                if not (is_ask or present("for")):
                    ban("urgent", "define.gate")
            if not present("urgent"):
                ban("harm-by", "define.gate")
            kind = one("kind")
            if is_ask and kind in self.sets["kind"] and kind != "decide":
                for key in self.options:
                    ban(key, "define.options", "h-options")
            verdict = one("verdict")
            if name == "VERDICT" and verdict in self.sets["verdict"] and verdict != "ready":
                ban("tier", "define.verdict-tier")
            if name == "REDACTION" and len(refs) <= 1:
                ban("redacted-asset" if refs else "original-after", "define.redaction-target")
            if present("take-up"):
                ban("hand-back", "define.take-up")
            if name == "WARNING" and not refs:
                ban("outcome", "define.outcome")

        # ---- the marker -------------------------------------------------------------------------
        if m.get("never"):
            o.fault("h-reserved-marker", loc("marker"), "define.never", at["marker"])
        if m.get("from") == "person" and not person:
            o.fault("h-reserved-marker", loc("marker"), "define.reserved-marker", at["marker"])
        for field, where, pos in (("to", loc("to"), at["to"]), ("sources", loc("sources"), (s + 1, 0))):
            if field in frame and (to if field == "to" else n) != frame[field]:
                o.fault("h-record-marker", where, "define.governance-frame", pos)
        if m["ask"] == "required" and ask_at is None:
            o.fault("h-ask-missing", "ask", "define.marker-ask", (end + 1, 0))
        if m["ask"] == "forbidden" and ask_at is not None:
            o.fault("h-ask-forbidden", "ask", "define.marker-ask", (ask_at + 1, 0))
        if (m.get("re") == "some" and not refs) or (m.get("re") == "one" and len(refs) != 1):
            o.fault("h-receipt-re", loc("re"), "define.answers", at["re"])
        if rules and (("to" in m and "to" not in frame and to != m["to"]) or ("to" not in m and to == "record")):
            o.fault("h-record-marker", loc("to"), "define.record-marker", at["to"])
        if "sources" in m and "sources" not in frame and n != m["sources"]:
            o.fault("h-record-marker", loc("sources"), "define.record-marker", (s + 1, 0))
        if rules and to == "all" and "to" not in m and name not in self.sets["to-all-marker"]:
            o.fault("h-to-all", loc("to"), "define.to-all", at["to"])
        if rules and self.pat["keyword"].fullmatch(to) and to not in self.sets["to-word"]:
            o.fault("h-keyword-form", loc("to"), "define.to-word", at["to"])

        # ---- every key ----------------------------------------------------------------------------
        for key in vals:
            if key in self.slot_keys:
                continue
            if key in self.sets["retired-key"]:
                o.fault("h-pointer" if key == "pointer" else "h-retired", loc(key), "define.retired", at[key])
            elif key not in self.v["key"]:
                if key.startswith("option-"):
                    o.cause("h-option-unknown", loc(key), "define.option-name", at[key])
                if m.get("unknown-keys") == "refuse":
                    o.fault("h-key-not-allowed", loc(key), "define.unknown-key-refused", at[key])
            elif key in barred:
                o.fault(barred[key][0], loc(key), barred[key][1], at[key])
            else:
                if len(vals[key]) > 1 and self.v["key"][key].get("repeat") != "adjoining":
                    o.fault("h-key-twice", loc(key), "define.once", at[key])
                fits[key] = all([self.value(o, key, name, value, loc(key), at[key], use) for value in vals[key]])

        # ---- what a hail of the marker carries, and the rules that tie keys together ----------------
        if rules:
            for key in m.get("need", []):
                need(key, "define.needed")
            if is_ask and tied:
                for key in self.ask_keys:
                    need(key, "define.decision-ask")
                if kind == "decide":
                    for i, key in enumerate(self.options):
                        if not present(key) and (i < 2 or any(present(later) for later in self.options[i + 1:])):
                            o.fault("h-options", loc(key), "define.options", missing(key))
                    top = -1
                    for key in sorted((k for k in self.options if present(k)), key=lambda k: at[k]):
                        if self.options.index(key) < top:
                            o.fault("h-options", loc(key), "define.options", at[key])
                        top = max(top, self.options.index(key))
                raised, clarify = one("raised-by"), one("clarify")
                if raised and clarify and fits["raised-by"] and fits["clarify"] and clarify.split(", ")[0] != raised:
                    o.fault("h-clarify-order", loc("clarify"), "define.clarify-order", at["clarify"])
            if name == "VERDICT" and verdict == "ready":
                need("tier", "define.verdict-tier")
            if name == "REDACTION":
                if len(refs) > 1:
                    o.fault("h-receipt-re", loc("re"), "define.redaction-target", at["re"])
                else:
                    need("original-after" if refs else "redacted-asset", "define.redaction-target")
            if present("original-after"):
                v = vals["original-after"]
                if ("none" in v and len(v) > 1) or len(set(v)) != len(v):
                    o.fault("h-id", loc("original-after"), "define.original-after", at["original-after"])
                if len(v) > self.env.limit["after"]:
                    o.fault("h-limit-exceeded", loc("original-after"), "define.original-after", at["original-after"])
            if present("disclosure-to") != present("disclosure-until"):
                need("disclosure-to", "define.disclosure")
                need("disclosure-until", "define.disclosure")
            if name == "STOP" and present("subject") and len(vals["subject"]) > 1:
                o.fault("h-stop-subject", loc("subject"), "define.stop-subject", at["subject"])
            session = one("session")
            if name in ("START", "FORCED END") and session and fits["session"] and frm.partition(" ")[2] == session:
                o.fault("h-session-distinct", loc("session"), "define.session-distinct", at["session"])
            if name == "DECISION" and one("answer") in ("no", "words") and not body:
                o.fault("h-reason-required", loc("answer"), "define.decision-reason", at["answer"])
            for k, i, label in self.env.labels(lines, end):
                if label not in self.sets["signature-label"]:
                    o.fault("h-signature-label", "signature %d" % k, "define.signature-label", (i + 1, 0))

        def ordered(d):
            rows = sorted(d.items(), key=lambda kv: (kv[1][0], self.code_order[kv[0][0]]))
            return [{"code": c, "location": l, "entry": e} for (c, l), (_, e) in rows]
        faults, causes = ordered(o.f), ordered(o.n)
        res.update({"verdict": "refuse" if faults else ("not-judged" if causes else "pass"), "faults": faults, "not-judged": causes})
        return res

    def time(self, o, t, entry, loc, pos):
        if not self.env.real_time(int(t[0:4]), int(t[5:7]), int(t[8:10]), int(t[11:13]), int(t[14:16]), int(t[17:19])):
            o.fault("h-time", loc, entry, pos)
            return False
        digits = t[19:].replace(":", "")[1:]
        if t[19:] != "Z" and (int(digits[:2]) > 23 or int(digits[2:]) > 59):
            o.fault("h-time-offset", loc, entry, pos)
            return False
        return True

    def value(self, o, key, marker, value, loc, pos, use):
        """define.value of the vocabulary, then define.words of the rules. True where the value gives no fault."""
        k, entry, before = self.v["key"][key], "key.%s" % key, len(o.f)
        form = k["value"]
        if form != "text":
            if not self.pat[form].fullmatch(value) or ("not" in k and self.pat[k["not"]].fullmatch(value)):
                o.fault(k["code"], loc, entry, pos)
                return False
            if form in ("ref", "none-or-ref") and value != "none":
                an_id = value.split(" ")[0]
                if not self.env.real_minute(an_id):
                    o.fault(k["code"], loc, entry, pos)
                else:
                    self.env.names(o, an_id[15:-7], loc, pos)
            elif form == "timestamp":
                self.time(o, value, "define.value", loc, pos)
            elif form in ("address", "addresses"):
                for one in value.split(", "):
                    self.env.names(o, one, loc, pos)
            elif form == "copy":                           # define.copy
                for one in value.split(", "):
                    if "." in one:
                        self.env.names(o, one, loc, pos)
                        continue
                    if one in self.env.reserved and one not in self.sets["copy-word"]:
                        o.fault("h-name-reserved", loc, "define.copy", pos)
                    if len(one.encode()) > self.env.limit["name"]:
                        o.fault("h-limit-exceeded", loc, "define.copy", pos)
            elif form in ("name", "profile-for"):
                name = value.rpartition(".")[2]
                if k.get("names") and name in self.env.reserved:
                    o.fault("h-name-reserved", loc, "define.value", pos)
                if len(name.encode()) > self.env.limit["name"]:
                    o.fault("h-limit-exceeded", loc, "define.value", pos)
            elif form == "session" and len(value.encode()) > self.env.limit["session"]:
                o.fault("h-limit-exceeded", loc, "define.value", pos)
        u = use.get(key, {})
        if "set" in u or "sets" in u:
            if value not in self.sets[u["set"] if "set" in u else u["sets"][marker]]:
                if key == "kind" and value in self.sets["retired-kind"]:
                    o.fault("h-retired", loc, "define.retired-kind", pos)
                else:
                    o.fault(u["code"], loc, "use.%s" % key, pos)
        elif "pattern" in u or "not" in u:
            if ("pattern" in u and not self.pat[u["pattern"]].fullmatch(value)) or ("not" in u and self.pat[u["not"]].fullmatch(value)):
                o.fault(u["code"], loc, "use.%s" % key, pos)
            elif value.startswith("later "):
                self.time(o, value[6:], "define.words", loc, pos)
        return len(o.f) == before
