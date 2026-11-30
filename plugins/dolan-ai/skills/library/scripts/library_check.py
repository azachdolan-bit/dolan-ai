#!/usr/bin/env python3
"""Inventory the user's Reference folder and any other library folder: every document with its edition and status,
which editions supersede which, amendments with their base, duplicate copies, undated files, and files with no text
layer. A folder that keeps its own index, or holds more than --max-list documents, is summarized from that index.

Usage:  python3 library_check.py [<folder> ...] [--register] [--max-list 200]

  folder      default: the Reference folder, Library path, and any folder the AI policy line names in CLAUDE.md
  --register  write or update <folder>/_library/register.csv. A rerun keeps what the user wrote. Never written into
              a folder that keeps its own index.
Exit 0 always. This is a report, not a gate. Nothing outside the register is written.
"""
import csv
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_common as L  # noqa: E402


def stamp(t):
    return time.strftime("%d %b %y", time.localtime(t))


def summarize(root, docs, ix, max_list):
    n = len(docs)
    if ix:
        print(f"  documents: {n}. The folder keeps its own index, so it is summarized here, not listed file by file.")
        print("  index: " + ", ".join(f"{f} ({rows} rows{', ' + kind if kind else ''})" for f, rows, kind, _ in ix["files"]))
        if ix["status_counts"]:
            print("  status in the index: " + ", ".join(f"{k} {v}" for k, v in sorted(ix["status_counts"].items(), key=lambda x: -x[1])))
        else:
            canc = sum(1 for r in ix["rows"].values() if r.get("status") == "canceled")
            print(f"  canceled in the index: {canc}")
        print(f"  in the index, file missing: {len(ix['missing'])}")
        for i, t, p in ix["missing"][:10]:
            print(f"    {i}  {t}  {p}")
        listed = {L.norm(r["path"]) for r in ix["rows"].values()}
        loose = [d for d in docs if L.norm(d.path) not in listed]
        print(f"  on disk, not in the index: {len(loose)}")
        for d in loose[:10]:
            print(f"    {d.rel}")
        if len(loose) > 10:
            print(f"    and {len(loose) - 10} more")
        newest = max((os.path.getmtime(d.path) for d in docs), default=0)
        old = [(f, t) for f, _, _, t in ix["files"] if t < newest - 60]
        if old:
            print("  index older than the newest file: " + ", ".join(f"{f} {stamp(t)}" for f, t in old)
                  + f". Newest file {stamp(newest)}. Rebuild it with the folder's own tool.")
        else:
            print("  index is as new as the newest file.")
    else:
        print(f"  documents: {n}. More than {max_list}, and no index of its own. Counted by folder:")
        counts = {}
        for d in docs:
            top = d.rel.split("/")[0] if "/" in d.rel else "(top level)"
            counts[top] = counts.get(top, 0) + 1
        for k, v in sorted(counts.items(), key=lambda x: -x[1])[:20]:
            print(f"    {v:6d}  {k}")
        print("  find_source.py searches it by file name. Full text search needs an index of the folder's own.")
    print("  This folder is read in place. Nothing from it is copied into the working folder.")


