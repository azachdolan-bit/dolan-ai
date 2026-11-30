#!/usr/bin/env python3
"""Find a standard, policy, or guide in the user's library before anyone goes to the web, and report its edition
and status, its amendments, and the other editions on disk. Then read it, search it with locators, or render a page.

Usage:  python3 find_source.py "<identifier, title words, or a file's path>" [--roots <dir> ...] [--all] [--on <date>]
                               [--text | --grep <regex> | --page N --png <out>]
        python3 find_source.py --search "<words>" [--roots <dir> ...]

  query     "AR 5144", "Policy 2210", "Maple Grove HOA Rules", or the path of one file (to read an amendment itself).
            A year or date in the query names an edition (a dated reference). With none, the latest edition on disk
            is used with its amendments.
  --on      the edition and amendments in force on a date ("1 Sep 2025"), for a question about that date
  --roots   folders to search. Default: the Reference folder, Library path, and any folder the AI policy line names
            in CLAUDE.md, then ./Reference. Underscore folders are skipped unless --all.
  --text    print the text of the document found
  --grep    print each matching rule once, joined into one line, with its locator (page, line, nearest heading,
            rule number), in the edition found and in each of its amendments
  --page N  render page N to <out>-N.png (pdftoppm) to read a page whose text is a picture
  --search  full text search through a folder's own index, when it keeps one

Exit 0 found and current. 1 not on disk (NOT ON DISK, or NO EXACT MATCH with near matches listed). 2 found, but
superseded, canceled, withdrawn, undated, or not the edition asked for. 3 an error, or no folder to search.
4 more than one document matches a read. Read only. Nothing in any library folder is written.
"""
import os
import re
import sqlite3
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_common as L  # noqa: E402

STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "my", "our", "what", "does", "say", "about"}
HEAD = re.compile(r"^\s*(#{1,6}\s+\S.*|(Section|Article|Chapter|Part|Appendix|Schedule|Title|Rule|Policy|Regulation)\s+[\dIVXLC]+[.:]?(\s.*)?|[A-Z][A-Z \d,.&]{4,60})$")
NUM = re.compile(r"^\s*(\d+(?:\.\d+)+|\d+\.)\s")
PRINTED = re.compile(r"^\s*(?:page\s+|p\.\s*|-\s*)?(\d{1,4})(?:\s+of\s+\d+)?(?:\s*-)?\s*$", re.I)
RULE_CAP = 25


def stemw(w):
    w = w.replace("'", "")
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith(("ches", "shes", "sses", "xes", "zes")):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def words_of(s):
    return [stemw(w) for w in re.findall(r"[a-z0-9']+", s.lower())]


def parse(q):
    ids = L.identifiers(q)
    bare = re.findall(r"(?<![\w.])(\d{3,}(?:\.\d+)*[A-Za-z]?)(?![\w.])", q)
    nums = {n for _, n in ids}
    for b in bare:
        if b not in nums and not re.fullmatch(r"(19|20)\d{2}", b):
            ids.append(("", b))
    dated = None
    m = re.search(L.DATE_RX, q, re.I)
    if m:
        dated = L.date_in(m.group(0))
    rest = q
    for pre, num in ids:
        rest = re.sub(r"\b" + re.escape(pre) + r"\.?[ _-]?" + re.escape(num) + r"\b" if pre else r"\b" + re.escape(num) + r"\b", " ", rest)
    if m:
        rest = rest.replace(m.group(0), " ")
    words = [w for w in words_of(rest) if w not in STOP and len(w) > 1]
    return ids, dated, words


def score(d, ids, words):
    """(identifier ok, words matched). A query's series never matches a file that names a different series."""
    hay = d.haystack()
    id_ok = True
    for pre, num in ids:
        if not re.search(r"(?<![\d.])" + re.escape(num) + r"(?![\d])", hay, re.I):
            id_ok = False
            break
        if pre:
            before = re.findall(r"\b([A-Za-z]{1,10})\.?[ _-]?" + re.escape(num) + r"(?![\d])", hay.replace("_", " "))
            named = [b for b in before if b.lower() not in L.NOT_SERIES]
            if named and not any(b.lower() == pre.lower() for b in named):
                id_ok = None
    have = set(words_of(hay))
    return id_ok, sum(1 for w in words if w in have)


def short(d):
    return f"{d.path} ({d.label or 'no date on the file'})"


def first_text(d):
    return "\n".join(L.pages_of(d.path, last=1))


