"""Reference replay of a record: the governing chain and the keys; who signs a hail and who vouches for it.

It binds nobody. It also works out the matters of a record. The order of the facts of a rule, and the code each gives, come from the third part of rules-1.toml;
what a fact means is written here from the text of its entry. The reading of one hail is body.py's.
A case gives a record as commits in order, each with the files it adds.

Every hail is judged where it lands, in the order of landing, by what landed before it. The one look ahead is
the fact of a tie, which asks whether another hail of the same commit is as rightly sent and signed.
"""
import datetime
import hashlib
import pathlib
import re
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from hailspec import sig  # noqa: E402
from hailspec.body import Body  # noqa: E402
from hailspec.parts import parts  # noqa: E402

GOV, OWN = "GOVERNANCE", "SELF-GOVERNANCE"
NS = ("hail", "hail-decision", "hail-governance")
G = "hail-governance"
TABLES = ("retired-people", "retired-identities", "retired-keys", "revoked-keys")
key_of, full_of = sig.key_of, sig.full_of


class Halt(Exception):
    pass


FOLDER = {GOV: "governance", OWN: "governance", "REDACTION": "governance", "PROFILE": "profiles", "USAGE": "usage"}


def paths_of(marker, an_id):
    """define.path-of-a-hail: the two paths at which a hail may lie, with the depth of days and with the depth of months."""
    stem, y, mo, d = "events/%s/" % FOLDER.get(marker, "hails"), an_id[:4], an_id[4:6], an_id[6:8]
    return ("%s%s/%s/%s/%s.txt" % (stem, y, mo, d, an_id), "%s%s/%s/%s.txt" % (stem, y, mo, an_id))


def tombstone(lines, env):
    """define.tombstone: what a file of the form tombstone holds: the id, the hash and the after lines of the hail it stands for, and the
    REDACTION it names. None where the lines are not of that form."""
    ref = lambda v: len(v.split(" ")) == 2 and bool(env.pat["id"].fullmatch(v.split(" ")[0])) and bool(re.fullmatch("[0-9a-f]{64}", v.split(" ")[1]))
    if len(lines) < 7 or lines[0] != env.plain["line"] + " tombstone" or lines[-2:] != [env.plain["end"] + " tombstone", ""]:
        return None
    an_id, original, after, by = lines[1], lines[2], lines[3:-3], lines[-3]
    if not (an_id.startswith("id: ") and env.pat["id"].fullmatch(an_id[4:]) and re.fullmatch("original-sha256: [0-9a-f]{64}", original)
            and after and all(l.startswith("after: ") for l in after) and by.startswith("redacted-by: ") and ref(by[len("redacted-by: "):])):
        return None
    after = [l[len("after: "):] for l in after]
    if after != ["none"] and not (all(ref(v) for v in after) and len(set(after)) == len(after)):
        return None
    if len(after) > env.limit["after"]:                                         # limit.after: no more of them than a hail may have
        return None
    return {"id": an_id[4:], "original": original[len("original-sha256: "):], "after": after, "by": by[len("redacted-by: "):]}


class Hail:
    def __init__(self, path, data, reader):
        self.path, self.data, self.sha = path, data, hashlib.sha256(data).hexdigest()
        lines = data.decode("utf-8", "replace").split("\n")
        res = reader.body.read(data)
        self.verdict = res["verdict"]
        self.code = (res["faults"] or res["not-judged"] or [{"code": None}])[0]["code"]
        env, head, s = reader.body.env, {}, None
        try:                                                                       # define.name-of-a-file: where the reading finds a header
            data.decode("utf-8")
            if lines[0] == env.plain["line"] and env.plain["end"] in lines[1:]:
                s = next((i for i in range(1, lines.index(env.plain["end"], 1)) if lines[i].startswith("sources:")), None)
        except UnicodeDecodeError:
            pass
        for line in (lines[1:s] if s is not None else []):
            k, v, ok = env.pair(line)
            if k is not None:
                head.setdefault(k, []).append(v if ok else None)
        ids = head.get("id", [])
        self.id = ids[0] if len(ids) == 1 and ids[0] is not None and env.pat["id"].fullmatch(ids[0]) else ""
        self.marker = (head.get("marker") or [None])[0]
        self.sender = ((head.get("from") or [""])[0] or "").split(" ")[0]
        self.session = (((head.get("from") or [""])[0] or "").split(" ") + [None])[1]   # the session of a bot that sends, as its from states it
        self.re, self.after, self.sup = ([v for v in head.get(k, []) if v is not None] for k in ("re", "after", "supersedes"))
        self.says_gov = s is not None and "marker: " + GOV in lines[1:s]          # define.later-version: read as the id is read, whatever the own reading gave
        self.said = next((l[len("marker: "):] for l in lines[1:s] if l.startswith("marker: ")), None) if s is not None else None   # define.redaction-names
        if self.verdict == "pass" and path not in paths_of(self.marker, self.id):   # define.at-its-path: a file that passes and lies elsewhere
            self.verdict, self.code = "refuse", reader.r["define"]["at-its-path"]["code"]
        if self.verdict != "pass":                                                # define.ancestors: of such a file nothing else is kept
            self.marker, self.sender, self.session, self.re, self.sup = None, "", None, [], []
        self.head = {k: [v for v in vs if v is not None] for k, vs in head.items()}   # every header key with its values, as they are written
        self.ref = "%s %s" % (self.id, self.sha)                                   # how another hail names this one
        self.at = None                                                             # where it lands: every finding is kept by this, a file at a time
        self.spent = False                                                         # define.lands-once: another file holds its id
        self.doc, self.blocks = None, []
        self.first = None                                                          # its first source, as it is written
        if self.verdict == "pass":
            end = lines.index(reader.body.env.plain["end"], 1)
            s = next(i for i in range(1, end) if lines[i].startswith("sources:"))
            self.first = lines[s + 1][len("[src#1] "):] if lines[s + 1].startswith("[src#1] ") else None
            if self.marker in (GOV, OWN, "USAGE", "PROFILE"):
                self.doc = tomllib.loads("\n".join(lines[s + 1:end]) + "\n")
            frame = ("\n".join(lines[:end + 1]) + "\n").encode("utf-8")
            for k, i, label in reader.body.env.labels(lines[:-1], end):
                j = lines.index(reader.body.env.block["end"].replace("<signature-label>", label), i + 1)
                self.blocks.append(sig.check(lines[i + 1:j], frame))            # define.signature: None where the block does not verify
        self.tomb = None
        if lines[0] == env.plain["line"] + " tombstone":                          # define.tombstone: the one named form that this file of rules reads
            self.verdict, self.code, self.tomb = "refuse", reader.r["define"]["tombstone"]["code"], tombstone(lines, env)
            if self.tomb is not None:                                             # it holds the id it states and is named by the hash it states
                self.id, self.after, self.ref = self.tomb["id"], list(self.tomb["after"]), "%s %s" % (self.tomb["id"], self.tomb["original"])
                if path not in [p for marker in (None, "PROFILE", "USAGE") for p in paths_of(marker, self.id)]:
                    self.tomb = None                                                  # at no path of a hail that may be redacted: it does not count; no fault of the layout is made of a tombstone (the Owner's B1, 2)

    def of(self, text, namespace=G):
        """define.key-of-a-block: a block that verifies, is of this key as written, and names the namespace."""
        return any(b and b[:3] == full_of(text) and b[3] == namespace for b in self.blocks)

    proves = of                                                               # define.proof-of-possession


def named(doc):
    """Whether the governing body names root keys."""
    return "root-keys" in doc["record"]


def enforced(doc):
    return doc["record"]["signing"] == "enforced"


def has_cover(doc, who):
    """define.has-cover: whether the person or the bot has cover in the governing body."""
    if not named(doc):
        return False
    if who.startswith("person."):
        p = doc.get("people", {}).get(who[7:])
        return p is not None and ("first-key" in p or doc["record"]["root-holder"] == who)
    b = doc.get("bots", {}).get(who)
    return b is not None and ("signing" in b.get("keys", {}) or bool(doc.get("teams", {}).get(who.split(".")[0], {}).get("filers")))


def covered_in(doc):
    """Every person and every bot that has cover in the governing body."""
    return {who for who in ["person." + n for n in doc.get("people", {})] + list(doc.get("bots", {})) if has_cover(doc, who)}


def roots(doc):
    return doc["record"].get("root-keys", [])


MATTER_KEYS = ("matter-name", "matter-title", "matter-team", "matter-parent", "matter-serves", "matter-tag", "matter-status")
ACT_OF = {"open": "matter.open", "close": "matter.close", "change": "matter.triage", "security": "matter.triage"}


def one(h, key):
    """The one value of a header key, or None where the hail does not carry it."""
    return (h.head.get(key) or [None])[0]


def said(h, key):
    """What a hail says of a matter by a key that it carries once. In matter-parent the word none is no parent."""
    value = one(h, key)
    return None if key == "matter-parent" and value == "none" else value


def closes(h):
    """define.decision-does: whether the answer of a DECISION closes its ask."""
    answer = one(h, "answer") or ""
    return answer in ("yes", "no", "words") or answer.startswith("option ")


def allows(h):
    """define.expires: whether a DECISION says yes or takes an option."""
    answer = one(h, "answer") or ""
    return answer == "yes" or answer.startswith("option ")


def to_of(h):
    """define.addressees: the addresses of a to, each without the session that may follow it, and each once. A word stands as it is."""
    out = []
    for entry in (one(h, "to") or "").split(", "):
        who = entry.split(" ")[0]
        if who and who not in out:
            out.append(who)
    return out


def clash(mine, theirs):
    """define.close-tie: whether two hails of one turn would change one thing. Of the principal only an AWAY and a BACK do."""
    if mine[0] == "principal":
        return theirs[0] == "principal" and theirs[1] != mine[1]
    if mine[0] == "session":                                                      # one session: a hail that ends it beside one that uses it
        return theirs[:3] == mine[:3] and mine[3] != theirs[3]
    return mine == theirs


OWES = {"QUESTION": "answer", "REQUEST": "wilco", "STOP": "done"}             # define.owed: what a hail of the marker asks of each it is to
CLOSES = {"RECEIVED": ("received",), "ANSWER": ("received", "answer"), "WILCO": ("received",), "DONE": ("received", "wilco", "done"),
          "DECISION": ("received",), "DECLINED": ()}                                                 # define.owed-closes: what a hail of the marker closes; DECLINED all


def instant(text):
    """A time of a header value, to hold against another."""
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


def is_owner(st, who):
    return who.startswith("person.") and st.get("people", {}).get(who[7:], {}).get("role") == "owner"


def is_host(st, who):
    return who.startswith("person.") and st.get("people", {}).get(who[7:], {}).get("standing") == "host"


def ids(texts):
    return {key_of(t) for t in texts}


def listed(doc, tables, key, holder=None):
    return any(key_of(e["public"]) == key and (holder is None or e.get("holder") == holder) for t in tables for e in doc.get(t, {}).values())


def own_doc(s):
    return s.doc["self"][s.sender[7:]]


def own_keys(s):
    return [k["public"] for k in own_doc(s).get("keys", {}).values()]


