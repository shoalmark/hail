"""Reference reader for the body of a governing hail, above the reading of one hail.

It binds nobody. It holds no field, set, pattern, act or limit of its own: all of them come from the second
part of rules-1.toml. Each fault names the entry it enforces and may only carry a code
that entry declares. It leans on its TOML library for nothing the data file states: the subset, the escapes and
the width of an integer are checked here.

The body is read in the two steps of define.first-step and define.second-step. A path is kept as a tuple of the
names from the top down, so that a key which holds a slash is no other key. In the first step drop() gives a
fault that leaves a key not known, and bar() one for a key that may not stand; two() gives a fault of the second.

Where the kind or the signing of the record is not known, or whether it names root keys, the second step is read
once for each value it may hold, and a fault is kept that every such reading gives. The other keys that decide are worked out in place: a
team whose keys org and audit are not known has one state of its heads for each sort of team it may be, and a
grant whose act is not known keeps the keys it wrote, each held to its form.
"""
import base64
import datetime
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec.parts import halves  # noqa: E402
from hailspec.vocab import Vocabulary  # noqa: E402

BODY = {"GOVERNANCE": "governance", "SELF-GOVERNANCE": "self", "PROFILE": "profile", "USAGE": "usage"}
BY_PATTERN = {"public-key": "define.public-key", "url": "define.urls", "file-path": "define.paths", "asset-path": "define.paths", "glob": "define.paths",
              "sha256": "define.hash", "role-name": "define.role-name"}
MUST_SIGN = ("forge.push", "forge.review", "forge.merge")
ENFORCED = "enforced"                                      # the word of set.signing that define.keys names
UNK = object()                                             # a head of a team that is not known


DEEP = object()                                                                   # limit.body-depth: what parse gives for a body that nests too deep

