#!/usr/bin/env python3
"""Chat exam: one multiple choice question at a time from a spec's quiz, with the key kept out of the chat
until the user locks an answer.

Usage:
  python3 exam.py ask    <spec.json> [--section WORDS] [--source FILE]
  python3 exam.py answer <spec.json> <A|B|C|D> [--source FILE]
  python3 exam.py skip   <spec.json> [--source FILE]
  python3 exam.py status <spec.json>
  python3 exam.py report <spec.json> [--end] [--all] [--root WORKING_FOLDER] [--label]
  python3 exam.py reset  <spec.json>

ask     prints the next question never asked in this cycle, with its lettered options only. A question
        already waiting is shown again instead of a new one. Exit 3 when the bank (or the section) is
        exhausted.
answer  locks the letter for the waiting question, then prints right or wrong, the correct answer, the
        explanation, the section, and the source line. A second answer to the same question is refused.
skip    records the waiting question as missed, then prints the answer, the section, and the source line.
status  prints how many questions this cycle has asked, and the round's score.
report  writes the weak area report to '<working folder>/00 Inbox/<set> - weak areas.md' and prints it:
        accuracy by section, every missed question, the sections to restudy first. --end closes the round.
        --all covers every round. --label puts the AI assistance line at the top. The working folder is
        --root, else the nearest folder above the spec that holds _build, else the highest folder above the
        spec that holds a 00 Inbox, else the parent of the 03 Study folder the spec sits under, else the
        parent of the spec's folder. The save line printed is save_product.py --move when the working
        folder has it, else the plain move with the older version to _archive.
reset   starts a new cycle. Questions missed in the last cycle come first. Each cycle reshuffles the
        options with its own seed, under the same balance and pattern rules.

The tracker is '<spec folder>/_progress/<set> - exam tracker.json', working state created on first use. It
records every question asked, across rounds and sessions. It never stores the correct letter of a waiting question.
Exit 0 ok, 2 refused, 3 bank exhausted."""
import datetime, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_lib as L

LETTERS = "ABCD"
SELF = os.path.abspath(__file__)
LABEL = L.LABEL


def cmdline(sub, spec_path):
    return 'python3 "%s" %s "%s"' % (SELF, sub, os.path.abspath(spec_path))


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def set_name(spec_path):
    stem = os.path.splitext(os.path.basename(spec_path))[0]
    return re.sub(r"(\s*-\s*|\s+)spec$", "", stem, flags=re.I) or stem


def tracker_path(spec_path):
    return os.path.join(os.path.dirname(os.path.abspath(spec_path)), "_progress", "%s - exam tracker.json" % set_name(spec_path))


def ancestors(path):
    d = os.path.dirname(os.path.abspath(path))
    out = [d]
    while os.path.dirname(d) != d:
        d = os.path.dirname(d)
        out.append(d)
    return out


def working_folder(spec_path, root=None):
    """--root, else the nearest folder holding _build, else the highest holding a 00 Inbox, else the parent of the
    03 Study folder the spec sits under, else the parent of the spec's folder."""
    if root:
        return os.path.abspath(root)
    up = ancestors(spec_path)
    for d in up:
        if os.path.isdir(os.path.join(d, "_build")):
            return d
    inboxes = [d for d in up if os.path.isdir(os.path.join(d, "00 Inbox"))]
    if inboxes:
        return inboxes[-1]
    for d in up:
        if os.path.basename(d).lower() == "03 study":
            return os.path.dirname(d)
    return up[1] if len(up) > 1 else up[0]


def qid(q):
    return hashlib.sha1(L.norm(q["q"]).encode("utf-8")).hexdigest()[:10]


def load_spec(path, cycle=1):
    """The spec with options balanced. Cycle 1 uses the spec's seed, each later cycle its own derived seed."""
    raw = L.load(path)
    if cycle > 1:
        raw["seed"] = int(raw.get("seed", 1)) * 1000 + cycle
    spec = L.balance(raw)
    qf, _ = L.quiz_fails(spec)
    if qf or L.trace(spec):
        print("NOT READY: this spec fails the quiz gates. Run gates.py on it and fix every flag first.")
        sys.exit(2)
    return spec


