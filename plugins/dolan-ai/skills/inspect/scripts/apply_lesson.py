#!/usr/bin/env python3
"""Write one approved overrides lesson into a new copy of Overrides/<tool>.md (Dolan AI, inspect).

Usage: python3 apply_lesson.py <queue> <YYYY-MM-DD> <tool> --overrides <Overrides folder> --out <file> [--match <words>]

Finds the one pending entry in the queue with that date, that tool, and destination overrides (--match
narrows by words in its Lesson line). The tool must be a skill folder of this plugin. A tool combined
into another in 0.9.0 is read under its new name (OLD below), and the older Overrides file is the starting
point when there is none under the new name. A tool retired in 0.9.0 stops and asks. Reads
<Overrides folder>/<tool>.md, or starts from an empty file when there is none. Adds "- <date>: <Lesson>"
as the last line under "## Lessons", creating the heading at the end of the file when it is absent. Nothing
already in the file is changed. Writes the result to --out, never to the Overrides file itself. The caller
saves --out with _build/save_product.py and then sets the entry's status.
Exit 0 written or already there, 1 stop and ask (no such tool, no entry, more than one entry, empty evidence)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(os.path.dirname(HERE))
TOOLS = {d for d in os.listdir(SKILLS) if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))}
OLD = {"capture-lesson": "debrief", "aar": "debrief", "rules-file": "start", "think": "qc-gates", "capture-source": "study-guide"}
RETIRED = {"week-ahead", "topic-brief", "inbox-triage", "folder-triage", "quiz-builder", "study-app", "share-method", "build-a-skill",
           "add-exemplar", "app-walkthrough-test"}
HEAD = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s+([a-z0-9-]+)\s+(high|medium|low)\s+->\s+(overrides|exemplar|plugin)\s*$", re.M)


def opt(args, k):
    if k in args:
        i = args.index(k)
        if i + 1 >= len(args):
            sys.exit(__doc__)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return None


def field(body, name):
    m = re.search(r"^" + name + r":[ \t]*(.*)$", body, re.M)
    return m.group(1).strip() if m else ""


def stop(msg):
    print("STOP AND ASK  " + msg)
    sys.exit(1)


def main():
    args = sys.argv[1:]
    odir, out, match = opt(args, "--overrides"), opt(args, "--out"), opt(args, "--match")
    if len(args) != 3 or not odir or not out:
        sys.exit(__doc__)
    queue, date, tool = args
    tool = OLD.get(tool, tool)
    if tool in RETIRED:
        stop(f"{tool} was retired in 0.9.0. Ask the user whether the lesson moves to another tool or the rules file, or is rejected as out of date.")
    if tool not in TOOLS:
        stop(f"no skill folder named {tool} in this plugin. Ask the user which tool the lesson is for.")
    parts = HEAD.split(open(queue, encoding="utf-8").read())
    hits = []
    for i in range(1, len(parts), 5):
        d, t, _, dest, body = parts[i:i + 5]
        body = re.split(r"^## ", body, flags=re.M)[0]
        if d == date and OLD.get(t, t) == tool and dest == "overrides" and field(body, "Status") == "pending":
            lesson = field(body, "Lesson")
            if not match or match.lower() in lesson.lower():
                hits.append((lesson, field(body, "Evidence")))
    if not hits:
        stop(f"no pending overrides lesson dated {date} for {tool} in {queue}.")
    if len(hits) > 1:
        stop(f"{len(hits)} pending lessons match. Pass --match with words from the one to apply: " + " | ".join(h[0] for h in hits))
    lesson, evidence = hits[0]
    if not evidence or not lesson:
        stop("the entry has no evidence or no lesson. Reject it with the reason.")
    src = home = os.path.join(odir, tool + ".md")
    for old, new in OLD.items():
        if new == tool and not os.path.isfile(src) and os.path.isfile(os.path.join(odir, old + ".md")):
            src = os.path.join(odir, old + ".md")
    text = open(src, encoding="utf-8").read() if os.path.isfile(src) else ""
    line = f"- {date}: {lesson}"
    if line in text.splitlines():
        print(f"already in {src}. Nothing written.")
        return 0
    lines = text.splitlines()
    at = next((k for k, ln in enumerate(lines) if re.match(r"^##\s+Lessons\s*$", ln)), None)
    if at is None:
        while lines and not lines[-1].strip():
            lines.pop()
        lines += ([""] if lines else []) + ["## Lessons", line]
    else:
        end = next((k for k in range(at + 1, len(lines)) if lines[k].startswith("#")), len(lines))
        last = end
        while last > at + 1 and not lines[last - 1].strip():
            last -= 1
        lines.insert(last, line)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"WROTE  {out}")
    print(f"  from {src}" + ("" if os.path.isfile(src) else " (new file)"))
    print(f"  added under ## Lessons: {line}")
    if src != home:
        print(f"  save it as {home.replace(os.sep, '/')}, the tool's new name, then move {os.path.basename(src)} to _archive")
    return 0


if __name__ == "__main__":
    sys.exit(main())
