#!/usr/bin/env python3
"""Check a topic brief or a timed, braided talk script against references/brief-shape.md and script-and-card.md.

Usage:
  python3 brief_check.py <brief.md> --kind brief [--sources <file> ...] [--numbers]
  python3 brief_check.py <script.md> --kind script [--sources <file> ...] [--element "<work>"] [--format 1,3,1] [--numbers]

Both kinds: a Topic line, every number traced to a row of the sources table, a lines not to say list
(a bullet that opens with a quoted line is a line that must never appear in the text), and no em or en dashes.
With --sources, every quote of four words or more is verbatim in a source.
Brief: the opening paragraph names the topic. One Context section, one paragraph, 120 words or fewer.
Every row of the sources table names its source. With --sources, every number said (digits or number words
such as "eleven" or "four or five") is found in a source file, not only in the table.
Script: a Braids line names two or three strands, and every strand is spoken in at least two timed sections
and again in the last one. Run time at the stated pace inside the Limit (reported at 130 and 150 too, a number
of three digits or more counted as the words it takes to say it). With a Minimum line, the run reaches it.
Every time mark within 20 seconds of where
the words put it. The format split when --format is given, the close at least its part less 30 seconds. No line from lines not to say spoken. With
--element, the work the assignment asks the talk to show is named in the sources table and quoted in the script.
--numbers lists every number with its sentence and its table rows, for the scope read the checker cannot do.
Exit 0 when everything passes, 1 otherwise. Sources may be .md, .txt, .html, .pdf (pdftotext), .docx."""
import argparse, os, re, subprocess, sys, zipfile

STOP = set("""the and for with from that this into over under about their there then than when what which while
were been being have has had does done will would could should against during after before where
more most less least very just only also each every other some such""".split())
FACT_HEAD = re.compile(r"where every fact|sources? table|^sources?$", re.I)
NOT_SAY_HEAD = re.compile(r"lines? (?:not to|to not) say|do not say", re.I)
AFTER_HEADS = re.compile(r"where every fact|^sources?$|lines? (?:not to|to not) say|do not say|^gaps?$|^maps?", re.I)
TIMED = re.compile(r"\d{1,2}:\d{2}\s*$")


def read(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        try:
            r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True)
        except FileNotFoundError:
            sys.exit("pdftotext is not installed. Capture %s to a text file with capture-source and pass that instead." % path)
        return r.stdout
    if ext == ".docx":
        x = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "ignore")
        return re.sub(r"<[^>]+>", " ", x.replace("</w:p>", "\n"))
    return open(path, encoding="utf-8", errors="ignore").read()


def sections(text):
    out, head, buf = [], None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.*)", line)
        if m:
            out.append((head, "\n".join(buf)))
            head, buf = m.group(1).strip(), []
        else:
            buf.append(line)
    out.append((head, "\n".join(buf)))
    return out


def spoken(body):
    body = re.sub(r"\*\([^)]*\)\*", " ", body)
    body = re.sub(r"\[[^\]]*\]", " ", body)
    return re.sub(r"[*_`>#]", " ", body)


def words(t):
    return re.findall(r"[A-Za-z0-9]+(?:['’][A-Za-z]+)?", t)


def spoken_count(t):
    """Words as spoken: a number of three digits takes two words aloud, four or more three."""
    n = 0
    for w in words(t):
        n += 1
        if w.isdigit() and len(w) >= 3:
            n += 1 if len(w) == 3 else 2
    return n


def norm(t):
    t = t.replace("’", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", t.lower()).split())


NUMRX = re.compile(r"(?<![A-Za-z0-9.,])(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:st|nd|rd|th|d)?(?![A-Za-z0-9])")


WORDNUM = {w: str(i) for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split())}
WORDNUM.update({w: str(i * 10) for i, w in zip(range(3, 10), "thirty forty fifty sixty seventy eighty ninety".split())})
WORDNUM.update({"hundred": "100", "thousand": "1000", "dozen": "12"})
SKIPWORD = {"zero", "one"}
WORDRX = re.compile(r"\b(" + "|".join(sorted(WORDNUM, key=len, reverse=True)) + r")\b", re.I)


