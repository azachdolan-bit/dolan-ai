#!/usr/bin/env python3
"""Shared parts of library_check.py and find_source.py: where the library is, what a document's edition and
status are, which files are editions of one document, and what a folder's own index says.

Nothing here writes anywhere. A folder outside the working folder is read where it is."""
import csv
import hashlib
import os
import re
import sqlite3
import subprocess
import sys

DOC_EXT = (".pdf", ".txt", ".md", ".docx", ".rtf", ".htm", ".html")
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
MON = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
NOT_SERIES = {"adopted", "issued", "edition", "summer", "spring", "fall", "winter", "autumn", "signed", "effective",
              "revised", "updated", "dated", "approved", "amendment", "addendum", "change", "supplement", "errata", "the",
              "of", "and", "no", "nd", "st", "rd", "th", "to"} | set(MONTHS)
ORD = r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|\d+(?:st|nd|rd|th))"
AMEND = re.compile(r"(?i)\b(?:" + ORD + r"\s+)?(amendment|addendum|errata|erratum|change|supplement)\b(?:\s+(?:no\.?\s*)?\d+)?(?:\s+(?:to|of)(?:\s+the)?\b)?")
AUTO_STATUS = ("(inferred)", "(index)")
PATH_COLS = ("path", "file", "file_path", "filepath", "out_path", "filename", "location", "local_path")
ID_COLS = ("identifier", "number", "id", "pub_number", "doc_number", "code")
TITLE_COLS = ("title", "name", "subject")
DATE_COLS = ("issued", "date", "date_signed", "signed_date", "signed", "adopted", "effective", "edition_date", "date_issued")
STATUS_COLS = ("status", "state")
CANCEL_COL = re.compile(r"(?i)^(canc(el+ed)?|canc_date|cancel_date|canc(el+)?ation_date|rescinded|withdrawn_date|superseded_by)$")
INDEX_CSV = ("manifest.csv", "index.csv", "catalog.csv", "register.csv")
SKIP_DIRS = ("node_modules", "__pycache__", "Exemplars")