def listing(root, docs):
    L.fill_text_dates(docs)
    fams = L.resolve(docs)
    print(f"  documents: {len(docs)}")
    print(f"  {'status':<44} {'edition':<44} {'pages':>5}  file")
    for d in sorted(docs, key=lambda x: x.rel.lower()):
        notes = []
        if d.path.lower().endswith(".pdf"):
            if d.text_layer is None:
                d.text_layer = bool("".join(L.pages_of(d.path, last=2)).strip())
            if not d.text_layer:
                notes.append("no text layer: render the pages and read them as images")
        if d.dup_of:
            notes.append(f"duplicate of {d.dup_of.rel}")
        if d.status == "undated":
            notes.append("undated: cannot be ordered against the dated editions")
        if d.base:
            notes.append(f"amends {d.base.rel}")
        if d.replaced_by:
            notes.append(f"replaced by {d.replaced_by.rel}")
        pages = L.page_count(d.path) if d.path.lower().endswith(".pdf") else None
        print(f"  {d.status:<44} {d.edition():<44} {pages or '':>5}  {d.rel}" + ("".join(f"  [{x}]" for x in notes)))
    multi = [m for m in fams.values() if len([d for d in m if not d.dup_of]) > 1]
    if multi:
        print("  editions of one document:")
        for m in multi:
            parts = [f"{d.status.split(' (')[0]} {d.label or 'undated'}" for d in sorted(m, key=lambda x: x.date or (0,)) if not d.dup_of]
            print(f"    {m[0].key}: " + ", ".join(parts))
    print("  A status marked inferred comes from the names and dates on the files. Confirm it in the register.")
    return fams


def write_register(root, docs):
    p = L.register_path(root)
    try:
        old = L.load_register(root)
    except ValueError as e:
        print(f"  register: not rewritten. {e}. Save it as UTF-8 or Windows text and run again.")
        return
    if os.path.exists(p):
        arch = os.path.join(os.path.dirname(p), "_archive")
        os.makedirs(arch, exist_ok=True)
        shutil.copy2(p, os.path.join(arch, f"register (previous, {time.strftime('%d %b %y %H%M')}).csv"))
    rows = []
    for d in sorted(docs, key=lambda x: x.rel.lower()):
        new = {"file": d.rel, "identifier": " ".join(f"{a} {b}".strip() for a, b in d.ids[:1]),
               "title": d.index.get("title") or d.key, "issued": L.fmt_date(d.date) if d.date and d.date[1] else (d.label or ""),
               "status": d.status.replace(" (register)", ""), "replaces": d.replaces.rel if d.replaces else "",
               "is_replaced_by": d.replaced_by.rel if d.replaced_by else "", "amends": d.base.rel if d.base else "",
               "source": "", "checked": "", "notes": f"duplicate of {d.dup_of.rel}" if d.dup_of else ""}
        o = old.pop(d.rel, None)
        if o:
            for c in L.REG_COLS:
                if c == "status":
                    if L.user_status(o):
                        new[c] = o[c]
                elif (o.get(c) or "").strip():
                    new[c] = o[c]
        rows.append(new)
    for o in old.values():
        o["notes"] = (o.get("notes") or "") + ("" if "not on disk" in (o.get("notes") or "") else " not on disk at the last check").strip()
        rows.append({c: o.get(c, "") for c in L.REG_COLS})
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=L.REG_COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"  register: {p} ({len(rows)} rows). Statuses marked inferred wait for the user to confirm them.")


def main():
    L.utf8_out()
    args = sys.argv[1:]
    reg = "--register" in args
    max_list = int(args[args.index("--max-list") + 1]) if "--max-list" in args else 200
    folders = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--max-list")]
    if not folders:
        folders = L.roots_from_rules(os.getcwd())
        if not folders:
            print("LIBRARY: no folder named, and no CLAUDE.md with a Reference folder line, and no Reference folder here.")
            return 0
    for root in folders:
        print(f"LIBRARY: {root}")
        if not os.path.isdir(root):
            print(f"  {root} does not exist. Create it and put the standards, policies, and guides there.")
            continue
        docs = L.walk([root])
        ix = L.load_index(root)
        L.attach(docs, [root])
        if ix or len(docs) > max_list:
            summarize(root, docs, ix, max_list)
            if reg:
                print("  register: not written. This folder keeps its own index or is too large, and the tool never writes into it.")
            continue
        listing(root, docs)
        if reg:
            wf = L.working_folder(os.getcwd())
            if L.inside(root, wf) and L.rules_file(os.getcwd()):
                write_register(root, docs)
            else:
                print(f"  register: not written. The register lives only in a Reference folder inside the working folder ({wf}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