def block(d, members, shown_amends):
    st = d.status.split(" (")[0]
    if st == "current":
        head = "FOUND"
    elif st == "superseded":
        head = "FOUND (SUPERSEDED)"
    elif "(index)" in d.status:
        head = f"FOUND ({st.upper()} per the folder's own index)"
    elif "(register)" in d.status:
        head = f"FOUND ({st.upper()} per the register)"
    else:
        head = f"FOUND ({st.upper()})"
    print(f"{head}: {d.path}")
    print(f"  edition: {d.edition()}")
    print(f"  status: {d.status}")
    if d.ids:
        print("  identifier: " + " ".join(f"{a} {b}".strip() for a, b in d.ids[:1]))
    if d.index.get("title"):
        print(f"  title in the folder's index: {d.index['title']}")
    for w in L.own_words(first_text(d)):
        print(f"  its own words: \"{w}\"")
    if d.replaced_by:
        print(f"  superseded by: {short(d.replaced_by)}")
    if d.same_date:
        print(f"  same date as: {short(d.same_date)}. Which one governs cannot be told from the files.")
    for a in shown_amends:
        print(f"  amended by: {short(a)}. Read it whole by its own path. Where they differ, the amendment governs the parts it changes.")
        for w in L.own_words(first_text(a), n=2):
            print(f"    its own words: \"{w}\"")
    for o in members:
        if o is d or o.dup_of or o in shown_amends or o is d.same_date or o is d.replaced_by:
            continue
        if o.status.startswith("superseded"):
            print(f"  superseded edition on disk: {short(o)}")
        elif o.amend:
            print(f"  amendment to another edition on disk: {short(o)}")
        elif not o.date:
            print(f"  undated on disk: {o.path}  status: {o.status}. Its order against the dated editions cannot be told from the file.")
        else:
            print(f"  other edition on disk: {short(o)}  status: {o.status}")
    for o in members:
        if o.dup_of is d:
            print(f"  duplicate copy: {o.path}")
    chk = (d.reg or {}).get("checked", "").strip()
    src = (d.reg or {}).get("source", "").strip()
    if chk:
        print(f"  publisher's page checked {chk}" + (f" at {src}" if src else "") + " per the register.")
    else:
        print(f"  The copy on disk is a reference copy ({d.label or 'no date on the file'}). It does not show the publisher's current edition until the publisher's own page is checked.")
    return 0 if head == "FOUND" else 2


def printed_page(lines):
    edge = [l for l in lines if l.strip()]
    for l in edge[:2] + edge[-2:]:
        m = PRINTED.match(l)
        if m:
            return m.group(1)
    return None


def locate(path, pat, out):
    """Every match, printed once per numbered rule or paragraph, joined into one quotable line, with its locator."""
    pages = L.pages_of(path)
    if not "".join(pages).strip():
        print(f"  no text layer in {path}. Render a page with --page N --png <out> and read it as an image.")
        return
    pdf = path.lower().endswith(".pdf")
    blank = [str(i) for i, p in enumerate(pages, 1) if pdf and not p.strip()]
    heading, seen, n = "", set(), 0
    for pi, page in enumerate(pages, 1):
        lines = page.splitlines()
        pp = printed_page(lines) if pdf else None
        heads = {}
        for li, ln in enumerate(lines):
            if HEAD.match(ln) and not NUM.match(ln):
                heading = ln.strip()
            heads[li] = heading
        for li, ln in enumerate(lines):
            if not pat.search(ln):
                continue
            n += 1
            start, rule = li, ""
            for back in range(li, max(-1, li - 8), -1):
                m = NUM.match(lines[back])
                if m:
                    start, rule = back, m.group(1).rstrip(".")
                    break
                if back < li and HEAD.match(lines[back]):
                    break
                if back < li and not lines[back].strip() and not lines[back + 1].startswith((" ", "\t")):
                    break
            if (pi, start) in seen:
                continue
            seen.add((pi, start))
            end = start + 1
            while end < len(lines) and end < start + RULE_CAP:
                nxt = lines[end]
                if NUM.match(nxt) or (HEAD.match(nxt) and nxt.strip()):
                    break
                if not nxt.strip() and (end + 1 >= len(lines) or not lines[end + 1].startswith((" ", "\t"))):
                    break
                end += 1
            cut = end == start + RULE_CAP and end < len(lines)
            loc = ""
            if pdf:
                loc = f"p. {pp} (PDF page {pi}), " if pp and pp != str(pi) else f"p. {pi}, "
            loc += f"line {start + 1}"
            if heads.get(start):
                loc += f", under \"{heads[start]}\""
            if rule:
                loc += f", at {rule}"
            out.append(loc)
            print(f"--- {loc}")
            print("  " + " ".join(x.strip() for x in lines[start:end] if x.strip()))
            if cut:
                print("  [the rule continues past this line. Read it whole with --text before quoting it.]")
    if not n:
        print("  no line matches in this file.")
    if blank:
        print(f"  page(s) {', '.join(blank)} have no text layer and were not searched. Render each with --page N --png <out> and read it.")


