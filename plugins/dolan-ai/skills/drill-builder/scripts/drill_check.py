#!/usr/bin/env python3
"""Gate for a drill file: the shape a fresh chat needs, every checklist line traced to the user's source.

Usage: python3 drill_check.py <drill.md> --source <file> [<file> ...] [--names <names.txt>]

Blocks (exit 1):
- the ten sections missing, out of order, or joined by a section the template does not have
- a checklist line not written as  - [Cn] <behavior> (<locator>): "<quote>"  or a quote not found in the sources
- fewer than two or more than five key points, a key point naming a check that does not exist, a check no
  key point names
- fewer than three levels in the difficulty ladder
- role player rules without "stay in character", without "never coach", or with no turn limit of 40 words
  or fewer
- a debrief that does not quote the learner, or has no what went well, what to change, and next run lines
- no run log table
- a title before a capitalized name (Mr., Ms., Mrs., Dr.), or any name in the --names file
- a pointer to a file the chat will not have (see the attached handout)
- no hint word for a learner who freezes, or no short debrief for voice mode
- a debrief that shows no filled run log line (run, date, level, score, the one change) for the next run
- an em dash or an en dash
Warns (does not block) when the role player is <PERSON> and the scene does not say it is the real person
the drill is about: a made up role takes an invented first name.
Prints the counts. Exit 0 when nothing blocks."""
import os, re, sys

SECTIONS = ["How to use", "The skill", "Key points", "Checklist", "The scene", "Role player rules",
            "Difficulty ladder", "Debrief", "Run log", "Stop rule"]
LOG_HEAD = "| Run | Date | Level | Score | One change |"
LOG_ROW = re.compile(r"^\|\s*\d+\s*\|\s*\d{2} \w{3} \d{2}\s*\|\s*\d+\s*\|\s*\d+ of \d+\s*\|[^|]*\w[^|]*\|\s*$", re.M)
REAL = re.compile(r"(?i)the real person (?:this|the) drill is about")


