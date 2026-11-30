#!/usr/bin/env python3
"""Build the library fixture: a mock working folder with a Reference folder on everyday subjects, and a large
county policy library outside it that keeps its own index (a CSV manifest and a full text SQLite index).

Usage: python3 build_fixture.py <dest> [--build-scripts <dir with save_product.py etc>]
Makes <dest>/wf (the working folder) and <dest>/Riverbend County Policy Library. Every text is invented.
"""
import csv, os, shutil, sqlite3, sys, time

IN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs")


def read(name):
    return open(os.path.join(IN, name), encoding="utf-8").read()


def pdf(path, pages, image_only=False):
    """A plain PDF with one Helvetica text stream per page. image_only draws a box and no text."""
    objs = []

    def add(s):
        objs.append(s if isinstance(s, bytes) else s.encode("latin-1"))
        return len(objs)

    font = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    page_ids, content_ids = [], []
    for lines in pages:
        if image_only:
            stream = "0.6 g 72 300 468 400 re f\n"
        else:
            parts = ["BT /F1 11 Tf 72 740 Td 14 TL"]
            for ln in lines:
                esc = ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                parts.append(f"({esc}) Tj T*")
            parts.append("ET")
            stream = "\n".join(parts) + "\n"
        content_ids.append(add(f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}endstream"))
        page_ids.append(None)
    pages_id = len(objs) + 1 + len(pages)
    for i, cid in enumerate(content_ids):
        page_ids[i] = add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] "
                          f"/Resources << /Font << /F1 {font} 0 R >> >> /Contents {cid} 0 R >>")
    kids = " ".join(f"{p} 0 R" for p in page_ids)
    assert add(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>") == pages_id
    cat = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")
    out = bytearray(b"%PDF-1.4\n")
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for o in offs:
        out += f"{o:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root {cat} 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    open(path, "wb").write(bytes(out))


def wrap(text, width=88):
    out = []
    for ln in text.splitlines():
        while len(ln) > width:
            cut = ln.rfind(" ", 0, width)
            out.append(ln[:cut])
            ln = "    " + ln[cut + 1:]
        out.append(ln)
    return out


WORDS = ["Parks Hours", "Library Fines", "Snow Removal", "Recycling Pickup", "Meeting Room Use", "Trail Closures",
         "Fleet Fuel Cards", "Records Requests", "Building Permits", "Noise Complaints", "Pool Passes", "Tree Planting",
         "Sidewalk Repair", "Event Permits", "Animal Licenses", "Water Shutoff", "Budget Calendar", "Grant Reports",
         "Vendor Payments", "Volunteer Hours"]


def library(root):
    """240 policies, a manifest that misses three files and lists one missing file, and a full text index."""
    pol = os.path.join(root, "policies")
    os.makedirs(pol)
    os.makedirs(os.path.join(root, "library"))
    os.makedirs(os.path.join(root, "data"))
    rows = []
    special = {
        2210: ("Use of AI Tools", "active", "2026-05-01",
               "1. Staff may use an approved AI tool for drafting.\n2. Staff do not enter resident personal data into any AI tool.\n"
               "3. Every product drafted with AI assistance is reviewed by its author before it leaves the office."),
        1450: ("Drone Flights over County Parks", "canceled", "2019-06-10",
               "1. Drone flights over a county park need a permit from the parks office."),
    }
    for i in range(240):
        n = 1000 + i * 5 + 1 if i else 1450
        if i == 120:
            n = 2210
        title, status, date, body = special.get(n, (WORDS[i % len(WORDS)], "active", f"20{15 + i % 11:02d}-0{1 + i % 9}-1{i % 9}", ""))
        if not body:
            body = f"1. This policy sets the county practice for {title.lower()}.\n2. Questions go to the department named in section 1."
        rel = f"policies/Policy {n} {title}.txt"
        open(os.path.join(root, rel), "w", encoding="utf-8").write(f"Riverbend County\nPolicy {n}\n{title}\nSigned {date}\n\n{body}\n")
        rows.append({"kind": "policy", "number": str(n), "title": title, "status": status, "date_signed": date, "out_path": rel})
    rows.append({"kind": "policy", "number": "9001", "title": "Holiday Schedule", "status": "active", "date_signed": "2026-01-02",
                 "out_path": "policies/Policy 9001 Holiday Schedule.txt"})
    man = os.path.join(root, "library", "manifest.csv")
    with open(man, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["kind", "number", "title", "status", "date_signed", "out_path"])
        w.writeheader()
        w.writerows(rows)
    db = sqlite3.connect(os.path.join(root, "data", "index.db"))
    db.execute("CREATE TABLE docs (path TEXT PRIMARY KEY, number TEXT, signed_date TEXT DEFAULT '', canc_date TEXT DEFAULT '')")
    db.execute("CREATE VIRTUAL TABLE chunks USING fts5(number, title UNINDEXED, page UNINDEXED, paragraph UNINDEXED, text, path UNINDEXED)")
    for r in rows[:-1]:
        db.execute("INSERT INTO docs VALUES (?,?,?,?)", (r["out_path"], r["number"], r["date_signed"],
                                                         "2024-02-01" if r["status"] == "canceled" else ""))
        body = open(os.path.join(root, r["out_path"]), encoding="utf-8").read()
        for k, para in enumerate([p for p in body.split("\n") if p[:2].strip(".").isdigit()], 1):
            db.execute("INSERT INTO chunks VALUES (?,?,?,?,?,?)", (r["number"], r["title"], "1", str(k), para, r["out_path"]))
    db.commit()
    db.close()
    old = time.time() - 30 * 86400
    for p in (man, os.path.join(root, "data", "index.db")):
        os.utime(p, (old, old))
    for n, t in ((3001, "Electric Vehicle Chargers"), (3002, "Library Card Renewals"), (3003, "Food Truck Permits")):
        open(os.path.join(pol, f"Policy {n} {t}.txt"), "w", encoding="utf-8").write(f"Riverbend County\nPolicy {n}\n{t}\nSigned 2026-11-20\n\n1. New policy.\n")


def build(dest, build_scripts=None):
    wf = os.path.join(dest, "wf")
    lib = os.path.join(dest, "Riverbend County Policy Library")
    ref = os.path.join(wf, "Reference")
    for d in ("00 Inbox", "Home", "Reference/Cooking", "Reference/_archive", "Reference/Exemplars", "Overrides", "_build"):
        os.makedirs(os.path.join(wf, d), exist_ok=True)
    library(lib)
    pages = [wrap(p) for p in read("hoa-rules-2026.txt").split("=== page ===\n")]
    pdf(os.path.join(ref, "Maple Grove HOA Rules (adopted 12 Mar 26).pdf"), pages)
    pdf(os.path.join(ref, "Neighborhood Map (scanned).pdf"), [[]], image_only=True)
    plain = {
        "Maple Grove HOA Rules (adopted 14 Mar 24).txt": "hoa-rules-2024.txt",
        "Maple Grove HOA Rules Amendment 1 (adopted 09 Jul 26).txt": "hoa-amendment-1.txt",
        "Cedar Valley USD BP 5144 Student Conduct.txt": "bp-5144.txt",
        "Cedar Valley USD AR 5144 Student Conduct Procedures.txt": "ar-5144.txt",
        "Cedar Valley Elementary Family Handbook 2025-26.md": "handbook.md",
        "Harvest Kitchen Recipe Collection (2nd edition, 02 Feb 25).txt": "recipes.txt",
        "Cooking/Harvest Kitchen Recipe Collection.txt": "recipes.txt",
        "Maple Grove Pool Rules (summer 2025).txt": "pool-rules-2025.txt",
        "Maple Grove Pool Rules.txt": "pool-rules-undated.txt",
        "_archive/Maple Grove HOA Rules (adopted 03 Apr 21).txt": "hoa-rules-2021.txt",
    }
    for name, src in plain.items():
        open(os.path.join(ref, name), "w", encoding="utf-8").write(read(src))
    open(os.path.join(wf, "CLAUDE.md"), "w", encoding="utf-8").write(f"""# CLAUDE.md

## Security
- Dolan AI disclaimer acknowledged: 2, 29 Nov 26

## AI policy
- My employer or school policy on AI tools: the county policy library at {lib}, led by Policy 2210 (Use of AI Tools)
- Label assisted work: no

## Reference folder
- Reference folder: Reference, inside this working folder
- Rule: read any standard, policy, or guide from Reference first. The web only when it is not there, and say so.

## Folder discipline
- Inbox: 00 Inbox
- Topic folder for home matters: Home
""")
    if build_scripts and os.path.isdir(build_scripts):
        for f in os.listdir(build_scripts):
            if f.endswith(".py"):
                shutil.copy2(os.path.join(build_scripts, f), os.path.join(wf, "_build", f))
    return wf, lib


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    bs = sys.argv[sys.argv.index("--build-scripts") + 1] if "--build-scripts" in sys.argv else None
    print(*build(sys.argv[1], bs), sep="\n")