def fts_search(roots, q):
    toks = [t for t in re.findall(r"[A-Za-z0-9]+", q) if t.lower() not in STOP]
    if not toks:
        print("ERROR: give words to search for.")
        return 3
    expr = " ".join(f'"{t}"' for t in toks)
    found_index, hits = False, 0
    for r in roots:
        ix = L.load_index(r)
        if not ix or not ix["fts"]:
            continue
        found_index = True
        for f in ix["fts"]:
            cols = f["cols"]
            pick = [c for c in cols if c.lower() in ("page", "paragraph", "para", "section", "title", "number")]
            sel = ", ".join(f'"{c}"' for c in [f["path"], f["text"]] + pick)
            t = f["table"]
            try:
                db = sqlite3.connect(f"file:{f['db']}?mode=ro", uri=True)
                total = db.execute(f'SELECT count(*) FROM "{t}" WHERE "{t}" MATCH ?', (expr,)).fetchone()[0]
                order = " ORDER BY rank" if f.get("fts5") else ""
                rows = db.execute(f'SELECT {sel} FROM "{t}" WHERE "{t}" MATCH ?{order} LIMIT 25', (expr,)).fetchall()
                db.close()
            except Exception as e:
                print(f"  the index at {f['db']} could not be searched ({e})")
                continue
            print(f"{total} passages match in {f['db']}" + (", the first 25 shown, best first." if total > 25 else "."))
            for row in rows:
                path, text = row[0], row[1]
                extra = dict(zip(pick, row[2:]))
                ap = os.path.normpath(L._resolve(str(path), f["bases"]) or str(path))
                meta = ix["rows"].get(L.norm(ap), {})
                loc = ", ".join(f"{k} {v}" for k, v in extra.items() if k.lower() in ("page", "paragraph", "para", "section") and v not in (None, ""))
                st = meta.get("status") or "current"
                print(f"--- {ap}" + (f", {loc}" if loc else "") + (f"  [{st} per the folder's own index]" if st != "current" else ""))
                if meta.get("date"):
                    print(f"  dated {meta['date']} in the folder's index")
                body = re.sub(r"\s+", " ", str(text)).strip()
                print(f"  {body[:400]}" + (" [cut here. Read the rest with --grep on that file.]" if len(body) > 400 else ""))
                hits += 1
    if not found_index:
        print("NO FULL TEXT INDEX in the folders searched: " + "  |  ".join(roots))
        print("Find the document by name, then use --grep on it.")
        return 1
    if not hits:
        print(f"NOT FOUND in the full text index: {q}")
        return 1
    return 0


def pick_targets(fam, dated, on):
    live = [d for d in fam if not d.dup_of]
    bases = [d for d in live if not d.amend] or live
    amends = [d for d in live if d.amend]
    if on:
        cands = [d for d in bases if d.date and L.not_after(d.date, on)]
        if not cands:
            return None, [], "none in force"
        t = sorted(cands, key=lambda x: x.date)[-1]
        return t, [a for a in amends if a.base is t and (not a.date or L.not_after(a.date, on))], ""
    if dated:
        want = [d for d in bases if d.date and d.date[0] == dated[0] and (not dated[1] or d.date[1] == dated[1])
                and (not dated[2] or d.date[2] == dated[2])]
        if not want:
            return None, [], "no such edition"
        t = want[-1]
        return t, [], ""
    cur = [d for d in bases if L.is_current(d)]
    t = cur[-1] if cur else sorted(bases, key=lambda x: x.date or (0,))[-1]
    return t, list(t.amended_by), ""


