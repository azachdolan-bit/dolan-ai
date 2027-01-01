#!/usr/bin/env python3
"""Copy the lessons queue to _archive before it is edited (Dolan AI standard 1).

Usage: python3 archive_queue.py <path to LEARNINGS.md>

The queue sits at the top of the working folder, where save_product.py saves nothing, so the copy is made
here. It is named `_archive/LEARNINGS (DD Mon YY).md` in the queue's folder, dated today. When a copy with
that name exists: identical content writes nothing, different content gets `, 2`, `, 3` inside the
parentheses. With no queue yet, nothing is archived. Prints the archive path. Exit 0."""
import datetime, filecmp, os, shutil, sys


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = os.path.abspath(sys.argv[1])
    if not os.path.isfile(src):
        print(f"no queue at {src}. Nothing archived.")
        return 0
    stem = os.path.splitext(os.path.basename(src))[0]
    stamp = datetime.date.today().strftime("%d %b %y")
    arch = os.path.join(os.path.dirname(src), "_archive")
    os.makedirs(arch, exist_ok=True)
    n = 1
    while True:
        dst = os.path.join(arch, f"{stem} ({stamp}).md" if n == 1 else f"{stem} ({stamp}, {n}).md")
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            print(f"ARCHIVED  {dst}")
            break
        if filecmp.cmp(src, dst, shallow=False):
            print(f"already archived, unchanged  {dst}")
            break
        n += 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
