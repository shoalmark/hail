"""The reference check of the tree of a record: the fifth part of rules-1.toml.

A check is given the record at one head, replayed by record.py, and the tree at that head: what the commits of the record put under
events, and what a case states beside it (tree.toml). The check of a filing is given the commits that would follow (filing.toml)
and who brings them. record.py reads nothing of this module. It is a reference for the cases and binds nobody: the cases bind.
"""
import hashlib
import pathlib
import re
import tomllib

from hailspec.parts import tree_part
from hailspec.record import GOV, MATTER_KEYS, OWN, Hail, Halt, Record, is_host, is_owner, one, own_doc, paths_of, roots, tombstone
from hailspec.sig import key_of

MAGIC = {"png": bytes.fromhex("89504e470d0a1a0a"), "jpg": bytes.fromhex("ffd8ff")}
PICTURE = re.compile("events/assets/([0-9a-f]{64})[.](png|jpg)")
CHECKPOINT = re.compile("hail[.]toml|profiles/(?:people|teams)/[^/]+[.]toml")
ORDER = ("filing-one-parent", "filing-regular", "filing-places", "filing-adds", "filing-reads", "filing-paths", "filing-once", "filing-named-in-after",
         "filing-names", "filing-pictures", "filing-by", "filing-covered", "filing-sources", "filing-checkpoints")
SOURCES = ("source-listed", "source-hail", "source-commit", "source-ancestry", "source-path", "source-change-path", "source-hash", "source-text", "source-range",
           "source-label")
COMMIT, AT, LINES = "(?:[0-9a-f]{40}|[0-9a-f]{64})", "(?P<repo>[^:@ ]+):(?P<path>.+)@", ":(?P<first>[0-9]+)-(?P<last>[0-9]+)"
FORMS = {"hail": "hail:(?P<ref>.+)", "asset": "asset:(?P<repo>[^:]+):(?P<path>.+) sha256 (?P<sha>[0-9a-f]{64})",
         "commit": "(?P<repo>[^:@ ]+)@(?P<c>%s)" % COMMIT, "change": "(?P<repo>[^:@ ]+)@(?P<a>%s)[.][.](?P<b>%s)" % (COMMIT, COMMIT),
         "file-change": AT + "(?P<a>%s)[.][.](?P<b>%s)" % (COMMIT, COMMIT), "file": AT + "(?P<c>%s) sha256 (?P<sha>[0-9a-f]{64})" % COMMIT,
         "range": AT + "(?P<c>%s)" % COMMIT + LINES, "labeled-range": AT + "(?P<c>%s)" % COMMIT + LINES + " (?P<label>[^ ]+)"}
sha = lambda data: hashlib.sha256(data).hexdigest()


def body_of(h, env):
    """define.checkpoints: the body of a hail: its lines after the line of sources and before its closing line. A hail of which a
    checkpoint is made carries no source (the rules of one hail)."""
    lines = h.data.decode("utf-8").split("\n")
    end = lines.index(env.plain["end"], 1)
    s = next(i for i in range(1, end) if lines[i].startswith("sources:"))
    return ("\n".join(lines[s + 1:end]) + "\n").encode("utf-8")