def digits(t):
    """The text with number words written as digits, so a spelled number is traced like a written one."""
    return WORDRX.sub(lambda m: WORDNUM[m.group(1).lower()], t)


def numbers(t):
    """Every number said, written as digits or as a word ("eleven", "four or five"). "one" and "zero" are skipped."""
    t = WORDRX.sub(lambda m: m.group(0) if m.group(1).lower() in SKIPWORD else WORDNUM[m.group(1).lower()], t)
    return [m.group(1).replace(",", "") for m in NUMRX.finditer(t)]


def traced(n, table):
    return re.search(r"(?<!\d)" + re.escape(n) + r"(?!\d)", digits(table).replace(",", "")) is not None


def empty_source_rows(table):
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table.splitlines()
            if r.strip().startswith("|") and not re.match(r"^\|\s*:?-", r.strip())]
    return [r[0] for r in rows[1:] if len(r) < 2 or not r[1]]


def forbidden(text):
    """The lines a lines not to say list forbids: each bullet that opens with a quoted line."""
    notsay = "\n".join(b for h, b in sections(text) if h and NOT_SAY_HEAD.search(h))
    out = []
    for b in notsay.splitlines():
        m = re.match(r'^\s*[-*]\s*["“]([^"”]+)["”]', b)
        if m and norm(m.group(1)):
            out.append(m.group(1))
    return out


def spoken_text(text):
    """Only what the speaker says: the timed sections, without the sources table or lines not to say."""
    return "\n".join(spoken(b) for h, b in sections(text) if h and TIMED.search(h) and not AFTER_HEADS.search(h))


def mmss(s):
    m, sec = s.split(":")
    return int(m) * 60 + int(sec)


