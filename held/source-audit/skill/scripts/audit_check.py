#!/usr/bin/env python3
"""Check a source audit report against the source audit standard.

Usage: audit_check.py <report.md> [--source <file> ...] [--draft] [--label]

Fails: a missing header line (Source, Audited in DD Mon YY, Scope, Searched, Fixes), numbering that is not
plain 1, 2, 3 or is out of sequence, a finding without both ends, a quoted end with no locator, an absence end
with no rendered search set, no Consequence line, a severity label or a characterizing word outside a quotation,
a fix when fixes were not requested, a counted claim with no Count line or with item rows that do not match it,
an item row with no Where, a quote not found verbatim in any --source file, a dash, a semicolon outside a
quotation, and (unless --draft) a missing Gate record file beside the report. --label requires the assisted
work line. Exit 0 = pass.
"""
import os, re, sys

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
HEADERS = ("Source", "Audited", "Scope", "Searched", "Fixes")
ENDS = {1: "One place", 2: "The other"}
SEVERITY = r"\b(critical|major|minor|severe|serious|trivial|cosmetic|blocker|showstopper|egregious|glaring|sloppy|careless|blatant|clearly|obviously|plainly|unacceptable|embarrassing|severity|priority)\b"
LEVEL = r"(?i)(\((high|medium|low)\)|\[(high|medium|low)\]|\b(severity|priority|impact|risk)\s*[:=]?\s*(high|medium|low)\b|^\s*(\d+\.\s*)?(high|medium|low)\s*[:.]\s)"
FIX = [r"\bshould (read|be|say|state|list)\b", r"(^|[.:]\s+)(change|correct|replace|amend|update|revise|rename)\b[^.]{0,40}\b(to|with)\b",
       r"\b(suggested|proposed|recommended) (fix|change|correction|wording|text)\b", r"\bcorrected text\b",
       r"\bwe recommend\b", r"\brecommend(ed)? that\b"]
NUMWORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
            "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20}
LOCWORDS = {"page", "pages", "step", "steps", "recipe", "recipes", "section", "sections", "item", "items", "line",
            "lines", "no", "number", "chapter", "chapters", "rule", "rules", "objective", "objectives", "lesson",
            "lessons", "part", "parts", "finding", "findings", "paragraph", "paragraphs", "table", "figure", "slide",
            "question", "week", "unit", "module", "appendix", "entry", "repair", "and", "to", "row", "rows"}
UNITS = {"degrees", "minutes", "hours", "seconds", "days", "weeks", "months", "years", "cups", "tablespoons",
         "teaspoons", "pounds", "ounces", "grams", "dollars", "cents", "percent", "inches", "feet", "miles", "meters",
         "liters", "quarts", "pints", "cloves", "cans", "loaves", "servings", "people", "times", "members", "am", "pm"}
PAIR = {"places", "statements", "ends", "amounts", "dates", "figures", "versions", "names", "values", "numbers",
        "sections", "pages", "rules", "documents", "things", "answers", "spellings", "titles", "times", "temperatures"}


STOP = {"and", "or", "by", "to", "in", "on", "at", "for", "from", "with", "but", "than", "while", "where", "when",
        "which", "that", "the", "a", "an", "is", "are", "was", "were"}
VERBS = {"this", "its", "has", "was", "does", "is", "lists", "gives", "says", "states", "shows", "includes", "contains",
         "uses", "needs", "calls", "reads", "makes", "serves", "bakes", "takes", "asks", "means", "appears", "names",
         "counts", "matches", "differs", "disagrees", "requires", "bars", "pays", "opens", "less", "unless", "plus"}
MONTHS = {"january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"}


def strip_quotes(s):
    return re.sub(r'"[^"]*"', '""', s)


def norm(s):
    return re.sub(r"\s+", " ", s.replace(chr(0x201C), '"').replace(chr(0x201D), '"').replace(chr(0x2019), "'")).strip()