def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[*_`]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def split_sections(text):
    parts = re.split(r"^## (.+?)\s*$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def main():
    a = sys.argv[1:]
    if not a or "--source" not in a:
        sys.exit(__doc__)
    names_file = None
    if "--names" in a:
        i = a.index("--names")
        names_file = a[i + 1]
        del a[i:i + 2]
    path = a[0]
    srcs = a[a.index("--source") + 1:]
    text = open(path, encoding="utf-8").read()
    src = norm(" ".join(open(p, encoding="utf-8", errors="ignore").read() for p in srcs))
    fails, warns = [], []
    secs = split_sections(text)
    heads = [h for h, _ in secs]
    body = {h: b for h, b in secs}
    extra = [h for h in heads if h not in SECTIONS]
    for h in extra:
        fails.append(f"section '{h}' is not in the template")
    present = [h for h in heads if h in SECTIONS]
    for h in SECTIONS:
        if h not in present:
            fails.append(f"section '{h}' is missing")
    if [h for h in SECTIONS if h in present] != present:
        fails.append("sections are out of the template's order: " + ", ".join(present))

    # Checklist
    checks = {}
    for ln in body.get("Checklist", "").splitlines():
        if not ln.startswith("- [C"):
            continue
        m = re.match(r'^- \[C(\d+)\] (.+?) \(([^()]+)\): "(.+)"\s*$', ln)
        if not m:
            fails.append(f"checklist line not in the form - [Cn] behavior (locator): \"quote\": {ln[:90]}")
            m2 = re.match(r"^- \[C(\d+)\]", ln)
            if m2:
                checks["C" + m2[1]] = ln
            continue
        cid, quote = "C" + m[1], m[4]
        if cid in checks:
            fails.append(f"{cid} appears twice")
        checks[cid] = ln
        if norm(quote).rstrip(".") not in src:
            fails.append(f"{cid} quote not found in the source: \"{quote[:80]}\"")
    if not checks:
        fails.append("no checklist lines")

    # Key points
    kp = [ln for ln in body.get("Key points", "").splitlines() if re.match(r"^\d+\. ", ln)]
    if not 2 <= len(kp) <= 5:
        fails.append(f"{len(kp)} key points, want two to five")
    named = set()
    for ln in kp:
        m = re.search(r"\(checks? ([C\d, ]+)\)\s*$", ln)
        if not m:
            fails.append(f"key point names no checks: {ln[:80]}")
            continue
        ids = {x.strip() for x in m[1].split(",") if x.strip()}
        for x in ids:
            if x not in checks:
                fails.append(f"key point names {x}, which is not in the checklist")
        named |= ids
    for cid in checks:
        if cid not in named:
            fails.append(f"{cid} is named by no key point")

    # Ladder
    levels = re.findall(r"^- Level (\d+):", body.get("Difficulty ladder", ""), re.M)
    if len(levels) < 3:
        fails.append(f"{len(levels)} levels in the difficulty ladder, want three or more")

    # Role player rules
    rr = body.get("Role player rules", "").lower()
    if "stay in character" not in rr:
        fails.append("role player rules do not say stay in character")
    if "never coach" not in rr:
        fails.append("role player rules do not say never coach during the scene")
    lim = re.search(r"under (\d+) words", rr)
    if not lim:
        fails.append("role player rules set no turn length")
    elif int(lim[1]) > 40:
        fails.append(f"turns under {lim[1]} words are too long for voice, want 40 or fewer")

    # Debrief
    db = body.get("Debrief", "").lower()
    for need, msg in (("quote", "the debrief does not quote the learner"), ("went well", "the debrief has no what went well line"),
                      ("change", "the debrief has no what to change line"), ("next run", "the debrief has no next run line")):
        if need not in db:
            fails.append(msg)

    if '"hint"' not in body.get("How to use", "") or '"hint"' not in body.get("Role player rules", ""):
        fails.append('no "hint" word in How to use and the role player rules')
    if not LOG_ROW.search(body.get("Debrief", "")):
        fails.append("the debrief shows no filled run log line for the next run, such as | 2 | 03 Dec 26 | 2 | 6 of 8 | <the one change> |")
    if "voice mode" not in db:
        fails.append("the debrief has no short form for voice mode")

    # Run log
    if LOG_HEAD not in body.get("Run log", ""):
        fails.append(f"no run log table with the header {LOG_HEAD}")

    # Names and pointers
    for m in re.finditer(r"\b(Mr|Mrs|Ms|Dr)\.? [A-Z][a-z]+", text):
        fails.append(f"a real name: {m.group(0)}. Use <PERSON>")
    if names_file:
        for n in (l.strip() for l in open(names_file, encoding="utf-8")):
            if n and re.search(r"\b" + re.escape(n) + r"\b", text, re.I):
                fails.append(f"a name from the names file: {n}")
    for m in re.finditer(r"(?i)\b(see|refer to|check|open|read) the (attached|uploaded)?\s*(handout|file|document|pdf|policy)\b|\battached (handout|file|document)", text):
        if "paste this" not in m.group(0).lower():
            fails.append(f"points to a file the chat will not have: \"{m.group(0)}\"")
    scene = body.get("The scene", "") + body.get("Role player rules", "")
    if "<PERSON>" in scene and not REAL.search(scene):
        warns.append("the role player is <PERSON>. A made up role takes an invented first name. Keep <PERSON> only for a real person the drill is about, and say so in the scene: \"<PERSON>, the real person this drill is about\"")
    for ch, nm in (("—", "em dash"), ("–", "en dash")):
        if ch in text:
            fails.append(f"an {nm}")

    print(f"# Drill check: {os.path.basename(path)}\n")
    print(f"{len(kp)} key points, {len(checks)} checklist lines, {len(levels)} levels.\n")
    if warns:
        print("## Warnings")
        for n, w in enumerate(warns, 1):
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