def fmt(sec):
    return "%d:%02d" % (sec // 60, round(sec % 60))


def quotes(t):
    t = t.replace("“", '"').replace("”", '"')
    return [q.strip() for q in re.findall(r'"([^"]+)"', t)]


def check(text, kind, sources=(), element=None, fmt_split=None):
    res = []

    def ok(c, m):
        res.append((bool(c), m))

    tm = re.search(r"^Topic:\s*(.+)$", text, re.M)
    ok(tm, "has a Topic line with the topic as assigned")
    topic = tm.group(1) if tm else ""
    secs = sections(text)
    table = "\n".join(b for h, b in secs if h and FACT_HEAD.search(h))
    ok(table.strip(), "has a 'Where every fact comes from' sources table")
    notsay = "\n".join(b for h, b in secs if h and NOT_SAY_HEAD.search(h))
    bullets = [ln for ln in notsay.splitlines() if ln.strip().startswith(("-", "*"))]
    ok(bullets, "has a lines not to say list with at least one line")
    content = [(h, b) for h, b in secs if not (h and AFTER_HEADS.search(h))]
    body_text = "\n".join(b for h, b in content)
    body_text = re.sub(r"^(Topic|Limit|Pace|Run time|Built|Braids|Cue card).*$", "", body_text, flags=re.M | re.I)
    if kind == "script":
        body_text = "\n".join(spoken(b) for h, b in content if h and TIMED.search(h))
    untraced = sorted(set(x for x in numbers(body_text) if not traced(x, table)), key=lambda x: int(x))
    ok(not untraced, "every number is traced to a row of the sources table" + (". Untraced: " + ", ".join(untraced) if untraced else ""))
    blank = empty_source_rows(table)
    ok(not blank, "every row of the sources table names its source" + (". Blank: " + " | ".join(b[:40] for b in blank) if blank else ""))
    if sources:
        raw = [read(s) for s in sources]
        unfound = sorted(set(x for x in numbers(body_text) if not any(traced(x, r) for r in raw)), key=lambda x: int(x))
        ok(not unfound, "every number said is found in a source file" + (". Not in any source: " + ", ".join(unfound) if unfound else ""))
    said = norm(body_text)
    spoken_bad = []
    for b in bullets:
        m = re.match(r'^\s*[-*]\s*["“]([^"”]+)["”]', b)
        if m and norm(m.group(1)) and norm(m.group(1)) in said:
            spoken_bad.append(m.group(1))
    ok(not spoken_bad, "no line from lines not to say appears in the text" + (". Found: " + " | ".join(spoken_bad) if spoken_bad else ""))
    ok(not re.search("[–—]", text), "no em or en dashes")
    src_text = {s: norm(read(s)) for s in sources}
    long_q = [q for q in quotes(body_text) if len(words(q)) >= 4]
    if sources:
        missing = [q for q in long_q if not any(norm(q) in t for t in src_text.values())]
        ok(not missing, "every quote of four words or more is verbatim in a source" + (". Not found: " + " | ".join(missing) if missing else ""))
    if kind == "brief":
        topic_words = [w.lower() for w in words(topic) if len(w) >= 4 and w.lower() not in STOP]
        first = ""
        for h, b in secs[:1]:
            paras = [p.strip() for p in re.split(r"\n\s*\n", b) if p.strip() and not p.strip().startswith(("#", "Topic:"))]
            first = paras[0] if paras else ""
        hit = [w for w in topic_words if w in first.lower()]
        ok(topic_words and len(hit) * 2 >= len(topic_words), "the opening paragraph names the topic (%d of %d topic words)" % (len(hit), len(topic_words)))
        ctx = [(h, b) for h, b in secs if h and re.search(r"context|background|history", h, re.I)]
        ok(len(ctx) == 1, "exactly one Context section, a heading with context, background, or history counting as one (found %d)" % len(ctx))
        if ctx:
            paras = [p for p in re.split(r"\n\s*\n", ctx[0][1]) if p.strip()]
            nw = len(words(ctx[0][1]))
            ok(len(paras) == 1 and nw <= 120, "context is one paragraph of 120 words or fewer (%d paragraphs, %d words)" % (len(paras), nw))
        return res
    lm = re.search(r"^Limit:\s*(\d{1,2}:\d{2})", text, re.M)
    pm = re.search(r"Pace:\s*(\d+)", text)
    ok(lm, "has a Limit line")
    limit = mmss(lm.group(1)) if lm else 0
    pace = int(pm.group(1)) if pm else 140
    timed = [(h, spoken(b)) for h, b in content if h and TIMED.search(h)]
    ok(timed, "sections carry time marks")
    counts = [spoken_count(b) for h, b in timed]
    total = sum(counts)
    run = total * 60.0 / pace
    ok(limit and run <= limit, "run time %s at %d wpm is inside the %s limit (%d words as spoken, %s at 130, %s at 150)" % (fmt(run), pace, fmt(limit), total, fmt(total * 60 / 130), fmt(total * 60 / 150)))
    mn = re.search(r"Minimum:\s*(\d{1,2}:\d{2})", text)
    if mn:
        ok(run >= mmss(mn.group(1)), "run time %s at %d wpm reaches the %s minimum" % (fmt(run), pace, mn.group(1)))
    marks = [mmss(re.search(r"(\d{1,2}:\d{2})\s*$", h).group(1)) for h, b in timed]
    ok(marks and marks[0] == 0 and marks == sorted(marks), "time marks start at 0:00 and run in order")
    off, cum = [], 0
    for (h, b), c, mk in zip(timed, counts, marks):
        at = cum * 60.0 / pace
        if abs(at - mk) > 20:
            off.append("%s marked %s, words put it at %s" % (re.sub(r"\s*\d{1,2}:\d{2}\s*$", "", h), fmt(mk), fmt(at)))
        cum += c
    ok(not off, "every time mark is within 20 seconds of where the words put it" + (". " + ". ".join(off) if off else ""))
    if fmt_split:
        a, b_, c = fmt_split
        ok(len(marks) > 1 and marks[1] <= a * 60 + 30, "the body starts by %s (format %s)" % (fmt(a * 60 + 30), ",".join("%g" % x for x in fmt_split)))
        ok(marks and marks[-1] >= (a + b_) * 60 - 30, "the close starts no earlier than %s (format %s)" % (fmt((a + b_) * 60 - 30), ",".join("%g" % x for x in fmt_split)))
        close = counts[-1] * 60.0 / pace if counts else 0
        ok(close >= c * 60 - 30, "the close runs %s, at least %s (format %s)" % (fmt(close), fmt(max(0, c * 60 - 30)), ",".join("%g" % x for x in fmt_split)))
    bm = re.search(r"^Braids:\s*(.+)$", text, re.M)
    strands = [s.strip() for s in bm.group(1).split("|") if s.strip()] if bm else []
    ok(2 <= len(strands) <= 3, "has a Braids line naming two or three strands, split by | (found %d)" % len(strands))
    if strands and timed:
        normed = [norm(b) for h, b in timed]
        weak = []
        for s in strands:
            ns = norm(s)
            where = [i for i, t in enumerate(normed) if ns in t]
            if len(where) < 2 or (len(normed) - 1) not in where:
                weak.append("'%s' in %d sections%s" % (s, len(where), "" if (len(normed) - 1) in where else ", not in the close"))
        ok(not weak, "every strand is spoken in at least two timed sections and again in the last" + (". Weak: " + ". ".join(weak) if weak else ""))
    if element:
        ok(element.lower() in table.lower(), "the sources table names %s" % element)
        key = re.sub(r"[^a-z0-9]", "", element.lower())
        esrc = [t for s, t in src_text.items() if key in re.sub(r"[^a-z0-9]", "", (os.path.basename(s) + t[:3000]).lower())]
        if esrc:
            ok(any(norm(q) in t for q in long_q for t in esrc), "the script quotes %s, not just names it" % element)
        else:
            ok(False, "the script quotes %s (pass its copy with --sources to verify the words)" % element)
    return res


def numbers_report(text, kind):
    """Every number, the sentence it is said in, and the table rows that carry it. The checker proves a number
    is sourced, not that it is said at the right scope, so this list is for that read."""
    secs = sections(text)
    rows = [ln for h, b in secs if h and FACT_HEAD.search(h) for ln in b.splitlines() if ln.startswith("|")]
    body = [b for h, b in secs if not (h and AFTER_HEADS.search(h))]
    if kind == "script":
        body = [spoken(b) for h, b in secs if h and TIMED.search(h)]
    out = ["Numbers to read for scope (number | sentence | rows):"]
    for sent in re.split(r"(?<=[.!?])\s+", " ".join(" ".join(body).split())):
        for x in dict.fromkeys(numbers(sent)):
            hits = [r.strip() for r in rows if traced(x, r)]
            out.append("- %s | %s | %s" % (x, sent[:140], " || ".join(hits) or "NO ROW"))
    return "\n".join(out)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--kind", choices=["brief", "script"], required=True)
    ap.add_argument("--sources", nargs="*", default=[])
    ap.add_argument("--element", help="the work whose passage the assignment asks the talk to show")
    ap.add_argument("--format")
    ap.add_argument("--numbers", action="store_true", help="also list every number with its sentence and its table rows")
    a = ap.parse_args()
    split = [float(x) for x in a.format.split(",")] if a.format else None
    if split and len(split) != 3:
        sys.exit("--format takes three parts in minutes, the opening, the body, and the close, such as 1,3,1")
    text = open(a.file, encoding="utf-8").read()
    res = check(text, a.kind, a.sources, a.element, split)
    if a.numbers:
        print(numbers_report(text, a.kind))
    for i, (c, m) in enumerate(res, 1):
        print("%2d. %s  %s" % (i, "PASS" if c else "FAIL", m))
    bad = sum(1 for c, _ in res if not c)
    print("-> %d of %d pass" % (len(res) - bad, len(res)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