class Body:
    def __init__(self, spec_dir, assigned_path=None, held=None, version=1):
        self.voc = Vocabulary(spec_dir, assigned_path, held, version)
        self.env = self.voc.env
        self.b = b = halves(spec_dir, version)[1]
        # define.rules-version: a GOVERNANCE that states a later version is read by the body reader of that version's rules file
        self.version = version
        self.later = {v: Body(spec_dir, assigned_path, held, v) for v in sorted(self.voc.versions) if v > 1} if version == 1 else {}
        self.raw = dict(self.voc.raw)
        self.raw.update(b["pattern"])
        self.pat = {n: re.compile(self.expand(self.raw[n]["re"])) for n in self.raw}
        self.sets = {n: set(s["values"]) for n, s in b["set"].items()}
        self.codes = dict(self.voc.codes)
        self.codes.update(b["code"])
        self.code_order = {c: i for i, c in enumerate(self.codes)}
        self.tree = {k: {"kids": {}} for k in BODY.values()}
        for f in b["field"]:
            node = self.tree[f["in"]]
            for seg in f["path"].split("/"):
                node = node["kids"].setdefault("*" if seg.startswith("<") else seg, {"kids": {}})
            node["field"] = f
        self.assigned = self.env.assigned
        self.step = {}
        for n, k in (("first-step", 1), ("second-step", 2)):           # the checker sees that every rule stands in one step
            listed = re.search(r"Its rules are ([^.]*)\.", b["define"].get(n, {}).get("text", ""))
            for name in re.split(", | and ", listed.group(1)) if listed else []:
                self.step.setdefault("define." + name, k)
        self.barred = self.env.c["charset"]["frame-text"]["barred"]

    def expand(self, text, depth=0):
        assert depth < 12, "pattern loop"
        return re.sub(r"<([a-z][a-z0-9-]*)>", lambda m: "(?:" + self.expand(self.raw[m.group(1)]["re"], depth + 1) + ")", text)

    def codes_of(self, entry):
        kind, _, n = entry.partition(".")
        e = self.b.get(kind, {}).get(n) if kind in ("define", "limit") else None
        if e is None:
            return self.voc.codes_of(entry)
        return ({e["code"]} if "code" in e else set()) | set(e.get("codes", {}))

    def declared(self):
        return {("%s.%s" % (k, n), c) for k in ("define", "limit") for n in self.b[k] for c in self.codes_of("%s.%s" % (k, n))}

    # ---- small parts ----------------------------------------------------------------------------
    def key(self, text):
        """(type, key bytes) of a public key whose bytes hold what define.keys says, else None."""
        typ, _, b64 = text.partition(" ")
        try:
            raw = base64.b64decode(b64, validate=True)
            if base64.b64encode(raw).decode() != b64:
                return None

            def take(buf):
                n = int.from_bytes(buf[:4], "big")
                if len(buf) < 4 or len(buf) < 4 + n:
                    raise ValueError
                return buf[4:4 + n], buf[4 + n:]
            t, rest = take(raw)
            k, rest = take(rest)
            if typ.startswith("sk-"):
                app, rest = take(rest)
                if app[:4] != b"ssh:" or not all(0x21 <= c <= 0x7E for c in app[4:]):
                    return None
            return (typ, k) if t == typ.encode() and len(k) == 32 and not rest else None
        except ValueError:
            return None

    def host_ok(self, text):
        m = re.fullmatch("(%s)(?::(%s))?" % (self.expand("<host>"), self.expand("<port>")), text)
        return bool(m) and bool(re.search("[A-Za-z]", m.group(1).rsplit(".", 1)[1])) and int(m.group(2) or 1) <= 65535

    def origin(self, url):
        """The origin of a URL of a permitted form, else None."""
        if not self.pat["url"].fullmatch(url):
            return None
        if "://" in url:
            hostport, path = url.split("://", 1)[1].split("/", 1)
            host, _, port = hostport.rsplit("@", 1)[-1].partition(":")
        else:
            hostpart, path = url.split(":", 1)
            host, port = hostpart.rsplit("@", 1)[-1], ""
        if not re.search("[A-Za-z]", host.rsplit(".", 1)[1]) or (port and int(port) > 65535) or any(s in (".", "..") for s in path.split("/")):
            return None
        return host.lower() + "/" + (path[:-4] if path.endswith(".git") else path)

    def unassigned(self, text):
        return self.assigned is not None and any(ord(ch) > 126 and ord(ch) not in self.assigned for ch in text)

    def stamp_ok(self, t):
        if not self.env.real_time(int(t[0:4]), int(t[5:7]), int(t[8:10]), int(t[11:13]), int(t[14:16]), int(t[17:19])):
            return False
        digits = t[19:].replace(":", "")[1:]
        return t[19:] == "Z" or (int(digits[:2]) <= 23 and int(digits[2:]) <= 59)

    @staticmethod
    def instant(t):
        """define.usage-window: the seconds of the date and the time of day in the envelope's calendar, less those of the offset."""
        seconds = datetime.date(int(t[0:4]), int(t[5:7]), int(t[8:10])).toordinal() * 86400 + int(t[11:13]) * 3600 + int(t[14:16]) * 60 + int(t[17:19])
        if t[19:] == "Z":
            return seconds
        digits = t[20:].replace(":", "")
        offset = int(digits[:2]) * 3600 + int(digits[2:]) * 60
        return seconds + offset if t[19] == "-" else seconds - offset

    def date_ok(self, s):
        return self.env.real_time(int(s[0:4]), int(s[5:7]), int(s[8:10]))

    def names_ok(self, parts):
        return not any(x in self.env.reserved for x in parts) and all(len(x.encode()) <= self.env.limit["name"] for x in parts)

    def address_ok(self, a):
        scope, _, addr = a.rpartition("~")
        home, _, name = addr.partition(".")
        return not scope and self.names_ok([name] + ([] if home == "person" else [home]))

    def bot_ok(self, a):
        return self.names_ok(a.split("."))

    def to_ok(self, x):
        """define.grants: one address or pattern of bots in the key to."""
        if not self.pat["bot-pattern"].fullmatch(x):
            return False
        home, _, rest = x.partition(".")
        names = [] if home == "*" else [home]
        if rest.endswith("-*"):
            if len(rest[:-2].encode()) + 2 > self.env.limit["name"]:
                return False
        elif rest != "*":
            names.append(rest)
        return self.names_ok(names)

    def ref_ok(self, r):
        an_id = r.split(" ")[0]
        return self.env.real_minute(an_id) and self.address_ok(an_id[15:-7])

    def subset(self, lines):
        """define.body-toml, as far as the text of the lines shows it."""
        if any('"""' in l or "'''" in l for l in lines):
            return False
        square = 0
        for line in lines:
            start = line.lstrip()
            header = square == 0 and start.startswith("[")
            if header and start.startswith("[["):
                return False
            i, curly, last, quote = 0, 0, "", None
            while i < len(line):
                ch = line[i]
                if quote == '"' and ch == "\\":
                    nxt = line[i + 1:i + 2]
                    if nxt in ("u", "U"):
                        width = 4 if nxt == "u" else 8
                        digits = line[i + 2:i + 2 + width]
                        if not re.fullmatch("[0-9A-Fa-f]{%d}" % width, digits):
                            return False
                        cp = int(digits, 16)
                        if cp == 10 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF or any(a <= cp <= b for a, b in self.barred):
                            return False
                        i += width
                    elif nxt not in ('"', "\\"):
                        return False
                    i += 1
                elif quote:
                    quote = None if ch == quote else quote
                elif ch in "\"'":
                    quote = ch
                elif ch == "#":
                    break
                elif ch == "{":
                    curly += 1
                elif ch == "}":
                    if last == "," or curly == 0:
                        return False
                    curly -= 1
                elif ch in "[]" and not header:
                    square += 1 if ch == "[" else -1
                    if square < 0:
                        return False
                if not quote and not ch.isspace():
                    last = ch
                i += 1
            if curly or quote:
                return False
        return square == 0

    def parse(self, lines):
        """The body as a table; None where it is not TOML of the subset; DEEP where a table or an array lies deeper than the limit."""
        if not self.subset(lines):
            return None
        try:
            doc = tomllib.loads("\n".join(lines) + "\n")
        except tomllib.TOMLDecodeError:
            return None
        except RecursionError:                                                    # limit.body-depth: nested far beyond the limit
            return DEEP
        most, todo = self.b["limit"]["body-depth"]["max"], [(doc, 0)]             # limit.body-depth: counted on the tree, the top table at 0
        while todo:
            v, d = todo.pop()
            if d > most:
                return DEEP
            todo += [(x, d + 1) for x in (v.values() if isinstance(v, dict) else v) if isinstance(x, (dict, list))]

        def bad(v):
            if isinstance(v, dict):
                return any(bad(x) for x in v.values())
            if isinstance(v, list):
                return any(bad(x) for x in v)
            if isinstance(v, int) and not isinstance(v, bool):
                return not -2 ** 63 <= v < 2 ** 63
            return isinstance(v, (datetime.datetime, datetime.date, datetime.time, float))
        return None if bad(doc) else doc

    # ---- the reader ---------------------------------------------------------------------------
    def read(self, data):
        res = self.voc.read(data)
        if res["faults"] or res["reports"] or any(c["entry"] == "define.rules-version" for c in res["not-judged"]):   # define.body-checked
            return res
        lines = data.decode("utf-8").split("\n")[:-1]
        end = lines.index(self.env.plain["end"], 1)
        s = next(i for i in range(1, end) if lines[i].startswith("sources:"))
        head = dict(l.partition(": ")[::2] for l in lines[1:s])
        if head["marker"] == "GOVERNANCE":                   # its version line is the third of its body, and it has no source
            stated = int(lines[s + 3].rpartition(" ")[2])
            if stated != self.version and stated in self.later:
                return self.later[stated].read(data)
        which = "body-governance" if head["marker"] == "GOVERNANCE" else "body-other"   # the one place that holds a file to its cap
        self.f, self.gone, self.kind, self.heads, self.second = {}, set(), BODY.get(head["marker"]), {}, set()
        if len(data) > self.b["limit"][which]["max"]:
            self.fault(self.b["limit"][which]["code"], (), "limit." + which)
        elif head["marker"] in BODY:
            self.go(data, lines[s + 1:end], head)
        else:
            return res
        rows = sorted(self.f.items(), key=lambda kv: (kv[0][1].encode("utf-8"), self.code_order[kv[0][0]]))
        faults = [{"code": c, "location": l, "entry": e} for (c, l), e in rows if self.codes[c]["exit"] == 1]
        causes = res["not-judged"] + [{"code": c, "location": l, "entry": e} for (c, l), e in rows if self.codes[c]["exit"] == 2]
        res.update({"verdict": "refuse" if faults else ("not-judged" if causes else "pass"), "faults": faults, "not-judged": causes})
        return res

    def fault(self, code, path, entry):
        assert code in self.codes_of(entry), (code, entry)
        self.f.setdefault((code, "body " + "/".join(path) if path else "body"), entry)

    def drop(self, code, path, entry):
        """First step: a key or table faulted in itself, or missing. The second step does not know it."""
        assert self.step.get(entry) == 1, entry
        self.fault(code, path, entry)
        self.gone.add(tuple(path))

    def bar(self, code, path, entry):
        """First step: a key or table that may not stand. For the second step it is not there."""
        assert self.step.get(entry) == 1, entry
        self.fault(code, path, entry)

    def two(self, code, path, entry):
        """Second step."""
        assert self.step.get(entry) == 2, entry
        self.second.add((code, "body " + "/".join(path) if path else "body"))
        self.fault(code, path, entry)

    def F(self, *path):
        """Not known to the second step: the key or table itself, or a table above it."""
        return any(path[:n] in self.gone for n in range(1, len(path) + 1))

    def go(self, data, body, head):
        doc = self.parse(body)
        if doc is DEEP:
            self.fault(self.b["limit"]["body-depth"]["code"], (), "limit.body-depth")
            return
        if doc is None:
            self.fault("h-gov-syntax", (), "define.body-toml")
            return
        self.doc, self.record, self.signing, self.named = doc, None, None, None
        if self.kind == "governance":
            rec = doc.get("record") if isinstance(doc.get("record"), dict) else {}
            self.record = rec.get("kind") if isinstance(rec.get("kind"), str) and rec.get("kind") in self.sets["record-kind"] else None
            self.signing = rec.get("signing") if isinstance(rec.get("signing"), str) and rec.get("signing") in self.sets["signing"] else None
            if "self" in doc:
                self.bar("h-gov-boundary", ("self",), "define.boundary")
                doc = {k: v for k, v in doc.items() if k != "self"}
            self.named = self.root_keys_named(doc)
        elif self.kind == "self":
            me = head["from"].partition(" ")[0].rpartition(".")[2]
            first = next((l for l in body if l.strip() and not l.lstrip().startswith("#")), "[")
            if not first.lstrip().startswith("["):
                self.bar("h-gov-boundary", (), "define.boundary")
            for k in doc:
                if k != "self":
                    self.bar("h-gov-boundary", (k,), "define.boundary")
            inner = doc.get("self")
            if isinstance(inner, dict):
                for k in inner:
                    if k != me:
                        self.bar("h-gov-boundary", ("self", k), "define.boundary")
                if me not in inner:
                    self.drop("h-gov-required", ("self", me), "define.boundary")
                doc = {"self": {k: v for k, v in inner.items() if k == me}}
            else:
                doc = {"self": inner} if "self" in doc else {}
        clean = self.walk(self.tree[self.kind], doc, ())
        if self.kind == "usage" and doc.get("models") == {}:
            self.drop("h-gov-value", ("models",), "define.usage-models")
        if self.kind == "governance" and None not in (self.record, self.signing, self.named):
            self.rules(clean)
        elif self.kind == "governance":                    # define.second-step: once for each value the key that decides may hold
            first, kept = self.f, None
            for kind in [self.record] if self.record is not None else sorted(self.sets["record-kind"]):
                for signing in [self.signing] if self.signing is not None else sorted(self.sets["signing"]):
                    self.record, self.signing, self.f, self.gone = kind, signing, {}, set()
                    there = self.root_keys_named(doc)
                    for named in [there] if there is not None else [False, True]:
                        self.named, self.f, self.gone, self.heads, self.second = named, {}, set(), {}, set()
                        self.rules(self.walk(self.tree[self.kind], doc, ()))
                        kept = dict.fromkeys(self.second, self.f) if kept is None else {k: v for k, v in kept.items() if k in self.second}
            self.f = first
            for key, found in kept.items():
                self.f.setdefault(key, found[key])
        elif self.kind == "self":
            self.own(clean)
        elif self.kind == "usage":                         # define.usage-window
            u = clean.get("usage", {})
            if "window-start" in u and "window-end" in u and self.instant(u["window-end"]) < self.instant(u["window-start"]):
                self.two("h-usage-window", ("usage", "window-end"), "define.usage-window")
        else:                                              # define.picture
            for path, pic in [(("picture",), clean.get("picture"))] + [(("bots", a, "picture"), b.get("picture")) for a, b in clean.get("bots", {}).items()]:
                if pic and "path" in pic and "sha256" in pic and pic["path"][len("events/assets/"):][:64] != pic["sha256"]:
                    self.two("h-gov-value", path + ("sha256",), "define.picture")

    # ---- the first step: the table of fields ---------------------------------------------------------
    def root_keys_named(self, doc):
        """define.schema: whether the record names root keys: True, False, or None where it is not known."""
        kid = self.tree["governance"]["kids"]["record"]["kids"]["root-keys"]
        if self.signing is not None and kid["field"].get("need") == self.signing:
            return True
        rec = doc.get("record")
        if not isinstance(rec, dict):
            return None
        if "root-keys" not in rec:
            return None if self.signing is None else False
        f, gone = dict(self.f), set(self.gone)             # the walk gives its faults; here it is asked alone whether the key stands
        ok = self.value(kid, kid["field"], rec["root-keys"], ("record", "root-keys"))[0]
        self.f, self.gone = f, gone
        return True if ok else None

    def here(self, f):
        """Whether the field may stand: of this kind of record, and with root keys where its entry says so."""
        return ("records" not in f or self.record is None or self.record in f["records"]) and ("with" not in f or self.named is not False)

    def walk(self, node, table, path, known=True):
        """One table of the body. known is False within a table that is itself neither refused nor asked for: no key of it decides."""
        clean, written = {}, {}
        # the keys of this table that decide whether another may stand: None where one is not known
        standing = table.get("standing") if known and self.record == "channel" and isinstance(table.get("standing"), str) else None
        standing = standing if standing in self.sets["standing"] else None
        flags = [table.get("org"), table.get("audit")]
        special = True if True in [x for x in flags if isinstance(x, bool)] else (None if any(x is not None and not isinstance(x, bool) for x in flags) else False)
        special = special if known else None

        def decided(f):
            """define.first-step: False where the key that decides whether the field may stand is not known: the field is neither
            refused nor asked for, and decides nothing in its turn. Where only its need is not known, as that of the root keys beside
            a signing that is not known, the field decides as it is written; that it is not asked for follows below, where no word
            of signing is its need."""
            return not (("records" in f and self.record is None) or ("with" in f and self.named is None)
                        or ("standing" in f and standing is None) or ("team" in f and special is None))
        for key, value in table.items():
            p = path + (key,)
            kid = node["kids"].get(key) or node["kids"].get("*")
            if kid is None or not self.here(kid["field"]):
                self.bar("h-gov-key", p, "define.schema")
                continue
            f = kid["field"]
            if "standing" in f and standing is not None and standing not in f["standing"]:
                self.bar("h-gov-key", p, "define.collaborator")
                continue
            if "team" in f and special is not None and (f["team"] == "special") != special:
                self.bar("h-team-shape", p, "define.team-head")
                continue
            if key not in node["kids"] and "key" in f and not self.name(f["key"], key, p):
                continue
            ok, cleaned = self.value(kid, f, value, p, known and decided(f))
            if not decided(f):
                if "team" in f:
                    written[key] = cleaned if ok else UNK
                self.gone.add(p)
            elif ok:
                clean[key] = cleaned
        for key, kid in node["kids"].items():
            f = kid["field"]
            if key == "*" or key in table or not self.here(f) or not decided(f):
                continue
            if "need" in f and f["need"] in ("always", self.signing):
                self.drop("h-gov-required", path + (key,), "define.schema")
            elif "team" in f and (f["team"] == "special") == special:
                self.drop("h-gov-required", path + (key,), "define.team-head")
        if known and special is None and any("team" in kid["field"] for kid in node["kids"].values()):
            # the heads of a team that may be of either sort: a principal as written, or missing and so not known, and no lead; or the other way
            self.heads[path[-1]] = [(written.get("principal", UNK), None), (None, written.get("lead", UNK))]
        return clean

    def keys_of(self, name):
        """The keys of a table at the top of the body that a value may name: none where the table may not stand."""
        t, f = self.doc.get(name), self.tree[self.kind]["kids"].get(name, {}).get("field")
        return t if isinstance(t, dict) and (f is None or self.here(f)) else {}

    def name(self, form, key, p):
        """define.names: the key of a table that stands for a name. False where it is faulted."""
        if not self.pat[form].fullmatch(key):
            self.drop("h-gov-value", p, "define.usage-models" if form == "model-id" else "define.names")
            return False
        if form in ("name", "bot-address"):
            parts = key.split(".")
            if any(x in self.env.reserved for x in parts) or (p[0] == "teams" and key == "all"):
                self.drop("h-name-reserved", p, "define.names")
            if any(len(x.encode()) > self.env.limit["name"] for x in parts):
                self.drop("h-limit-exceeded", p, "define.names")
            return p not in self.gone
        if form == "short-name" and key in self.env.c["set"]["reserved-repo-name"]["values"]:
            self.drop("h-name-reserved", p, "define.names")
            return False
        return True

    def text(self, f, v, p):
        """One string of a field. False where it is faulted."""
        if v == "":
            self.drop("h-gov-value", p, "define.schema")
        elif "set" in f:
            if v not in self.sets[f["set"]]:
                self.drop("h-gov-value", p, "define.schema")
        elif "pattern" in f:
            form = f["pattern"]
            ok = self.pat[form].fullmatch(v) is not None
            if form == "public-key":
                ok = ok and self.key(v) is not None
            elif form == "url":
                ok = self.origin(v) is not None
            elif form == "role-name":
                ok = ok and re.search("[A-Za-z]", v) is not None
            elif form in ("file-path", "glob"):
                ok = ok and not any(seg in (".", "..") for seg in v.split("/"))
            deeper = {"timestamp": self.stamp_ok, "date": self.date_ok, "ref": self.ref_ok, "address": self.address_ok,
                      "person-address": self.address_ok, "bot-address": self.bot_ok}
            if not ok:
                self.drop(f.get("code", "h-gov-value"), p, BY_PATTERN.get(form, "define.schema"))
            elif form in ("file-path", "glob") and self.unassigned(v):
                self.drop("h-unicode-unassigned", p, "define.paths")
            elif form in deeper and not deeper[form](v):
                self.drop("h-gov-value", p, "define.values")
        elif "names" in f and v not in self.keys_of(f["names"]):
            self.drop("h-gov-value", p, "define.schema")
        return p not in self.gone

    def value(self, node, f, v, p, known=True):
        """(True, what the second step may read) or (False, None)."""
        t = f["type"]
        if t == "table":
            if isinstance(v, dict):
                return True, self.walk(node, v, p, known)
        elif t == "string":
            if isinstance(v, str):
                return self.text(f, v, p), v
        elif t == "integer":
            if not isinstance(v, bool) and isinstance(v, int) and v >= f.get("min", v):
                return True, v
        elif t == "boolean":
            if isinstance(v, bool):
                return True, v
        elif t == "strings":
            if isinstance(v, list) and all(isinstance(x, str) for x in v):
                for x in v:
                    self.text(f, x, p)
                if v == [] and (f.get("set") in ("namespace", "bot-namespace") or f["path"] == "people/<name>/matters"):
                    self.drop("h-gov-value", p, "define.values")
                return p not in self.gone, v
        elif t == "grants":
            if isinstance(v, list):                        # each grant: its keys that stand, or None where the grant is no table
                return True, [self.grant(g, p + (str(i),), "person" if p[0] == "people" else "bot") for i, g in enumerate(v, 1)]
        elif t == "sandbox":
            return self.sandbox(v, p, known), v
        elif t == "destinations":
            if isinstance(v, list) and all(isinstance(x, str) for x in v):
                for x in v:
                    if self.pat["short-name"].fullmatch(x):
                        if x not in self.keys_of("repositories"):
                            self.drop("h-gov-value", p, "define.urls")
                    elif self.origin(x) is None:
                        self.drop("h-url-form", p, "define.urls")
                return p not in self.gone, v
        elif isinstance(v, list):                          # skills and paths
            entry = "define.skills" if t == "skills" else "define.paths"
            form = "file-path" if t == "skills" else "glob"
            for x in v:
                if t == "paths" and isinstance(x, str):
                    self.text({"pattern": "glob", "code": "h-path-invalid"}, x, p)
                elif isinstance(x, dict) and set(x) == {"repo", "path"} and isinstance(x["repo"], str) and isinstance(x["path"], str):
                    if x["repo"] == "" or x["repo"] not in self.keys_of("repositories"):
                        self.drop("h-gov-value", p, entry)
                    if not self.pat[form].fullmatch(x["path"]) or any(seg in (".", "..") for seg in x["path"].split("/")):
                        self.drop("h-path-invalid", p, entry)
                    elif self.unassigned(x["path"]):
                        self.drop("h-unicode-unassigned", p, "define.paths")
                else:
                    self.drop("h-gov-value", p, entry)
            return p not in self.gone, v
        self.drop("h-gov-value", p, "define.schema")
        return False, None

    def sandbox(self, v, p, known=True):
        if not isinstance(v, dict):
            self.drop("h-gov-value", p, "define.sandbox")
            return False
        net = v.get("network")
        decides = known and ("network" not in v or (isinstance(net, str) and net in self.sets["network"]))
        for k, x in v.items():
            q = p + (k,)
            if k == "hosts":
                if decides and net != "restricted":
                    self.bar("h-profile-hosts", q, "define.sandbox")
                elif not isinstance(x, list) or not all(isinstance(h, str) for h in x):
                    self.drop("h-gov-value", q, "define.sandbox")
                elif not all(self.host_ok(h) for h in x):
                    self.drop("h-host-form", q, "define.sandbox")
            elif k not in ("isolation", "writes", "network", "escape", "held-by", "secrets"):
                self.bar("h-gov-key", q, "define.sandbox")
            elif not isinstance(x, str) or x not in self.sets[k]:
                self.drop("h-gov-value", q, "define.sandbox")
        return True

    def grant(self, g, p, holder):
        """define.grants and define.holders. The keys of the grant that stand, or None where it is no table."""
        acts, gkeys = self.b["act"], self.b["grant-key"]
        if not isinstance(g, dict):
            self.drop("h-grant-value", p, "define.grants")
            return None
        act, clean, kept = None, {}, {}
        if "act" not in g:
            self.drop("h-missing-grant-key", p + ("act",), "define.grants")
        elif not isinstance(g["act"], str):
            self.drop("h-grant-value", p + ("act",), "define.grants")
        elif g["act"] not in acts:
            self.drop("h-unknown-act", p + ("act",), "define.grants")
        else:
            act = acts[g["act"]]
            if holder not in act["holders"] or ("records" in act and self.record is not None and self.record not in act["records"]):
                self.bar("h-role-act", p + ("act",), "define.holders")
                return {}                                  # the grant is not there: its other keys are held to no form
            elif "records" in act and self.record is None:
                self.gone.add(p + ("act",))                # decided by the kind of the record, which is not known
                act = None
            else:
                clean["act"] = g["act"]
                for k in act["need"]:
                    if k not in g or g[k] == []:
                        self.drop("h-missing-grant-key", p + (k,), "define.grants")
        teams, kinds = self.keys_of("teams"), self.keys_of("kinds")
        for k, v in g.items():
            q = p + (k,)
            if k == "act":
                continue
            if k not in gkeys:
                self.bar("h-unknown-grant-key", q, "define.grants")
                continue
            if act is not None and (k not in act["keys"] or (k == "in" and g["act"] == "bot.wake" and holder == "bot")):
                self.bar("h-grant-key-inapplicable", q, "define.holders" if k in act["keys"] else "define.grants")
                continue
            words = v if isinstance(v, list) and all(isinstance(x, str) and x != "" for x in v) else None
            if k == "earned":
                ok = isinstance(v, str) and v != ""
            elif k == "after":
                ok = v == "ready"
            elif k == "until":
                ok = isinstance(v, str) and bool(self.pat["ref"].fullmatch(v)) and self.ref_ok(v)
            elif words is None or (words == [] and not (act is not None and k in act["need"])):
                ok = False
            elif k == "to":
                ok = all(self.to_ok(x) for x in words)
            elif k == "only":
                ok = all(x in self.voc.v["marker"] for x in words)
            elif k in ("teams", "in"):
                ok = all(x in teams for x in words)
            elif k == "kinds":
                ok = all(x in kinds for x in words)
            else:
                ok = True
                if not all(self.pat["glob"].fullmatch(x) and not any(seg in (".", "..") for seg in x.split("/")) for x in words):
                    self.drop("h-path-invalid", q, "define.grants")
            if not ok:
                self.drop("h-grant-value", q, "define.grants")
            elif act is None:
                self.gone.add(q)                           # decided by an act that is not known
                kept[k] = v
            elif q not in self.gone:
                clean[k] = v
        if act is None:
            clean[None] = kept                             # what the grant wrote, each key held to its form
        return clean

    # ---- the second step: the rules of a GOVERNANCE body ---------------------------------------------
    def rules(self, doc):
        F, two = self.F, self.two
        people, teams, bots, kinds = (doc.get(k, {}) for k in ("people", "teams", "bots", "kinds"))
        rec, retired = doc.get("record", {}), doc.get("retired-people", {})

        def home(a):
            return a.split(".")[0]

        def dark(table):
            """The entries of a table that are not known."""
            return {g[1] for g in self.gone if len(g) == 2 and g[0] == table}

        def grants(e):
            return list(enumerate(e.get("grants", []), 1))

        def heads(n):
            """The states the heads of a team may be in, each a pair of principal and lead: the bot named, None where the key is not there,
            UNK where it is not known. An empty list where no such team stands; None where the team itself is not known."""
            if n not in teams:
                return None if F("teams", n) else []
            if n in self.heads:
                return self.heads[n]
            return [tuple(teams[n][k] if k in teams[n] else (UNK if F("teams", n, k) else None) for k in ("principal", "lead"))]
        # define.homes
        clash = {n for n in teams if n in people}
        for n in clash:
            two("h-gov-value", ("teams", n), "define.homes")
        for group, t in (("people", people), ("teams", teams)):
            for n in t:
                if n in retired:
                    two("h-gov-value", (group, n), "define.homes")
        for a, b in bots.items():
            h, by = home(a), b.get("answered-by")
            if self.record is None:
                continue
            # whether the home is a person, and a team, of the record: True, False, or None where an entry of that name is not known
            person = True if h in people else (None if F("people", h) else False)
            team = True if h in teams else (None if F("teams", h) else False)
            if self.record == "channel":
                x = by[7:] if by is not None and by.startswith("person.") else None
                if by is not None and (x is None or (x not in people and not F("people", x))):
                    two("h-gov-value", ("bots", a, "answered-by"), "define.homes")
                if x is not None and person is True and x != h:
                    two("h-gov-value", ("bots", a), "define.homes")
                continue
            if person is False and team is False:
                two("h-gov-value", ("bots", a), "define.homes")
            if by is not None and (by not in ("person." + h, h) or (by == "person." + h and team is True and person is False)
                                   or (by == h and person is True and team is False)):
                two("h-gov-value", ("bots", a, "answered-by"), "define.homes")
        # define.roles
        word = "standing" if self.record == "channel" else "role"
        if self.record is not None and not F("people"):
            known = [p[word] for p in people.values() if word in p]
            unknown = len(dark("people")) + sum(1 for p in people.values() if word not in p)
            if self.record == "personal":
                bad = len(people) >= 2 or (len(people) == 1 and known not in ([], ["owner"])) or (not people and not unknown)
            elif self.record == "org":
                bad = "owner" not in known and not unknown
            else:
                bad = known.count("host") >= 2 or ("host" not in known and not unknown)
            if bad:
                two("h-gov-value", ("people",), "define.roles")
        # define.keys
        holder, root = rec.get("root-holder"), rec.get("root-keys", [])
        who = holder[7:] if holder is not None else None
        if self.named:
            if "root-keys" in rec and not 1 <= len(root) <= 2:
                two("h-gov-value", ("record", "root-keys"), "define.keys")
            if who is not None:
                p = people.get(who)
                if p is None:
                    if not F("people", who):
                        two("h-gov-value", ("record", "root-holder"), "define.keys")
                elif p.get("role") not in (None, "owner") or p.get("standing") not in (None, "host"):
                    two("h-gov-value", ("record", "root-holder"), "define.keys")
                for n, p in people.items():
                    if self.signing == ENFORCED and n != who and "first-key" not in p and not F("people", n, "first-key"):
                        two("h-gov-required", ("people", n, "first-key"), "define.keys")
        for a, b in bots.items():
            named = heads(home(a))
            files = a in teams.get(home(a), {}).get("filers", [])
            acts = any(g is not None and g.get("act") in MUST_SIGN for _, g in grants(b))
            must = self.record in ("personal", "channel") or (bool(named) and all(a in state for state in named)) or files or acts
            if must and b.get("signing-required") is False:
                two("h-gov-value", ("bots", a, "signing-required"), "define.keys")
            asked = (must if self.signing == ENFORCED else files or acts) or b.get("signing-required") is True
            if self.named and asked:                       # where signing is enforced the record names root keys
                if "signing" not in b.get("keys", {}) and not F("bots", a, "keys", "signing"):
                    two("h-gov-required", ("bots", a, "keys", "signing"), "define.keys")
        # define.key-unique
        held = [((0, b""), ("record", "root-keys"), x) for x in root]
        for group, t, keys in (("people", people, ("first-key", "public")), ("bots", bots, ("keys", "signing"))):
            for n, e in t.items():
                if keys[1] in e.get(keys[0], {}):
                    path = (group, n) + keys
                    held.append(((1, "/".join(path).encode()), path, e[keys[0]][keys[1]]))
        roots = {self.key(x) for x in root}
        retired = {self.key(e["public"]) for e in doc.get("retired-keys", {}).values() if "public" in e}
        revoked = set()
        for i, e in doc.get("revoked-keys", {}).items():
            if "public" in e:
                revoked.add(self.key(e["public"]))
                if self.key(e["public"]) in roots:         # the fault of a root key that is revoked stands here, not at the root keys
                    two("h-gov-value", ("revoked-keys", i, "public"), "define.key-unique")
        seen = set()
        for _, path, x in sorted(held, key=lambda r: r[0]):
            k = self.key(x)
            if k in seen:
                two("h-identity-duplicate", path, "define.key-unique")
            seen.add(k)
            if k in retired or (k in revoked and path != ("record", "root-keys")):
                two("h-identity-retired-live", path, "define.key-unique")
        # define.identities and define.retired-identities
        seen, gone = set(), doc.get("retired-identities", {})
        rows = [((g, n, "identities"), i) for g, t in (("bots", bots), ("people", people)) for n, e in t.items() for i in e.get("identities", [])]
        for path, i in sorted(rows, key=lambda r: "/".join(r[0]).encode()):
            if i in seen:
                two("h-identity-duplicate", path, "define.identities")
            seen.add(i)
            if i in gone:
                two("h-identity-retired-live", path, "define.identities")
        for i, e in gone.items():
            n = ("bot" in e) + ("person" in e)
            if n == 2 or (n == 0 and not F("retired-identities", i, "bot") and not F("retired-identities", i, "person")):
                two("h-gov-value", ("retired-identities", i), "define.retired-identities")
        # define.teams
        for flag in ("org", "audit"):
            for n in sorted((t for t in teams if teams[t].get(flag) is True), key=lambda x: x.encode())[1:]:
                two("h-team-shape", ("teams", n), "define.teams")
        for n, t in teams.items():
            if t.get("org") is True and t.get("audit") is True:
                two("h-team-shape", ("teams", n), "define.teams")
            for head in ("principal", "lead"):
                if head in t:
                    b = bots.get(t[head])
                    if home(t[head]) != n or (b is None and not F("bots", t[head])) or (b is not None and b.get("role") != head
                                                                                      and not F("bots", t[head], "role")):
                        two("h-team-shape", ("teams", n, head), "define.teams")
        for a, b in bots.items():
            role, named = b.get("role"), heads(home(a))
            if role in ("principal", "lead") and named is not None:
                which = ("principal", "lead").index(role)
                if all(state[which] is not UNK and state[which] != a for state in named):
                    two("h-team-shape", ("bots", a, "role"), "define.teams")
        # define.lead-acts
        for a, b in bots.items():
            named = heads(home(a))
            if named is not None and all(a not in state and UNK not in state for state in named):
                for i, g in grants(b):
                    if g is not None and g.get("act") in ("bot.wake", "hail.brief"):
                        two("h-role-act", ("bots", a, "grants", str(i), "act"), "define.lead-acts")
        # define.filer

        def files(v, n):
            """Whether the bot holds hail.file for the team: True, False, or None where it is not known."""
            if F("bots", v, "grants"):
                return None
            known = True
            for i, g in grants(bots[v]):
                if g is None:
                    known = False
                elif F("bots", v, "grants", str(i), "act"):  # the act may be hail.file: then the teams it wrote are its teams
                    known = known and "teams" in g.get(None, {}) and n not in g[None]["teams"]
                elif g.get("act") == "hail.file":
                    if n in g.get("teams", []):
                        return True
                    known = known and "teams" in g
            return False if known else None
        for n, t in teams.items():
            if "filers" in t:                                              # a list that is not empty and names no bot twice; each a filer of this team
                vs = t["filers"]
                if not vs or len(set(vs)) != len(vs) or any(home(v) != n or (v not in bots and not F("bots", v)) or (v in bots and files(v, n) is False)
                                                              for v in vs):
                    two("h-record-filer", ("teams", n, "filers"), "define.filer")
        for a, b in bots.items():
            for i, g in grants(b):
                if g is not None and g.get("act") == "hail.file":
                    if any(x in teams and a not in teams[x].get("filers", []) and not F("teams", x, "filers") for x in g.get("teams", [])):
                        two("h-record-filer", ("bots", a, "grants", str(i), "teams"), "define.filer")
        # define.kinds
        for n, t in teams.items():
            mine = [a for a in bots if home(a) == n]
            if t.get("org") is True or F("teams", n, "org") or len(mine) < 2:
                continue
            # a bot of the team whose kind is not known, or that is itself not known, may be of one kind that is asked for
            spare = sum(1 for a in mine if F("bots", a, "kind")) + sum(1 for a in dark("bots") if home(a) == n)
            held = {bots[a].get("kind") for a in mine}
            if sum(1 for k, e in kinds.items() if e.get("required") is True and k not in held) > spare:
                two("h-team-shape", ("teams", n), "define.kinds")
        # define.member-scope

        def above(n):
            """Who oversees the person through the lists that stand, and whether a list that is not known may add to them."""
            todo, met, more = [n], set(), False
            while todo:
                x = todo.pop()
                more = more or F("people", x, "seen-by")
                for o in people[x].get("seen-by", []):
                    if o not in people:
                        more = more or F("people", o)
                    elif o not in met:
                        met.add(o)
                        todo.append(o)
            return met, more
        over = {n: above(n) for n in people}

        def member(n):
            """True for a person who is known to be no owner."""
            return people[n].get("role") not in (None, "owner")
        for n, p in people.items():
            mine, seen = p.get("teams", []), p.get("seen-by", [])
            if any((x not in teams and not F("teams", x)) or teams.get(x, {}).get("org") is True or teams.get(x, {}).get("audit") is True for x in mine):
                two("h-member-scope", ("people", n, "teams"), "define.member-scope")
            bad = any(o == n or (o not in people and not F("people", o)) for o in seen) or n in over[n][0]
            if not F("people", n, "teams"):
                bad = bad or any(o in people and member(o) and not F("people", o, "teams") and not set(mine) <= set(people[o].get("teams", []))
                                 for o in seen)
            if bad:
                two("h-member-scope", ("people", n, "seen-by"), "define.member-scope")
        names = sorted((n for n in people if people[n].get("teams") and member(n)), key=lambda x: ("people/%s/teams" % x).encode())
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if (set(people[a]["teams"]) & set(people[b]["teams"]) and a not in over[b][0] and b not in over[a][0]
                        and not over[a][1] and not over[b][1]):
                    two("h-member-scope", ("people", b, "teams"), "define.member-scope")
        # define.grant-scope
        for n, p in people.items():
            if p.get("role") == "member" and not F("people", n, "teams"):
                for i, g in grants(p):
                    if g is not None and not all(x in p.get("teams", []) for x in g.get("in", [])):
                        two("h-grant-value", ("people", n, "grants", str(i), "in"), "define.grant-scope")
        # define.origins
        repos, seen = doc.get("repositories", {}), set()
        for table in ("repositories", "attachments"):      # the stores after the repositories: what they share is a fault of the store
            t = doc.get(table, {})
            for short in sorted(t, key=lambda x: x.encode()):
                o = self.origin(t[short])
                if o in seen or (table == "attachments" and short in repos):   # a repository that is not known is held against nothing
                    two("h-gov-value", (table, short), "define.origins")
                seen.add(o)

    def own(self, doc):
        """define.key-unique in a person's own part."""
        for name, part in doc.get("self", {}).items():
            gone = {self.key(e["public"]) for e in part.get("retired-keys", {}).values() if "public" in e}
            seen = set()
            for i in sorted(part.get("keys", {}), key=lambda x: ("self/%s/keys/%s/public" % (name, x)).encode()):
                e = part["keys"][i]
                k = self.key(e["public"]) if "public" in e else None
                if k is None:
                    continue
                if k in seen:
                    self.two("h-identity-duplicate", ("self", name, "keys", i, "public"), "define.key-unique")
                seen.add(k)
                if k in gone:
                    self.two("h-identity-retired-live", ("self", name, "keys", i, "public"), "define.key-unique")
