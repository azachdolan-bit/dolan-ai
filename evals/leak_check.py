#!/usr/bin/env python3
"""Leak check for the Dolan AI repo. Two passes.

Pass 1, always: every text file in the repo is scanned for the terms in evals/private/leak_terms.txt (service, rank,
organization, course, and personal terms that must never ship). Whole word matching. An all capitals term
matches case sensitively. A hit is allowed only by a line in evals/leak_allow.txt naming the file, the term,
and a reason.

Pass 2, with --source DIR: every run of K or more words (default 10) that a repo file shares with any text,
Markdown, HTML, CSV, JSON, Word, or PDF file under DIR is listed with both ends. DIR is the user's own working
folder. Folders named with --exclude (relative to DIR) are skipped, such as the folder the repo itself lives in.
A shared run is listed for judgment. It fails the check when it carries a leak term or a number of 13 or more.

Usage: python3 evals/leak_check.py [--source DIR] [--exclude SUBDIR ...] [--k 10] [--report out.md]
Exit 0 clean, 1 leak found."""
import argparse, glob, os, re, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "evals")
TEXT_EXT = {".md", ".py", ".json", ".txt", ".sh", ".yaml", ".yml", ".html", ".csv"}
SRC_EXT = {".md", ".txt", ".html", ".htm", ".csv", ".json", ".docx", ".pdf"}


def load_terms():
    """(term, scope) pairs. A "#! scope military" line starts terms the military tools may carry."""
    out, scope = [], "everywhere"
    p = os.path.join(HERE, "private", "leak_terms.txt")
    if not os.path.isfile(p):
        sys.exit("Verdict: NOT RUN. evals/private/leak_terms.txt is missing. The list is private: keep it there, never commit it.")
    for ln in open(p, encoding="utf-8"):
        ln = ln.strip()
        if ln.startswith("#! scope"):
            scope = ln.split()[-1]
            if scope not in ("military", "everywhere"):
                sys.exit(f"leak_terms.txt: unknown scope {scope!r}")
        elif ln and not ln.startswith("#"):
            out.append((ln, scope))
    return out


def load_military_scope():
    """File globs where the military scope terms are allowed: the military writing tools and the files that list them."""
    out = []
    p = os.path.join(HERE, "military_scope.txt")
    if os.path.isfile(p):
        for ln in open(p, encoding="utf-8"):
            ln = ln.split("#", 1)[0].strip()
            if ln:
                out.append(ln)
    return out


def load_allow():
    out = []
    p = os.path.join(HERE, "leak_allow.txt")
    if not os.path.isfile(p):
        return out
    for n, ln in enumerate(open(p, encoding="utf-8"), 1):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = [x.strip() for x in ln.split("|")]
        if len(parts) != 3 or not parts[2]:
            sys.exit(f"leak_allow.txt line {n}: write 'file glob | term | reason'")
        out.append(parts)
    return out


def rx(term):
    exact = term.upper() == term and re.search("[A-Z]", term)
    body = re.escape(term).replace(r"\ ", r"\s+")
    return re.compile(r"(?<![A-Za-z0-9])" + body + r"(?![A-Za-z0-9])", 0 if exact else re.I)


def repo_files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in {".git", ".claude", "dist", "__pycache__", "results", "private"}]
        for f in fn:
            p = os.path.join(dp, f)
            if os.path.splitext(f)[1].lower() in TEXT_EXT or f in {"LICENSE", ".gitignore"}:
                yield p


def read_any(p):
    ext = os.path.splitext(p)[1].lower()
    try:
        if ext == ".docx":
            x = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "ignore")
            return re.sub(r"<[^>]+>", " ", x.replace("</w:p>", "\n"))
        if ext == ".pdf":
            r = subprocess.run(["pdftotext", "-q", p, "-"], capture_output=True, text=True, timeout=60)
            return r.stdout
        return open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        return ""


