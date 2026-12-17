"""Reference reader for the hail/2 envelope.

It binds nobody (contract.toml, binds.never). It holds no key, pattern, character range or limit of
its own: all of them come from envelope.toml. Each fault it gives names the entry of the envelope
that it enforces, and may only carry a code that entry declares, so the checker can see that every
entry is enforced and proven.

What it gives follows contract.toml, result: a fault is a code at a location, given once; faults
stand in the order of the lines their locations stand for, then in the order of the table of codes.
"""
import hashlib
import re
import tomllib
import unicodedata


class Envelope:
    def __init__(self, path, assigned_path=None):
        self.c = c = tomllib.loads(open(path, encoding="utf-8").read())
        self.pat = {n: re.compile(self.expand(c["pattern"][n]["re"])) for n in c["pattern"]}
        self.slots = c["slot"]
        self.keys = [s["key"] for s in self.slots]
        self.star = self.keys.index("*")
        self.sources = [(s["name"], re.compile(self.expand(s["re"]))) for s in c["source"]]
        self.source_faults = [(re.compile(self.expand(s["re"])), s["code"]) for s in c["source-fault"]]
        self.reserved = set(c["set"]["reserved-name"]["values"])
        self.reserved_repo = c["set"]["reserved-repo-name"]
        self.plain = c["form"]["plain"]
        word = "(?:" + self.expand("<" + c["form"]["named"]["word"] + ">") + ")"
        self.named = re.compile(re.escape(c["form"]["named"]["line"]).replace("<word>", word))
        self.block = c["block"]["signature"]
        parts = re.split(r"<([a-z][a-z0-9-]*)>", self.block["begin"])      # text, name, text, ...: kind block of contract.toml
        self.block_names = parts[1::2]
        self.block_begin = re.compile("".join(re.escape(p) if i % 2 == 0 else "(%s)" % self.expand("<%s>" % p) for i, p in enumerate(parts)))
        self.limit = {n: v["max"] for n, v in c["limit"].items()}
        self.code_order = {name: i for i, name in enumerate(c["code"])}
        self.assigned = None
        if assigned_path:                                  # Unicode 13.0.0's assigned code points
            self.assigned = {int(l, 16) for l in open(assigned_path, encoding="ascii").read().split()}

    def expand(self, text, depth=0):
        assert depth < 12, "pattern loop"
        return re.sub(r"<([a-z][a-z0-9-]*)>",
                      lambda m: "(?:" + self.expand(self.c["pattern"][m.group(1)]["re"], depth + 1) + ")", text)

    def codes_of(self, entry):
        """The codes an entry declares: its code, its codes, or the code of a slot."""
        kind, _, name = entry.partition(".")
        e = next(s for s in self.slots if s["key"] == name) if kind == "slot" else self.c[kind][name]
        return ({e["code"]} if "code" in e else set()) | set(e.get("codes", {}))

    def declared(self):
        """Every (entry, code) pair the envelope declares for a reader to enforce."""
        out = set()
        for kind in ("define", "charset", "limit", "block", "form"):
            for name in self.c.get(kind, {}):
                out |= {("%s.%s" % (kind, name), code) for code in self.codes_of("%s.%s" % (kind, name))}
        for s in self.slots:
            if "code" in s:
                out.add(("slot.%s" % s["key"], s["code"]))
        return out

    # ---- bytes and time -----------------------------------------------------------------------
    def barred(self, s, charset="frame-text"):
        return any(a <= ord(ch) <= b for ch in s for a, b in self.c["charset"][charset]["barred"])

    def nfc(self, s):
        """NFC as Unicode 13.0.0 defines it: what 13.0.0 leaves unassigned passes through unchanged."""
        if self.assigned is None:
            return unicodedata.normalize("NFC", s)
        out, run, state = [], [], None
        for ch in s:
            known = ord(ch) in self.assigned
            if state is not None and known != state:
                out.append(unicodedata.normalize("NFC", "".join(run)) if state else "".join(run))
                run = []
            run.append(ch)
            state = known
        if run:
            out.append(unicodedata.normalize("NFC", "".join(run)) if state else "".join(run))
        return "".join(out)

    @staticmethod
    def real_time(y, mo, d, h=0, mi=0, s=0):
        """define.calendar: the Gregorian rules for every year from 0001 to 9999; no second 60."""
        if not (1 <= y <= 9999 and 1 <= mo <= 12 and h <= 23 and mi <= 59 and s <= 59):
            return False
        leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
        return 1 <= d <= [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo - 1]

    @staticmethod
    def ids_of(kind, value):
        if kind == "id":
            return [value]
        if kind == "ref":
            return [value.split(" ")[0]]
        if kind == "matter-ref":
            return [value.split("/")[-1].split(" ")[0]]
        return []

    def real_minute(self, an_id):
        t = an_id[:14]
        return self.real_time(int(t[0:4]), int(t[4:6]), int(t[6:8]), int(t[9:11]), int(t[11:13]))

    # ---- the reader ---------------------------------------------------------------------------
    def read(self, data):
        o = _Out(self, data)
        first_raw = data.split(b"\n", 1)[0]
        try:
            first = first_raw.decode("utf-8")
        except UnicodeDecodeError:
            o.fault(self.c["define"]["utf8"]["code"], "file", "define.utf8", (0, 0))
            o.reports.add("file-not-checked")
            return o.done()
        if data:
            self.line(o, first, "frame", (1, 0))
        if first != self.plain["line"]:                    # define.dispatch: the first line alone decides
            if self.named.fullmatch(first):
                o.cause(self.c["form"]["named"]["code"], "frame", "form.named", (1, 0))
            elif self.pat["opening-line"].fullmatch(first):
                o.cause(self.c["define"]["dispatch"]["code"], "frame", "define.dispatch", (1, 0))
            else:
                o.fault(self.c["define"]["first-line"]["code"], "frame", "define.first-line", (1, 0))
            o.reports.add("frame-not-checked")
            return o.done()
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            o.fault(self.c["define"]["utf8"]["code"], "file", "define.utf8", (0, 0))
            o.reports.add("file-not-checked")
            return o.done()
        lines = text.split("\n")
        closed = text.endswith("\n")
        if closed:
            lines.pop()
        if self.plain["end"] not in lines[1:]:
            o.fault(self.c["define"]["file"]["code"], "frame", "define.file", (1, 0))
            o.reports.add("frame-not-checked")
            return o.done()
        if not closed:                                     # part three of define.canonical, where a closing line stands
            o.fault(self.c["define"]["canonical"]["code"], "file", "define.canonical", (0, 0))
        end = lines.index(self.plain["end"], 1)
        self.after(o, lines, end)
        s = next((i for i in range(1, end) if lines[i].startswith("sources:")), None)
        if s is None:
            o.fault(self.c["define"]["required"]["code"], "header sources", "define.required", (end + 1, 0))
            o.reports.add("sources-delimiter-not-checked")
            return o.done()

        # ---- header ---------------------------------------------------------------------------
        seen, top, last, values, first_at, fit, count = set(), 0, None, {}, {}, {}, {}
        for i in range(1, s):
            key, value, ok = self.pair(lines[i])
            if key is None:                                # a line of no key
                loc, pos, last = "header line %d" % (i + 1), (i + 1, 0), None
                self.line(o, lines[i], loc, pos)
                o.fault(self.c["define"]["header"]["code"], loc, "define.header", pos)
                continue
            loc, pos = "header %s" % key, first_at.setdefault(key, (i + 1, 0))
            self.line(o, lines[i], loc, pos)
            idx = self.keys.index(key) if key in self.keys and key != "*" else self.star
            slot = self.slots[idx]
            if idx < top:
                o.fault(self.c["define"]["order"]["code"], loc, "define.order", pos)
            top = max(top, idx)
            if key in seen and not (slot.get("repeat") == "adjoining" and last == key):
                o.fault(self.c["define"]["repeat"]["code"], loc, "define.repeat", pos)
            seen.add(key)
            count[key] = count.get(key, 0) + 1          # every line of the key, well formed or not
            last = key
            if idx == self.star and key.startswith("must-"):
                o.cause(self.c["define"]["unknown-key"]["code"], loc, "define.unknown-key", pos)
            if not ok:                                     # a line of its key; its value is not checked further
                o.fault(self.c["define"]["header"]["code"], loc, "define.header", pos)
                continue
            values.setdefault(key, []).append(value)
            if idx == self.star:
                continue
            fit.setdefault(key, []).append((value, self.value(o, key, slot, value, loc, pos)))
        for key in ("re", "after"):
            v = values.get(key, [])
            if ("none" in v and len(v) > 1) or len(set(v)) != len(v):
                o.fault(self.slots[self.keys.index(key)]["code"], "header %s" % key, "define.none", first_at[key])
        if count.get("after", 0) > self.limit["after"]:
            o.fault(self.c["limit"]["after"]["code"], "header after", "limit.after", first_at["after"])
        sender = next((v for v, good in fit.get("from", []) if good), None)
        if sender is not None and any(good and v[15:-7] != sender.split(" ")[0] for v, good in fit.get("id", [])):
            o.fault(self.c["define"]["id"]["code"], "header id", "define.id", first_at["id"])
        for n, slot in enumerate(self.slots):
            k = slot["key"]
            if k not in ("*", "sources") and slot.get("required", True) and k not in seen:
                o.fault(self.c["define"]["required"]["code"], "header %s" % k, "define.required", (s + 1, 1 + n))

        # ---- the sources line -----------------------------------------------------------------
        key, value, ok = self.pair(lines[s])
        self.line(o, lines[s], "header sources", (s + 1, 0))
        if not ok:
            o.fault(self.c["define"]["header"]["code"], "header sources", "define.header", (s + 1, 0))
        elif not self.pat[self.slots[-1]["value"]].fullmatch(value):
            o.fault(self.slots[-1]["code"], "header sources", "slot.sources", (s + 1, 0))
        else:
            self.rest(o, lines, s, int(value), end)
            return o.done()
        o.reports.add("source-count-not-checked")
        return o.done()

    def rest(self, o, lines, s, n, end):
        """Sources, body, ask and citations."""
        labels_ok = True
        for k in range(1, n + 1):
            i, loc, pre, pos = s + k, "source %d" % k, "[src#%d] " % k, (s + k + 1, 0)
            if i >= end:                                   # location.source: a missing source stands at the closing line
                pos = (end + 1, k)
                o.fault(self.c["define"]["sources"]["code"], loc, "define.sources", pos)
                labels_ok = False
                continue
            self.line(o, lines[i], loc, pos)
            if not lines[i].startswith(pre):
                o.fault(self.c["define"]["sources"]["code"], loc, "define.sources", pos)
                labels_ok = False
                continue
            self.source(o, lines[i][len(pre):], loc, pos)
        body = list(range(min(s + n + 1, end), end))
        ask_at = next((i for i in body if lines[i].startswith("ask:")), None)
        cited = set()
        for j, i in enumerate(body, 1):
            loc, pos = ("ask" if i == ask_at else "body line %d" % j), (i + 1, 0)
            self.line(o, lines[i], loc, pos)
            if self.pat["frame-line"].fullmatch(lines[i]) or self.pat["armor-line"].fullmatch(lines[i]):
                o.fault(self.c["define"]["body"]["code"], loc, "define.body", pos)
            if i == ask_at and not (lines[i].startswith("ask: ") and len(lines[i]) > 5 and lines[i][5] != " "):
                o.fault("h-ask-form", loc, "define.ask", pos)
            if ask_at is not None and i > ask_at:
                o.fault("h-ask-twice" if lines[i].startswith("ask:") else "h-after-ask", loc, "define.ask", pos)
            if labels_ok:
                for c in re.findall(r"\[src#([0-9]+)\]", lines[i]):
                    if c.startswith("0") or not 1 <= int(c) <= n:
                        o.fault("h-citation", loc, "define.citation", pos)
                    else:
                        cited.add(int(c))
        if labels_ok:
            for k in range(1, n + 1):
                if k not in cited:
                    o.fault("h-source-uncited", "source %d" % k, "define.citation", (s + k + 1, 0))
        else:
            o.reports.add("source-labels-not-checked")

    # ---- parts ----------------------------------------------------------------------------------
    def line(self, o, line, loc, pos):
        if self.barred(line):
            o.fault(self.c["charset"]["frame-text"]["code"], loc, "charset.frame-text", pos)
        if line.endswith(" ") or self.nfc(line) != line:
            o.fault(self.c["define"]["canonical"]["code"], loc, "define.canonical", pos)
        if len(line.encode("utf-8")) > self.limit["line"]:
            o.fault(self.c["limit"]["line"]["code"], loc, "limit.line", pos)

    def pair(self, line):
        """(key or None, value, well-formed?)"""
        head, sep, rest = line.partition(":")
        key = head if sep and self.pat["key"].fullmatch(head) else None
        ok = bool(sep) and key is not None and rest.startswith(" ") and len(rest) > 1 and rest[1] != " "
        return key, rest[1:], ok

    def names(self, o, address, loc, pos):
        """define.reserved, define.scope and limit.name, wherever an address stands. True for a person."""
        scope, _, addr = address.rpartition("~")
        if scope:
            o.cause(self.c["define"]["scope"]["code"], loc, "define.scope", pos)
        home, _, name = addr.partition(".")
        parts = [name] + ([scope] if scope else []) + ([] if home == "person" else [home])
        if any(p in self.reserved for p in parts):
            o.fault(self.c["define"]["reserved"]["code"], loc, "define.reserved", pos)
        if any(len(p.encode()) > self.limit["name"] for p in parts):
            o.fault(self.c["limit"]["name"]["code"], loc, "limit.name", pos)
        return home == "person"

    def party(self, o, text, loc, pos, sender):
        address, _, session = text.partition(" ")
        person = self.names(o, address, loc, pos)
        if (person and session) or (sender and not person and not session):
            o.fault(self.c["define"]["address"]["code"], loc, "define.address", pos)
        if len(session.encode()) > self.limit["session"]:
            o.fault(self.c["limit"]["session"]["code"], loc, "limit.session", pos)

    def value(self, o, key, slot, value, loc, pos):
        """True where the value fits its slot."""
        kind = slot["value"]
        if slot.get("none") and value == "none":
            return True
        ids = self.ids_of(kind, value) if self.pat[kind].fullmatch(value) else None
        if ids is None or not all(self.real_minute(i) for i in ids):
            o.fault(slot["code"], loc, "slot." + key, pos)
            return False
        for an_id in ids:
            self.names(o, an_id[15:-7], loc, pos)
        if key == "from":
            self.party(o, value, loc, pos, sender=True)
        elif key == "to" and "." in value:
            for one in value.split(", "):
                self.party(o, one, loc, pos, sender=False)
        elif key == "written-at":
            if not self.real_time(int(value[0:4]), int(value[5:7]), int(value[8:10]),
                                  int(value[11:13]), int(value[14:16]), int(value[17:19])):
                o.fault(slot["code"], loc, "slot." + key, pos)
                return False
            digits = value[19:].replace(":", "")[1:]
            if value[19:] != "Z" and (int(digits[:2]) > 23 or int(digits[2:]) > 59):
                o.fault(self.c["define"]["time"]["code"], loc, "define.time", pos)
        return True

    def source(self, o, value, loc, pos):
        form = next((name for name, p in self.sources if p.fullmatch(value)), None)
        if form is None:
            code = next((c for p, c in self.source_faults if p.fullmatch(value)), "h-source-form")
            o.fault(code, loc, "define.source-value", pos)
            return
        if form == "hail":
            an_id = value[len("hail:"):].split(" ")[0]
            if not self.real_minute(an_id):
                o.fault("h-source-form", loc, "define.source-value", pos)
            else:
                self.names(o, an_id[15:-7], loc, pos)
            return
        named = re.split("[:@ ]", value)[1 if form == "asset" else 0]             # the store of an attachment, or the repository
        if named in self.reserved_repo["values"]:                                 # define.source-value: neither bears such a name
            o.fault(self.reserved_repo["code"], loc, "define.source-value", pos)
            return
        if form in ("range", "labeled-range"):
            a, b = value.split("@", 1)[1].split(":", 1)[1].split(" ")[0].split("-")
            if int(a) > int(b):
                o.fault("h-source-range-order", loc, "define.source-value", pos)
        if form == "labeled-range" and self.barred(value.rsplit(" ", 1)[1], "label"):
            o.fault(self.c["charset"]["label"]["code"], loc, "charset.label", pos)

    def block_end(self, begun):
        """The last line of a block whose first line is matched: each name holds what it held there."""
        line = self.block["end"]
        for name, text in zip(self.block_names, begun.groups()):
            line = line.replace("<%s>" % name, text)
        return line

    def labels(self, lines, end):
        """Of a file the envelope finds no fault in: each signature block's number, first line and label."""
        out, i = [], end + 1
        while i < len(lines):
            begun = self.block_begin.fullmatch(lines[i])
            out.append((len(out) + 1, i, begun.group(1)))
            i = lines.index(self.block_end(begun), i + 1) + 1
        return out

    def after(self, o, lines, end):
        """What follows the closing line, block by block (define.file)."""
        i, k, b = end + 1, 0, self.block
        while i < len(lines):
            begun = self.block_begin.fullmatch(lines[i])
            if not begun:
                o.fault(self.c["define"]["file"]["code"], "after frame", "define.file", (i + 1, 0))
                for x in range(i, len(lines)):
                    self.line(o, lines[x], "after frame", (i + 1, 0))
                return
            k += 1
            last_line = self.block_end(begun)
            j = next((x for x in range(i + 1, len(lines)) if lines[x] == last_line), None)
            last = len(lines) - 1 if j is None else j
            inner = lines[i + 1:len(lines) if j is None else j]
            for x in range(i, last + 1):
                self.line(o, lines[x], "signature %d" % k, (i + 1, 0))
            if j is None or not inner or not all(self.pat[b["line"]].fullmatch(x) for x in inner):
                o.fault(b["code"], "signature %d" % k, "block.signature", (i + 1, 0))
            i = last + 1


class _Out:
    def __init__(self, env, data):
        self.env, self.f, self.n, self.reports = env, {}, {}, set()
        self.sha = hashlib.sha256(data).hexdigest()

    def _add(self, where, want_exit, code, location, entry, pos):
        assert code in self.env.codes_of(entry) and self.env.c["code"][code]["exit"] == want_exit, (code, entry)
        where.setdefault((code, location), (pos, entry))

    def fault(self, code, location, entry, pos):
        self._add(self.f, 1, code, location, entry, pos)

    def cause(self, code, location, entry, pos):
        self._add(self.n, 2, code, location, entry, pos)

    def done(self):
        def ordered(d):
            rows = sorted(d.items(), key=lambda kv: (kv[1][0], self.env.code_order[kv[0][0]]))
            return [{"code": c, "location": l, "entry": e} for (c, l), (_, e) in rows]
        faults, causes = ordered(self.f), ordered(self.n)
        return {"verdict": "refuse" if faults else ("not-judged" if causes else "pass"),
                "faults": faults, "not-judged": causes,
                "reports": [r for r in self.env.c["report"] if r in self.reports], "file-sha256": self.sha}