def load_source(p):
    if p.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
            return " ".join((pg.extract_text() or "") for pg in PdfReader(p).pages)
        except Exception as e:
            print(f"WARN could not read {p} ({e})")
            return ""
    return open(p, encoding="utf-8", errors="replace").read()


def counted_numbers(text):
    """Numbers in prose (outside quotes) that count a plural thing: 8 ingredients, three of the 12 recipes."""
    t = strip_quotes(text).lower()
    words = re.findall(r"\$?[\d/.,]+|[a-z]+", t)
    out = []
    for i, w in enumerate(words):
        if w.startswith("$"):
            continue
        if re.fullmatch(r"\d+", w):
            n = int(w)
        elif w in NUMWORDS:
            n = NUMWORDS[w]
        else:
            continue
        prev = words[i - 1] if i else ""
        if prev in LOCWORDS or prev in ("of",) and i > 1 and words[i - 2] in LOCWORDS:
            continue
        if prev in MONTHS:
            continue
        nxt = []
        for x in words[i + 1:i + 4]:
            if x in STOP:
                break
            nxt.append(x)
        if words[i + 1:i + 2] == ["of"]:
            continue  # "8 of the 9 stated ingredients": the noun belongs to the next number
        noun = next((x for x in nxt if re.fullmatch(r"[a-z]{3,}s", x) and x not in VERBS), None)
        if not noun or noun in UNITS:
            continue
        if any(x in UNITS for x in nxt[:nxt.index(noun)]):
            continue
        if n == 2 and noun in PAIR:
            continue
        if n == 1:
            continue
        out.append((n, noun))
    return out


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
        return 2
    path = a[0]
    draft = "--draft" in a
    label = "--label" in a
    sources = [a[i + 1] for i, x in enumerate(a) if x == "--source" and i + 1 < len(a)]
    text = open(path, encoding="utf-8").read()
    src = " ".join(norm(load_source(s)) for s in sources)
    fails, warns = [], []

    if chr(0x2014) in text or chr(0x2013) in text:
        fails.append("an em or en dash is in the report. Rewrite the sentence")
    if label and LABEL not in text:
        fails.append(f'the label line is missing. Put "{LABEL}" at the top')

    head = text.split("## Findings")[0]
    for h in HEADERS:
        m = re.search(rf"^{h}:(.*)$", head, re.M)
        if not m:
            fails.append(f"header: no {h} line")
        elif h != "Searched" and not m.group(1).strip():
            fails.append(f"header: {h} is empty")
    m = re.search(r"^Audited:\s*(.*)$", head, re.M)
    if m and not re.fullmatch(r"\d{1,2} [A-Z][a-z]{2} \d{2}", m.group(1).strip()):
        fails.append("header: the Audited date is not in DD Mon YY form (30 Nov 26)")
    sh = re.search(r"^Searched:(.*?)(?=^[^-\s])", head + "\nEND", re.M | re.S)
    slines = [l for l in (sh.group(1).splitlines() if sh else []) if l.strip()]
    printed_all = bool(slines) and all(re.search(r"rendered|as printed", l, re.I) for l in slines)
    fixes_ok = bool(re.search(r"^Fixes:\s*requested", head, re.M | re.I))
    if not draft:
        m = re.search(r"^Gate record:\s*(.+)$", head, re.M)
        if not m:
            fails.append("header: no Gate record line. Run Gate 0 and Gate 1 and build the gate record, or check a draft with --draft")
        else:
            gp = os.path.join(os.path.dirname(os.path.abspath(path)), m.group(1).strip())
            g = open(gp, encoding="utf-8").read() if os.path.exists(gp) else ""
            if not g:
                fails.append(f"the gate record file {m.group(1).strip()} is not beside the report")
            elif not (re.search(r"^Gate 0:.*drafted.*surviv", g, re.M | re.I) and re.search(r"^Gate 1:", g, re.M)):
                fails.append("the gate record has no Gate 0 line with drafted and survive counts, or no Gate 1 line")

    if "## Findings" not in text:
        fails.append("no ## Findings part")
        sec = ""
    else:
        sec = re.split(r"^## (?!Findings)", text.split("## Findings", 1)[1], flags=re.M)[0]

    # split the findings: every non-indented, non-blank line is a headline
    blocks, cur = [], None
    for line in sec.splitlines():
        if not line.strip():
            if cur is not None:
                cur["lines"].append(line)
            continue
        if not line.startswith((" ", "\t")):
            cur = {"head": line, "lines": []}
            blocks.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    expect = 1
    counted = absent = 0
    for b in blocks:
        m = re.match(r"^(\d+)\.\s+\S", b["head"])
        tag = f"finding {m.group(1)}" if m else f'"{b["head"][:30]}"'
        if not m:
            fails.append(f"{tag}: not plain numbering. Number findings 1. 2. 3. with no labels or letters")
        else:
            n = int(m.group(1))
            if n != expect:
                fails.append(f"{tag}: out of sequence, expected {expect}")
            expect = n + 1
        body = "\n".join(b["lines"])
        full = b["head"] + "\n" + body
        prose = "\n".join(l for l in full.splitlines() if not l.strip().startswith("|"))
        bare = strip_quotes(prose)
        ends = {k: re.search(rf"^\s*{ENDS[k]}:\s*(.*)$", body, re.M) for k in (1, 2)}
        if re.search(r"^\s*End \d:", body, re.M):
            fails.append(f"{tag}: End 1 and End 2 are process words. Label the ends One place: and The other:")
        cl = re.search(r"^\s*Count:\s*(.*)$", body, re.M)
        rows = [l for l in body.splitlines() if re.match(r"^\s*\|\s*\d+\s*\|", l)]
        for k, e in ends.items():
            if not e:
                fails.append(f"{tag}: no {ENDS[k]} line. A finding names both ends")
                continue
            v = e.group(1).strip()
            if v.lower().startswith("not found"):
                absent += 1
                sm = re.search(r"Searched:(.*)", v)
                if not sm and printed_all and re.search(r"\([^)]+\)", v):
                    pass  # the header's search set covers it: every document read as printed
                elif not sm:
                    fails.append(f"{tag}: {ENDS[k]} says not found with no Searched set. Name every document searched and how it was read")
                elif not re.search(r"rendered|as printed", sm.group(1).lower()):
                    fails.append(f"{tag}: {ENDS[k]} absence proven only against a capture or text copy. Read the source as printed before reporting it absent")
            elif '"' in v:
                if not re.search(r'"\s*\(([^)]*[\d]|[^)]*\b(page|section|chapter|rule|step|item|line|title|header|heading|contents|appendix|table|list)\b)[^)]*\)', v, re.I):
                    fails.append(f"{tag}: {ENDS[k]} quote has no locator. Put the place in the source's own numbering in parentheses after it")
            elif not (cl and rows):
                fails.append(f"{tag}: {ENDS[k]} is neither a quotation, an absence with its search set, nor a count with item rows")
            elif not re.search(r"\([^)]+\)", v):
                fails.append(f"{tag}: {ENDS[k]} has no locator")
        if not re.search(r"^\s*Consequence:\s*\S", body, re.M):
            fails.append(f"{tag}: no Consequence line. Name the reader and the use the difference touches")
        elif re.search(r"^\s*Consequence:\s*none\b", body, re.M | re.I):
            warns.append(f"{tag}: Consequence is none. Say why it is still reported, or let Gate 0 decide")
        for w in set(x.lower() for x in re.findall(SEVERITY, bare, re.I)):
            fails.append(f'{tag}: "{w}" is a severity label or a characterizing word. Order carries priority')
        for line in bare.splitlines():
            lm = re.search(LEVEL, line)
            if lm:
                fails.append(f'{tag}: "{lm.group(0).strip()}" is a severity label')
        if not fixes_ok:
            if re.search(r"^\s*(Fix|Suggestion|Recommendation|Correction|Suggested fix):", body, re.M | re.I):
                fails.append(f"{tag}: a fix line, and fixes were not requested. Report the error, the owner decides the fix")
            for p in FIX:
                fm = re.search(p, bare, re.I | re.M)
                if fm and not re.match(r"^\s*(One place|The other|Count|Which is right):", bare[bare.rfind("\n", 0, fm.start()) + 1:]):
                    fails.append(f'{tag}: "{fm.group(0)}" proposes a fix, and fixes were not requested')
                    break
        if ";" in bare:
            fails.append(f"{tag}: a semicolon outside a quotation")
        if all(e and '"' in e.group(1) for e in ends.values()) and not re.search(r"^\s*Which is right:", body, re.M):
            warns.append(f"{tag}: no Which is right line. Name the end the source makes authoritative, or not stated")
        # counted claims
        cn = counted_numbers(b["head"] + "\n" + "\n".join(l for l in body.splitlines() if re.match(r"^\s*(Consequence|Count):", l)))
        if cl or cn:
            counted += 1
        if cn and not cl:
            fails.append(f"{tag}: counted claim ({cn[0][0]} {cn[0][1]}) with no Count line. Decompose it into one row per item")
        if cl:
            first = re.search(r"\d+", strip_quotes(cl.group(1)))
            nrow = len(rows)
            if not rows:
                fails.append(f"{tag}: counted claim with no item rows. Add the Items table, one row per item")
            elif first and int(first.group()) != nrow:
                fails.append(f"{tag}: the Count line says {first.group()} and there are {nrow} item rows")
            cnums = set(int(x) for x in re.findall(r"\d+", cl.group(1)))
            for n, noun in cn:
                if n not in cnums and n != nrow:
                    fails.append(f"{tag}: {n} {noun} is not the count the item rows prove ({nrow})")
            for r in rows:
                cells = [c.strip() for c in r.strip().strip("|").split("|")]
                if len(cells) < 3 or not cells[-1]:
                    fails.append(f"{tag}: item row {cells[0]} has no Where")
        # verbatim
        if src:
            quotes = []
            for k, e in ends.items():
                if e:
                    quotes += re.findall(r'"([^"]+)"', e.group(1))
            for r in rows:
                quotes += re.findall(r'"([^"]+)"', r)
            for q in quotes:
                if norm(q) not in src:
                    fails.append(f'{tag}: the quote "{q[:60]}" is not found in the source verbatim')

    if not blocks:
        warns.append("no findings. Say so in one line and name the search set")
    clean = 0
    if "## Checked with no error" in text:
        cs = re.split(r"^## ", text.split("## Checked with no error", 1)[1], flags=re.M)[0]
        clean = len([l for l in cs.splitlines() if re.match(r"^\s*[-|]\s*\S", l) and not re.match(r"^\s*\|\s*-", l)])
    elif not draft:
        warns.append("no Checked with no error part. List what was checked and held, so the owner sees the population")
    m = re.search(r"^Scope:(.*)$", head, re.M)
    if m and re.search(r"\b(because|assum\w*|could not be asked|so that|which means)\b", m.group(1), re.I):
        warns.append("the Scope line explains or carries an assumption. Put assumptions on an Assumed line")
    for line in head.splitlines():
        if ";" in strip_quotes(line):
            fails.append("header: a semicolon. Use a line per item")
            break

    for w in warns:
        print("WARN " + w)
    for f in fails:
        print("FAIL " + f)
    n = len(blocks)
    summary = f"{n} finding{'s' if n != 1 else ''}, {counted} counted, {absent} absence, {clean} clean"
    mode = "draft" if draft else "final"
    if fails:
        print(f"-> {len(fails)} problems in {os.path.basename(path)} ({mode}, {summary})")
        return 1
    print(f"PASS {os.path.basename(path)} ({mode}, {summary})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
