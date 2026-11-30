#!/usr/bin/env python3
"""Build a source audit report from its findings file.

The findings file (JSON) is the data. The report and its gate record are built from it and rebuilt after every
gate cut. Never patch the built report by hand.

Usage:
  finding_scaffold.py template                         print an empty findings file
  finding_scaffold.py build <findings.json> --out <report.md> [--draft] [--previous <old.json> ...]

--draft   renders every finding not yet killed or cut, numbered, for the blind reviewers. No gate record.
(final)   every finding must carry a status from the gates: survives, kill, demote, or cut. Survivors are
          renumbered 1, 2, 3 in file order. The rest go to the gate record, saved beside the report as
          "<report name> gate record.md", with the gate and the reason.
--previous  earlier findings files. A survivor whose two quoted ends match an earlier survivor goes under
          Reported before with the earlier Audited date, and is not numbered as new.
"""
import json, os, re, sys

TEMPLATE = {
    "source": "<title, edition or version, date>",
    "audited": "<DD Mon YY>",
    "kind": "two way | contradiction | discrepancy report",
    "period": "<week of DD Mon YY, discrepancy reports only, else delete>",
    "scope": "<what was compared against what, one line>",
    "assumed": "<what was assumed because it could not be asked, or delete>",
    "searched": [{"document": "<file name>", "where": "<pages or sections>", "read": "rendered | capture"}],
    "fixes_requested": False,
    "findings": [
        {
            "headline": "<one line: what disagrees with what>",
            "end1": {"quote": "<verbatim>", "where": "<locator in the source's own numbering>"},
            "end2": {"quote": "<verbatim>", "where": "<locator>"},
            "governs": "<which end governs and the document that says so, or not stated (optional)>",
            "count": {"stated": 0, "what": "<plural noun>", "items": [{"quote": "<verbatim>", "where": "<locator>"}]},
            "consequence": "<the reader and the use the difference touches>",
            "status": "draft",
        }
    ],
    "clean": ["<each check that held, with its place: Recipe 2: 6 stated, 6 listed (page 4)>"],
    "gates": {"gate0": "<N drafted, K survive. Killed: ...>", "gate1": "<N claims, K SUBSTANTIVE. Cut: ...>"},
}
GONE = ("kill", "demote", "cut")
LABEL = {1: "One place", 2: "The other"}
READ = {"rendered": "as printed", "as printed": "as printed", "capture": "as a text copy only"}
STATUSES = ("draft", "survives") + GONE


def die(msg):
    print("REFUSED " + msg)
    sys.exit(1)


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip().lower()


def end_line(n, e, f):
    if e.get("absent"):
        return f"   {LABEL[n]}: not found. Searched: {e.get('searched', '')}"
    if "quote" in e:
        return f'   {LABEL[n]}: "{e["quote"]}" ({e.get("where", "")})'
    if "counted" in e:
        if not f.get("count"):
            die(f'"{f["headline"][:50]}": {LABEL[n]} is a count with no count block of item rows')
        return f"   {LABEL[n]}: {e['counted']} ({e.get('where', '')})"
    die(f'"{f["headline"][:50]}": {LABEL[n]} needs a quote, a count, or absent with searched')


def validate(d, final):
    for k in ("source", "audited", "kind", "scope", "searched", "findings"):
        if not d.get(k):
            die(f"the findings file has no {k}")
    for f in d["findings"]:
        h = f.get("headline", "")[:50]
        for k in ("headline", "end1", "end2", "consequence"):
            if not f.get(k):
                die(f'"{h}": no {k}')
        st = f.get("status", "draft")
        if st not in STATUSES:
            die(f'"{h}": status {st} is not one of {", ".join(STATUSES)}')
        if final and st == "draft":
            die(f'"{h}" has not been through the gates. Run Gate 0 and Gate 1, record each verdict as the status, or build with --draft')
        if st in GONE and not (f.get("gate") and f.get("reason")):
            die(f'"{h}": a {st} needs the gate and the reason')
        if f.get("fix") and not d.get("fixes_requested"):
            die(f'"{h}" carries a fix and fixes were not requested. Report the error, the owner decides the fix')
        c = f.get("count")
        if c:
            items = c.get("items") or []
            if not items:
                die(f'"{h}": a count with no item rows. Decompose it, one row per item')
            if "n" in c and c["n"] != len(items):
                die(f'"{h}": the count says {c["n"]} and there are {len(items)} item rows')
            for it in items:
                if not it.get("where"):
                    die(f'"{h}": an item row with no where')
    if final and not (d.get("gates", {}).get("gate0") and d.get("gates", {}).get("gate1")):
        die("the gates block needs a gate0 and a gate1 line")