class Tree:
    def __init__(self, spec_dir, assigned, held=None):
        self.R, self.k = Record(spec_dir, assigned, held), tree_part(spec_dir)
        assert tuple(row["fact"] for row in self.k["check"]["filing"]["holds"]) == ORDER, "the facts of the check filing, in the order of the file"
        assert tuple(row["fact"] for row in self.k["check"]["sources"]["holds"]) == SOURCES, "the facts of the check sources, in the order of the file"
        self.who = {row["fact"] for r in self.R.rules.values() for n in ("governance", "self", "cover", "redaction")
                    for row in r["rule"][n]["holds"]} | {"profile-by"}

    def replay(self, d, rec):
        try:
            return self.R.read(d, rec)
        except Halt as h:
            return {"verdict": "halt", "halt": h.args[0]}

    def cause(self, out):
        """Why the reading of a record did not reach its head: the code of the halt or of the stop; None where it did."""
        if out["verdict"] == "halt":
            return out["halt"]
        if out["merge"] is not None:
            return self.R.r["define"]["merge-in-a-record"]["code"]
        return next((h["code"] for h in out["hails"] if h["fact"] == "later-version"), None)

    def ask(self, case_dir):
        d = pathlib.Path(case_dir)
        load = lambda n: tomllib.loads((d / n).read_text(encoding="utf-8"))
        rec, ask = load("record.toml"), load("ask.toml")
        self.entry = lambda e: {"kind": e.get("kind", "file"), "data": (d / e["file"]).read_bytes() if "file" in e else None}
        tree = {f["path"]: self.entry(f) for f in load("tree.toml").get("file", [])}
        for commit in rec.get("commit", []):                                      # and what the commits of the record put under events
            for e in commit.get("adds", []) + commit.get("changes", []):
                tree[e["path"]] = self.entry(e)
            for e in commit.get("removes", []):
                tree.pop(e["path"], None)
        out = self.replay(d, rec)
        if self.cause(out) is not None:                                           # the state at the head is not known
            return {"verdict": "not-judged", "code": self.cause(out)}
        if ask["check"] == "checkpoints":
            for row in self.k["check"]["checkpoints"]["holds"]:
                if not getattr(self, "f_" + row["fact"].replace("-", "_"))(out, tree):
                    return {"verdict": "refused", "check": "checkpoints", "fact": row["fact"], "code": row["code"]}
            return {"verdict": "allowed"}
        if ask["check"] == "sources":
            return self.sources(ask["hail"], load("repos.toml"))
        filing = load("filing.toml")
        for commit in filing.get("commit", []):                                   # each against the record as it stands with the commits before it
            found, rec, tree = self.commit(d, rec, tree, commit, filing["by"])
            if found is not None:
                return found
        return {"verdict": "allowed"}

    # ---- the checkpoints: out is what replay gave, and self.R is as that replay left it ----
    def wanted(self, out):
        """define.checkpoints: path -> the bytes that replay gives."""
        R, env = self.R, self.R.body.env
        text = body_of(R.head, env)
        for name in sorted(R.head.doc.get("people", {}), key=lambda n: n.encode("utf-8")):
            own = R.own.get("person." + name)
            text += b"\n" + body_of(own, env) if own is not None else b""
        want = {"hail.toml": text}
        for subject, ref in out["profiles"].items():
            folder, name = ("people", subject[7:]) if subject.startswith("person.") else ("teams", subject)
            want["profiles/%s/%s.toml" % (folder, name)] = body_of(R.hails[R.place[ref]], env)
        return want

    def f_checkpoint_governance(self, out, tree):
        e = tree.get("hail.toml")
        return e is not None and e["kind"] == "file" and e["data"] == self.wanted(out)["hail.toml"]

    def f_checkpoint_profiles(self, out, tree):
        want = {p: v for p, v in self.wanted(out).items() if p != "hail.toml"}
        have = {p: e for p, e in tree.items() if p.startswith("profiles/")}
        return set(have) == set(want) and all(e["kind"] == "file" and e["data"] == want[p] for p, e in have.items())

    # ---- a filing: one commit, against the record and the tree as they stand with the commits before it ----
    def commit(self, d, rec, tree, commit, by):
        """(the answer where the commit breaks a fact or is not judged, else None; the record and the tree with the commit)."""
        R, env = self.R, self.R.body.env
        code = {row["fact"]: row["code"] for row in self.k["check"]["filing"]["holds"]}
        no = lambda fact: ({"verdict": "refused", "check": "filing", "fact": fact, "code": code[fact]}, rec, tree)
        adds, changes, removes = (commit.get(k, []) for k in ("adds", "changes", "removes"))
        under = lambda rows: [e for e in rows if e["path"].startswith("events/")]
        before = rec["commit"][-1].get("id") if rec.get("commit") else None      # the head, or the commit of the filing before this one
        if commit.get("parents", 1) != 1 or commit.get("parent", before) != before:
            return no("filing-one-parent")
        if any(e.get("kind", "file") != "file" for e in adds + changes):
            return no("filing-regular")
        if any(not (e["path"].startswith("events/") or CHECKPOINT.fullmatch(e["path"])) for e in adds + changes + removes):
            return no("filing-places")
        self.replay(d, rec)                                                       # the record before this commit
        st, matters = R.head.doc, R.matters
        new = sorted(((e, (d / e["file"]).read_bytes()) for e in under(adds) if not e["path"].startswith("events/assets/")), key=lambda row: row[0]["path"].encode("utf-8"))
        alone = [Hail(e["path"], data, R) for e, data in new]                     # each file read as one hail, at the path it is brought to
        for h in alone:                                                           # a file that this reader cannot read: no fault is made of it
            if h.verdict == "not-judged":
                return {"verdict": "not-judged", "code": h.code}, rec, tree
        events = lambda rows: [{k: v for k, v in e.items() if k != "kind"} for e in under(rows)]
        rec2 = dict(rec, commit=rec.get("commit", []) + [{"id": commit.get("id"), "adds": events(adds), "changes": events(changes), "removes": events(removes)}])
        tree2 = dict(tree)
        for e in adds + changes:
            tree2[e["path"]] = self.entry(e)
        for e in removes:
            tree2.pop(e["path"], None)
        after = self.replay(d, rec2)                                              # the record with this commit; self.R is as this replay left it
        took = after.get("redactions", [])
        if any(e["path"] in tree for e in under(adds)):
            return no("filing-adds")
        for e in under(changes):                                                  # a file may become its tombstone, and nothing else
            was = tree.get(e["path"])
            tomb = tombstone((d / e["file"]).read_bytes().decode("utf-8", "replace").split("\n"), env)
            hail = next((x for x in R.hails if x.path == e["path"]), None)             # the hail that first landed at that path
            if (was is None or tomb is None or hail is None or tomb["original"] != sha(was["data"]) or tomb["after"] != hail.after      # the REDACTION names id and hash
                    or not any("%s %s" % (row["id"], row["sha256"]) == tomb["by"] and row["takes"] == "%s %s" % (tomb["id"], tomb["original"]) for row in took)):
                return no("filing-adds")
        for e in under(removes):                                                  # a picture may go, and nothing else
            if not any(row["takes"].split(" ")[0] == e["path"] for row in took):       # a REDACTION takes a hail by its id and a picture by its path
                return no("filing-adds")
        for (e, data), h in zip(new, alone):
            if R.body.read(data)["verdict"] != "pass":
                return no("filing-reads")
            right = h if h.verdict == "pass" else Hail(paths_of(h.said, h.id)[0], data, R)
            if any(b is None for b in right.blocks):
                return no("filing-reads")
        at = {h.path: x for x, h in enumerate(R.hails)}                           # where each file of the record with this commit landed
        mine = [R.hails[at[e["path"]]] for e, data in new]
        for h in mine:
            depth = R.before[h.at].doc["record"]["date-depth"]
            if h.path != paths_of(h.said, h.id)[0 if depth == "day" else 1]:
                return no("filing-paths")
        if any(h.at in R.spent for h in mine):
            return no("filing-once")
        anc = {h.at: R.ancestors(h) for h in mine}
        for a in mine:
            for b in mine:
                if a.at < b.at and (self.leans(a, b) or self.leans(b, a)) and a.ref not in anc[b.at]:      # the later names the earlier, or neither does
                    return no("filing-named-in-after")
        for h in mine:                                                            # define.filing-names: after is not none, and every reference names a file
            matter = [m for m in (R.local(v) for v in h.head.get("matter", []) + [v for v in h.head.get("matter-parent", []) if v != "none"]
                                  + h.head.get("matter-serves", [])) if m is not None]
            if h.after == ["none"] or any(v not in R.place or R.place[v] >= h.at for v in [v for v in h.after + h.re if v != "none"] + h.sup + matter):   # landed before it
                return no("filing-names")
        named = {}                                                                # a picture's path -> the senders of the PROFILEs that stand and name it
        stands = {(row["id"], row["sha256"]) for row in after["hails"] if row["result"] == "stands"}
        for h in R.hails:                                                         # the PROFILEs of the record and of the filing so far
            if h.marker == "PROFILE" and (h.id, h.sha) in stands:
                for t in [h.doc] + list(h.doc.get("bots", {}).values()):
                    if "picture" in t:
                        named.setdefault(t["picture"]["path"], set()).add(h.sender)       # the hash beside it is the hash in the path (the rules of a body)
        for e in under(adds):
            if e["path"].startswith("events/assets/"):
                data, m = (d / e["file"]).read_bytes(), PICTURE.fullmatch(e["path"])
                if (m is None or sha(data) != m.group(1) or not data.startswith(MAGIC[m.group(2)]) or len(data) > self.k["limit"]["picture"]["max"]
                        or e["path"] not in named or any(row["takes"].split(" ")[0] == e["path"] for row in took)):
                    return no("filing-pictures")
        pictures = [named[e["path"]] for e in under(adds) if e["path"].startswith("events/assets/")]
        if not self.brings(by, mine, st, matters, pictures, bool(under(changes) or under(removes)) or not (mine or pictures)):
            return no("filing-by")
        rows = {(row["id"], row["sha256"]): row for row in after["hails"]}
        if any(rows[(h.id, h.sha)]["fact"] in self.who for h in mine):            # void by a fact of a rule that asks who sends and who signs
            return no("filing-covered")
        for h in mine:                                                            # define.filing-sources: the first fact of the check sources, and no other
            if any(not self.listed(form, m, R.before[h.at].doc) for form, m in self.sources_of(h)):
                return no("filing-sources")
        if not (self.f_checkpoint_governance(after, tree2) and self.f_checkpoint_profiles(after, tree2)):
            return no("filing-checkpoints")
        return None, rec2, tree2

    # ---- the sources of one hail ----
    def sources_of(self, h):
        """The sources of a hail that passes its own reading: (the form, its parts), in their order."""
        lines = h.data.decode("utf-8").split("\n")
        s = next(i for i in range(1, len(lines)) if lines[i].startswith("sources:"))
        out = []
        for k in range(1, int(lines[s][len("sources: "):]) + 1):
            value = lines[s + k][len("[src#%d] " % k):]
            form = next(name for name, p in self.R.body.env.sources if p.fullmatch(value))
            out.append((form, re.fullmatch(FORMS[form], value)))
        return out

    def listed(self, form, m, st):
        """define.source-listed"""
        return form == "hail" or m["repo"] in st.get("attachments" if form == "asset" else "repositories", {})

    def sources(self, an_id, held):
        R = self.R
        x = next(i for i, h in enumerate(R.hails) if h.id == an_id)               # the file that holds the id lands first
        h, code = R.hails[x], {row["fact"]: row["code"] for row in self.k["check"]["sources"]["holds"]}
        repos = {r["name"]: r for r in held.get("repository", [])}
        absent = False                                                            # a source that could not be asked: no fault, and never allowed
        for k, (form, m) in enumerate(self.sources_of(h), 1):
            found = self.source(form, m, R.before[x].doc, x, repos)
            if found == "absent":
                absent = True
            elif found is not None:
                return {"verdict": "refused", "check": "sources", "fact": found, "code": code[found], "source": k}
        return {"verdict": "not-judged", "code": "h-source-unavailable"} if absent else {"verdict": "allowed"}

    def source(self, form, m, st, x, repos):
        """The first fact that one source breaks; "absent" where the reader does not hold what it names; None where it holds every fact."""
        if not self.listed(form, m, st):
            return "source-listed"
        if form == "asset":                                                       # nothing else is asked of a store: no path, no byte
            return None
        if form == "hail":
            return "source-hail" if self.R.place.get(m["ref"], x) >= x else None
        repo = repos.get(m["repo"])
        if repo is None:
            return "absent"
        commits = {c["id"]: c for c in repo.get("commit", [])}
        named = [m["a"], m["b"]] if form in ("change", "file-change") else [m["c"]]
        if any(c in {o["id"] for o in repo.get("object", [])} for c in named):
            return "source-commit"
        if any(c not in commits for c in named):
            return "absent"
        tree = lambda c: repo.get("tree", {}).get(commits[c].get("tree"), {})
        data = lambda e: bytes.fromhex(e["hex"]) if "hex" in e else e["text"].encode("utf-8")
        if form in ("change", "file-change"):
            seen, todo, lost = set(), [m["b"]], False
            while todo:
                c = todo.pop()
                if c not in seen:
                    seen.add(c)
                    lost = lost or c not in commits
                    todo += commits[c]["parents"] if c in commits else []
            if m["a"] not in seen:
                return "absent" if lost else "source-ancestry"
        if form in ("file", "range", "labeled-range"):
            e = tree(m["c"]).get(m["path"])
            if e is None or e["kind"] != "file":
                return "source-path"
        if form == "file-change":
            both = [e for e in (tree(m["a"]).get(m["path"]), tree(m["b"]).get(m["path"])) if e is not None]
            if not both or any(e["kind"] != "file" for e in both):
                return "source-change-path"
        if form == "file" and sha(data(e)) != m["sha"]:
            return "source-hash"
        if form in ("range", "labeled-range"):
            text = data(e)
            try:
                text.decode("utf-8")
            except UnicodeDecodeError:
                return "source-text"
            if b"\x00" in text:
                return "source-text"
            rows = text.split(b"\n")
            rows = rows[:-1] if rows[-1] == b"" else rows                         # bytes after the last line feed are one more line
            if int(m["last"]) > len(rows):                                        # the first is 1 or more and not after the last: the rules of one hail
                return "source-range"
            if form == "labeled-range" and m["label"].encode("utf-8") not in rows[int(m["first"]) - 1]:
                return "source-label"
        return None

    def leans(self, h, g):
        """define.filing-named-in-after: whether the hail h leans on the hail g of its commit. It does where g changes what the passes before
        the pass asks keep: a governing hail, an own hail, a REDACTION, a hail that opens or changes a matter. What h reads is not asked."""
        return g.marker in (GOV, OWN, "REDACTION") or any(k in g.head for k in MATTER_KEYS)

    def brings(self, by, mine, st, matters, pictures, other):
        """define.filing-by: whether the holder brings the commit, by the governing state before it: every hail; every picture, given as the
        senders of the PROFILEs that name it; and, where other is so, a commit that changes or takes away a path or brings no hail and no picture."""
        people, bots, teams = st.get("people", {}), st.get("bots", {}), st.get("teams", {})
        person, org = by.startswith("person."), st["record"]["kind"] == "org"
        if (by[7:] not in people) if person else (by not in bots):
            return False
        in_force = lambda g: "until" not in g or (g["until"] in matters and not matters[g["until"]]["closed"])
        files = lambda team: any(g.get("act") == "hail.file" and team in g.get("teams", []) and in_force(g) for g in bots[by].get("grants", []))   # define.filer: who holds it is listed
        of_org = lambda: any(files(t) for t, e in teams.items() if e.get("org") is True)

        def hails_of(s):
            if person:
                return s == by or bots.get(s, {}).get("answered-by") == by
            if not org:
                return s == by
            if s.startswith("person."):
                return of_org() if is_owner(st, s) else any(files(t) for t in people.get(s[7:], {}).get("teams", []))
            return files(s.split(".")[0])
        if not all(hails_of(h.sender) for h in mine) or not all(any(hails_of(s) for s in senders) for senders in pictures):
            return False
        return not other or ((is_owner(st, by) or is_host(st, by)) if person else (org and of_org()))
