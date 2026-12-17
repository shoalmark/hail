"""Lift the rows of revision 4's tables on the governance body, the acts, the namespaces and the size caps into TOML rows.

    python3 -I lift.py <lifted-tables.toml of the probe> <hail-2-draft-rev4.md> > lifted-rows.toml

One row for each data row of a table, with the line of revision 4 it stands on and its cells word for word.
The fields of rules-1.toml are given to these rows by hand afterwards; the old cells stay beside them until
the review has compared the two. It stops when a row's first cell is not found on the line it names.
"""
import json
import sys
import tomllib

TABLES = {("8.4.3", 453): ("field", ["path", "type", "scope", "rule"]), ("8.7", 572): ("act", ["act", "keys", "allows"]),
          ("9.1", 686): ("namespace", ["namespace", "required-for", "holders"]), ("3.7", 284): ("limit", ["limit", "maximum"])}
RULED = {464: "dropped: the Owner's ruling of 8 Dec 2026, all existing hails are archived"}
ENVELOPE = {286: "envelope: limit.name", 287: "envelope: limit.session", 288: "envelope: limit.line", 289: "envelope: limit.after",
            290: "envelope: slot.sources"}

d = tomllib.loads(open(sys.argv[1], encoding="utf-8").read())
rev4 = open(sys.argv[2], encoding="utf-8").read().split("\n")
out = ["# Rows lifted from revision 4 by lift.py. Not edited by hand.", ""]
count = {}
for t in d["table"]:
    key = (t["section"], t["first-line"])
    if key not in TABLES:
        continue
    kind, names = TABLES[key]
    for i, row in enumerate(t["rows"]):
        cells = [c.strip() for c in row]
        line = t["first-line"] + i
        if i < 2:
            continue
        assert cells[0] and cells[0] in rev4[line - 1], (line, cells[0])
        out.append("[[%s]]" % kind)
        out.append("was = %d" % line)
        for n, c in zip(names, cells):
            out.append("%s = %s" % (n, json.dumps(c)))
        if line in RULED:
            out.append("ruled = %s" % json.dumps(RULED[line]))
        if line in ENVELOPE:
            out.append("held-by = %s" % json.dumps(ENVELOPE[line]))
        out.append("")
        count[kind] = count.get(kind, 0) + 1
text = "\n".join(out)
sys.stdout.write(text)
sys.stderr.write("rows: %s\n" % count)