class Record:
    def __init__(self, spec_dir, assigned=None, held=None):
        self.body = Body(spec_dir, assigned, held)
        self.rules = {v: parts(spec_dir, v)[2] for v in sorted(self.body.voc.versions)}
        self.r = self.rules[1]

    def under(self, head):
        """The rules of a record under the rules file that its head states."""
        self.r = self.rules[head.doc["record"]["rules-version"]]

    # ---- landing and ancestors -------------------------------------------------------------------------
    def order(self, entries):
        """define.landing, within one commit: after the hails of the commit that its after lines name, else by the bytes of the
        path. An after line names the file that holds that id, by its hash too. A file whose id another file holds waits for
        nothing and nothing waits for it: such files stand after every other, by their paths."""
        files = sorted(entries, key=lambda h: h.path.encode("utf-8"))
        left, out = [h for h in files if not h.spent], []
        while left:
            refs = {h.ref for h in left if h.id}                                  # the files of the commit that hold an id and have not landed
            nxt = next((h for h in left if not any(a in refs and a != h.ref for a in h.after)), left[0])
            left.remove(nxt)
            out.append(nxt)
        return out + [h for h in files if h.spent]

    def parents(self, h):
        return [a for a in h.after if a in self.place and self.place[a] < h.at]

    def turns(self):
        """define.turns: the turn of every file within its commit: the first where no parent of it landed in that commit, else the turn
        after the last turn among those parents. A parent lands before the hail that names it."""
        turn = []
        for x, h in enumerate(self.hails):
            mates = [turn[self.place[a]] for a in ([] if x in self.spent else self.parents(h)) if self.commit_of[self.place[a]] == self.commit_of[x]]
            turn.append(1 + max(mates) if mates else 0)
        return turn

    def ancestors(self, h):
        """define.ancestors: the references of the hails h descends from; each landed before the hail that names it."""
        seen, todo = set(), self.parents(h)
        while todo:
            a = todo.pop()
            if a not in seen:
                seen.add(a)
                todo += self.parents(self.hails[self.place[a]])
        return seen

    # ---- a rule: its facts in the order of the file ----------------------------------------------------
    def judge(self, rule, hail, c):
        """(code, fact, the hail that made it void) of the first fact that does not hold; (None, None, None) where all hold."""
        for row in self.r["rule"][rule]["holds"]:
            name = row["fact"]
            if name.endswith("no-tie"):
                rival = self.rival(rule, hail, c)
                if rival is not None:
                    return row["code"], name, rival
            elif not getattr(self, "f_" + name.replace("-", "_"))(hail, c):
                return row["code"], name, None
        return None, None, None

    # ---- redaction: the rule of a REDACTION; h the hail, c: st the governing state where it lands, x where it lands, taken what the
    # REDACTIONs that stand before it take ----
    def takes(self, h, x):
        """What a REDACTION names: ("hail", where that file landed) for the file that holds the id it names, by its hash, and landed before
        it; ("picture", the path and the hash as they are written); None where it names no such file."""
        if h.re == ["none"]:
            return ("picture", (h.head.get("redacted-asset") or [""])[0])
        t = self.place.get(h.re[0]) if len(h.re) == 1 else None
        return ("hail", t) if t is not None and t < x else None

    def f_redaction_root(self, h, c):
        return any(h.of(t, G) for t in roots(c["st"]))

    def f_redaction_names(self, h, c):
        what = self.takes(h, c["x"])
        if what is None:
            return False
        if what[0] == "picture":
            m = re.fullmatch("events/assets/([0-9a-f]{64})[.](?:png|jpg) ([0-9a-f]{64})", what[1])
            return m is not None and m.group(1) == m.group(2)
        target = self.hails[what[1]]
        return (target.marker if target.verdict == "pass" else target.said) not in (GOV, OWN, "REDACTION")

    def f_redaction_after(self, h, c):
        what = self.takes(h, c["x"])
        return what[0] == "picture" or h.head.get("original-after", []) == self.hails[what[1]].after

    def f_redaction_once(self, h, c):
        return self.takes(h, c["x"]) not in c["taken"]

    def before_tie(self, rule, hail, c):
        for row in self.r["rule"][rule]["holds"]:
            if row["fact"].endswith("no-tie"):
                return True
            if not getattr(self, "f_" + row["fact"].replace("-", "_"))(hail, c):
                return False
        return True

    def rival(self, rule, hail, c):
        """define.no-tie, define.self-no-tie: the first other hail of the commit that is in a tie with this one."""
        x = hail.at
        if rule in ("decision", "expire", "claim", "merge-claim", "presence", "withdrawal", "take-up", "start", "session", "forced-end", "usage", "profile"):
            return self.close_rival(rule, hail, c)
        for y, other in enumerate(self.hails):
            if (y in (0, x) or y >= self.stop or y in self.spent or self.commit_of[y] != self.commit_of[x] or other.marker != hail.marker
                    or other.verdict != "pass"):
                continue                                                          # the first hail is held to its own rule and ties with nobody
            if rule == "governance":
                if y < x:
                    ok, head = self.judged[y]                             # as it was found where it landed, and against which head
                else:                                                             # this hail not standing, the head is the same where the other lands
                    ok, head = self.before_tie(rule, other, c), c["h"]
                if ok and head is c["h"]:
                    return other
            elif other.sender == hail.sender:
                if y < x:
                    ok, base = self.judged[y]                             # as it was found where it landed
                else:
                    there = self.own_at(other.sender, y)                          # where it lands, this hail not standing
                    ok, base = self.before_tie(rule, other, {"st": self.before[y].doc, "own": there}), there
                if ok and base is c["own"]:
                    return other
        return None

    # ---- the facts of rule.governance: g the hail, c["h"] the head ----------------------------------------
    def f_names_head(self, g, c):
        return g.sup == [c["h"].ref]

    def f_record_fixed(self, g, c):
        h = c["h"]
        return (g.doc["record"]["kind"] == h.doc["record"]["kind"] and (enforced(g.doc) or not enforced(h.doc))
                and (named(g.doc) or not named(h.doc)))

    def f_version_kept(self, g, c):
        return g.doc["record"]["rules-version"] >= c["h"].doc["record"]["rules-version"]

    def f_may_govern(self, g, c):
        h = c["h"]
        if named(h.doc):
            return g.sender == h.doc["record"]["root-holder"]
        p = h.doc.get("people", {}).get(g.sender[7:]) if g.sender.startswith("person.") else None
        return bool(p) and (p.get("role") == "owner" or p.get("standing") == "host")

    def f_root_signed(self, g, c):
        h = c["h"]
        if named(h.doc):
            return any(g.of(t) for t in roots(h.doc))
        if named(g.doc):
            return g.sender == g.doc["record"]["root-holder"] and any(g.of(t) for t in roots(g.doc))
        return True

    def f_root_keys_proven(self, g, c):
        return all(g.proves(t) for t in roots(g.doc) if full_of(t) not in {full_of(u) for u in roots(c["h"].doc)})

    def f_tables_kept(self, g, c):
        return all(g.doc.get(t, {}).get(n) == e for t in TABLES for n, e in c["h"].doc.get(t, {}).items())

    def f_revoked_once(self, g, c):
        had = c["h"].doc.get("revoked-keys", {})
        return not any(key_of(e["public"]) in ids(x["public"] for x in had.values()) for n, e in g.doc.get("revoked-keys", {}).items() if n not in had)

    def f_leaves_listed(self, g, c):
        h, ended = c["h"], ("retired-keys", "revoked-keys")
        if not all(listed(g.doc, ended[:1], k, h.doc["record"]["root-holder"]) for k in ids(roots(h.doc)) - ids(roots(g.doc))):
            return False
        for name, p in h.doc.get("people", {}).items():
            now = g.doc.get("people", {}).get(name)
            if now is None and name not in g.doc.get("retired-people", {}):
                return False
            if "first-key" in p:
                k = key_of(p["first-key"]["public"])
                if not (now and "first-key" in now and key_of(now["first-key"]["public"]) == k) and not listed(g.doc, ended, k, "person." + name):
                    return False
        for addr, b in h.doc.get("bots", {}).items():
            if "signing" in b.get("keys", {}):
                k = key_of(b["keys"]["signing"])
                now = g.doc.get("bots", {}).get(addr, {}).get("keys", {}).get("signing")
                if not (now and key_of(now) == k) and not listed(g.doc, ended, k, addr):
                    return False
        return True

    def f_cover_kept(self, g, c):
        if enforced(g.doc):                                                       # asked where the signing of the hail is optional
            return True
        listed = ["person." + n for n in g.doc.get("people", {})] + list(g.doc.get("bots", {}))
        return all(has_cover(g.doc, who) for who in listed if who in self.had_cover)   # in the head, or in a governing hail that stood before it

    def f_root_not_revoked(self, g, c):
        return not any(key_of(e["public"]) in self.root_history | ids(roots(g.doc)) for e in g.doc.get("revoked-keys", {}).values())

    def f_cut_in_ancestors(self, g, c):
        anc, had = self.ancestors(g), c["h"].doc.get("revoked-keys", {})
        return all(x in anc for n, e in g.doc.get("revoked-keys", {}).items() if n not in had for x in e["cut"])

    # ---- the keys in force --------------------------------------------------------------------------------
    def active(self, holder, st, own):
        """define.active-keys: {key: (namespaces, the key as written)} of a holder under the governing state st."""
        if not named(st):
            return {}
        out = {}
        if holder.startswith("person."):
            p = st.get("people", {}).get(holder[7:])
            if p is None:
                return {}
            taken = ids(roots(st)) | ids(e["public"] for t in ("retired-keys", "revoked-keys") for e in st.get(t, {}).values())
            taken |= ids(q["first-key"]["public"] for q in st.get("people", {}).values() if "first-key" in q)
            taken |= ids(b["keys"]["signing"] for b in st.get("bots", {}).values() if "signing" in b.get("keys", {}))
            if own is not None:
                for k in own_doc(own).get("keys", {}).values():
                    if key_of(k["public"]) not in taken:
                        out[key_of(k["public"])] = (list(k["namespaces"]), k["public"])
            if "first-key" in p:
                out[key_of(p["first-key"]["public"])] = (list(p["first-key"]["namespaces"]), p["first-key"]["public"])
            if st["record"]["root-holder"] == holder:
                out.update({key_of(t): (list(NS), t) for t in roots(st)})
        else:
            keys = st.get("bots", {}).get(holder, {}).get("keys", {})
            if "signing" in keys:
                out[key_of(keys["signing"])] = (list(keys.get("namespaces", ["hail"])), keys["signing"])
        return out

    def signers(self, s, c):
        """The active keys of the sender of whose key a block of the hail is, in the namespace of governing: {key: namespaces}."""
        act = self.active(s.sender, c["st"], c["own"])
        return {k: ns for k, (ns, text) in act.items() if s.of(text)}

    # ---- the facts of rule.self: s the hail, c: st the governing state where it lands, own the sender's standing hail --
    def new_keys(self, s, c):
        had = ids(own_keys(c["own"])) if c["own"] is not None else set()
        return [t for t in own_keys(s) if key_of(t) not in had]

    def f_self_person(self, s, c):
        return s.sender.startswith("person.") and s.sender[7:] in c["st"].get("people", {})

    def f_self_names_own(self, s, c):
        cur = c["own"]
        return s.sup == [] if cur is None else (s.sup == [cur.ref] and cur.ref in self.ancestors(s))

    def f_self_keys_with_root_keys(self, s, c):
        return named(c["st"]) or not ("keys" in own_doc(s) or "retired-keys" in own_doc(s))

    def f_self_signed(self, s, c):
        return not named(c["st"]) or bool(self.signers(s, c))

    def f_self_key_governs(self, s, c):
        return not named(c["st"]) or any(G in ns for ns in self.signers(s, c).values())

    def f_self_intervals_own(self, s, c):
        bots = c["st"].get("bots", {})
        return all(b in bots and bots[b]["answered-by"] == s.sender for b in own_doc(s).get("intervals", {}))

    def f_self_retires_own(self, s, c):
        cur = c["own"]
        had = own_doc(cur).get("retired-keys", {}) if cur is not None else {}
        gave = ids(own_keys(cur)) if cur is not None else set()
        return all(key_of(e["public"]) in gave for n, e in own_doc(s).get("retired-keys", {}).items() if n not in had)

    def f_self_keys_not_ended(self, s, c):
        ended = ids(e["public"] for t in ("retired-keys", "revoked-keys") for e in c["st"].get(t, {}).values())
        return not any(key_of(t) in ended for t in self.new_keys(s, c))

    def f_self_keys_new(self, s, c):
        return not any(key_of(t) in self.given for t in self.new_keys(s, c))

    def f_self_keys_proven(self, s, c):
        had = {full_of(t) for t in own_keys(c["own"])} if c["own"] is not None else set()
        return all(s.proves(t) for t in own_keys(s) if full_of(t) not in had)

    def f_self_tables_kept(self, s, c):
        cur = c["own"]
        return cur is None or all(own_doc(s).get("retired-keys", {}).get(n) == e for n, e in own_doc(cur).get("retired-keys", {}).items())

    def f_self_leaves_listed(self, s, c):
        cur = c["own"]
        if cur is None:
            return True
        gives = ids(own_keys(s))
        return all(key_of(t) in gives or listed(own_doc(s), ("retired-keys",), key_of(t)) for t in own_keys(cur))

    # ---- the cover of a hail: rule.cover; h the hail, c: st the governing state where it lands, own the sender's standing hail --
    def namespace(self, marker):
        """define.namespace-of-a-marker"""
        sets = self.r["set"]
        return "hail-decision" if marker in sets["namespace-decision"]["values"] else G if marker in sets["namespace-governance"]["values"] else "hail"

    def covering(self, h, st, own):
        """define.covered, define.vouched: who covers the hail, and those of that holder's active keys of which a block of the
        hail is, in the namespace of the hail: {key: (namespaces, the key as written)}."""
        who = h.sender
        bot = st.get("bots", {}).get(h.sender)
        if bot is not None and "signing" not in bot.get("keys", {}):               # define.vouched: one filer of its team, and no second
            space, hit = self.namespace(h.marker), []
            for filer in st.get("teams", {}).get(h.sender.split(".")[0], {}).get("filers", []):
                keys = {k: v for k, v in self.active(filer, st, None).items() if h.of(v[1], space)}
                if keys:
                    hit.append((filer, keys))
            return hit[0] if len(hit) == 1 else (None, {})
        if who is None:
            return None, {}
        act = self.active(who, st, own if who == h.sender else None)
        return who, {k: v for k, v in act.items() if h.of(v[1], self.namespace(h.marker))}

    def f_sender_listed(self, h, c):
        return (h.sender.startswith("person.") and h.sender[7:] in c["st"].get("people", {})) or h.sender in c["st"].get("bots", {})

    def head_of(self, h, st):
        """define.pins-a-head: (the repository, the commit) that a REQUEST pins under the governing state st, or None."""
        if h.marker != "REQUEST" or h.first is None or st["record"]["kind"] != "org" or not named(st):
            return None
        if next((name for name, p in self.body.env.sources if p.fullmatch(h.first)), None) != "commit":
            return None
        repo, commit = h.first.split("@")
        return (repo, commit) if self.places(st, repo) else None

    def places(self, st, repo):
        """The teams of the governing state that name the repository among their places."""
        return {name for name, t in st.get("teams", {}).items() if repo in t.get("places", [])}

    def direct(self, h, st):
        """define.covered, define.signed-directly: a REQUEST that pins a head; and in an organisation's record a WILCO whose re names
        one hail and no other, a VERDICT whose own reading passed and that landed before it. A file whose own reading failed has no
        marker here (define.ancestors)."""
        if self.head_of(h, st) is not None:
            return True
        if h.marker != "WILCO" or st["record"]["kind"] != "org" or len(h.re) != 1:
            return False
        at = self.place.get(h.re[0])
        return at is not None and at < h.at and self.hails[at].marker == "VERDICT"

    def needs(self, h, st):
        """define.covered: whether the hail needs a signature where it lands."""
        return named(st) and (enforced(st) or has_cover(st, h.sender) or self.namespace(h.marker) != "hail"
                              or h.marker in self.r["set"]["direct-only"]["values"] or h.marker in self.r["set"]["always-covered"]["values"]
                              or self.direct(h, st))

    def f_covered(self, h, c):
        return not self.needs(h, c["st"]) or bool(self.covering(h, c["st"], c["own"])[1])

    def f_key_takes_namespace(self, h, c):
        return not self.needs(h, c["st"]) or any(self.namespace(h.marker) in names for names, text in self.covering(h, c["st"], c["own"])[1].values())

    def f_signed_directly(self, h, c):
        return (not self.needs(h, c["st"]) or not (h.marker in self.r["set"]["direct-only"]["values"] or self.direct(h, c["st"]))
                or self.covering(h, c["st"], c["own"])[0] == h.sender)

    def counting(self, h, st, own):
        """define.signs: who covers the hail and the keys by which it is signed in its namespace: {key: the key as written}."""
        who, keys = self.covering(h, st, own)
        return who, {k: text for k, (names, text) in keys.items() if self.namespace(h.marker) in names}

    # ---- the matters: rule.matter; h the hail, c: st the governing state where it lands, m the matters that are there ----
    def local(self, value):
        """define.matter-known: the reference of a matter of this record, or None for a matter of another record."""
        first, _, rest = value.partition("/")
        if not rest:
            return value
        return rest if first == self.record_id else None

    def team_of(self, h, st):
        """define.matter-team: the team of the matter that an opening hail opens, or None where it gives none."""
        if st["record"]["kind"] != "org":
            return None
        return one(h, "matter-team") or (None if h.sender.startswith("person.") else h.sender.split(".")[0])   # the fact asks whether it is a team

    def does(self, m, h, st):
        """define.matter-does: what a hail that stands does to the matters m."""
        named = one(h, "matter")
        if named is None:
            if "matter-name" in h.head:
                m[h.ref] = {"id": h.id, "sha256": h.sha, "name": one(h, "matter-name"), "title": one(h, "matter-title"), "team": self.team_of(h, st),
                            "parent": said(h, "matter-parent"), "serves": list(dict.fromkeys(h.head.get("matter-serves", []))),
                            "tags": list(dict.fromkeys(h.head.get("matter-tag", []))), "status": "open", "closed": False}
            return
        x = m.get(self.local(named))
        if x is None:
            return
        status = one(h, "matter-status")
        if status is not None:
            x["status"] = status
            x["closed"] = x["closed"] or status == "closed"
        for key, field in (("matter-title", "title"), ("matter-name", "name"), ("matter-parent", "parent")):
            if key in h.head:
                x[field] = said(h, key)
        for key, field in (("matter-serves", "serves"), ("matter-tag", "tags")):
            x[field] += [v for v in dict.fromkeys(h.head.get(key, [])) if v not in x[field]]

    def matters_at(self, p):
        """define.matters-there: the matters where a hail lands at p, from the hails that stand there, in the order of landing."""
        m = {}
        for y in sorted(self.counts):
            if y < p and self.counts[y] and not (y in self.fell_at and self.fell_at[y] < p):
                self.does(m, self.hails[y], self.before[y].doc)
        return m

    def asks(self, h, c):
        """What the hail does to a matter, as the rights it asks: (right, the team of the matter) for each. define.matter-does:
        a hail that says what is so already asks none."""
        m, named = c["m"], one(h, "matter")
        if named is None:
            if "matter-name" not in h.head:
                return []
            team = self.team_of(h, c["st"])
            return [("open", team)] + ([("security", team)] if "security" in h.head.get("matter-tag", []) else [])
        x = m.get(self.local(named))
        if x is None:
            return []
        out, status = [], one(h, "matter-status")
        if status is not None and status != x["status"]:
            out.append(("close", x["team"]))
        if any(key in h.head and said(h, key) != x[field] for key, field in (("matter-title", "title"), ("matter-name", "name"), ("matter-parent", "parent"))):
            out.append(("change", x["team"]))
        new_tags = [v for v in h.head.get("matter-tag", []) if v not in x["tags"]]
        if any(v not in x["serves"] for v in h.head.get("matter-serves", [])) or any(v != "security" for v in new_tags):
            out.append(("change", x["team"]))
        if "security" in new_tags:
            out.append(("security", x["team"]))
        return list(dict.fromkeys(out))

    def grants_for(self, st, who, right, team):
        """define.matter-act: the grants of the sender that give the right for the team, each as it is written."""
        kind = st["record"]["kind"]
        if who.startswith("person."):
            entry = st.get("people", {}).get(who[7:], {})
            reach = set(entry.get("teams", []))
        else:
            entry = st.get("bots", {}).get(who, {})
            reach = {who.split(".")[0]} & set(st.get("teams", {}))
        out = []
        for g in entry.get("grants", []):
            if g.get("act") == ACT_OF[right] and (kind != "org" or team in (g["in"] if "in" in g else reach)):
                out.append(g)
        return out

    def by_role(self, st, who, right):
        """define.matter-act: whether the sender may do it without a grant."""
        kind = st["record"]["kind"]
        if right == "open" and kind != "org":
            return True
        if is_owner(st, who) or is_host(st, who):
            return True
        audit = next((t.get("principal") for t in st.get("teams", {}).values() if t.get("audit") is True), None)
        return right == "security" and audit is not None and who == audit

    def f_matter_shape(self, h, c):
        named, keys = one(h, "matter"), [k for k in MATTER_KEYS if k in h.head]
        if named is None:
            return not keys or ("matter-name" in keys and "matter-title" in keys and one(h, "matter-status") in (None, "open"))
        if "matter-team" in keys or h.marker == "PROFILE":
            return False
        return self.local(named) is not None or not keys

    def f_matter_known(self, h, c):
        named = one(h, "matter")
        refs = [] if named is None or self.local(named) is None else [self.local(named)]
        return all(r in c["m"] for r in refs + [r for r in h.head.get("matter-parent", []) if r != "none"] + h.head.get("matter-serves", []))

    def f_collaborator_scope(self, h, c):
        st = c["st"]
        if st["record"]["kind"] != "channel" or h.marker == "PROFILE":
            return True
        who = h.sender if h.sender.startswith("person.") else st.get("bots", {}).get(h.sender, {}).get("answered-by", "")
        p = st.get("people", {}).get(who[7:], {})
        if p.get("standing") != "collaborator" or "matters" not in p:
            return True
        named = one(h, "matter")
        return named is not None and self.local(named) in p["matters"]

    def f_matter_team(self, h, c):
        if one(h, "matter") is not None or "matter-name" not in h.head:
            return True
        if c["st"]["record"]["kind"] != "org":
            return "matter-team" not in h.head
        return self.team_of(h, c["st"]) in c["st"].get("teams", {})

    def f_matter_act(self, h, c):
        return all(self.by_role(c["st"], h.sender, right) or self.grants_for(c["st"], h.sender, right, team) for right, team in self.asks(h, c))

    def f_matter_act_in_force(self, h, c):
        def in_force(g):                                                          # define.grant-in-force
            return "until" not in g or (g["until"] in c["m"] and not c["m"][g["until"]]["closed"])
        return all(self.by_role(c["st"], h.sender, right) or any(in_force(g) for g in self.grants_for(c["st"], h.sender, right, team))
                   for right, team in self.asks(h, c))

    def f_matter_new(self, h, c):
        m, named, name = c["m"], one(h, "matter"), one(h, "matter-name")
        if name is None:
            return True
        if named is None:
            return not any(x["name"] == name or x["id"][-6:] == h.id[-6:] for x in m.values())
        return m[self.local(named)]["name"] == name or not any(x["name"] == name for x in m.values())

    def f_matter_no_cycle(self, h, c):
        m, named = c["m"], one(h, "matter")
        mine = h.ref if named is None else self.local(named)
        x = m.get(mine, {"parent": None, "serves": []})                           # a matter that the hail opens has no link yet
        new = [r for r in h.head.get("matter-parent", []) if r not in ("none", x["parent"])] + [r for r in h.head.get("matter-serves", []) if r not in x["serves"]]

        def leads(start):
            seen, todo = {start}, [start]
            while todo:
                ref = todo.pop()
                if ref == mine:
                    return True
                y = m.get(ref)                                                      # a matter that is not there leads nowhere
                for nxt in ([] if y is None else [r for r in [y["parent"]] + y["serves"] if r]):
                    if nxt not in seen:
                        seen.add(nxt)
                        todo.append(nxt)
            return False
        return not any(leads(ref) for ref in new)

    # ---- asks and decisions: the rules of the pass asks; h the hail, c: st the governing state where it lands, m the matters,
    # a the asks, d the decisions and w every hail of the pass that is there ----
    def read_as(self, marker):
        return marker if marker in self.body.voc.v["marker"] else "INFORMATION"   # define.unknown-marker

    def is_ask(self, h):
        """define.ask-for-a-decision"""
        to = one(h, "to") or ""
        return h.marker == "QUESTION" and (to == "owner" or ("kind" in h.head and to.startswith("person.") and ", " not in to))

    def withdraws(self, h):
        """define.withdrawal: whether the hail is of a marker that withdraws, and carries supersedes."""
        return bool(h.sup) and self.read_as(h.marker) in self.r["set"]["withdrawable"]["values"]

    def ask_rules(self, h, s):
        """The rules of the pass asks that judge the hail, in their order: the rule of its marker, then the rule withdrawal."""
        target = h.re[0] if len(h.re) == 1 else None
        if h.marker == "WILCO":                                                   # judged where it claims (define.merge-claim, define.claim)
            rules = ["merge-claim"] if target in s["von"] else ["claim"] if s["d"].get(target, {}).get("scope") == "once" else []
        elif h.marker == "REQUEST":                                               # define.pins-a-head, by the governing state that the turns give
            rules = ["submission"] if self.head_of(h, s["st"]) is not None else []
        elif h.marker == "VERDICT":                                               # define.verdict-on
            rules = ["verdict"] if target in s["sub"] and not s["sub"][target]["withdrawn"] else []
        else:
            rules = [r for r in [{"DECISION": "decision", "EXPIRE": "expire", "STOP": "stop", "AWAY": "presence", "BACK": "presence", "START": "start",
                                  "END": "session", "CLAIM": "session", "RELEASE": "session", "FORCED END": "forced-end", "USAGE": "usage",
                                  "PROFILE": "profile"}.get(h.marker)] if r]
            rules += ["take-up"] if "take-up" in h.head or "hand-back" in h.head else []           # the vocabulary lets them stand on an INFORMATION alone
        return rules + (["withdrawal"] if self.withdraws(h) else [])

    def ask_does(self, s, h, st, there, held):
        """What a hail that counts does to the asks, the decisions, the stops and the presence of the principal. there: the hails that were
        there before its turn (define.asks-there): it does nothing to any other, whatever it names. held: the matters each running session
        held before that turn (define.sessions-there)."""
        a, d = s["a"], s["d"]
        target = h.re[0] if len(h.re) == 1 and h.re[0] in there else None
        kind, tos = self.read_as(h.marker), to_of(h)
        s["w"][h.ref] = {"sender": h.sender, "marker": kind, "withdrawn": False, "to": tos}
        if h.marker == "PROFILE":                                                 # define.profile-does: the profile of its subject from here on
            s["pf"][one(h, "profile-for")] = h.ref
        if self.withdraws(h) and h.sup[0] in there and h.sup[0] in s["w"]:        # define.withdrawal
            gone = h.sup[0]
            s["w"][gone]["withdrawn"] = True
            if gone in s["sub"]:                                                  # define.submission-does: withdrawn, it is one no more
                s["sub"][gone]["withdrawn"] = True
            if gone in a and a[gone]["state"] == "open":
                a[gone].update(state="withdrawn", taker=None)
            s["stops"].pop(gone, None)
            s["o"].pop(gone, None)
        asked = ["received"] * (one(h, "receipt") == "received") + ([] if self.is_ask(h) else [w for w in [OWES.get(kind)] if w])    # define.owed
        if asked:                                                                 # the rules of one hail let nothing that asks go to all or to the record
            s["o"][h.ref] = {"id": h.id, "sha256": h.sha, "sender": h.sender, "request": kind == "REQUEST", "due-by": one(h, "due-by"),
                             "debts": {who: list(asked) for who in tos}}
        judged = self.judged_by.get(h.at, [])                                     # the rules of this pass that judged it where it landed
        shuts = CLOSES.get(h.marker, CLOSES["DONE"] if "verdict" in judged else None)   # define.owed-closes: a verdict on a submission as a DONE
        if shuts is not None:                                                     # define.owed-closes
            for ref in h.re:
                debts = s["o"].get(ref, {}).get("debts", {}) if ref in there else {}
                who = h.sender if h.sender in debts else "owner" if "owner" in debts and is_owner(st, h.sender) else None
                stop = s["stops"].get(ref)
                if who is not None and stop is not None:                              # define.owed-closes: the session that holds its subject, and no other
                    holders = [sid for sid, holds in held.get(h.sender, {}).items() if holds & set(stop["subjects"])]
                    who = who if not holders or h.session in holders else None
                if who is not None:
                    debts[who] = [] if h.marker == "DECLINED" else [("done" if w == "wilco" and h.marker == "WILCO" else w) for w in debts[who]
                                                                    if w not in shuts]
        if h.marker == "EXPIRE" and target in s["o"]:
            s["o"][target]["debts"] = {}                                          # define.owed-closes: nothing is owed for it any more
        if self.is_ask(h):
            a[h.ref] = {"id": h.id, "sha256": h.sha, "sender": h.sender, "to": tos[0], "kind": one(h, "kind"), "raised-by": one(h, "raised-by"),
                        "decide-by": one(h, "decide-by"), "options": [k[-1].upper() for k in h.head if k.startswith("option-")], "re": list(h.re),
                        "for-team": one(h, "for-team"), "matter": self.local(one(h, "matter")) if one(h, "matter") else None, "taker": None,
                        "state": "open", "decision": None}
        elif h.marker == "DECISION" and target in a:
            x = a[target]
            d[h.ref] = {"ask": target, "sender": h.sender, "to": tos, "scope": one(h, "scope") or "once", "allows": allows(h),
                        "yes": one(h, "answer") == "yes", "claim": None, "lapsed": False}
            if closes(h):
                x["state"], x["decision"] = "closed", h.ref
            elif h.sup:
                x["state"], x["decision"] = "open", None
            if is_owner(st, h.sender):
                x["taker"] = None                                                 # define.taken-up: an owner's decision ends a take-up
        elif h.marker == "EXPIRE" and target in a:
            a[target].update(state="expired", taker=None)
        elif h.marker == "EXPIRE" and target in d:
            d[target]["lapsed"] = True
        elif h.marker == "WILCO" and target in d and d[target]["scope"] == "once":
            d[target]["claim"] = h.ref
        elif "take-up" in h.head and one(h, "take-up") in a and one(h, "take-up") in there:
            a[one(h, "take-up")]["taker"] = h.sender
        elif "hand-back" in h.head and one(h, "hand-back") in a and one(h, "hand-back") in there:
            a[one(h, "hand-back")]["taker"] = None
        elif h.marker == "STOP":
            s["stops"][h.ref] = {"id": h.id, "sha256": h.sha, "subjects": [self.thing(v) for v in h.head.get("subject", [])]}
        elif h.marker in ("AWAY", "BACK"):
            s["away"] = h.marker == "AWAY"
        if "submission" in judged:                                                # define.submission-does
            s["sub"][h.ref] = {"id": h.id, "sha256": h.sha, "sender": h.sender, "first": h.first, "repo": h.first.split("@")[0],
                               "matter": self.local(one(h, "matter")), "withdrawn": False}
        elif "verdict" in judged:                                                 # define.verdict-in-force: of the submission it named where it landed
            s["von"][h.ref] = {"sub": h.re[0], "sender": h.sender, "says": one(h, "verdict"), "first": h.first,
                               "matter": self.local(one(h, "matter")), "p": h.at}
        elif "merge-claim" in judged:                                             # define.merge-claim: of the submission of the verdict it named
            s["mc"][h.ref] = {"sub": self.hails[self.place[h.re[0]]].re[0], "verdict": h.re[0], "sender": h.sender}
        bot, sid = one(h, "bot"), one(h, "session")
        if h.marker == "START":                                                   # define.session-does
            s["run"].setdefault(bot, {})[sid] = {"id": h.id, "sha256": h.sha, "holds": {}, "p": h.at}
        elif h.marker in ("END", "FORCED END"):
            if s["run"].get(bot, {}).pop(sid, None) is not None:
                s["ended"].setdefault(bot, set()).add(sid)
        elif h.marker == "CLAIM" and sid in s["run"].get(bot, {}):
            s["run"][bot][sid]["holds"].setdefault(self.thing(one(h, "matter")), h.at)
        elif h.marker == "RELEASE" and sid in s["run"].get(bot, {}):
            s["run"][bot][sid]["holds"].pop(self.thing(one(h, "matter")), None)
        elif h.marker == "USAGE":                                                 # define.usage-does
            if h.sup and h.sup[0] in there and h.sup[0] in s["u"]:
                s["u"][h.sup[0]]["withdrawn"] = True
            s["u"][h.ref] = {"id": h.id, "sha256": h.sha, "bot": bot, "session": sid, "by": h.sender, "doc": h.doc, "withdrawn": False, "p": h.at,
                             "matter": self.thing(one(h, "matter")) if one(h, "matter") else None, "re": [x for x in h.re if x != "none"], "at": one(h, "written-at")}

    def thing(self, value):
        """A matter as a session hail, a STOP or a USAGE names it: the reference of a matter of this record, with or without the id of the
        record before it; and every other value as it is written, a matter of another record or the plain words of a subject. Never
        nothing: two values name one thing only where they are equal so. The id of this record is taken off before a reference of this
        record alone, which holds no slash: before anything else it stays, so that no words become the reference of a matter of another
        record by it."""
        first, _, rest = value.partition("/")
        return rest if rest and "/" not in rest and first == self.record_id else value

    def gov_ends(self, s, doc):
        """define.session-ends-with: at the end of a commit that holds a standing governing hail, by the governing state doc that the record
        has there: the sessions of a bot that is of the record no more end, all of them; and of a bot with more running sessions than its
        cap, the latest started: by the commit and the turn of their START, of which no two running sessions of one bot share one
        (define.close-tie)."""
        for bot in list(s["run"]):
            run = s["run"][bot]
            room = int(doc.get("bots", {}).get(bot, {}).get("sessions", 1)) if bot in doc.get("bots", {}) else 0
            for sid in sorted(run, key=lambda x: (self.commit_of[run[x]["p"]], self.turn[run[x]["p"]]))[room:]:
                run.pop(sid)
                s["ended"].setdefault(bot, set()).add(sid)

    def turn_before(self, y, x):
        """define.turns: the file at y is of a commit before that of the file at x, or of an earlier turn of its commit."""
        return (self.commit_of[y], self.turn[y]) < (self.commit_of[x], self.turn[x])

    def state_found(self, x):
        """define.turns: the governing state that a hail of the pass asks finds: that of the last governing hail that stands and is of a
        commit before its own or of an earlier turn of its commit; where there is none, the first."""
        found = [g for g in self.standing if self.turn_before(g.at, x)]
        return found[-1] if found else self.standing[0]

    def matters_found(self, x):
        """define.turns: the matters that a hail of the pass asks finds: as the hails that count for the matters, of the commits before its
        own and of the earlier turns of its commit, have left them; a hail has fallen for it where the governing hail that made it fall
        is of such a commit or turn."""
        m = {}
        for y in sorted(self.counts):
            if self.turn_before(y, x) and self.counts[y] and not (y in self.fell_at and self.turn_before(self.fell_at[y], x)):
                self.does(m, self.hails[y], self.before[y].doc)
        return m

    def asks_at(self, p):
        """define.asks-there: what the hail that lands at p finds: what the hails that count have done, those of the commits before its
        own, and those of the earlier turns of its own commit (define.turns). The hails of a turn are counted only when each of them has
        been judged (ask_turn), so that none finds what another of its turn does. With p past the last hail: what the record holds."""
        s = {"a": {}, "d": {}, "w": {}, "o": {}, "stops": {}, "away": False, "run": {}, "ended": {}, "u": {}, "sub": {}, "von": {}, "mc": {}, "pf": {}}
        last, there, held = None, set(), {}
        mine = self.commit_of[p] if p < len(self.hails) else None                 # the commit of the hail; past the last hail, none
        ends = {}                                                                 # define.session-ends-with: {a commit before: the governing state at its end}
        for g in self.standing:                                                   # in the order of landing: the last of a commit says its state
            if g.at > 0 and (mine is None or self.commit_of[g.at] < mine):
                ends[self.commit_of[g.at]] = g.doc
        for y in sorted(self.acounts, key=lambda y: (self.commit_of[y], self.turn[y], y)):
            for k in sorted(k for k in ends if k < self.commit_of[y]):            # the commits that ended before this hail's: their governing hails end sessions there
                self.gov_ends(s, ends.pop(k))
            if (self.commit_of[y], self.turn[y]) != last:
                last, there = (self.commit_of[y], self.turn[y]), set(s["w"])      # what the hails of this turn found
                held = {bot: {sid: set(x["holds"]) for sid, x in run.items()} for bot, run in s["run"].items()}
            if self.acounts[y] and not (y in self.fell_at and (p >= len(self.hails) or self.turn_before(self.fell_at[y], p))):
                self.ask_does(s, self.hails[y], self.state_found(y).doc, there, held)
        for k in sorted(ends):                                                    # and the commits before the hail's own that no counted hail came after
            self.gov_ends(s, ends[k])
        return s

    def lifted(self, s):
        """define.stop-does: the stops that a decision lifts: a yes that is in force and has not lapsed, to an ask of the kind allow-once
        whose re names the STOP."""
        return {ref for x in s["a"].values() if x["kind"] == "allow-once" and x["decision"] and s["d"][x["decision"]]["yes"]
                and not s["d"][x["decision"]]["lapsed"] for ref in x["re"]}

    def owed(self, s, st):
        """define.owed, define.owed-closes: what is still owed, hail by hail in the order of landing, addressee by addressee."""
        rows, lifted = [], self.lifted(s)
        for ref in sorted(s["w"], key=self.place.get):                            # in the order of landing, whatever the turns
            x = s["a"].get(ref)
            if (x is not None and x["state"] != "open") or (ref in s["stops"] and ref in lifted):
                continue                                                          # an ask that is open no more, a STOP while it is lifted: nothing is owed
            for who, whats in s["o"].get(ref, {}).get("debts", {}).items():
                rows += [{"id": s["o"][ref]["id"], "sha256": s["o"][ref]["sha256"], "by": who, "what": w} for w in whats]
            if x is not None:                                                     # the decision is owed by those who decide (define.decider)
                by = "owner" if st["record"]["kind"] != "channel" else x["to"] if st.get("bots", {}).get(x["sender"], {}).get("answered-by") == x["to"] else None
                rows += [{"id": x["id"], "sha256": x["sha256"], "by": by, "what": "decision"}] if by else []
        return rows

    def stops_in_force(self, s):
        """define.stop-does: the stops that no decision lifts."""
        lifted = self.lifted(s)
        return [{"id": s["stops"][ref]["id"], "sha256": s["stops"][ref]["sha256"]} for ref in sorted(s["stops"], key=self.place.get) if ref not in lifted]

    def usable(self, c, ref):
        """define.expires, define.claim-open: a decision that is in force, allows something, has not lapsed and is not claimed."""
        x = c["d"].get(ref)
        return x is not None and c["a"][x["ask"]]["decision"] == ref and x["allows"] and not x["lapsed"] and x["claim"] is None

    def f_decision_names_ask(self, h, c):
        return len(h.re) == 1 and h.re[0] in c["a"]

    def ask_teams(self, c, x):
        """define.ask-teams"""
        st = c["st"]
        bot = x["raised-by"] or x["sender"]                                       # the bot its raised-by names, or else its sender
        home = bot.split(".")[0]
        teams = {x["for-team"]} if x["for-team"] else ({home} if not bot.startswith("person.") and home in st.get("teams", {}) else set())
        ref, seen = x["matter"], set()
        while ref in c["m"] and ref not in seen:                                  # up along the parent, each matter once
            seen.add(ref)
            teams |= {c["m"][ref]["team"]} - {None}
            ref = c["m"][ref]["parent"]
        return teams

    def over_the_ask(self, c, who, x):
        """define.decider, define.take-up-scope: a member whose teams hold a team of the ask."""
        p = c["st"].get("people", {}).get(who[7:], {}) if who.startswith("person.") else {}
        return p.get("role") == "member" and bool(set(p.get("teams", [])) & self.ask_teams(c, x))

    def oversees(self, st, who, person):
        """define.member-scope: whether who oversees the person, directly or through others."""
        seen, todo = set(), [person[7:]]
        while todo:
            for name in st.get("people", {}).get(todo.pop(), {}).get("seen-by", []):
                if "person." + name == who:
                    return True
                if name not in seen:
                    seen.add(name)
                    todo.append(name)
        return False

    def f_decision_decider(self, h, c):
        x, st = c["a"][h.re[0]], c["st"]                                          # define.decider
        if st["record"]["kind"] != "channel":
            return is_owner(st, h.sender) or (st["record"]["kind"] == "org" and x["taker"] == h.sender and self.over_the_ask(c, h.sender, x))
        return x["to"] == h.sender and st.get("bots", {}).get(x["sender"], {}).get("answered-by") == h.sender

    def f_decision_open(self, h, c):
        x = c["a"][h.re[0]]
        return x["state"] in ("open", "closed") and h.sup == ([x["decision"]] if x["decision"] else [])

    def f_decision_fits(self, h, c):
        x, answer = c["a"][h.re[0]], one(h, "answer")
        if to_of(h) != [x["sender"]]:
            return False
        if answer.startswith("option ") and answer[-1] not in x["options"]:      # the rules of one hail let an ask of the kind decide alone carry options
            return False
        return one(h, "scope") != "standing" or x["kind"] == "decide"

    def f_expire_open(self, h, c):
        target = h.re[0] if len(h.re) == 1 else None
        if target in c["a"]:
            return c["a"][target]["state"] == "open"
        if target in c["d"]:
            return self.usable(c, target) and c["d"][target]["scope"] == "once"
        x = c["o"].get(target)
        return x is not None and x["request"] and x["due-by"] is not None and any(x["debts"].values())

    def f_expire_may(self, h, c):
        target, st, who = h.re[0], c["st"], h.sender
        over = is_owner(st, who) or is_host(st, who)                              # an owner; in a channel the host
        if target in c["a"]:
            x = c["a"][target]
            return (over or who in (x["sender"], x["raised-by"], x["to"])) and instant(one(h, "written-at")) >= instant(x["decide-by"])
        if target in c["d"]:
            return over or who == c["d"][target]["sender"]                        # each of them a person: no bot ends a decision
        return (over or who == c["o"][target]["sender"]) and instant(one(h, "written-at")) >= instant(c["o"][target]["due-by"])

    def f_claim_open(self, h, c):
        return self.usable(c, h.re[0])

    def f_claim_by(self, h, c):
        return [h.sender] == c["d"][h.re[0]]["to"]

    # ---- review and merge: rule.submission, rule.verdict, rule.merge-claim; c also holds sub the submissions, von the verdicts on
    # them and mc the merge claims that are there ----
    def signed_by_sender(self, h):
        """define.submission-signed, define.verdict-signed, define.merge-claim-signed: the rule cover held the hail as one that needs a
        signature and found it covered by a key of its own sender, where it landed."""
        return self.landed[h.at][1] == h.sender

    def forge_grants(self, st, who, act, repo):
        """The grants of the act that name, in their key in, a team which names the repository among its places."""
        entry = st.get("people", {}).get(who[7:], {}) if who.startswith("person.") else st.get("bots", {}).get(who, {})
        return [g for g in entry.get("grants", []) if g.get("act") == act and self.places(st, repo) & set(g.get("in", []))]

    def grant_in_force(self, c, g):
        """define.grant-in-force"""
        return "until" not in g or (g["until"] in c["m"] and not c["m"][g["until"]]["closed"])

    def f_submission_signed(self, h, c):
        return self.signed_by_sender(h)

    def f_submission_matter(self, h, c):
        return one(h, "matter") is not None and self.local(one(h, "matter")) is not None

    def f_submission_by(self, h, c):
        st, repo = c["st"], h.first.split("@")[0]
        if is_owner(st, h.sender):
            return True
        if h.sender.startswith("person."):
            p = st.get("people", {}).get(h.sender[7:], {})
            return p.get("role") == "member" and bool(set(p.get("teams", [])) & self.places(st, repo))
        return bool(self.forge_grants(st, h.sender, "forge.push", repo))

    def f_submission_by_in_force(self, h, c):
        if h.sender.startswith("person."):                                        # an owner, or a member by their teams: no grant is asked
            return True
        return any(self.grant_in_force(c, g) for g in self.forge_grants(c["st"], h.sender, "forge.push", h.first.split("@")[0]))

    def f_verdict_signed(self, h, c):
        return self.signed_by_sender(h)

    def f_verdict_fits(self, h, c):
        x = c["sub"][h.re[0]]
        return one(h, "matter") is not None and self.local(one(h, "matter")) == x["matter"] and h.first == x["first"]

    def reviews_by_role(self, st, who):
        """define.verdict-by: an owner, or the principal of the audit team."""
        audit = next((t.get("principal") for t in st.get("teams", {}).values() if t.get("audit") is True), None)
        return is_owner(st, who) or (audit is not None and who == audit)

    def f_verdict_by(self, h, c):
        st = c["st"]
        return self.reviews_by_role(st, h.sender) or (not h.sender.startswith("person.")
                                                      and bool(self.forge_grants(st, h.sender, "forge.review", c["sub"][h.re[0]]["repo"])))

    def f_verdict_by_in_force(self, h, c):
        st = c["st"]
        return self.reviews_by_role(st, h.sender) or any(self.grant_in_force(c, g)
                                                         for g in self.forge_grants(st, h.sender, "forge.review", c["sub"][h.re[0]]["repo"]))

    def f_verdict_independent(self, h, c):
        return h.sender != c["sub"][h.re[0]]["sender"]

    def verdict_in_force(self, s, ref):
        """define.verdict-in-force: the verdict is there, and no other verdict on its submission that is there, of its turn or of a later
        one, says changes-requested or blocked."""
        v = s["von"].get(ref)
        return v is not None and not any(o is not v and o["sub"] == v["sub"] and o["says"] in ("changes-requested", "blocked")
                                         and not self.turn_before(o["p"], v["p"]) for o in s["von"].values())

    def f_merge_claim_signed(self, h, c):
        return self.signed_by_sender(h)

    def f_merge_claim_fits(self, h, c):
        v = c["von"][h.re[0]]
        return one(h, "matter") is not None and self.local(one(h, "matter")) == v["matter"] and h.first == v["first"]

    def f_merge_claim_open(self, h, c):
        v = c["von"][h.re[0]]
        x, m = c["sub"].get(v["sub"]), c["m"].get(v["matter"])
        return (x is not None and not x["withdrawn"] and self.verdict_in_force(c, h.re[0]) and v["says"] == "ready"
                and m is not None and m["status"] == "open" and not any(k["sub"] == v["sub"] for k in c["mc"].values()))

    def f_merge_claim_by(self, h, c):
        st = c["st"]
        return is_owner(st, h.sender) or bool(self.forge_grants(st, h.sender, "forge.merge", c["von"][h.re[0]]["first"].split("@")[0]))

    def f_merge_claim_by_in_force(self, h, c):
        st = c["st"]
        return is_owner(st, h.sender) or any(self.grant_in_force(c, g)
                                             for g in self.forge_grants(st, h.sender, "forge.merge", c["von"][h.re[0]]["first"].split("@")[0]))

    def f_merge_claim_independent(self, h, c):
        return h.sender != c["von"][h.re[0]]["sender"]

    def submissions_out(self, s):
        """define.replay-result: the submissions in the order of landing, each with the verdicts on it that are in force and say ready,
        and the merge claim on it."""
        rows, at = [], self.place.get
        for ref in sorted(s["sub"], key=at):
            x = s["sub"][ref]
            ready = [v for v in sorted(s["von"], key=at) if s["von"][v]["sub"] == ref and s["von"][v]["says"] == "ready" and self.verdict_in_force(s, v)]
            claim = next((k for k in sorted(s["mc"], key=at) if s["mc"][k]["sub"] == ref), None)
            rows.append({"id": x["id"], "sha256": x["sha256"], "head": x["first"], "matter": x["matter"], "withdrawn": x["withdrawn"],
                         "ready": ready, "claim": claim})
        return rows

    def holds(self, who, act, to, marker=None, re=None):
        """define.holds: whether who holds the act toward the address, at the end of the record."""
        st, s, m = self.head.doc, self.asks_end, self.matters
        kind, person = st["record"]["kind"], who.startswith("person.")
        bots, people, teams = st.get("bots", {}), st.get("people", {}), st.get("teams", {})
        entry = people.get(who[7:]) if person else bots.get(who)
        if entry is None:
            return False
        to_bot, to_person = to in bots, to.startswith("person.") and to[7:] in people
        owner, listed_to = is_owner(st, who), to in bots or (to.startswith("person.") and to[7:] in people)
        org = next((t for t in teams.values() if t.get("org") is True), None)

        def in_force(g):                                                          # define.grant-in-force
            return "until" not in g or (g["until"] in m and not m[g["until"]]["closed"])

        def granted(fits=lambda g: True):
            return any(g.get("act") == act and to_bot and self.reaches(g, to) and fits(g) and in_force(g) for g in entry.get("grants", []))
        if act == "bot.wake":
            return self.may_wake(st, who, to, m)
        if act == "hail.owner":
            if to != "owner":                                                     # a channel has no owner, no member and no team: nobody of it holds this
                return False
            if owner or (kind == "personal" and not person) or (person and entry.get("role") == "member"):
                return True
            team = teams.get(who.split(".")[0], {})
            if team.get("principal") == who and (team.get("org") is True or team.get("audit") is True):
                return True
            if kind == "org" and not person and any(g.get("act") == act and in_force(g) for g in entry.get("grants", [])):
                return True
            return not person and team.get("lead") == who and (org is None or s["away"])
        if act == "hail.stop":
            return to_bot and (self.stops_by_role(st, who, to) or granted())
        if act == "hail.brief":
            return to_bot and (owner or granted())
        open_channel = kind == "channel" and (person or "grants" not in entry) and listed_to
        if act == "hail.warn":
            if open_channel or (listed_to and (owner or (person and to_person))):   # in a channel as hail.message is
                return True
            same_team = not person and to_bot and who.split(".")[0] == to.split(".")[0] and who.split(".")[0] in teams
            return same_team or granted()
        if act == "hail.message":
            if self.read_as(marker or "INFORMATION") not in ("INFORMATION", "ADVICE", "QUESTION", "REQUEST"):
                return False
            if listed_to and (owner or open_channel or (person and to_person)):
                return True
            if person and kind == "org" and org is not None and to == org.get("principal"):
                return True
            return granted(lambda g: "only" not in g or self.read_as(marker or "INFORMATION") in g["only"])
        if act == "hail.answer":
            if listed_to and (owner or open_channel or (person and to_person)):
                return True
            asked = s["w"].get(re, {})
            if not person and to_person and asked.get("sender") == to and who in asked.get("to", []):
                return True
            return granted()
        return False

    def reaches(self, grant, bot):
        """define.grant-reach"""
        home, _, name = bot.partition(".")
        return any(e == bot or (e.endswith(".*") and e[:-2] == home) or (e.startswith("*.") and e[2:] == name) or (e.endswith("-*") and bot.startswith(e[:-1]))
                   for e in grant.get("to", []))

    def stop_grants(self, st, who, bot):
        """define.holds-stop: the grants of hail.stop of the sender whose to reaches the bot."""
        holder = st.get("people", {}).get(who[7:], {}) if who.startswith("person.") else st.get("bots", {}).get(who, {})
        return [g for g in holder.get("grants", []) if g.get("act") == "hail.stop" and self.reaches(g, bot)]

    def stops_by_role(self, st, who, bot):
        return is_owner(st, who) or (st["record"]["kind"] == "channel" and st["bots"][bot].get("answered-by") == who)

    def f_stop_act(self, h, c):
        st = c["st"]
        tos = to_of(h)
        return bool(tos) and all(b in st.get("bots", {}) and (self.stops_by_role(st, h.sender, b) or self.stop_grants(st, h.sender, b)) for b in tos)

    def f_stop_act_in_force(self, h, c):
        def in_force(g):                                                          # define.grant-in-force
            return "until" not in g or (g["until"] in c["m"] and not c["m"][g["until"]]["closed"])
        st = c["st"]
        return all(self.stops_by_role(st, h.sender, b) or any(in_force(g) for g in self.stop_grants(st, h.sender, b)) for b in to_of(h))

    def f_presence_may(self, h, c):
        st = c["st"]
        org = next((t for t in st.get("teams", {}).values() if t.get("org") is True), None)
        return is_owner(st, h.sender) and org is not None and to_of(h) == [org.get("principal")]   # an organisation's record alone has teams

    def f_take_up_open(self, h, c):
        key = "take-up" if "take-up" in h.head else "hand-back"
        x = c["a"].get(one(h, key))
        return x is not None and x["state"] == "open" and x["taker"] == (None if key == "take-up" else h.sender)

    def f_take_up_scope(self, h, c):
        if "take-up" not in h.head:
            return True                                                           # a hand-back gives a thing back; no scope is asked
        x, st = c["a"][one(h, "take-up")], c["st"]
        return (st["record"]["kind"] == "org" and self.over_the_ask(c, h.sender, x)
                and (not x["sender"].startswith("person.") or self.oversees(st, h.sender, x["sender"])))

    def f_withdraws_own(self, h, c):
        x = c["w"].get(h.sup[0]) if len(h.sup) == 1 else None
        return (x is not None and x["sender"] == h.sender and x["marker"] in self.r["set"]["withdrawable"]["values"] and not x["withdrawn"]
                and (h.sup[0] not in c["a"] or c["a"][h.sup[0]]["state"] == "open"))    # an ask for a decision only while it is open

    def may_wake(self, st, who, bot, m):
        """define.wake: whether who may start a session of the bot, under the governing state st with the matters m."""
        bots, teams, kind = st.get("bots", {}), st.get("teams", {}), st["record"]["kind"]
        if bot not in bots:
            return False
        if is_owner(st, who):
            return True
        if kind != "org":                                                          # a personal record: its owner; a channel: the person the bot answers to
            return kind == "channel" and bots[bot].get("answered-by") == who
        home = teams.get(bot.split(".")[0], {})
        if who == bot:
            return False                                                           # no bot starts a session of itself
        person = who.startswith("person.")
        entry = st.get("people", {}).get(who[7:]) if person else bots.get(who)
        if entry is None:
            return False
        mine = teams.get(who.split(".")[0], {}) if not person else {}
        for g in entry.get("grants", []):
            if g.get("act") != "bot.wake" or ("kinds" in g and bots[bot].get("kind") not in g["kinds"]):
                continue
            if "until" in g and not (g["until"] in m and not m[g["until"]]["closed"]):       # define.grant-in-force
                continue
            if person:
                reach = entry.get("role") == "member" and bot.split(".")[0] in g.get("in", entry.get("teams", []))
            elif mine.get("org") is True and mine.get("principal") == who:
                reach = bot.split(".")[0] == who.split(".")[0] or home.get("lead") == bot
            else:
                reach = mine.get("lead") == who and bot.split(".")[0] == who.split(".")[0]
            if reach:
                return True
        return False

    def f_start_bot(self, h, c):
        return one(h, "bot") in c["st"].get("bots", {})

    def f_start_may(self, h, c):
        return self.may_wake(c["st"], h.sender, one(h, "bot"), c["m"])

    def f_start_new(self, h, c):
        bot, sid = one(h, "bot"), one(h, "session")
        return sid not in c["run"].get(bot, {}) and sid not in c["ended"].get(bot, set())

    def room(self, c, bot):
        return int(c["st"]["bots"][bot].get("sessions", 1)) - len(c["run"].get(bot, {}))

    def f_start_room(self, h, c):
        return self.room(c, one(h, "bot")) > 0

    def f_start_skills(self, h, c):
        st = c["st"]
        kind = st.get("kinds", {}).get(st["bots"][one(h, "bot")].get("kind"), {})
        return sorted(h.head.get("skills", [])) == sorted("%s:%s" % (x["repo"], x["path"]) for x in kind.get("skills", []))

    def f_session_own(self, h, c):
        return h.sender == one(h, "bot") and h.session == one(h, "session")

    def f_session_runs(self, h, c):
        return one(h, "session") in c["run"].get(one(h, "bot"), {})

    def f_session_matter(self, h, c):
        bot, sid = one(h, "bot"), one(h, "session")
        if h.marker == "END":
            return True
        matter = self.thing(one(h, "matter"))
        if h.marker == "RELEASE":                                                 # the session holds it
            return matter in c["run"][bot][sid]["holds"]
        return not any(matter in x["holds"] for other, x in c["run"][bot].items() if other != sid)    # a CLAIM: no other session of the bot holds it

    def f_forced_runs(self, h, c):
        return self.f_session_runs(h, c)

    def f_forced_may(self, h, c):
        st, bot = c["st"], one(h, "bot")

        def in_force(g):                                                          # define.grant-in-force
            return "until" not in g or (g["until"] in c["m"] and not c["m"][g["until"]]["closed"])
        return bot in st.get("bots", {}) and (self.stops_by_role(st, h.sender, bot) or any(in_force(g) for g in self.stop_grants(st, h.sender, bot)))

    def f_forced_stop(self, h, c):
        bot = one(h, "bot")
        holds = c["run"][bot][one(h, "session")]["holds"]
        lifted, named = self.lifted(c), [ref for ref in h.re if ref != "none"]
        stops = [c["stops"][ref] for ref in named if ref in c["stops"] and ref not in lifted and bot in c["w"][ref]["to"]]
        if not holds:
            return not named                                                       # nothing held: no STOP is asked, and none is named
        return len(stops) == len(named) and all(any(matter in x["subjects"] for x in stops) for matter in holds)

    def usage_may(self, st, who, bot):
        """define.usage-may"""
        bots, kind = st.get("bots", {}), st["record"]["kind"]
        if who == bot or is_owner(st, who):
            return True
        if kind == "channel":
            return bots[bot].get("answered-by") == who
        if kind != "org":
            return False
        home = bot.split(".")[0]
        p = st.get("people", {}).get(who[7:], {}) if who.startswith("person.") else {}
        return who in st.get("teams", {}).get(home, {}).get("filers", []) or (p.get("role") == "member" and home in p.get("teams", []))

    def f_usage_bot(self, h, c):
        return one(h, "bot") in c["st"].get("bots", {})

    def f_usage_sender(self, h, c):
        return self.usage_may(c["st"], h.sender, one(h, "bot")) or self.may_wake(c["st"], h.sender, one(h, "bot"), c["m"])

    def f_usage_names(self, h, c):
        if not h.sup:
            return True
        x = c["u"].get(h.sup[0]) if len(h.sup) == 1 else None
        return (x is not None and not x["withdrawn"] and (x["bot"], x["session"]) == (one(h, "bot"), one(h, "session"))
                and (x["by"] == h.sender or is_owner(c["st"], h.sender)
                     or (c["st"]["record"]["kind"] == "channel" and c["st"]["bots"][x["bot"]].get("answered-by") == h.sender)))

    # ---- profiles: the rule of a PROFILE; c: st the governing state where it lands, pf the profile of each subject that is there ----
    def f_profile_by(self, h, c):
        st, subject = c["st"], one(h, "profile-for")
        named = (h.doc or {}).get("bots", {})                                     # the bots that the profile speaks of
        answers = [b for b, e in st.get("bots", {}).items() if e.get("answered-by") == subject]
        if subject.startswith("person."):
            return h.sender == subject and all(b in answers for b in named)       # the sender is a person of the record: the rule cover asked it
        return subject in st.get("teams", {}) and is_owner(st, h.sender) and all(b in answers for b in named)   # an organisation's record alone has teams (define.schema)

    def f_profile_chain(self, h, c):
        now = c["pf"].get(one(h, "profile-for"))
        return h.sup == ([now] if now else [])

    def things(self, h, c):
        """define.close-tie: what the hail would change that one hail of a turn alone can change: (the rule that judges it, the thing).
        A thing is an ask for a decision, the decision in force for it counted with it; a hail that is no such ask; or the principal."""
        out, target = [], h.re[0] if len(h.re) == 1 else None
        if h.marker == "PROFILE":
            out.append(("profile", ("profile", one(h, "profile-for"))))
        if h.marker == "DECISION":
            out.append(("decision", ("ask", target)))
        elif h.marker == "EXPIRE":
            of = target if target in c["a"] else c["d"][target]["ask"] if target in c["d"] else None
            out.append(("expire", ("ask", of) if of else ("hail", target)))
        elif h.marker == "WILCO" and target in c["d"] and c["d"][target]["scope"] == "once":
            out.append(("claim", ("ask", c["d"][target]["ask"])))
        elif h.marker == "WILCO" and target in c["von"]:
            out.append(("merge-claim", ("hail", c["von"][target]["sub"])))
        elif h.marker in ("AWAY", "BACK"):
            out.append(("presence", ("principal", h.marker)))
        bot, sid = one(h, "bot"), one(h, "session")
        if h.marker == "START":
            out.append(("start", ("room", bot)))                                  # two STARTs of one bot in one turn: which came first, only their paths could say
        elif h.marker in ("END", "FORCED END"):
            out.append(("session" if h.marker == "END" else "forced-end", ("session", bot, sid, "end")))
        elif h.marker in ("CLAIM", "RELEASE"):
            out += [("session", ("session", bot, sid, "use")), ("session", ("held", bot, self.thing(one(h, "matter"))))]
        elif h.marker == "USAGE":
            if h.doc["usage"]["mode"] == "cumulative":
                out.append(("usage", ("count", bot, sid)))                        # two running totals of one session in one turn: the same
            if h.sup:
                out.append(("usage", ("checkpoint", h.sup[0])))
        if "take-up" in h.head or "hand-back" in h.head:
            out.append(("take-up", ("ask", one(h, "take-up" if "take-up" in h.head else "hand-back"))))
        if self.withdraws(h):
            out.append(("withdrawal", ("ask" if h.sup[0] in c["a"] else "hail", h.sup[0])))
        return out

    def plain(self, h, c, rules):
        """define.close-tie: the hail holds every fact of the rules that judge it, the facts of ties left aside."""
        return all(getattr(self, "f_" + row["fact"].replace("-", "_"))(h, c)
                   for r in rules for row in self.r["rule"][r]["holds"] if not row["fact"].endswith("no-tie"))

    def ask_turn(self, xs):
        """The hails of one turn of one commit (define.turns): each is held against what the commits and the turns before leave, and none
        finds what another of them does. {where it landed: ((code, fact, by), the rules that judged it)}."""
        self.tinfo = {}
        for x in xs:
            h = self.hails[x]
            c = dict(self.asks_at(x), st=self.state_found(x).doc, m=self.matters_found(x))
            rules = self.ask_rules(h, c)
            self.tinfo[x] = (c, rules, self.things(h, c) if self.plain(h, c, rules) else [])
        found = {}
        for x in xs:
            c, rules, _ = self.tinfo[x]
            found[x] = (None, None, None)
            for rule in rules:
                found[x] = self.judge(rule, self.hails[x], c)
                if found[x][0] is not None:
                    break
        for x in xs:
            self.acounts[x] = found[x][0] is None
        return {x: (found[x], self.tinfo[x][1]) for x in xs}

    def close_rival(self, rule, h, c):
        """define.close-tie: the first other hail of its turn that would change the thing this one would change by the rule."""
        mine = [thing for r, thing in self.tinfo[h.at][2] if r == rule]
        for y in sorted(self.tinfo):
            if y != h.at and any(clash(thing, other) for thing in mine for _, other in self.tinfo[y][2]):
                return self.hails[y]
        return None

    # ---- what a revocation takes ----------------------------------------------------------------------
    def revoked(self, limit):
        """define.revocation: {key: (the hails that the cuts of its entries keep, the governing hail that revoked it)} by what
        landed before limit."""
        out, had = {}, {}
        for r in self.standing:
            if r.at >= limit:
                break
            fresh = {}
            for name, e in r.doc.get("revoked-keys", {}).items():
                k = key_of(e["public"])
                if name not in had and k not in out:                               # the hail that first lists the key; its cuts add up
                    keep = set(e["cut"])
                    for cut in e["cut"]:
                        keep |= self.ancestors(self.hails[self.place[cut]]) if cut in self.place and self.place[cut] < r.at else set()
                    fresh[k] = (fresh[k][0] | keep if k in fresh else keep, r)
            out.update(fresh)
            had = r.doc.get("revoked-keys", {})
        return out

    def falls(self, limit):
        """define.falls: which of the own hails that stood have fallen by what landed before limit, each with its code
        and the hail that made it fall."""
        fallen = {}
        for r in self.standing:
            if r.at >= limit:
                break
            revoked = self.revoked(r.at + 1)
            for s in self.stood:
                by = self.signed_by[s.at]
                if s.at not in fallen and s.at < r.at and by and all(k in revoked and s.ref not in revoked[k][0] for k in by):
                    fallen[s.at] = ("h-key-revoked", r)
            more = True
            while more:
                more = False
                for s in self.stood:
                    named = self.named[s.at]                                      # the standing own hail it named where it landed: that file
                    if s.at not in fallen and named is not None and named.at in fallen:
                        fallen[s.at] = ("h-gov-chain-fork", named)
                        more = True
        return fallen

    def own_at(self, sender, limit):
        """define.governing-state: the standing own hail of a sender where a hail lands at limit."""
        fallen, cur = self.falls(limit), None
        for s in self.stood:
            if s.sender == sender and s.at < limit and s.at not in fallen:
                cur = s
        return cur

    # ---- replay ---------------------------------------------------------------------------------------
    def replay(self, case_dir):
        case_dir = pathlib.Path(case_dir)
        rec = tomllib.loads((case_dir / "record.toml").read_text(encoding="utf-8"))
        try:
            return self.read(case_dir, rec)
        except Halt as h:
            return {"verdict": "halt", "halt": h.args[0], "fact": h.args[1]}

    def read(self, case_dir, rec):
        self.r = self.rules[1]
        code = {row["fact"]: row["code"] for row in self.r["rule"]["genesis"]["holds"]}
        if not rec.get("complete", True):                  # define.whole-chain
            raise Halt(code["whole-chain"], "whole-chain")
        self.hails, self.commit_of, held = [], [], set()
        merge_at, merge_commit, changes = None, None, []
        for n, commit in enumerate(rec.get("commit", [])):
            if n == 0 and commit.get("parents", 1) > 1:                             # the first commit: there is no state before it
                raise Halt(self.r["define"]["merge-in-a-record"]["code"], "merge-in-a-record")
            if merge_at is None and commit.get("parents", 1) > 1:                   # define.merge-in-a-record: the reading stops before this commit
                merge_at, merge_commit = len(self.hails), n
            changes += [(n, {"path": c["path"], "commit": commit.get("id"), "what": what}, (case_dir / c["file"]).read_bytes() if "file" in c else None)
                        for key, what in (("changes", "changed"), ("removes", "taken away")) for c in commit.get(key, []) if c["path"].startswith("events/")]
            files = [Hail(a["path"], (case_dir / a["file"]).read_bytes(), self) for a in commit.get("adds", [])
                     if not a["path"].startswith("events/assets/")]                 # define.picture-file: a picture is no hail and is not read
            for h in sorted(files, key=lambda h: h.path.encode("utf-8")):          # define.lands-once: the earliest commit, then the first path
                h.spent = bool(h.id) and h.id in held
                held |= {h.id} if h.id else set()
            landed = self.order(files)
            self.hails += landed
            self.commit_of += [n] * len(landed)
        hails = self.hails
        self.place, self.spent = {}, set()                 # a reference names the one file that holds its id
        for at, h in enumerate(hails):
            h.at = at
            if h.spent:
                self.spent.add(at)
            elif h.id:
                self.place[h.ref] = at
        first = hails[0] if hails else None
        if first is not None and first.verdict == "not-judged":                            # define.first-not-judged
            raise Halt(first.code, "first-not-judged")
        d = first.doc if first is not None and first.marker == GOV and first.verdict == "pass" else None
        form = d is not None and first.re == ["none"] and first.after == ["none"] and not first.sup
        if form and named(d):
            form = first.sender == d["record"]["root-holder"]
        elif form:
            p = d.get("people", {}).get(first.sender[7:]) if first.sender.startswith("person.") else None
            form = bool(p) and (p.get("role") == "owner" or p.get("standing") == "host")
        if not form:
            raise Halt(code["genesis-form"], "genesis-form")
        if named(d) and not all(first.proves(t) for t in roots(d)):
            raise Halt(code["genesis-signed"], "genesis-signed")
        pin = rec.get("pin")
        if pin and pin["record-id"] != first.sha:                                          # define.pin
            raise Halt(self.r["define"]["pin"]["code"], "pin")
        if pin and "last-head" in pin and pin["last-head"] not in [c.get("id") for c in rec.get("commit", [])]:   # define.pin-head
            raise Halt(self.r["define"]["pin-head"]["code"], "pin-head")

        def pinned(first_roots):
            if pin and "root-keys" in pin and {full_of(t) for t in pin["root-keys"]} != {full_of(t) for t in first_roots}:
                raise Halt(self.r["define"]["pin"]["code"], "pin")
        if named(d):
            pinned(roots(d))
        # ---- pass governance: each hail where it lands ----
        n = len(hails)
        self.stop = next((x for x in range(1, n) if x not in self.spent and hails[x].verdict == "not-judged"           # define.later-version
                          and (hails[x].says_gov or hails[x].path.startswith("events/governance/"))), n)
        cause = (hails[self.stop].code, "later-version") if self.stop < n else None
        stop_commit = self.commit_of[self.stop] if self.stop < n else len(rec.get("commit", []))
        self.merge = None
        if merge_at is not None and merge_commit <= stop_commit:                    # the commit with more than one parent comes first, or brings the file that would stop
            self.stop, cause, stop_commit = merge_at, (self.r["define"]["merge-in-a-record"]["code"], "merge-in-a-record"), merge_commit
            self.merge = rec["commit"][merge_commit].get("id")
        changes = [(at, row, data) for at, row, data in changes if at < stop_commit]   # of the commits before the one where the reading stopped
        result, self.head, self.root_history, self.judged = {0: ("stands", None, None, None)}, first, ids(roots(d)), {}
        self.had_cover = covered_in(d)                     # define.cover-kept: who has or had cover in a governing hail that stood
        for x in self.spent:
            if x < self.stop:
                result[x] = ("void", self.r["define"]["lands-once"]["code"], "lands-once", None)
        self.before = [None] * n
        standing = [first]
        for x in range(1, self.stop):
            g = hails[x]
            self.before[x] = self.head
            if g.marker != GOV or x in result:                                              # a file whose own reading did not pass has no marker
                continue
            self.under(self.head)                                              # the rule governance is that of the head's rules file
            self.judged[x] = (self.before_tie("governance", g, {"h": self.head}), self.head)
            found = self.judge("governance", g, {"h": self.head})
            if found[0] is not None:
                result[x] = ("void",) + found
                continue
            result[x] = ("stands", None, None, None)
            was_named = named(self.head.doc)
            self.head = g
            standing.append(g)
            self.root_history |= ids(roots(g.doc))
            self.had_cover |= covered_in(g.doc)
            if not was_named and named(g.doc):
                pinned(roots(g.doc))
        self.under(self.head)
        for x in range(self.stop, n):
            if hails[x].marker in (GOV, OWN) or x == self.stop:
                result[x] = ("not-judged",) + cause + (None,)
        # ---- pass self: each hail where it lands, after the revocations that landed before it ----
        assert "governance" in self.r["pass"]["self"]["reads"], "the pass self reads what the pass governance found"
        self.given, self.stood, self.signed_by, self.named, self.standing = set(), [], {}, {}, standing
        noted = 0
        for x in range(1, self.stop):
            s = hails[x]
            if s.marker != OWN or x in result:                                              # a file whose own reading did not pass has no marker
                continue
            while noted < len(standing) and standing[noted].at < x:          # what the governing hails before it gave
                r = standing[noted]
                self.given |= ids(roots(r.doc)) | ids(p["first-key"]["public"] for p in r.doc.get("people", {}).values() if "first-key" in p)
                self.given |= ids(b["keys"]["signing"] for b in r.doc.get("bots", {}).values() if "signing" in b.get("keys", {}))
                noted += 1
            c = {"st": self.before[x].doc, "own": self.own_at(s.sender, x)}
            self.judged[x] = (self.before_tie("self", s, c), c["own"])
            found = self.judge("self", s, c)
            if found[0] is not None:
                result[x] = ("void",) + found
                continue
            result[x] = ("stands", None, None, None)
            self.signed_by[s.at] = set(k for k, ns in self.signers(s, c).items() if G in ns) if named(c["st"]) else None
            self.named[s.at] = c["own"]
            self.stood.append(s)
            self.given |= ids(own_keys(s))
        fallen = self.falls(n + 1)
        for at, (why, by) in fallen.items():
            result[at] = ("void", why, "falls", by)
        self.own = {}
        for s in self.stood:
            if s.at not in fallen:
                self.own[s.sender] = s
        # ---- pass hails: every other hail where it lands, for its sender and its signature ----
        assert set(self.r["pass"]["hails"]["reads"]) == {"governance", "self"}, "the pass hails reads what the two passes before it found"
        landed, self.fell_at = {}, {}
        self.landed = landed                               # what the rule cover found, hail by hail: (the own hail, who covers it, the keys)
        for x in range(1, n):
            h = hails[x]
            if h.marker in (GOV, OWN) or x in result:
                continue
            if x > self.stop:                                                               # define.later-version, define.merge-in-a-record
                result[x] = ("not-judged",) + cause + (None,)
                continue
            if h.verdict != "pass":                                                         # define.own-reading
                result[x] = ("void" if h.verdict == "refuse" else "not-judged", h.code, "own-reading", None)
                continue
            c = {"st": self.before[x].doc, "own": self.own_at(h.sender, x)}
            found = self.judge("cover", h, c)
            if found[0] is not None:
                result[x] = ("void",) + found
                continue
            result[x] = ("stands", None, None, None)
            landed[x] = (c["own"],) + (self.counting(h, c["st"], c["own"]) if self.needs(h, c["st"]) else (None, None))
        self.cover, after = {}, {}                                                          # define.cover-falls
        for x, (own, who, keys) in landed.items():
            if who is None:
                self.cover[x] = ("unsigned", None, [])
                continue
            h, left, gave = hails[x], dict(keys), own                                       # gave: the own hail that gives the keys so far
            ref = h.ref                                                                     # a cut keeps a hail by its reference
            for r in standing:                                                              # each governing hail that lands after it, in order
                at = r.at
                if at < x:
                    continue
                if at not in after:
                    after[at] = (self.revoked(at + 1), self.falls(at + 1))
                revoked, gone = after[at]
                last = None
                for s in self.stood:                                                        # the sender's standing hail before it, the fallen taken out
                    if s.sender == h.sender and s.at < x and s.at not in gone:
                        last = s
                still = self.counting(h, self.before[x].doc, last)[1]
                taken = [k for k in left if k in revoked and ref not in revoked[k][0]]
                left = {k: text for k, text in left.items() if k in still and k not in taken}
                if not left:                                                                # its revocation took one itself, or the own hail fell there
                    result[x] = ("void", next(iter(self.r["define"]["cover-falls"]["codes"])), "cover-falls",
                                   r if any(revoked[k][1] is r for k in taken) else gave)
                    self.fell_at[x] = at                                                        # from this governing hail on it stands no more
                    break
                gave = last
            else:
                self.cover[x] = ("signed" if who == h.sender else "vouched", who, sorted(left.values()))
        # ---- pass redactions: every REDACTION that the rule cover let stand where it landed ----
        assert set(self.r["pass"]["redactions"]["reads"]) == {"governance", "self", "hails"}, "the pass redactions reads what the three passes before it found"
        self.redactions, taken, self.judged_by = [], set(), {}                              # (where the REDACTION landed, what it takes)
        took = self.r["define"]["redaction-does"]["code"]
        for x in sorted(landed):
            h = hails[x]
            if h.marker != "REDACTION":
                continue
            found = self.judge("redaction", h, {"st": self.before[x].doc, "x": x, "taken": taken})
            self.judged_by[x] = ["redaction"]
            del landed[x]                                                                   # no hail of the passes after this one
            if found[0] is not None:
                result[x] = ("void",) + found
                self.cover.pop(x, None)
                continue
            what = self.takes(h, x)
            taken.add(what)
            self.redactions.append((x, what))
            t = what[1] if what[0] == "hail" else None
            if t in landed and (t not in self.fell_at or self.fell_at[t] > x):              # it stood until here: from here on it is as a hail that has fallen
                result[t] = ("void", took, "redaction-does", h)
                self.fell_at[t] = x
                self.cover.pop(t, None)
        for x in range(1, min(self.stop, n)):                                               # define.tombstone: it counts where a REDACTION that stands names it
            tomb = hails[x].tomb
            if tomb is not None and x not in self.spent:
                by = next((hails[at] for at, what in self.redactions if what == ("hail", x) and hails[at].ref == tomb["by"]), None)
                result[x] = ("void", took, "tombstone", by) if by is not None else ("void", self.r["define"]["tombstone"]["code"], "tombstone", None)
        first_at = {}
        for x, h in enumerate(hails):
            first_at.setdefault(h.path, x)

        def allowed(at, row, data):
            """define.never-changes: a file may become its tombstone, and a picture may go, where a REDACTION that stands by then names it."""
            if row["what"] == "changed" and row["path"] in first_at:
                x, tomb = first_at[row["path"]], tombstone(data.decode("utf-8", "replace").split("\n"), self.body.env)
                return tomb is not None and "%s %s" % (tomb["id"], tomb["original"]) == hails[x].ref and tomb["after"] == hails[x].after and any(
                    what == ("hail", x) and hails[y].ref == tomb["by"] and self.commit_of[y] <= at for y, what in self.redactions)
            return row["what"] == "taken away" and any(what[0] == "picture" and what[1].split(" ")[0] == row["path"] and self.commit_of[y] <= at
                                                       for y, what in self.redactions)
        self.changed = [row for at, row, data in changes if not allowed(at, row, data)]
        # ---- pass matters: every hail that the rule cover let stand, where it lands, against the matters that are there ----
        assert set(self.r["pass"]["matters"]["reads"]) == {"governance", "self", "hails", "redactions"}, "the pass matters reads what the four passes before it found"
        self.counts, self.record_id = {}, first.sha
        for x in sorted(landed):
            found = self.judge("matter", hails[x], {"st": self.before[x].doc, "m": self.matters_at(x)})
            self.counts[x] = found[0] is None
            if found[0] is not None:                                                            # void where it landed, whatever fell later
                result[x] = ("void",) + found
                self.cover.pop(x, None)
        self.matters = self.matters_at(n)
        # ---- pass asks: every hail that the rule matter let stand, where it lands, against the asks that are there ----
        assert set(self.r["pass"]["asks"]["reads"]) == {"governance", "self", "hails", "redactions", "matters"}, "the pass asks reads what the five passes before it found"
        self.acounts, self.turn = {}, self.turns()                                           # judged_by holds the REDACTIONs already
        self.apass = [x for x in sorted(landed) if self.counts[x]]
        for turn in sorted({(self.commit_of[x], self.turn[x]) for x in self.apass}):               # define.turns: commit by commit, turn by turn
            for x, (found, rules) in self.ask_turn([x for x in self.apass if (self.commit_of[x], self.turn[x]) == turn]).items():
                self.judged_by[x] = rules
                if found[0] is not None:                                                        # void where it landed, whatever fell later
                    result[x] = ("void",) + found
                    self.cover.pop(x, None)
        self.asks_end = self.asks_at(n)                                                     # (the method asks is the rule matter's)
        # ---- what replay gives ----
        st = self.head.doc
        out = {"verdict": "read", "record-id": first.sha, "head": self.head.id, "hails": [], "own": {}, "keys": [], "matters": [], "asks": [], "stops": [], "away": False, "owed": [],
               "sessions": [], "usage": [], "submissions": [], "merge": self.merge, "changed": self.changed,
               "redactions": [{"id": hails[x].id, "sha256": hails[x].sha, "takes": hails[what[1]].ref if what[0] == "hail" else what[1]} for x, what in self.redactions]}
        out["profiles"] = {subject: ref for subject, ref in sorted(self.asks_end["pf"].items())     # define.profile-does: of those who are of the record at the head
                           if (subject[7:] in st.get("people", {}) if subject.startswith("person.") else subject in st.get("teams", {}))}
        for x, h in enumerate(hails):
            if x in result:
                r = result[x]
                kind, who, keys = self.cover.get(x, (None, None, None))
                out["hails"].append({"id": h.id, "path": None if h.id else h.path, "sha256": h.sha, "marker": h.marker, "result": r[0], "code": r[1],
                                     "fact": r[2], "by": r[3].id if r[3] else None, "cover": kind, "signer": who, "keys": keys, "rules": self.judged_by.get(x, [])})
        for who, h in sorted(self.own.items()):
            if who[7:] in st.get("people", {}):
                out["own"][who[7:]] = h.id
        for holder in ["person." + name for name in st.get("people", {})] + list(st.get("bots", {})):
            for k, (ns, text) in self.active(holder, st, self.own.get(holder)).items():
                out["keys"].append({"holder": holder, "public": text, "namespaces": [x for x in NS if x in ns]})
        out["keys"].sort(key=lambda r: (r["holder"], r["public"]))
        for x in self.matters.values():
            out["matters"].append({k: x[k] for k in ("id", "sha256", "name", "title", "team", "parent", "serves", "tags", "status")})
        for ref in sorted(self.asks_end["a"], key=self.place.get):                             # in the order of landing, whatever the turns
            x = self.asks_end["a"][ref]
            used = self.asks_end["d"].get(x["decision"], {})
            out["asks"].append(dict({k: x[k] for k in ("id", "sha256", "state", "decision", "taker")}, claim=used.get("claim"), lapsed=bool(used.get("lapsed"))))
        out["stops"], out["away"], out["owed"] = self.stops_in_force(self.asks_end), self.asks_end["away"], self.owed(self.asks_end, st)
        out["sessions"], out["usage"] = self.sessions_out(self.asks_end), self.usage_out(self.asks_end)
        out["submissions"] = self.submissions_out(self.asks_end)
        return out

    def sessions_out(self, s):
        """define.replay-result: the running sessions in the order in which they started, each with the matters it holds as it took them."""
        rows = [(x["p"], {"bot": bot, "session": sid, "id": x["id"], "sha256": x["sha256"], "holds": sorted(x["holds"], key=x["holds"].get)})
                for bot, run in s["run"].items() for sid, x in run.items()]
        return [row for _, row in sorted(rows, key=lambda r: r[0])]

    def usage_out(self, s):
        """define.usage-adds: the checkpoints that count, in the order of landing, each with what it adds, model by model and counter by
        counter, and with its marks. What each adds is worked out by commits and turns, not as the files landed: no two running totals
        of one session are of one turn (define.close-tie)."""
        rows, before, modes = {}, {}, {}
        live = [x for x in s["u"].values() if not x["withdrawn"]]
        for x in live:
            modes.setdefault((x["bot"], x["session"]), set()).add(x["doc"]["usage"]["mode"])
        for x in sorted(live, key=lambda x: (self.commit_of[x["p"]], self.turn[x["p"]], x["p"])):
            key, mode, marks, adds = (x["bot"], x["session"]), x["doc"]["usage"]["mode"], [], {}
            for model in sorted(x["doc"]["models"]):
                adds[model] = {}
                for counter in sorted(x["doc"]["models"][model]):
                    now = x["doc"]["models"][model][counter]
                    was = before.get(key, {}).get((model, counter), 0) if mode == "cumulative" else 0
                    if now < was and "counter-reset" not in marks:
                        marks.append("counter-reset")
                    adds[model][counter] = now - was if now >= was else now
                    if mode == "cumulative":
                        before.setdefault(key, {})[(model, counter)] = now
            if len(modes[key]) > 1:
                marks.insert(0, "mode-mix")
            rows[x["p"]] = {"id": x["id"], "sha256": x["sha256"], "bot": x["bot"], "session": x["session"], "by": x["by"], "mode": mode,
                            "matter": x["matter"], "re": x["re"], "at": x["doc"]["usage"].get("window-end", x["at"]), "adds": adds, "marks": marks}
        return [rows[p] for p in sorted(rows)]


if __name__ == "__main__":
    import json
    R = Record(str(HERE.parent.parent / "spec"), sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(R.replay(sys.argv[1]), indent=1))