def bank(spec):
    """Every multiple choice question, in spec order, with the section it sits in and the section that teaches it."""
    secs = {s["id"]: s for s in spec["sections"]}
    out = []
    for sid, q in L.all_questions(spec):
        if L.is_recall(q):
            continue
        home = secs.get(sid)
        if home and not home.get("final"):
            tsec = home
        else:
            title = L.locate(spec, q)
            tsec = next((s for s in spec["sections"] if s["title"] == title), home)
        teach = tsec["title"] if tsec else "Practice quiz"
        out.append({"id": qid(q), "q": q, "home": home, "teach": tsec, "sid": sid, "section": teach})
    return out


def load_tracker(spec_path):
    p = tracker_path(spec_path)
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return {"set": set_name(spec_path), "cycle": 1, "round": 1, "pending": None, "priority": [], "history": []}


def save_tracker(spec_path, tr):
    p = tracker_path(spec_path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(tr, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, p)


def matches(item, words):
    """Whole word match against the teaching section's id, title, eyebrow, and branch. A final check question
    counts under the section that teaches it."""
    w = L.norm(words)
    h = item["teach"] or {}
    fields = [h.get("id", ""), h.get("title", ""), h.get("eyebrow", ""), h.get("branch", "")]
    pat = re.compile(r"(?:^| )" + re.escape(w) + r"(?: |$)")
    return bool(w) and any(pat.search(L.norm(f)) for f in fields if f)


def show(item, n, total, note=""):
    q = item["q"]
    lines = []
    if note:
        lines.append(note)
    lines.append("Question %d of %d" % (n, total))
    lines.append("")
    lines.append(q["q"])
    lines.append("")
    for i, o in enumerate(q["o"]):
        lines.append("%s. %s" % (LETTERS[i], o))
    lines.append("")
    lines.append("Lock your answer with one letter.")
    print("\n".join(lines))


def source_line(spec, item, source):
    """The source line the answer comes from: the line in the source file when one is known, else the body sentence."""
    q = item["q"]
    proof = q.get("src") or L.answer_text(q)
    if source and os.path.exists(source):
        for i, ln in enumerate(open(source, encoding="utf-8", errors="replace"), 1):
            if ln.strip() and L._found(proof, L.norm(ln)):
                return "%s (line %d of %s)" % (ln.strip(), i, os.path.basename(source))
    secs = [s for s in spec["sections"] if s["title"] == item["section"]] + spec["sections"]
    for s in secs:
        for sent in re.split(r"(?<=[.!?])\s+", L.plain(s.get("body", ""))):
            if sent.strip() and L._found(proof, L.norm(sent)):
                return sent.strip()
    return proof


def cycle_asked(tr):
    return [h["id"] for h in tr["history"] if h["cycle"] == tr["cycle"]]


def cmd_ask(spec_path, section, source):
    tr = load_tracker(spec_path)
    spec = load_spec(spec_path, tr["cycle"])
    items = bank(spec)
    if source:
        tr["source"] = source
    asked = set(cycle_asked(tr))
    if tr.get("pending"):
        item = next((x for x in items if x["id"] == tr["pending"]["id"]), None)
        if item:
            show(item, len(asked) + 1, len(items), "Still waiting on this question.")
            save_tracker(spec_path, tr)
            return 0
        tr["pending"] = None
    scope = items
    if section:
        scope = [x for x in items if matches(x, section)]
        if not scope:
            names = sorted({"%s (%s)" % (s["title"], s.get("eyebrow") or s["id"]) for s in spec["sections"] if s.get("quiz")})
            print("No section matches '%s'. Sections with questions: %s." % (section, ", ".join(names)))
            return 2
    order = [x for pid in tr.get("priority", []) for x in scope if x["id"] == pid] + scope
    nxt = next((x for x in order if x["id"] not in asked), None)
    if nxt is None:
        missed = len({h["id"] for h in tr["history"] if h["cycle"] == tr["cycle"] and not h["correct"]})
        left = len([x for x in items if x["id"] not in asked])
        where = "in %s" % section if section else "in this set"
        print("BANK EXHAUSTED: all %d questions %s have been asked in cycle %d." % (len(scope), where, tr["cycle"]))
        if section and left:
            print("%d questions remain in other sections." % left)
        print("Offer a reset. It starts cycle %d with the %d missed questions first: %s" % (tr["cycle"] + 1, missed, cmdline("reset", spec_path)))
        save_tracker(spec_path, tr)
        return 3
    tr["pending"] = {"id": nxt["id"], "q": nxt["q"]["q"], "section": nxt["section"], "asked_at": now()}
    save_tracker(spec_path, tr)
    show(nxt, len([x for x in scope if x["id"] in asked]) + 1, len(scope))
    return 0


def cmd_answer(spec_path, letter, source, skip=False):
    tr = load_tracker(spec_path)
    spec = load_spec(spec_path, tr["cycle"])
    items = bank(spec)
    if not tr.get("pending"):
        last = tr["history"][-1] if tr["history"] else None
        if last:
            print("No question is waiting. The last answer, %s, is locked and graded as given. Next question: %s" % (last["locked"], cmdline("ask", spec_path)))
        else:
            print("No question is waiting. Ask first: %s" % cmdline("ask", spec_path))
        return 2
    letter = "skipped" if skip else (letter or "").strip().upper()
    if not skip and (len(letter) != 1 or letter not in LETTERS):
        print("Answer with one letter, A to D. The question is still waiting.")
        return 2
    item = next((x for x in items if x["id"] == tr["pending"]["id"]), None)
    if item is None:
        tr["pending"] = None
        save_tracker(spec_path, tr)
        print("The spec changed since this question was asked. Ask again: %s" % cmdline("ask", spec_path))
        return 2
    q = item["q"]
    right = LETTERS[q["a"]]
    correct = letter == right
    tr["history"].append({"id": item["id"], "q": q["q"], "section": item["section"], "locked": letter, "right": right,
                          "answer": q["o"][q["a"]], "correct": correct, "cycle": tr["cycle"], "round": tr["round"], "at": now()})
    tr["pending"] = None
    if item["id"] in tr.get("priority", []):
        tr["priority"].remove(item["id"])
    save_tracker(spec_path, tr)
    rnd = [h for h in tr["history"] if h["round"] == tr["round"]]
    print("Skipped. Recorded as missed." if skip else "Locked: %s" % letter)
    print("%s. The answer is %s. %s" % ("SKIPPED" if skip else ("CORRECT" if correct else "WRONG"), right, q["o"][q["a"]]))
    print("Why: %s" % q["e"])
    print("Section: %s" % item["section"])
    print("Source line: %s" % source_line(spec, item, source or tr.get("source")))
    print("Asked %d of %d this cycle. Round %d: %d of %d correct." % (
        len(set(cycle_asked(tr))), len(items), tr["round"], sum(1 for h in rnd if h["correct"]), len(rnd)))
    return 0


def cmd_status(spec_path):
    tr = load_tracker(spec_path)
    spec = load_spec(spec_path, tr["cycle"])
    items = bank(spec)
    rnd = [h for h in tr["history"] if h["round"] == tr["round"]]
    print("Cycle %d: %d of %d asked. Round %d: %d of %d correct.%s" % (
        tr["cycle"], len(set(cycle_asked(tr))), len(items), tr["round"], sum(1 for h in rnd if h["correct"]), len(rnd),
        " A question is waiting for a letter." if tr.get("pending") else ""))
    return 0


def cmd_report(spec_path, end, every, root=None, label=False):
    tr = load_tracker(spec_path)
    spec = load_spec(spec_path, tr["cycle"])
    hist = tr["history"] if every else [h for h in tr["history"] if h["round"] == tr["round"]]
    order = [s["title"] for s in spec["sections"]]
    stats = {}
    for h in hist:
        st = stats.setdefault(h["section"], [0, 0])
        st[0] += 1
        st[1] += 1 if h["correct"] else 0
    scope = "all rounds" if every else "round %d" % tr["round"]
    out = ([LABEL, ""] if label else []) + ["# Weak areas: %s" % spec["title"], "", "%s, %s. Cycle %d." % (scope.capitalize(), now(), tr["cycle"]), ""]
    out += ["## Accuracy by section", ""]
    if stats:
        out += ["| Section | Asked | Correct | Accuracy |", "|---|---|---|---|"]
        for sec in sorted(stats, key=lambda x: order.index(x) if x in order else 99):
            a, c = stats[sec]
            out.append("| %s | %d | %d | %d%% |" % (sec, a, c, round(100.0 * c / a)))
        a = sum(v[0] for v in stats.values())
        c = sum(v[1] for v in stats.values())
        out.append("| All | %d | %d | %d%% |" % (a, c, round(100.0 * c / a)))
    else:
        out.append("No questions answered in %s." % scope)
    missed = [h for h in hist if not h["correct"]]
    out += ["", "## Missed questions", ""]
    if missed:
        out += ["| # | Section | Question | Locked | Correct answer |", "|---|---|---|---|---|"]
        for i, h in enumerate(missed, 1):
            out.append("| %d | %s | %s | %s | %s. %s |" % (i, h["section"], h["q"].replace("|", "/"), h["locked"], h["right"], h["answer"].replace("|", "/")))
    else:
        out.append("Nothing missed.")
    out += ["", "## Restudy first", ""]
    weak = [s for s in stats if stats[s][0] > stats[s][1]]
    weak.sort(key=lambda s: (-(stats[s][0] - stats[s][1]), stats[s][1] / stats[s][0], order.index(s) if s in order else 99))
    if weak:
        for i, s in enumerate(weak, 1):
            m = stats[s][0] - stats[s][1]
            out.append("%d. %s: %d missed of %d" % (i, s, m, stats[s][0]))
    else:
        out.append("No section to restudy.")
    text = "\n".join(out) + "\n"
    wf = working_folder(spec_path, root)
    inbox = os.path.join(wf, "00 Inbox")
    os.makedirs(inbox, exist_ok=True)
    p = os.path.join(inbox, "%s - weak areas.md" % set_name(spec_path))
    open(p, "w", encoding="utf-8").write(text)
    topic = os.path.dirname(os.path.abspath(spec_path))
    print(text)
    print("Written to the inbox: %s" % p)
    sp = os.path.join(wf, "_build", "save_product.py")
    if os.path.isfile(sp):
        rel_topic = os.path.relpath(topic, wf).replace(os.sep, "/")  # save_product.py takes the topic folder relative to the working folder
        rel_file = os.path.relpath(p, wf).replace(os.sep, "/")
        print('Save it, from the working folder: python3 _build/save_product.py "%s" "%s" --move' % (rel_file, rel_topic))
    else:
        print("Save it: this folder has no _build/save_product.py. Move any older '%s - weak areas.md' in %s to its _archive "
              "folder with its version and date appended, then move this file to %s under its plain name." % (set_name(spec_path), topic, topic))
    if end:
        tr["round"] += 1
        save_tracker(spec_path, tr)
        print("Round closed. The next answer starts round %d." % tr["round"])
    return 0


def cmd_reset(spec_path):
    tr = load_tracker(spec_path)
    load_spec(spec_path, tr["cycle"])
    last = {}
    for h in tr["history"]:
        if h["cycle"] == tr["cycle"]:
            last[h["id"]] = h["correct"]
    missed = [i for i, c in last.items() if not c]
    tr["cycle"] += 1
    tr["pending"] = None
    tr["priority"] = missed
    save_tracker(spec_path, tr)
    print("Cycle %d started. %d missed questions come first. History is kept for the report." % (tr["cycle"], len(missed)))
    return 0


def main(argv):
    if len(argv) < 3 or argv[1] not in ("ask", "answer", "skip", "status", "report", "reset"):
        print(__doc__)
        return 2
    cmd, spec_path, rest = argv[1], argv[2], argv[3:]
    opt = {"--section": None, "--source": None, "--root": None}
    flags, pos = set(), []
    it = iter(rest)
    for a in it:
        if a in opt:
            opt[a] = next(it, None)
        elif a.startswith("--"):
            flags.add(a)
        else:
            pos.append(a)
    if cmd == "ask":
        return cmd_ask(spec_path, opt["--section"], opt["--source"])
    if cmd == "answer":
        return cmd_answer(spec_path, pos[0] if pos else "", opt["--source"])
    if cmd == "skip":
        return cmd_answer(spec_path, "", opt["--source"], skip=True)
    if cmd == "status":
        return cmd_status(spec_path)
    if cmd == "report":
        return cmd_report(spec_path, "--end" in flags, "--all" in flags, opt["--root"], "--label" in flags)
    return cmd_reset(spec_path)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