def main():
    L.utf8_out()
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 3
    roots = []
    if "--roots" in args:
        i = args.index("--roots") + 1
        while i < len(args) and not args[i].startswith("--"):
            roots.append(args[i])
            i += 1
    if not roots:
        roots = L.roots_from_rules(os.getcwd())
    gone = [r for r in roots if not os.path.isdir(r)]
    for r in gone:
        print(f"does not exist: {r}")
    roots = [r for r in roots if os.path.isdir(r)]
    if not roots:
        print("NO FOLDERS TO SEARCH. No CLAUDE.md with a Reference folder line, no Reference folder here, and no --roots folder that exists.")
        print("Nothing was searched, so nothing can be called missing.")
        return 3
    if "--search" in args:
        return fts_search(roots, args[args.index("--search") + 1])
    query = args[0]
    on = L.date_in(args[args.index("--on") + 1]) if "--on" in args else None
    reading = any(x in args for x in ("--text", "--grep", "--page"))
    docs = L.walk(roots, include_underscore="--all" in args)
    as_path = os.path.isfile(query)
    if as_path:
        root = next((r for r in roots if L.inside(query, r)), os.path.dirname(os.path.abspath(query)))
        if root not in roots:
            docs += L.walk([root])
            roots = roots + [root]
        hits = [d for d in docs if L.norm(d.path) == L.norm(query)]
        ids, dated, words, scored = [], None, [], []
    else:
        ids, dated, words = parse(query)
        if not ids and not words:
            print("ERROR: give an identifier, title words, or a file's path to find.")
            return 3
    L.attach(docs, roots)
    if not as_path:
        scored = [(d, *score(d, ids, words)) for d in docs]
        hits = [d for d, ok, n in scored if ok and n == len(words)]
    if not hits:
        need = max(1, -(-len(words) // 2))
        near = [d for d, ok, n in scored if (ids and ok is not False and n >= need - 1) or (words and n >= need)]
        near = sorted(near, key=lambda d: -score(d, ids, words)[1])[:10]
        print(f"{'NO EXACT MATCH' if near else 'NOT ON DISK'}: {query}. It is not in your Reference folder or the other folders searched:")
        for r in roots:
            print(f"  {r}")
        if near:
            print("Near matches on disk. Read these names and search again with the right words before calling it missing:")
            for d in near:
                print(f"  {d.path}")
        print("When it is truly not on disk, say so and ask for a copy. Only then read it from the web, and mark what came from the web with its address and the date read.")
        return 1
    keys = {(L.norm(d.root), d.key) for d in hits}
    members = [d for d in docs if (L.norm(d.root), d.key) in keys]
    L.fill_text_dates(members)
    fams = L.resolve(members)
    if as_path:
        t = next(d for d in members if L.norm(d.path) == L.norm(query))
        targets = [(t, list(t.amended_by), fams[(L.norm(t.root), t.key)])]
    else:
        targets = []
    rc = 0
    for k in ([] if as_path else sorted(keys, key=lambda x: x[1])):
        fam = fams[k]
        t, amends, why = pick_targets(fam, dated, on)
        if not t:
            live = [d for d in fam if not d.dup_of]
            label = f"on {L.fmt_date(on)}" if on else query
            print(f"{'NO EDITION ON DISK IN FORCE' if on else 'NO SUCH EDITION ON DISK'}: {label}. Editions on disk:")
            for d in sorted(live, key=lambda x: x.date or (0,)):
                print(f"  {d.status:<40} {d.label or 'no date on the file'}  {d.path}")
            if not on:
                print("  For what was in force on a date, ask with --on <date>.")
            rc = max(rc, 2)
            continue
        targets.append((t, amends, fam))
    if len(targets) > 10:
        print(f"{len(targets)} documents match. The first 10 are shown. Narrow the words.")
    for i, (t, amends, fam) in enumerate(targets[:10]):
        if on:
            print(f"IN FORCE ON {L.fmt_date(on)}: the edition below, with the amendments listed.")
        r = block(t, fam, amends)
        rc = max(rc, 0 if on and t.status.startswith("superseded") else r)
        if len(targets) > 1:
            print()
    if len(targets) > 1:
        print(f"{len(targets)} documents match. Name the one meant, or ask which.")
        if reading:
            print("MORE THAN ONE DOCUMENT MATCHES. Nothing was read. Name one, or pass its path, then read it.")
            return 4
    if not targets:
        return rc
    t, amends, _ = targets[0]
    if "--page" in args:
        n = args[args.index("--page") + 1]
        out = args[args.index("--png") + 1] if "--png" in args else f"page{n}"
        out = re.sub(r"\.png$", "", out)
        try:
            r = subprocess.run(["pdftoppm", "-f", n, "-l", n, "-r", "110", "-png", t.path, out], capture_output=True, text=True)
            print(f"rendered page {n} to {out}-*.png. Read it as an image." if r.returncode == 0 else f"ERROR: page {n} could not be rendered: {r.stderr.strip()}")
            if r.returncode:
                return 3
        except FileNotFoundError:
            print(f"ERROR: page {n} not rendered. pdftoppm is not on this computer. Say so, and ask the user to open page {n} and describe or screenshot it.")
            return 3
    if "--text" in args:
        text = "\f".join(L.pages_of(t.path))
        if not text.replace("\f", "").strip():
            print(f"no text layer in {t.path}. Render a page with --page N --png <out> and read it as an image.")
        else:
            print(text)
    if "--grep" in args:
        pat = re.compile(args[args.index("--grep") + 1], re.I)
        locs = []
        for f in [t] + amends:
            print(f"=== {f.path} ({'amendment, ' if f.amend else ''}{f.label or 'no date on the file'})")
            locate(f.path, pat, locs)
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}. Nothing was found or ruled out. Report this, never treat it as not on disk.")
        sys.exit(3)
