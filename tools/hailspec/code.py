"""The reference check of what is read off a code repository: the fourth part of rules-1.toml.

A check is given the record at one head, replayed by record.py, and a code repository as a case states it (code.toml).
record.py reads nothing of this module. Like the replay it is a reference for the cases and binds nobody: the cases bind.
"""
import pathlib
import tomllib

from hailspec.parts import code_part
from hailspec.record import Halt, Record, full_of, is_owner, key_of, named, own_doc, roots

POINTER = ".hail-record.toml"


class Tables:
    """Unicode 13.0.0, from the three files beside Assigned.txt: which code points are assigned, the canonical decompositions and
    combining classes (for NFD), and the full case foldings (rows C and F)."""

    def __init__(self, assigned):
        d = pathlib.Path(assigned).parent
        self.assigned = {int(l, 16) for l in pathlib.Path(assigned).read_text(encoding="ascii").split()}
        self.decomp, self.ccc = {}, {}
        for line in (d / "UnicodeData.txt").read_text(encoding="utf-8").split("\n"):
            f = line.split(";")
            if len(f) < 6:
                continue
            cp = int(f[0], 16)
            if f[3] != "0":
                self.ccc[cp] = int(f[3])
            if f[5] and not f[5].startswith("<"):
                self.decomp[cp] = [int(x, 16) for x in f[5].split()]
        self.folding = {}
        for line in (d / "CaseFolding.txt").read_text(encoding="utf-8").split("\n"):
            f = [x.strip() for x in line.split("#")[0].split(";")]
            if len(f) >= 3 and f[1] in ("C", "F"):
                self.folding[int(f[0], 16)] = [int(x, 16) for x in f[2].split()]

    def nfd(self, cps):
        out = []
        for cp in cps:
            if 0xAC00 <= cp <= 0xD7A3:                                           # a Hangul syllable, by the algorithm of the standard
                s = cp - 0xAC00
                out += [0x1100 + s // 588, 0x1161 + (s % 588) // 28] + ([0x11A7 + s % 28] if s % 28 else [])
            elif cp in self.decomp:
                out += self.nfd(self.decomp[cp])
            else:
                out.append(cp)
        i = 0
        while i < len(out):                                                      # canonical ordering: a stable sort of every run of marks
            j = i
            while j < len(out) and self.ccc.get(out[j], 0):
                j += 1
            out[i:j] = sorted(out[i:j], key=lambda c: self.ccc[c])
            i = j + 1 if j == i else j
        return out

    def known(self, path):
        return all(ord(c) in self.assigned for c in path)

    def fold(self, path):
        """define.fold: NFD, the full case folding, NFD again. A code point that is not assigned has no row and stands for itself."""
        cps = self.nfd([ord(c) for c in path])
        cps = [y for c in cps for y in self.folding.get(c, [c])]
        return "".join(chr(c) for c in self.nfd(cps))


def segment_fits(pat, seg):
    """One segment of a pattern against one of a path: an asterisk takes any run of characters, the empty run too."""
    parts = pat.split("*")
    if len(parts) == 1:
        return pat == seg
    if not seg.startswith(parts[0]) or not seg.endswith(parts[-1]) or len(parts[0]) + len(parts[-1]) > len(seg):
        return False
    at = len(parts[0])
    for mid in parts[1:-1]:
        at = seg.find(mid, at, len(seg) - len(parts[-1]))
        if at < 0:
            return False
        at += len(mid)
    return True


def fits(pat, path):
    """define.pattern-fits, on what is folded already or, for a branch, on the bytes as they are."""
    def lay(p, s):
        if not p:
            return not s
        if p[0] == "**":
            return any(lay(p[1:], s[i:]) for i in range(len(s) + 1))
        return bool(s) and segment_fits(p[0], s[0]) and lay(p[1:], s[1:])
    return lay(pat.split("/"), path.split("/"))


class Code:
    def __init__(self, spec_dir, assigned, held=None):
        self.R = Record(spec_dir, assigned, held)
        self.k = code_part(spec_dir)
        self.u = Tables(assigned)

    def replay(self, case_dir, at=None):
        """The record of a case as replay reads it up to one of its commits (the last where none is named)."""
        rec = tomllib.loads((pathlib.Path(case_dir) / "record.toml").read_text(encoding="utf-8"))
        if at is not None:
            ids = [c["id"] for c in rec.get("commit", [])]
            rec = dict(rec, commit=rec["commit"][:ids.index(at) + 1])
        try:
            return self.R.read(pathlib.Path(case_dir), rec)
        except Halt as h:
            return {"verdict": "halt", "halt": h.args[0]}

    def ask(self, case_dir):
        """What a case asks: the check it names, held to the facts of that check in their order."""
        case_dir = pathlib.Path(case_dir)
        c = {"code": tomllib.loads((case_dir / "code.toml").read_text(encoding="utf-8")),
             "ask": tomllib.loads((case_dir / "ask.toml").read_text(encoding="utf-8"))}
        c["case"], c["out"] = case_dir, self.replay(case_dir, c["ask"].get("at"))
        c["commits"] = {x["id"]: x for x in c["code"].get("commit", [])}
        for row in self.k["check"]["repository"]["holds"]:
            if not getattr(self, "f_" + row["fact"].replace("-", "_"))(c):
                return {"verdict": "refused", "check": "repository", "fact": row["fact"], "code": row["code"]}
        if c["ask"]["check"] == "repository":
            return {"verdict": "allowed"}
        c["H"], c["views"] = c["code"]["head"], [self.view(case_dir, c["ask"].get("at"))]
        if c["ask"]["check"] == "push":                                          # define.holds-push, of a holder and the full name of a branch
            return {"verdict": "told", "holds": self.holds_push(c, c["views"][0], c["ask"]["who"], c["ask"]["branch"])}
        if c["ask"]["check"] == "tier":                                          # define.tier, of a head that somebody means to submit or has submitted
            c["W"] = c["ask"]["of"]
            return {"verdict": "told", "tier": self.tier(c, c["views"][0], c["ask"].get("matter"))}
        c["M"] = c["commits"][c["ask"]["to"]]
        for row in self.k["check"]["merge"]["holds"]:
            fact = getattr(self, "f_" + row["fact"].replace("-", "_"))
            if not all(fact(c, v) for v in list(c["views"])):
                return {"verdict": "refused", "check": "merge", "fact": row["fact"], "code": row["code"]}
        return {"verdict": "allowed"}

    def view(self, case_dir, at):
        """The record as replay reads it up to one commit: what the facts of the check merge read of it."""
        out, R = self.replay(case_dir, at), self.R
        if out["verdict"] != "read":                                             # nothing of the record is judged there: no view
            return None
        stood = {(h["id"], h["sha256"]) for h in out["hails"] if h["result"] == "stands"}
        return {"out": out, "st": R.head.doc, "s": R.asks_end, "m": R.matters, "hails": R.hails, "place": R.place, "stood": stood, "at": at, "own": dict(R.own), "commit_of": list(R.commit_of), "turn": list(R.turn)}

    # ---- the check repository ----
    def tree(self, c, commit):
        return c["code"].get("tree", {}).get(c["commits"][commit]["tree"], {})

    def f_record_whole(self, c):
        return c["out"]["verdict"] == "read" and self.R.stop == len(self.R.hails)

    def f_default_known(self, c):
        return bool(c["code"].get("default-branch")) and c["code"].get("head") in c["commits"]

    def f_pointer_file(self, c):
        return self.tree(c, c["code"]["head"]).get(POINTER, {}).get("kind") == "file"

    def f_pointer_alone(self, c):
        tops = {p.split("/")[0] for p in self.tree(c, c["code"]["head"])} - {POINTER}
        return not any(self.u.fold(p) == self.u.fold(POINTER) for p in tops)

    def f_pointer_form(self, c):
        b, text = self.R.body, self.tree(c, c["code"]["head"])[POINTER].get("text")
        lines = text.split("\n") if isinstance(text, str) else [chr(0)]
        lines = lines[:-1] if lines[-1] == "" else lines                         # the line feed that ends the file ends its last line
        doc = None if any(b.env.barred(line) for line in lines) else b.parse(lines)      # define.body-toml, as a governing body is read
        g = doc.get("governance") if isinstance(doc, dict) else None
        c["pointer"] = g
        hexes = lambda s: isinstance(s, str) and len(s) == 64 and all(ch in "0123456789abcdef" for ch in s)
        return (isinstance(doc, dict) and list(doc) == ["governance"] and isinstance(g, dict) and sorted(g) == ["record", "record-id", "root-keys"]
                and isinstance(g["record"], str) and g["record"] != "" and hexes(g["record-id"])
                and isinstance(g["root-keys"], list) and g["root-keys"] != []
                and all(isinstance(k, str) and b.pat["public-key"].fullmatch(k) is not None and b.key(k) is not None for k in g["root-keys"])
                and len({key_of(k) for k in g["root-keys"]}) == len(g["root-keys"]))

    def f_pointer_record(self, c):
        pinned = next((g for g in self.R.standing if named(g.doc)), None)        # define.pin: the first governing hail that stands and names root keys
        return (c["pointer"]["record-id"] == self.R.hails[0].sha and pinned is not None
                and {full_of(t) for t in c["pointer"]["root-keys"]} == {full_of(t) for t in roots(pinned.doc)})      # as a pin: the same keys, in any order

    def f_pointer_place(self, c):
        return bool(self.R.places(self.R.head.doc, c["code"].get("name")))

    # ---- the change of a move, and its tier ----
    def ancestors(self, c, cid):
        seen, todo = set(), [cid]
        while todo:
            x = todo.pop()
            if x not in seen and x in c["commits"]:
                seen.add(x)
                todo += c["commits"][x]["parents"]
        return seen

    def whole(self, c, cid):
        """define.change: whether the check is given the commit and every commit that it holds: no parent is missing."""
        return cid in c["commits"] and all(p in c["commits"] for x in self.ancestors(c, cid) for p in c["commits"][x]["parents"])

    def change(self, c):
        """define.change: the commits that W holds and H does not."""
        return self.ancestors(c, c["W"]) - self.ancestors(c, c["H"])

    def merge_bases(self, c):
        both = self.ancestors(c, c["W"]) & self.ancestors(c, c["H"])
        return {x for x in both if not any(x in self.ancestors(c, y) for y in both - {x})}

    def touched(self, c):
        """define.change: every path that a commit of the change adds, takes away or changes against a parent of it. What differs between a
        merge base and W is among them: the change holds every commit between the two."""
        tree = lambda cid: self.tree(c, cid) if cid is not None else {}           # a commit without a parent adds every path it holds
        diff = lambda a, b: {p for p in set(a) | set(b) if a.get(p) != b.get(p)}
        out = set()
        for cid in self.change(c):
            for parent in c["commits"][cid]["parents"] or [None]:
                out |= diff(tree(parent), tree(cid))
        return out

    def critical_paths(self, st, name):
        pats = [POINTER, ".githooks/**", ".github/**", "skills/**"]
        for kind in st.get("kinds", {}).values():
            pats += [sk["path"] + "/**" for sk in kind.get("skills", []) if sk["repo"] == name]      # two asterisks take no segment too: the path of the folder itself fits
            pats += [kind["definition"]["path"]] if kind.get("definition", {}).get("repo") == name else []
        pats += st["record"].get("critical-paths", [])                            # patterns alone, for every repository of the record
        for team in st.get("teams", {}).values():
            for g in team.get("critical-paths", []):
                pats += [g] if isinstance(g, str) and name in team.get("places", []) else [g["path"]] if not isinstance(g, str) and g["repo"] == name else []
        return pats

    def tier(self, c, v, matter):
        """define.tier."""
        if not (self.whole(c, c["W"]) and self.whole(c, c["H"])):                 # the change cannot be read
            return "critical"
        paths = self.touched(c)
        if any(not self.u.known(p) for p in paths):
            return "critical"
        pats = [self.u.fold(p) for p in self.critical_paths(v["st"], c["code"]["name"])]
        if any(fits(pat, self.u.fold(p)) for p in paths for pat in pats) or len(self.merge_bases(c)) != 1:
            return "critical"
        if any(t == "Tier: critical" for cid in self.change(c) for t in c["commits"][cid].get("trailers", [])):
            return "critical"
        matter = self.R.local(matter) if matter else None                        # define.matter-known: the id of this record before the reference, or the reference alone
        tagged = any("security" in m["tags"] for m in v["out"].get("matters", []) if "%s %s" % (m["id"], m["sha256"]) == matter)
        return "critical" if tagged else "standard"

    # ---- whom a commit is tied to ----
    def holders(self, v):
        st = v["st"]
        return {**{"person." + n: p for n, p in st.get("people", {}).items()}, **st.get("bots", {})}

    def keys_of_record(self, v):
        """Every key that the record gives a holder at the head asked, active or ended: key -> holder."""
        out = {key_of(row["public"]): row["holder"] for row in v["out"].get("keys", [])}
        for table in ("revoked-keys", "retired-keys"):
            for e in v["st"].get(table, {}).values():
                if "public" in e and "holder" in e:
                    out.setdefault(key_of(e["public"]), e["holder"])
        for who, own in v["own"].items():                                        # the own hail of a person that stands, whether or not the person is still of the record
            for table in ("keys", "retired-keys"):
                for e in own_doc(own).get(table, {}).values():
                    out.setdefault(key_of(e["public"]), who)
        return out

    def whose(self, v, identity):
        """The holders that the governing state gives an identity: who lists it, and whom the table of retired identities names for it."""
        out = {h for h, e in self.holders(v).items() if identity in e.get("identities", [])}
        e = v["st"].get("retired-identities", {}).get(identity, {})
        return out | ({e["bot"]} if "bot" in e else set()) | ({e["person"]} if "person" in e else set())

    def tied(self, c, v, cid):
        """define.commit-tied: the holders a commit is tied to, by its signer and by the identities it states."""
        x, out = c["commits"][cid], set()
        if x.get("signed-by"):                                                   # the fact merge-commits-tied has refused a signature that does not verify
            out |= {self.keys_of_record(v).get(key_of(x["signed-by"]))} - {None}
        return out | self.whose(v, x["author"]) | self.whose(v, x["committer"])

    # ---- who may push ----
    def holds_push(self, c, v, who, ref):
        """define.holds-push: whether who holds forge.push for the branch of the full name ref, at the head of the record that is given."""
        st, name, default = v["st"], c["code"]["name"], c["code"]["default-branch"]
        if not ref.startswith("refs/heads/"):
            return False
        branch = ref[len("refs/heads/"):]
        if self.u.fold(branch) == self.u.fold(default):
            return False
        if who.startswith("person."):
            p = st.get("people", {}).get(who[7:], {})
            return is_owner(st, who) or bool(set(p.get("teams", [])) & self.R.places(st, name))      # a person of an organisation's record is an owner or a member
        return any(self.in_force(v, g) and any(fits(pat, branch) for pat in g.get("branches", [])) for g in self.R.forge_grants(st, who, "forge.push", name))

    def in_force(self, v, g):
        """define.grant-in-force, at the head asked: as for a hail that would land there next."""
        return "until" not in g or (g["until"] in v["m"] and not v["m"][g["until"]]["closed"])

    # ---- the check merge ----
    def trailers(self, c, name):
        return [t[len(name) + 2:] for t in c["M"].get("trailers", []) if t.startswith(name + ": ")]

    def claim(self, c, v):
        """The claim that the merge names, its verdict and its submission as they are at the head asked. The claim stays the merge claim
        whatever falls after it (define.merge-claim); a verdict or a submission that has fallen is there no more."""
        ref = self.trailers(c, "Hail-Merge")[0]
        claim = v["s"]["mc"][ref]
        return ref, claim, v["s"]["von"].get(claim["verdict"]), v["s"]["sub"].get(claim["sub"])

    def f_merge_parents(self, c, v):
        p = c["M"]["parents"]
        if len(p) != 2 or p[0] != c["H"] or p[1] == c["H"]:
            return False
        c["W"] = p[1]
        return self.whole(c, c["W"]) and c["H"] in self.ancestors(c, c["W"])      # H is held by W, so what H holds is given with it

    def f_merge_tree(self, c, v):
        return self.tree(c, c["ask"]["to"]) == self.tree(c, c["W"])

    def f_merge_trailers(self, c, v):
        mine = [t for t in c["M"].get("trailers", []) if t.startswith("Hail-")]
        hexes = lambda s: len(s) == 64 and all(ch in "0123456789abcdef" for ch in s)
        one = all(len(self.trailers(c, n)) == 1 for n in ("Hail-Record", "Hail-Merge", "Hail-Head")) and len(mine) == 3
        if not one:
            return False
        ref = self.trailers(c, "Hail-Merge")[0].split(" ")
        return (len(ref) == 2 and bool(self.R.body.env.pat["id"].fullmatch(ref[0])) and hexes(ref[1])
                and self.trailers(c, "Hail-Head")[0] != "" and " " not in self.trailers(c, "Hail-Head")[0]
                and self.trailers(c, "Hail-Record")[0] == c["pointer"]["record-id"])     # 64 lower-case hex digits, as the pointer file holds them

    def f_merge_head(self, c, v):
        ids = [x["id"] for x in tomllib.loads((c["case"] / "record.toml").read_text(encoding="utf-8")).get("commit", [])]
        given = ids if c["ask"].get("at") is None else ids[:ids.index(c["ask"]["at"]) + 1]
        named_head = self.trailers(c, "Hail-Head")[0]
        if named_head not in given:
            return False
        head = self.view(c["case"], named_head)                                  # the head asked; a guard asks at the head it is given too
        if head is None:                                                         # define.merge-head: the record does not read at the commit named
            return False
        c["views"][:] = [head] + ([v] if c["ask"].get("asked") == "guard" and named_head != given[-1] else [])
        return True

    def f_merge_claim_named(self, c, v):
        """The merge claims that replay keeps at the head asked are those that stand there: a claim that has fallen is none of them."""
        ref = self.trailers(c, "Hail-Merge")[0]
        return ref in v["s"]["mc"] and v["hails"][v["place"][ref]].first == "%s@%s" % (c["code"]["name"], c["W"])

    def f_merge_signed(self, c, v):
        sender, m = self.claim(c, v)[1]["sender"], c["M"]
        active = {full_of(row["public"]) for row in v["out"]["keys"] if row["holder"] == sender}
        return (bool(m.get("signed-by")) and m.get("signature") != "bad" and full_of(m["signed-by"]) in active
                and m["committer"] in self.holders(v).get(sender, {}).get("identities", []))

    def f_merge_by(self, c, v):
        sender = self.claim(c, v)[1]["sender"]
        return is_owner(v["st"], sender) or bool(self.R.forge_grants(v["st"], sender, "forge.merge", c["code"]["name"]))

    def f_merge_by_in_force(self, c, v):
        sender = self.claim(c, v)[1]["sender"]
        return is_owner(v["st"], sender) or any(self.in_force(v, g) for g in self.R.forge_grants(v["st"], sender, "forge.merge", c["code"]["name"]))

    def f_merge_in_force(self, c, v):
        """What replay gives of the submission of the claim (define.replay-result): it is there only while it stands, and it lists the
        verdicts on it that stand, are in force and say ready."""
        claim = self.claim(c, v)[1]
        row = next((r for r in v["out"]["submissions"] if "%s %s" % (r["id"], r["sha256"]) == claim["sub"]), None)
        return row is not None and not row["withdrawn"] and claim["verdict"] in row["ready"]

    def f_merge_commits_tied(self, c, v):
        known = self.keys_of_record(v)
        for cid in self.change(c):
            x = c["commits"][cid]
            if x.get("signature") == "bad" or (x.get("signed-by") and key_of(x["signed-by"]) not in known):
                return False
            if len(self.whose(v, x["author"])) > 1 or len(self.whose(v, x["committer"])) > 1:
                return False
        return True

    def f_merge_tier(self, c, v):
        ref, claim, verdict, sub = self.claim(c, v)
        v["tier"] = self.tier(c, v, sub["matter"])                               # of this head, and of no other
        stated = v["hails"][v["place"][claim["verdict"]]].head["tier"][0]        # a verdict that says ready states its tier: the rules of one hail
        return stated == "critical" or v["tier"] == "standard"

    def f_merge_critical_owner(self, c, v):
        return v["tier"] != "critical" or is_owner(v["st"], self.claim(c, v)[1]["sender"])

    def f_merge_own_commits(self, c, v):
        sender = self.claim(c, v)[1]["sender"]
        return is_owner(v["st"], sender) or not any(sender in self.tied(c, v, cid) for cid in self.change(c))

    def f_merge_independent(self, c, v):
        _, claim, verdict, sub = self.claim(c, v)
        writers = set().union(*[self.tied(c, v, cid) for cid in self.change(c)]) if self.change(c) else set()
        if verdict["sender"] in writers:
            return False
        if v["tier"] != "critical" or verdict["sender"].startswith("person."):
            return True
        vh = v["hails"][v["place"][claim["verdict"]]]
        before = lambda h: (v["commit_of"][h.at], v["turn"][h.at]) < (v["commit_of"][vh.at], v["turn"][vh.at])      # define.turns: a commit before, or a turn before in its own
        starts = [h for h in v["hails"] if before(h) and h.marker == "START" and (h.id, h.sha) in v["stood"] and (h.head.get("bot") or [None])[0] == vh.sender
                  and (h.head.get("session") or [None])[0] == vh.session]             # those that landed before the verdict
        if not starts:                                                           # define.session-started-by: nobody is known to have started it
            return False
        starter = starts[-1].sender
        return starter.startswith("person.") or (starter != sub["sender"] and starter not in writers)

    def f_merge_skills(self, c, v):
        t = {self.u.fold(p): [] for p in self.tree(c, c["W"])}
        for p, e in self.tree(c, c["W"]).items():
            t[self.u.fold(p)].append(e)
        for kind in v["st"].get("kinds", {}).values():
            for sk in kind.get("skills", []):
                if sk["repo"] != c["code"]["name"]:
                    continue
                folder = self.u.fold(sk["path"])
                inside = [es for p, es in t.items() if p.startswith(folder + "/")]
                if (folder in t or not inside or self.u.fold(sk["path"] + "/SKILL.md") not in t
                        or any(len(es) != 1 or es[0].get("kind") != "file" for es in inside)):
                    return False
        return True