def finding_md(n, f):
    out = [f"{n}. {f['headline']}", end_line(1, f["end1"], f), end_line(2, f["end2"], f)]
    if f.get("governs"):
        out.append(f"   Which is right: {f['governs']}")
    c = f.get("count")
    if c:
        k = len(c["items"])
        what = c.get("what", "items")
        if c.get("stated") not in (None, 0, ""):
            out.append(f"   Count: {k} {what} found against {c['stated']} stated. Items below.")
        else:
            out.append(f"   Count: {k} {what}. Items below.")
    out.append(f"   Consequence: {f['consequence']}")
    if f.get("fix"):
        out.append(f"   Fix: {f['fix']}")
    if c:
        out += ["", f"   Items, finding {n}:", "", "   | No. | Item | Where |", "   |---|---|---|"]
        for i, it in enumerate(c["items"], 1):
            item = f'"{it["quote"]}"' if "quote" in it else it.get("item", "")
            out.append(f"   | {i} | {item} | {it['where']} |")
    return "\n".join(out)


def held_ends(f):
    """A demoted finding is true and stays visible to the owner, one line with both ends (the errata hold)."""
    parts = []
    for e in (f["end1"], f["end2"]):
        if "quote" in e:
            parts.append(f'"{e["quote"]}" ({e.get("where", "")})')
        elif "counted" in e:
            parts.append(f"{e['counted']} ({e.get('where', '')})")
        else:
            parts.append(f"not found ({e.get('searched', '')})")
    return " Against ".join(parts) + "."


def key(f):
    q = lambda e: norm(e.get("quote") or e.get("counted") or e.get("searched"))
    return (q(f["end1"]), q(f["end2"]))


def build(src, out, draft, previous):
    d = json.load(open(src, encoding="utf-8"))
    validate(d, not draft)
    seen = {}
    for p in previous:
        old = json.load(open(p, encoding="utf-8"))
        for f in old.get("findings", []):
            if f.get("status", "survives") == "survives":
                seen.setdefault(key(f), (old.get("audited", "an earlier report"), f["headline"]))
    keep, before, gone = [], [], []
    for f in d["findings"]:
        st = f.get("status", "draft")
        if st in GONE:
            gone.append(f)
        elif not draft and key(f) in seen:
            before.append((f, seen[key(f)][0]))
        else:
            keep.append(f)
    base = os.path.splitext(os.path.basename(out))[0]
    rec_name = f"{base} gate record.md"
    title = d["source"].split(",")[0]
    L = [f"# Source audit: {title}", "", f"Source: {d['source']}", f"Audited: {d['audited']}"]
    if d.get("period") and not d["period"].startswith("<"):
        L.append(f"Period: {d['period']}")
    L.append(f"Scope: {d['scope']}")
    if d.get("assumed") and not d["assumed"].startswith("<"):
        L.append(f"Assumed: {d['assumed']}")
    L.append("Searched:")
    for s in d["searched"]:
        how = READ.get(s.get("read", "rendered"), s.get("read", ""))
        L.append(f"- {s['document']}, {s.get('where', 'all')}, read {how}")
    L.append("Fixes: requested" if d.get("fixes_requested") else "Fixes: not requested")
    if draft:
        L.append("Status: draft for the gates")
    else:
        L.append(f"Gate record: {rec_name}")
    L += ["", "## Findings", ""]
    if not keep:
        L.append("No findings in the search set above.")
    for n, f in enumerate(keep, 1):
        L += [finding_md(n, f), ""]
    clean = [c for c in d.get("clean", []) if not c.startswith("<")]
    if clean:
        L += ["## Checked with no error", ""] + [f"- {c}" for c in clean] + [""]
    held = [f for f in gone if f.get("status") == "demote"]
    if held:
        L += ["## Also true, held for the next revision", ""]
        for f in held:
            L.append(f"- {f['headline']} {held_ends(f)}")
        L.append("")
    if before:
        L += ["## Reported before", ""]
        for f, when in before:
            L.append(f"- {f['headline']} First reported {when}.")
        L.append("")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L).rstrip() + "\n")
    if not draft:
        g = d["gates"]
        R = [f"# Gate record: {title}", "", f"Report: {os.path.basename(out)}", f"Findings file: {os.path.basename(src)}",
             "", f"Gate 0: {g['gate0']}", f"Gate 1: {g['gate1']}", "", "## Not reported", ""]
        if not gone:
            R.append("None.")
        for f in gone:
            R.append(f"- {f['headline']} {f['gate']}, {f['status'].upper()}: {f['reason']}.")
        if before:
            R += ["", "## Reported before", ""] + [f"- {f['headline']} First reported {w}." for f, w in before]
        with open(os.path.join(os.path.dirname(os.path.abspath(out)), rec_name), "w", encoding="utf-8") as fh:
            fh.write("\n".join(R) + "\n")
    mode = "draft" if draft else "final"
    nheld = len([f for f in gone if f.get("status") == "demote"]) if not draft else 0
    print(f"Built {out} ({mode}): {len(keep)} findings, {nheld} held, {len(gone) - nheld} not reported, {len(before)} reported before")
    if not draft:
        print(f"Gate record: {rec_name}")


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    if a[0] == "template":
        print(json.dumps(TEMPLATE, indent=2))
        return 0
    if a[0] == "build" and len(a) >= 2 and "--out" in a:
        out = a[a.index("--out") + 1]
        prev = [a[i + 1] for i, x in enumerate(a) if x == "--previous" and i + 1 < len(a)]
        build(a[1], out, "--draft" in a, prev)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