def utf8_out():
    """Print any character the documents carry, on any console."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def norm(p):
    return os.path.normcase(os.path.abspath(p))


def inside(path, folder):
    a, b = norm(path), norm(folder)
    return a == b or a.startswith(b.rstrip("\\/") + os.sep)


# ---------- where the library is ----------

def candidates(path):
    """A Windows path from the rules file, and where the same folder appears when the session runs elsewhere:
    a connected folder mounted by its own name under $HOME/mnt, or staged under /mnt/user-data/uploads."""
    out = [path]
    m = re.match(r"^[A-Za-z]:[\\/](.*)$", path)
    if m:
        parts = [x for x in m.group(1).replace("\\", "/").split("/") if x]
        for i in range(len(parts)):
            sub = "/".join(parts[i:])
            out += [os.path.join(os.path.expanduser("~"), "mnt", sub), os.path.join("/mnt/user-data/uploads", sub)]
    return out


def dir_from_text(value, base):
    """The first folder a rules file value names, absolute or relative to the rules file."""
    found = []
    for m in re.finditer(r"(?:[A-Za-z]:[\\/]|/)[^,;()\n`]+", value):
        s = m.group(0).strip().rstrip(".")
        while s:
            hit = next((c for c in candidates(s) if os.path.isdir(c)), None)
            if hit:
                found.append(hit)
                break
            if " " not in s.strip():
                break
            s = s.rsplit(" ", 1)[0].strip()
    if not found:
        first = value.split(",")[0].strip().strip("`").strip()
        if first and not re.match(r"(?i)not recorded", first) and os.path.isdir(os.path.join(base, first)):
            found.append(os.path.join(base, first))
    return found


def rules_file(start):
    d = os.path.abspath(start)
    for _ in range(6):
        p = os.path.join(d, "CLAUDE.md")
        if os.path.exists(p):
            return p
        nd = os.path.dirname(d)
        if nd == d:
            return None
        d = nd
    return None


def working_folder(start):
    rf = rules_file(start)
    return os.path.dirname(rf) if rf else os.path.abspath(start)


def roots_from_rules(start):
    """Reference folder, Library path, and any folder the AI policy line names, then ./Reference."""
    roots = []
    rf = rules_file(start)
    if rf:
        base = os.path.dirname(rf)
        for line in open(rf, encoding="utf-8", errors="ignore"):
            m = re.search(r"(?i)(Reference folder|Library path|Publications library|policy on AI tools)\s*:\s*(.+)", line)
            if m:
                roots += dir_from_text(m.group(2), base)
    ref = os.path.join(start, "Reference")
    if os.path.isdir(ref):
        roots.append(ref)
    out, seen = [], set()
    for r in roots:
        if norm(r) not in seen:
            seen.add(norm(r))
            out.append(os.path.abspath(r))
    return out


# ---------- editions ----------

def _date(y, m=0, d=0):
    y = int(y)
    return (y + 2000 if y < 100 else y, int(m), int(d))


def date_in(s):
    """(year, month, day) of the first date in s, parts unknown as 0, or None."""
    s = s.replace("_", " ")
    m = re.search(r"\b(\d{1,2})\s+" + MON + r"\.?,?\s+(\d{4}|\d{2})\b", s, re.I)
    if m:
        return _date(m.group(3), MONTHS[m.group(2)[:3].lower()], m.group(1))
    m = re.search(MON + r"\.?\s+(\d{1,2}),\s+(\d{4})", s, re.I)
    if m:
        return _date(m.group(3), MONTHS[m.group(1)[:3].lower()], m.group(2))
    m = re.search(r"\b((?:19|20)\d{2})-(\d{2})-(\d{2})\b", s)
    if m:
        return _date(*m.groups())
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/((?:19|20)\d{2}|\d{2})\b", s)
    if m:
        return _date(m.group(3), m.group(1), m.group(2))
    m = re.search(r"\b" + MON + r"\.?,?\s+((?:19|20)\d{2})\b", s, re.I)
    if m:
        return _date(m.group(2), MONTHS[m.group(1)[:3].lower()])
    m = re.search(r"\b((?:19|20)\d{2})-(\d{2})\b", s)
    if m:
        return _date(m.group(1))
    m = re.search(r"\b((?:19|20)\d{2})\b", s)
    if m:
        return _date(m.group(1))
    return None


DATE_RX = (r"\b\d{1,2}\s+" + MON + r"\.?,?\s+\d{2,4}\b|\b" + MON + r"\.?\s+\d{1,2},\s+\d{4}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b"
           r"|\b(?:19|20)\d{2}-\d{2}(?:-\d{2})?\b|\b" + MON + r"\.?,?\s+(?:19|20)\d{2}\b"
           r"|\b(?:(?:summer|spring|fall|winter|autumn)\s+)?(?:19|20)\d{2}\b")


def edition_from_name(stem):
    """The edition as the file name states it: the parenthetical when there is one, else the date or edition words."""
    stem = stem.replace("_", " ")
    paren = re.findall(r"\(([^)]*)\)", stem)
    label = next((p for p in paren if date_in(p) or re.search(r"(?i)edition|\d(st|nd|rd|th)\b", p)), "")
    d = date_in(label) if label else None
    if not label:
        m = re.search(DATE_RX, stem, re.I)
        if m:
            label, d = m.group(0).strip(), date_in(m.group(0))
    if not label:
        m = re.search(r"(?i)\b(\d+(?:st|nd|rd|th)\s+edition|edition\s+\d+)\b", stem)
        if m:
            label = m.group(1)
    return label, d


OWN_WORDS = re.compile(r"(?i)\b(replac|supersed|rescind|amend|in place of)")


def edition_from_text(text):
    """The document's own adoption or issue date. A line that names what it replaces or amends is not its date."""
    for line in text.splitlines()[:40]:
        if OWN_WORDS.search(line):
            continue
        if re.search(r"(?i)\b(adopted|issued|effective|signed|revised|approved|dated|edition)\b", line):
            d = date_in(line)
            if d and d[1]:
                m = re.search(r"(?i)\b(adopted|issued|effective|signed|revised|approved|dated|edition)\b.*", line)
                return m.group(0).strip()[:60], d
    return "", None


def own_words(text, n=3):
    """Lines in which a document says what it replaces, supersedes, rescinds, or amends."""
    out = []
    for line in text.splitlines()[:60]:
        if OWN_WORDS.search(line) and line.strip():
            out.append(re.sub(r"\s+", " ", line.strip()))
        if len(out) >= n:
            break
    return out


