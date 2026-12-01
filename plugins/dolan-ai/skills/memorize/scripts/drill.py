#!/usr/bin/env python3
"""Chat drill for a memorization inventory: one cue at a time, typed recall, spaced by the test date.

Usage:
  python3 drill.py next   --inventory <inv.json> --tracker <tracker.json> [--today YYYY-MM-DD] [--test-date YYYY-MM-DD]
  python3 drill.py answer <id> "<typed answer>" --inventory <inv.json> --tracker <tracker.json> [--today ...] [--test-date ...]
  python3 drill.py report --inventory <inv.json> --tracker <tracker.json> [--out <file.md>] [--today ...]
  python3 drill.py plan   --inventory <inv.json> --tracker <tracker.json> [--out <file.md>] [--today ...] [--test-date ...]
  python3 drill.py sheet  --inventory <inv.json> --out <sheet.md>
  python3 drill.py export --inventory <inv.json> --out <cards.csv>

next prints one cue and its id, never the answer. Order: items due today, then new items in source order (the
parts of a list before the whole list, and only as many new items a day as fit before the test, 20 with no test
date), then items missed today. answer grades the typed text against the inventory and only then prints the answer, its
source line, and its locator. A session is one calendar day. An item is learned once it is answered right in
three separate sessions, and a miss resets that count and brings the item back the next day. The gap after a
right answer is set from the test date (about 30 percent of the days left at a week out, falling to about 7.5
percent at a year out, never less than one day, never past the test). With no test date the gaps are 1, 3, and
7 days. The tracker is created on first use and keeps the test date once given."""
import collections, csv, datetime, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memo_lib import DONT_KNOW, grade, is_group, load, missing_extra, near_miss, sep, show  # noqa: E402


def opt(a, name, default=None):
    if name in a:
        i = a.index(name)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return default


def gap_days(today, test_date, streak):
    if not test_date:
        return [1, 3, 7][min(streak, 3) - 1]
    left = (test_date - today).days
    if left <= 1:
        return 1
    lo, hi = math.log(7), math.log(365)
    x = min(max((math.log(left) - lo) / (hi - lo), 0.0), 1.0)
    frac = 0.30 + (0.075 - 0.30) * x
    g = max(1, round(frac * left))
    return min(g, max(1, left - 1))


def load_tracker(p):
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return {"test_date": None, "items": {}}


def save_tracker(p, t):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    json.dump(t, open(p, "w", encoding="utf-8"), indent=1)


def kind_hint(it):
    if is_group(it):
        n = len(it["answer"])
        order = "in order" if it.get("ordered", it.get("kind") in ("sequence", "acronym")) else "any order"
        return f" ({n} items, {order}, separated by {sep(it)})"
    return ""


def intro_days(left):
    """Days on which new items may be introduced, counting today. With the test 6 or more days out, every item is
    introduced by the test date minus 4 days, so each has time for three separate sessions before the test.
    Closer in, new items stop two days before the test."""
    if left >= 6:
        return left - 3
    return max(1, left - 2)


def new_cap(t, today, n_new, intro_today):
    """New items a session may introduce, so every item is introduced in time for its spaced reviews."""
    if not t.get("test_date"):
        return 20
    left = (datetime.date.fromisoformat(t["test_date"]) - today).days
    return math.ceil((n_new + intro_today) / intro_days(left))


def first_seen(s):
    return s["history"][0][0] if s.get("history") else None


def queue(inv, t, today):
    items = inv["items"]
    st = t["items"]
    iso = today.isoformat()
    kids = collections.defaultdict(list)
    for it in items:
        if it.get("parent"):
            kids[it["parent"]].append(it["id"])
    due, new, again = [], [], []
    for it in items:
        s = st.get(it["id"])
        if s is None:
            if is_group(it) and not all(k in st for k in kids.get(it["id"], [])):
                continue  # the whole list waits until each of its parts has been drilled
            new.append(it)
        elif s.get("learned"):
            continue
        elif s.get("last_miss") == iso and s.get("last_right") != iso:
            again.append(it)
        elif s.get("next_due", iso) <= iso:
            due.append((s.get("next_due", iso), it))
    intro_today = sum(1 for s in st.values() if first_seen(s) == iso)
    n_new_all = sum(1 for it in items if it["id"] not in st)
    cap = max(0, new_cap(t, today, n_new_all, intro_today) - intro_today)
    again.sort(key=lambda it: st[it["id"]].get("seq", 0))  # the least recently asked first, so one hard item never blocks the rest
    return [x for _, x in sorted(due, key=lambda d: d[0])] + new[:cap] + again


