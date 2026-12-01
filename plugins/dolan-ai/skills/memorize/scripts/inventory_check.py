#!/usr/bin/env python3
"""Gate for a memorization inventory: every item traces to its source, every list is split, nothing is missing.

Usage: python3 inventory_check.py <inventory.json> --source <file> [<file> ...]

Blocks (exit 1): an unknown kind, a duplicate id, a missing locator, a source line not found in the sources,
an answer not found in its own source line, an answer printed in its own cue, a number with no unit, a list,
sequence, or acronym with no split, a split with a missing or extra position or a child answer that is not
its parent's, a distinction with no pair, a statement whose cue has no ___ blank or does not rebuild its
source line with the answer filled in, and any number in the sources that no item carries and the
inventory's "not_memorized" list does not name. Headings and the TEXT ONLY line are not counted.
Warns on every source sentence no item quotes, and on an answer that drops a qualifier its source line puts
right before it ("more than", "at least", "up to", "about", "nearly", "less than", "no more than"), such as
the answer "10 miles" from "more than 10 miles", unless the cue carries the qualifier. Prints the count by kind. Exit 0 when nothing blocks."""
import collections, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memo_lib import KINDS, NUM, answer_list, flat, is_group, load, norm  # noqa: E402


def has_unit(a):
    rest = NUM.sub(" ", a)
    return bool(re.search(r"[A-Za-z$%°]", rest))


QUALIFIERS = ("no more than", "more than", "at least", "up to", "about", "nearly", "less than")


def dropped_qualifier(ans, line, cue):
    """The qualifier the source line puts right before the answer, when the answer and the cue both leave it out."""
    a, low = str(ans).strip().lower(), line.lower()
    if not a:
        return None
    k = low.find(a)
    while k != -1:
        before = re.sub(r"\s+", " ", low[:k]).rstrip(" ,:")
        for q in QUALIFIERS:
            if (before == q or before.endswith(" " + q)) and q not in cue.lower():
                return q
        k = low.find(a, k + 1)
    return None