def family_key(stem):
    s = stem.replace("_", " ")
    s = re.sub(r"\([^)]*\)", " ", s)
    s = AMEND.sub(" ", s)
    s = re.sub(DATE_RX, " ", s, flags=re.I)
    s = re.sub(r"(?i)\b(scanned|\d+(st|nd|rd|th)\s+edition|edition\s+\d+)\b", " ", s)
    s = re.sub(r"[^a-z0-9.]+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip(" .")


SERIES_RX = re.compile(r"\b([A-Za-z]{1,10})\.?[ _-]?(\d{3,}(?:\.\d+)*[A-Za-z]?)\b")


def identifiers(s):
    """(series, number) pairs such as ('BP', '5144') or ('Policy', '2210'). A year is not a number."""
    out = []
    for m in SERIES_RX.finditer(s.replace("_", " ")):
        pre, num = m.group(1), m.group(2)
        if pre.lower() in NOT_SERIES:
            continue
        if re.fullmatch(r"(19|20)\d{2}", num) and not pre.isupper():
            continue
        out.append((pre, num))
    return out


def fmt_date(d):
    if not d:
        return ""
    if d[1] and d[2]:
        return f"{d[0]:04d}-{d[1]:02d}-{d[2]:02d}"
    return f"{d[0]:04d}" + (f"-{d[1]:02d}" if d[1] else "")


def not_after(a, b):
    """a is on or before b, compared only as far as both dates are known."""
    n = 3
    for i in (1, 2):
        if not a[i] or not b[i]:
            n = i
            break
    return a[:n] <= b[:n]


# ---------- text ----------

def pdf_pages(path, last=None):
    cmd = ["pdftotext", "-layout"] + (["-l", str(last)] if last else []) + [path, "-"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=120).stdout
    except Exception:
        try:
            from pypdf import PdfReader
            return [(p.extract_text() or "") for p in PdfReader(path).pages[:last]]
        except Exception:
            return []
    pages = out.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return pages


def pages_of(path, last=None):
    """A list of page texts. A text file is one page with no page number."""
    low = path.lower()
    if low.endswith(".pdf"):
        return pdf_pages(path, last)
    if low.endswith(".docx"):
        try:
            import docx
            return ["\n".join(p.text for p in docx.Document(path).paragraphs)]
        except Exception:
            return [""]
    try:
        return [open(path, encoding="utf-8", errors="ignore").read()]
    except Exception:
        return [""]


def page_count(path):
    try:
        from pypdf import PdfReader
        return len(PdfReader(path).pages)
    except Exception:
        return None


def sha(path):
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------- a folder's own index ----------

def _col(fields, names):
    low = {f.lower().strip(): f for f in fields if f}
    return next((low[n] for n in names if n in low), None)


def _resolve(p, base_dirs):
    p = p.strip()
    if not p:
        return None
    if os.path.isabs(p) and os.path.exists(p):
        return p
    for b in base_dirs:
        q = os.path.join(b, p)
        if os.path.exists(q):
            return q
    return None


def _status(v):
    """An index status in one word: current, or the word that says it is not."""
    v = (v or "").strip().lower()
    if not v:
        return ""
    if "cancel" in v:
        return "canceled"
    for w in ("superseded", "withdrawn", "rescinded", "obsolete", "inactive", "archived", "replaced", "expired", "repealed",
              "draft", "proposed", "pending", "retired"):
        if w[:6] in v:
            return w
    return "current"


def load_index(root):
    """The folder's own index, when it keeps one: CSV manifests and SQLite tables with a path column, two levels
    down at most. Underscore folders are skipped (the register lives there). Read only."""
    info = {"files": [], "rows": {}, "missing": [], "fts": [], "status_counts": {}}
    for dp, dn, fn in os.walk(root):
        depth = os.path.relpath(dp, root).count(os.sep) + (0 if dp == root else 1)
        dn[:] = [d for d in dn if not d.startswith((".", "_"))] if depth < 2 else []
        for f in fn:
            p = os.path.join(dp, f)
            if f.lower() in INDEX_CSV:
                _load_csv(p, root, info)
            elif f.lower().endswith((".db", ".sqlite", ".sqlite3")):
                _load_db(p, root, info)
    return info if info["files"] else None


def _merge(info, path, meta):
    k = norm(path)
    cur = info["rows"].setdefault(k, {"path": path})
    for key, v in meta.items():
        if v and not cur.get(key):
            cur[key] = v


def _read_csv(p):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return list(csv.DictReader(open(p, encoding=enc, newline="")))
        except UnicodeDecodeError:
            continue
    raise ValueError(f"{p} could not be read as UTF-8 or Windows text")


def _load_csv(p, root, info):
    try:
        rows = _read_csv(p)
    except Exception:
        return
    if not rows:
        return
    f = list(rows[0].keys())
    pc = _col(f, PATH_COLS)
    if not pc:
        return
    ic, tc, dc, sc = _col(f, ID_COLS), _col(f, TITLE_COLS), _col(f, DATE_COLS), _col(f, STATUS_COLS)
    bases = [os.path.dirname(p), root, os.path.dirname(os.path.dirname(p))]
    for r in rows:
        meta = {"id": (r.get(ic) or "").strip() if ic else "", "title": (r.get(tc) or "").strip() if tc else "",
                "date": (r.get(dc) or "").strip() if dc else "", "status": _status(r.get(sc)) if sc else ""}
        if meta["status"]:
            raw = (r.get(sc) or "").strip().lower()
            info["status_counts"][raw] = info["status_counts"].get(raw, 0) + 1
        hit = _resolve(r.get(pc) or "", bases)
        if hit:
            _merge(info, hit, meta)
        elif (r.get(pc) or "").strip():
            info["missing"].append((meta["id"], meta["title"], (r.get(pc) or "").strip()))
    info["files"].append((os.path.relpath(p, root).replace(os.sep, "/"), len(rows), "", os.path.getmtime(p)))


def _load_db(p, root, info):
    try:
        db = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        tables = db.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
    except Exception:
        return
    used, n_rows, fts = False, 0, False
    shadow = re.compile(r"_(data|idx|content|docsize|config|segments|segdir|stat)$")
    bases = [root, os.path.dirname(p), os.path.dirname(os.path.dirname(p))]
    for name, sql in tables:
        if shadow.search(name):
            continue
        try:
            cols = [c[1] for c in db.execute(f'PRAGMA table_info("{name}")')]
        except Exception:
            continue
        pc = _col(cols, PATH_COLS)
        if not pc:
            continue
        if re.search(r"(?i)\bfts[345]\b", sql or ""):
            tx = _col(cols, ("text", "body", "content", "chunk"))
            if tx:
                info["fts"].append({"db": p, "table": name, "cols": cols, "path": pc, "text": tx, "bases": bases,
                                    "fts5": "fts5" in (sql or "").lower()})
                fts = used = True
            continue
        ic, tc, dc = _col(cols, ID_COLS), _col(cols, TITLE_COLS), _col(cols, DATE_COLS)
        cc = [c for c in cols if CANCEL_COL.match(c)]
        sc = _col(cols, STATUS_COLS)
        try:
            rows = db.execute(f'SELECT * FROM "{name}"').fetchall()
        except Exception:
            continue
        used = True
        n_rows = max(n_rows, len(rows))
        for row in rows:
            r = dict(zip(cols, row))
            st = _status(r.get(sc)) if sc else ""
            if not st and any(str(r.get(c) or "").strip() not in ("", "[]", "0", "None") for c in cc):
                st = "canceled"
            meta = {"id": str(r.get(ic) or "") if ic else "", "title": str(r.get(tc) or "") if tc else "",
                    "date": str(r.get(dc) or "") if dc else "", "status": st}
            hit = _resolve(str(r.get(pc) or ""), bases)
            if hit:
                _merge(info, hit, meta)
    db.close()
    if used:
        info["files"].append((os.path.relpath(p, root).replace(os.sep, "/"), n_rows, "full text" if fts else "", os.path.getmtime(p)))


# ---------- the register ----------

REG_COLS = ["file", "identifier", "title", "issued", "status", "replaces", "is_replaced_by", "amends", "source", "checked", "notes"]


def register_path(root):
    return os.path.join(root, "_library", "register.csv")


def load_register(root):
    """The register's rows by file. Raises ValueError when the file is there and cannot be read."""
    p = register_path(root)
    if not os.path.exists(p):
        return {}
    return {r.get("file", ""): r for r in _read_csv(p)}


def user_status(row):
    s = (row or {}).get("status", "").strip()
    if not s or any(a in s for a in AUTO_STATUS):
        return ""
    return s


# ---------- the documents and their families ----------

class Doc:
    def __init__(self, path, root):
        self.path, self.root = path, root
        self.rel = os.path.relpath(path, root).replace(os.sep, "/")
        self.name = os.path.basename(path)
        self.stem = os.path.splitext(self.name)[0]
        self.key = family_key(self.stem)
        self.amend = bool(AMEND.search(re.sub(r"\([^)]*\)", " ", self.stem.replace("_", " "))))
        self.label, self.date = edition_from_name(self.stem)
        self.where = "from the file name" if self.label else ""
        self.ids = identifiers(self.stem)
        self.index, self.reg = {}, {}
        self.status, self.notes = "", []
        self.replaces = self.replaced_by = self.base = self.dup_of = self.same_date = None
        self.amended_by = []
        self.text_layer = None

    def edition(self):
        if self.label:
            return f"{self.label} ({self.where})"
        return "no date on the file"

    def haystack(self):
        return " ".join([self.stem.replace("_", " "), self.index.get("id", ""), self.index.get("title", "")])


def walk(roots, include_underscore=False):
    """Every document under the roots. Exemplars are the user's own approved products, not sources."""
    docs = []
    for r in roots:
        for dp, dn, fn in os.walk(r):
            dn[:] = [d for d in dn if not d.startswith(".") and d not in SKIP_DIRS
                     and (include_underscore or not d.startswith("_"))]
            for f in sorted(fn):
                if f.lower().endswith(DOC_EXT) and not f.startswith(("~$", ".")) and f.lower() not in ("index.md",):
                    docs.append(Doc(os.path.join(dp, f), r))
    return docs


def attach(docs, roots):
    """Fold in each root's own index and register."""
    idx = {norm(r): load_index(r) for r in roots}
    regs = {}
    for r in roots:
        try:
            regs[norm(r)] = load_register(r)
        except ValueError:
            regs[norm(r)] = {}
    for d in docs:
        ix = idx.get(norm(d.root))
        if ix:
            d.index = ix["rows"].get(norm(d.path), {})
            if not d.label and d.index.get("date"):
                d.label, d.date, d.where = d.index["date"], date_in(d.index["date"]), "from the folder's index"
            if not d.ids and d.index.get("id"):
                d.ids = identifiers(f"x {d.index['id']}") or [("", d.index["id"])]
        d.reg = regs.get(norm(d.root), {}).get(d.rel, {})
    return idx


def fill_text_dates(docs):
    for d in docs:
        if d.label:
            continue
        pages = pages_of(d.path, last=1)
        text = "\n".join(pages)
        d.text_layer = bool(text.strip())
        lab, dt = edition_from_text(text)
        if lab:
            d.label, d.date, d.where = lab, dt, "from the text"


def resolve(docs, hash_dupes=True):
    """Status for every document: register first, then the folder's index, then what the editions imply."""
    fams = {}
    for d in docs:
        fams.setdefault((norm(d.root), d.key), []).append(d)
    if hash_dupes:
        for members in fams.values():
            if len(members) < 2:
                continue
            seen = {}
            for d in sorted(members, key=lambda x: (not x.label, x.rel.count("/"), x.rel)):
                h = sha(d.path)
                if h in seen:
                    d.dup_of = seen[h]
                else:
                    seen[h] = d
    for members in fams.values():
        live = [d for d in members if not d.dup_of]
        bases = [d for d in live if not d.amend]
        dated = sorted([d for d in bases if d.date], key=lambda x: x.date)
        undated = [d for d in bases if not d.date]
        for i, d in enumerate(dated):
            if i < len(dated) - 1:
                d.status, d.replaced_by = "superseded (inferred)", dated[i + 1]
            else:
                d.status = "current (inferred)"
            if i:
                d.replaces = dated[i - 1]
        for a, b in zip(dated, dated[1:]):
            if a.date == b.date:
                for x, y in ((a, b), (b, a)):
                    x.status, x.same_date, x.replaced_by, x.replaces = "same date (inferred)", y, None, None
        for d in undated:
            d.status = "undated (inferred)" if dated or len(undated) > 1 else "current (inferred)"
        for a in (d for d in live if d.amend):
            cands = [b for b in dated if not a.date or not_after(b.date, a.date)] or dated or undated
            a.base = cands[-1] if cands else None
            if a.base:
                a.base.amended_by.append(a)
            a.status = "amendment (inferred)"
            if a.base and a.base.status.startswith("superseded"):
                a.status = "amendment to a superseded edition (inferred)"
        for d in members:
            if d.dup_of:
                d.status = "duplicate (inferred)"
    for d in docs:
        ist = d.index.get("status", "")
        if ist and ist != "current":
            d.status = f"{ist} (index)"
        elif ist == "current" and d.status.startswith("current"):
            d.status = "current (index)"
        us = user_status(d.reg)
        if us:
            d.status = f"{us} (register)"
    return fams


def is_current(d):
    return d.status.split(" (")[0] == "current"