def cmd_next(inv, t, today):
    items = inv["items"]
    st = t["items"]
    pick = queue(inv, t, today)
    if not pick:
        upcoming = sorted(s["next_due"] for s in st.values() if not s.get("learned") and s.get("next_due"))
        learned = sum(1 for s in st.values() if s.get("learned"))
        nxt = upcoming[0] if upcoming else "none, every item is learned"
        print(f"Nothing left for today. Learned {learned} of {len(items)}. Next session: {nxt}.")
        return
    it = pick[0]
    left = len(pick) - 1
    s = st.get(it["id"], {})
    cue = it.get("alt_cue") if it.get("alt_cue") and s.get("last_miss") == today.isoformat() else it["cue"]
    print(f"[{it['id']}] ({it['kind']}) {cue}{kind_hint(it)}")
    print(f"Type your answer. {left} more after this one today.")


def cmd_plan(inv, t, today, out):
    st = t["items"]
    n_new = sum(1 for it in inv["items"] if it["id"] not in st)
    L = [f"# Study plan: {inv.get('title', '')}", ""]
    if not t.get("test_date"):
        L.append(f"No test date given. Up to 20 new items a session, {n_new} not yet seen. Reviews come back after 1, 3, and 7 days.")
    else:
        test = datetime.date.fromisoformat(t["test_date"])
        left_days = (test - today).days
        days = intro_days(left_days)
        per = math.ceil(n_new / days) if n_new else 0
        last_new = today + datetime.timedelta(days=days - 1)
        L.append(f"Test {test.strftime('%a %d %b %y')}. {n_new} items not yet seen. A session is one sitting a day.")
        if n_new and left_days >= 6:
            L.append(f"Every new item is introduced by {last_new.strftime('%a %d %b')}, four days before the test, so each has time to be right in three separate sessions.")
        L.append("")
        d, left = today, n_new
        while d < test:
            k = min(per, left)
            left -= k
            due = sum(1 for s in st.values() if not s.get("learned") and s.get("next_due") == d.isoformat())
            if k:
                what = f"{k} new items, then every review due"
            elif d == test - datetime.timedelta(days=1):
                what = "every review due, then every item not yet learned once more"
            else:
                what = "every review due, then the items missed so far"
            L.append(f"- {d.strftime('%a %d %b')}: {what}" + (f" ({due} already scheduled)" if due else ""))
            d += datetime.timedelta(days=1)
        L.append(f"- {test.strftime('%a %d %b')}: test")
    L += ["", "An item is learned once it is right in three separate sessions."]
    txt = "\n".join(L) + "\n"
    print(txt)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        open(out, "w", encoding="utf-8").write(txt)
        print(f"saved {out}")


def cmd_sheet(inv, out):
    L = [f"# Study sheet: {inv.get('title', '')}", "", "Read it once, then close it and drill. Every line is quoted from the source with its locator.", ""]
    by =collections.OrderedDict()
    for it in inv["items"]:
        if it.get("parent"):
            continue
        by.setdefault(it["locator"], []).append(it)
    for loc, its in by.items():
        L.append(f"## {loc}")
        L.append("")
        for it in its:
            L.append(f"- {it['cue']} **{show(it['answer'])}**")
            L.append(f"  - Source: \"{it['source_line']}\"")
        L.append("")
    txt = "\n".join(L) + "\n"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8").write(txt)
    print(f"saved {out} ({sum(len(v) for v in by.values())} items under {len(by)} headings)")


