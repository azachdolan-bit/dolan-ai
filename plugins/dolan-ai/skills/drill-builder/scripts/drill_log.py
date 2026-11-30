#!/usr/bin/env python3
"""Run log for a drill file: append a run and say which level the next run starts at.

Usage:
  python3 drill_log.py next <drill.md>
  python3 drill_log.py log  <drill.md> --score <met>/<applied> --change "<the one change>" [--date YYYY-MM-DD]

The level rule: 80 percent or more moves up one level, under 50 percent moves down one, anything else stays.
Never below Level 1 or past the drill's top level. A run's level is the level the log said for it.
The row is appended to the table under "## Run log" in the drill file itself, so the file carries its own
history into a fresh chat."""
import datetime, re, sys

HEAD = "| Run | Date | Level | Score | One change |"


def read(p):
    return open(p, encoding="utf-8").read()


def rows(text):
    i = text.find(HEAD)
    if i < 0:
        sys.exit("no run log table in the drill file")
    out = []
    for ln in text[i:].splitlines()[2:]:
        m = re.match(r"^\| (\d+) \| ([^|]+) \| (\d+) \| (\d+) of (\d+) \| (.*) \|\s*$", ln)
        if not m:
            break
        out.append((int(m[1]), int(m[3]), int(m[4]), int(m[5])))
    return out


def top(text):
    lv = [int(x) for x in re.findall(r"^- Level (\d+):", text, re.M)]
    return max(lv) if lv else 1


def next_level(text):
    r = rows(text)
    if not r:
        return 1
    _, lvl, met, appl = r[-1]
    pct = met / appl if appl else 0
    if pct >= 0.8:
        lvl += 1
    elif pct < 0.5:
        lvl -= 1
    return min(max(lvl, 1), top(text))


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    cmd, path = a[0], a[1]
    text = read(path)
    if cmd == "next":
        print(f"Next run: Level {next_level(text)} of {top(text)}.")
        return
    if cmd != "log":
        sys.exit(__doc__)
    opts = dict(zip(a[2::2], a[3::2]))
    m = re.fullmatch(r"(\d+)/(\d+)", opts.get("--score", ""))
    if not m or int(m[2]) == 0 or int(m[1]) > int(m[2]):
        sys.exit("--score must be met/applied, met no more than applied, applied above zero")
    change = opts.get("--change", "").strip()
    if not change or any(c in change for c in "—–|"):
        sys.exit("--change must be one line with no dash and no pipe")
    date = datetime.date.fromisoformat(opts.get("--date", datetime.date.today().isoformat()))
    lvl = next_level(text)
    n = len(rows(text)) + 1
    row = f"| {n} | {date.strftime('%d %b %y')} | {lvl} | {m[1]} of {m[2]} | {change} |"
    i = text.find(HEAD)
    lines = text[i:].splitlines()
    k = 2 + len(rows(text))
    lines.insert(k, row)
    new = text[:i] + "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    open(path, "w", encoding="utf-8").write(new)
    print(f"logged run {n} at Level {lvl}: {m[1]} of {m[2]}. Next run: Level {next_level(new)}.")


if __name__ == "__main__":
    main()