def words(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).split()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source")
    ap.add_argument("--exclude", nargs="*", default=[])
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--report")
    a = ap.parse_args()
    scoped = load_terms()
    terms = [t for t, _ in scoped]
    military = {t for t, s in scoped if s == "military"}
    mil_globs = load_military_scope()
    allow = load_allow()
    rxs = [(t, rx(t)) for t in terms]
    in_scope = []
    fails, allowed, L = [], [], []
    texts = {}
    for p in repo_files():
        rel = os.path.relpath(p, ROOT)
        if rel.replace(os.sep, "/") in {"evals/leak_allow.txt", "evals/military_scope.txt"}:
            continue
        mil_ok = any(glob.fnmatch.fnmatch(rel.replace(os.sep, "/"), g) for g in mil_globs)
        t = open(p, encoding="utf-8", errors="ignore").read()
        texts[rel] = t
        for term, r in rxs:
            for m in r.finditer(t):
                ln = t.count("\n", 0, m.start()) + 1
                ctx = t[max(0, m.start() - 50):m.end() + 50].replace("\n", " ")
                if mil_ok and term in military:
                    in_scope.append(rel)
                elif any(glob.fnmatch.fnmatch(rel, g) and term.lower() == tt.lower() for g, tt, _ in allow):
                    allowed.append(f"{rel}:{ln} `{term}`")
                else:
                    fails.append(f"{rel}:{ln} term `{term}`: ...{ctx}...")
    L.append(f"# Leak check\n\nPass 1: {len(terms)} terms across {len(texts)} repo files.\n")
    L += ["## Term hits"] + ([f"{i+1}. {x}" for i, x in enumerate(fails)] or ["none"])
    L += ["", "## Allowed by leak_allow.txt"] + (allowed or ["none"])
    L += ["", f"## Military scope terms in the military tools: {len(in_scope)} hits in {len(set(in_scope))} files (evals/military_scope.txt)"]
    if a.source:
        k = a.k
        grams = {}
        for rel, t in texts.items():
            w = words(t)
            for i in range(len(w) - k + 1):
                grams.setdefault(tuple(w[i:i + k]), rel)
        ex = [os.path.normpath(os.path.join(a.source, e)) for e in a.exclude]
        nfiles, shared = 0, {}
        for dp, dn, fn in os.walk(a.source):
            if any(os.path.normpath(dp).startswith(e) for e in ex):
                dn[:] = []
                continue
            dn[:] = [d for d in dn if d not in {".git", "node_modules", "__pycache__"}]
            for f in fn:
                if os.path.splitext(f)[1].lower() not in SRC_EXT:
                    continue
                p = os.path.join(dp, f)
                nfiles += 1
                w = words(read_any(p))
                i = 0
                while i <= len(w) - k:
                    g = tuple(w[i:i + k])
                    if g in grams:
                        j = i + 1
                        while j <= len(w) - k and tuple(w[j:j + k]) in grams:
                            j += 1
                        run = " ".join(w[i:j + k - 1])
                        shared.setdefault((grams[g], run), set()).add(os.path.relpath(p, a.source))
                        i = j + k - 1
                    else:
                        i += 1
        L += ["", f"## Pass 2: runs of {k} or more words shared with {a.source} ({nfiles} files read)"]
        bad_runs = []
        for i, ((rel, run), srcs) in enumerate(sorted(shared.items())):
            terms_in = [t for t, r in rxs if r.search(run)]
            carries = terms_in + [x for x in re.findall(r"\b\d+\b", run) if int(x) >= 13]
            # A run judged to be the plugin's own method (code, standards text) is allowed by a line in leak_allow.txt
            # written "file glob | @shared | reason". Its numbers no longer fail it. A leak term always fails.
            judged = [why for g, tt, why in allow if tt == "@shared" and glob.fnmatch.fnmatch(rel.replace(os.sep, "/"), g)]
            tag = "FAIL" if terms_in or (carries and not judged) else ("judged" if carries else "read")
            if tag == "FAIL":
                bad_runs.append(rel)
            s = sorted(srcs)
            L.append(f"{i+1}. [{tag}] {rel} <-> {s[0]}{' and %d more' % (len(s)-1) if len(s) > 1 else ''}: \"{run[:220]}\"" + (f" carries {carries}" if carries else "") + (f". Judged: {judged[0]}" if tag == "judged" else ""))
        if not shared:
            L.append("none")
        fails += [f"shared run carries a leak term or value: {r}" for r in bad_runs]
    L += ["", f"Verdict: {'CLEAN' if not fails else 'NOT CLEAN'} ({len(fails)} failing)"]
    out = "\n".join(L) + "\n"
    print(out)
    if a.report:
        open(a.report, "w", encoding="utf-8").write(out)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