def cmd_answer(inv, t, today, iid, typed):
    it = next((x for x in inv["items"] if x["id"] == iid), None)
    if it is None:
        sys.exit(f"no item {iid} in the inventory")
    right, slip = grade(it, typed)
    iso = today.isoformat()
    s = t["items"].setdefault(iid, {"sessions_correct": 0, "seen": 0, "misses": 0, "learned": False, "history": []})
    s["seen"] += 1
    t["seq"] = t.get("seq", 0) + 1
    s["seq"] = t["seq"]
    s["history"].append([iso, right])
    td = datetime.date.fromisoformat(t["test_date"]) if t.get("test_date") else None
    if right:
        if s.get("last_right") != iso and s.get("last_miss") != iso:
            s["sessions_correct"] += 1
        s["last_right"] = iso
        if s["sessions_correct"] >= 3:
            s["learned"] = True
        g = gap_days(today, td, max(1, s["sessions_correct"]))
        s["next_due"] = (today + datetime.timedelta(days=g)).isoformat()
        print("Right.")
    else:
        dk = bool(DONT_KNOW.match(typed or ""))
        s["sessions_correct"] = 0
        s["misses"] += 1
        s["learned"] = False
        s["last_miss"] = iso
        s["next_due"] = (today + datetime.timedelta(days=1)).isoformat()
        where = f" The first slip is at position {slip}." if slip else ""
        if is_group(it) and not slip:
            miss, extra = missing_extra(it, typed)
            if miss:
                where += " Missing: " + "; ".join(miss) + "."
            if extra:
                where += " Not in the list: " + "; ".join(extra) + "."
        if not is_group(it) and not dk:
            where += near_miss(it, typed)
        print("Here it is. Counted as a miss: it comes back later in this session, and again at the next review below." if dk else f"Not quite.{where}")
    print(f"Answer: {show(it['answer'])}")
    print(f"Source ({it['locator']}): \"{it['source_line']}\"")
    if not right and it.get("aid"):
        print(f"Memory aid: {it['aid']}")
    status = "learned" if s["learned"] else f"{s['sessions_correct']} of 3 sessions"
    print(f"Status: {status}. Next review: {s['next_due']}.")


def cmd_report(inv, t, today, out):
    st = t["items"]
    items = inv["items"]
    learned = [i for i in items if st.get(i["id"], {}).get("learned")]
    seen = [i for i in items if i["id"] in st and not st[i["id"]].get("learned")]
    unseen = [i for i in items if i["id"] not in st]
    missed = sorted((i for i in items if st.get(i["id"], {}).get("misses")), key=lambda i: (-st[i["id"]]["misses"], items.index(i)))
    L = [f"# Weak item report: {inv.get('title', '')}", "", f"Run {today.strftime('%d %b %y')}." + (f" Test date {datetime.date.fromisoformat(t['test_date']).strftime('%d %b %y')}." if t.get("test_date") else ""), ""]
    L += [f"- Learned (right in three separate sessions): {len(learned)}", f"- In progress: {len(seen)}", f"- Not seen: {len(unseen)}", ""]
    L += ["## Missed items, most missed first", ""]
    if missed:
        for i in missed:
            s = st[i["id"]]
            L.append(f"- {i['id']} ({i['kind']}), missed {s['misses']} of {s['seen']}: {i['cue']} Answer: {show(i['answer'])}. {i['locator']}.")
    else:
        L.append("- none")
    kinds = {}
    for i in items:
        s = st.get(i["id"])
        if s:
            k = kinds.setdefault(i["kind"], [0, 0])
            k[0] += s["seen"] - s["misses"]
            k[1] += s["seen"]
    L += ["", "## By kind", ""] + [f"- {k}: {r} of {n} right" for k, (r, n) in sorted(kinds.items())]
    txt = "\n".join(L) + "\n"
    print(txt)
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        open(out, "w", encoding="utf-8").write(txt)
        print(f"saved {out}")


def cmd_export(inv, out):
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["front", "back", "locator", "kind", "id"])
        for i in inv["items"]:
            w.writerow([i["cue"], show(i["answer"]), i["locator"], i["kind"], i["id"]])
    print(f"exported {len(inv['items'])} cards to {out}")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd = a.pop(0)
    inv_p, tr_p, out = opt(a, "--inventory"), opt(a, "--tracker"), opt(a, "--out")
    today = datetime.date.fromisoformat(opt(a, "--today") or datetime.date.today().isoformat())
    test = opt(a, "--test-date")
    if not inv_p:
        sys.exit("--inventory is required")
    inv = load(inv_p)
    if cmd in ("export", "sheet"):
        if not out:
            sys.exit(f"{cmd} needs --out")
        return cmd_export(inv, out) if cmd == "export" else cmd_sheet(inv, out)
    if not tr_p:
        sys.exit("--tracker is required")
    t = load_tracker(tr_p)
    if test:
        t["test_date"] = test
    if cmd == "next":
        cmd_next(inv, t, today)
    elif cmd == "answer":
        if len(a) < 2:
            sys.exit("answer needs <id> and the typed answer")
        cmd_answer(inv, t, today, a[0], a[1])
    elif cmd == "plan":
        cmd_plan(inv, t, today, out)
    elif cmd == "report":
        cmd_report(inv, t, today, out)
    else:
        sys.exit(__doc__)
    save_tracker(tr_p, t)


if __name__ == "__main__":
    main()