def main():
    a = sys.argv[1:]
    if not a or "--source" not in a:
        sys.exit(__doc__)
    inv_path = a[0]
    srcs = a[a.index("--source") + 1:]
    inv = load(inv_path)
    raw = "\n".join(open(p, encoding="utf-8", errors="ignore").read() for p in srcs)
    src = flat(raw)
    items = inv.get("items", [])
    byid = {}
    fails, qwarns = [], []
    for it in items:
        i = it.get("id", "?")
        if i in byid:
            fails.append(f"{i}: duplicate id")
        byid[i] = it
    for it in items:
        i, k = it.get("id", "?"), it.get("kind")
        if k not in KINDS:
            fails.append(f"{i}: kind '{k}' is not one of {', '.join(KINDS)}")
        if not str(it.get("locator", "")).strip():
            fails.append(f"{i}: no locator")
        line = it.get("source_line", "")
        if not line or flat(line) not in src:
            fails.append(f"{i}: source line not found in the source: \"{line[:80]}\"")
        fl = flat(line)
        for ans in answer_list(it.get("answer", "")):
            if not str(ans).strip():
                fails.append(f"{i}: empty answer")
            elif norm(ans) not in fl:
                fails.append(f"{i}: answer \"{ans}\" not found in its source line")
            if k == "numbers" and not has_unit(ans):
                fails.append(f"{i}: number \"{ans}\" carries no unit")
            q = dropped_qualifier(ans, line, it.get("cue", ""))
            if q:
                qwarns.append(f"{i}: answer \"{ans}\" drops \"{q}\", which the source line puts right before it. Write \"{q} {ans}\" in the answer, or put \"{q}\" in the cue")
        if k != "distinction" and not is_group(it):
            if norm(it.get("answer", "")) and norm(it["answer"]) in norm(it.get("cue", "")):
                fails.append(f"{i}: the answer is printed in its own cue")
        if k == "statement":
            cue = it.get("cue", "")
            if "___" not in cue and not cue.rstrip().endswith("?"):
                fails.append(f"{i}: statement cue is neither a ___ blank nor a question")
            elif "___" in cue and flat(cue.replace("___", str(it.get("answer", "")), 1)) not in flat(line):
                fails.append(f"{i}: statement cue with its answer filled in does not match its source line")
        if k == "distinction":
            p = it.get("pair")
            if not p or p not in byid or byid[p].get("pair") != i:
                fails.append(f"{i}: distinction with no matching pair")
    kids = collections.defaultdict(list)
    for it in items:
        if it.get("parent"):
            if it["parent"] not in byid:
                fails.append(f"{it['id']}: parent {it['parent']} not in the inventory")
            else:
                kids[it["parent"]].append(it)
    for it in items:
        if is_group(it):
            want = it["answer"]
            ch = kids.get(it["id"], [])
            if not ch:
                fails.append(f"{it['id']}: {it.get('kind')} has no split, one item per position")
                continue
            pos = sorted(c.get("position") for c in ch if isinstance(c.get("position"), int))
            if pos != list(range(1, len(want) + 1)):
                fails.append(f"{it['id']}: split positions are {pos}, want 1 to {len(want)}")
            for c in ch:
                p = c.get("position")
                if isinstance(p, int) and 1 <= p <= len(want) and norm(c.get("answer", "")) != norm(want[p - 1]):
                    fails.append(f"{c['id']}: answer \"{c.get('answer')}\" is not position {p} of {it['id']}")
    # Coverage: every number in the source is carried by an item or named as not memorized.
    carried = set()
    for it in items:
        for ans in answer_list(it.get("answer", "")):
            carried |= set(NUM.findall(str(ans)))
    skipped = {str(x.get("value")) for x in inv.get("not_memorized", []) if x.get("reason")}
    body = "\n".join(l for l in raw.splitlines() if not l.lstrip().startswith("#") and not l.startswith("TEXT ONLY"))
    missing = sorted({n for n in NUM.findall(body) if n not in carried and n not in skipped}, key=lambda x: float(x.replace(",", "")))
    for n in missing:
        ctx = re.search(r"[^\n]{0,50}\b" + re.escape(n) + r"\b[^\n]{0,50}", body)
        fails.append(f"source number {n} is carried by no item: \"{ctx.group(0).strip() if ctx else n}\"")
    # Sentences no item quotes: a warning for the drafter, not a block. Prose that is understood, not recited, may stay out.
    quoted = [flat(it.get("source_line", "")) for it in items]
    skipped_text = [flat(str(x.get("text", ""))) for x in inv.get("not_memorized", []) if x.get("text")]
    warns = []
    for para in body.splitlines():
        for sent in re.split(r"(?<=[.!?])\s+", para.strip()):
            f = flat(sent)
            if len(f.split()) < 4:
                continue
            if not any(f in q or q in f for q in quoted if q) and not any(f in s for s in skipped_text):
                warns.append(sent.strip())
    counts = collections.Counter(it.get("kind") for it in items if not it.get("parent"))
    print(f"# Inventory check: {inv.get('title', os.path.basename(inv_path))}\n")
    print("Items by kind (whole items, splits not counted): " + ", ".join(f"{k} {counts.get(k, 0)}" for k in KINDS))
    print(f"Splits: {sum(len(v) for v in kids.values())}. Total items: {len(items)}.\n")
    if warns:
        print(f"## Sentences no item quotes ({len(warns)}). Add a statement item or list it under not_memorized with a reason.")
        for n, w in enumerate(warns, 1):
            print(f"{n}. {w[:160]}")
        print()
    if qwarns:
        print(f"## Answers that drop a qualifier ({len(qwarns)}). The test may turn on it.")
        for n, w in enumerate(qwarns, 1):
            print(f"{n}. {w}")
        print()
    if fails:
        print("## Blocking")
        for n, f in enumerate(fails, 1):
            print(f"{n}. {f}")
    else:
        print("Nothing blocking.")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
