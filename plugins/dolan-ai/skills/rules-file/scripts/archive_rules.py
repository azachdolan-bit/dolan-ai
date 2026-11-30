#!/usr/bin/env python3
"""Copy a rules file to _archive before it is edited (Dolan AI standard 1).

Usage: python archive_rules.py <path to CLAUDE.md>

The copy is always named `_archive/CLAUDE (rules DD Mon YY).md`, the date taken from the file's Updated line
in whatever form it was written (29 Nov 26, 2026-11-29, 11/29/2026, November 29, 2026, 3 Dec 2026). With no
readable Updated line, the file's last modified date is used. When a copy with that name already exists:
identical content writes nothing, different content gets `, 2`, `, 3` inside the parentheses.
Prints the archive path. Exit 0 on success, 1 when the rules file is missing."""
import datetime, filecmp, os, re, shutil, sys

FORMATS = ["%d %b %y", "%d %b %Y", "%d %B %y", "%d %B %Y", "%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y",
           "%B %d, %Y", "%b %d, %Y", "%B %d %Y", "%b %d %Y", "%d-%b-%y", "%d-%b-%Y"]


def updated_date(text):
    m = re.search(r"Updated:\s*([^\n|]+?)\s*(?:$|\s{2,}|\|)", text, re.M)
    if not m:
        return None
    raw = re.sub(r"[()\[\]]", "", m.group(1)).strip().rstrip(".")
    for f in FORMATS:
        try:
            return datetime.datetime.strptime(raw, f).date()
        except ValueError:
            pass
    return None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = os.path.abspath(sys.argv[1])
    if not os.path.isfile(src):
        print(f"no rules file at {src}")
        sys.exit(1)
    d = updated_date(open(src, encoding="utf-8", errors="ignore").read())
    if d is None:
        d = datetime.date.fromtimestamp(os.path.getmtime(src))
    stamp = d.strftime("%d %b %y")
    arch = os.path.join(os.path.dirname(src), "_archive")
    os.makedirs(arch, exist_ok=True)
    n = 1
    while True:
        name = f"CLAUDE (rules {stamp}).md" if n == 1 else f"CLAUDE (rules {stamp}, {n}).md"
        dst = os.path.join(arch, name)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            break
        if filecmp.cmp(src, dst, shallow=False):
            break
        n += 1
    print(dst)


if __name__ == "__main__":
    main()
