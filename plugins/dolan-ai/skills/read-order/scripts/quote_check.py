#!/usr/bin/env python3
"""Check a reply about an order against the order itself.

Usage:  python3 quote_check.py <reply.md> <order.txt or .pdf> [<order> ...]

FAIL  a quote that is in none of the orders, a quote credited to the wrong order or the wrong paragraph, or a paragraph
      number that no order has
It does not know whether the reading is right, or whether a date was missed. A line with a link is not checked, because
its source is not here. PDFs need pdftotext. Exit 0 clean, 1 with a FAIL, 2 when a file cannot be read.
"""
import os
import re
import subprocess
import sys

M = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)(?![a-z])"
ID = r"(?:(?:MARADMIN|ALMAR)S?\s+\d+[-/]\d\d|(?:MCO|MCBul|NAVMC|SECNAVINST|MCTP|MCWP|MCRP|BnO|RegtO)S?\s+P?\d[\d.]*[A-Z]?(?:-\d\d)?(?![\d.]*\d))"
CH = r"(?:\b(?:[Cc]h\.|[Cc]hapter) (\d+),? (?:para\.? |paragraph )?)?"
PARA = r"(?<![\w/.$-])\d{1,2}(?:\.[A-Za-z0-9]{1,2}(?![A-Za-z0-9])|\.?\([a-z0-9]{1,2}\))+(?![\w%/])|(?<=aragraph )\d{1,2}\b(?!\.\w)"  # 3.b.2, 4.D.2, 5.c.(3), paragraph 2
NAMED = CH + "(" + PARA + ")"


def flat(s):
    for a, b in (("\u201c", '"'), ("\u201d", '"'), ("\u2018", "'"), ("\u2019", "'"), ("\u2013", "-"), ("\u2014", "-"), ("\u00a0", " "), ("\u2011", "-")):
        s = s.replace(a, b)
    return s


def load(path):
    if path.lower().endswith(".pdf"):
        return flat(subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout)
    return flat(open(path, encoding="utf-8", errors="replace").read())


def body(text):
    """Drop web page menus around a message, page headers and footers, and blank lines."""
    i = text.find("MSGID/")
    if i >= 0 and not re.search(r"^\s*(?:From:|MARINE CORPS (?:ORDER|BULLETIN))", text[:i], re.M):  # a sample message inside an order is not one
        s = [m.start() for m in re.finditer(r"^\s*(?:[RPOZ] )?\d{6}Z [A-Z]{3} \d\d|^\s*(?:MARADMIN|ALMAR)\s+\d+/\d\d\s*$", text[:i], re.M)]
        dtg = [x for x in s if re.match(r"\s*(?:[RPOZ] )?\d{6}Z", text[x:])]
        text = text[(dtg or s or [i])[-1]:]
        e = re.search(r"Release authorized by.*?//", text, re.S | re.I)
        text = text[:e.end()] if e else text
        text = re.sub(r"(GENTEXT/\s*REMARKS\s*/\s*)", r"\1\n", text, flags=re.I)
    out, seen = [], set()
    for l in text.replace("\f", "\n").splitlines():
        t = l.strip()
        if re.fullmatch(rf"(?:MCO|MCBul|NAVMC|[A-Z][A-Za-z]*O) P?\d{{4,5}}R?(?:\.\d+[A-Z]?)?(?: .{{0,20}})?|\d{{1,2}} {M} \d{{4}}", t, re.I):  # a page header
            if t in seen:
                continue
            seen.add(t)
        if not t or re.fullmatch(r"\d{1,3}|\d+-\d+(?:\s+Enclosure \(\d+\))?|Enclosure \(\d+\)", t):
            continue
        out.append(l.rstrip())
    return out


TOKEN = re.compile(r"^(\s*)(?:(\d+(?:\.[A-Za-z0-9]+)+)\.?|(\d{1,2})\.|([a-z])\.|\((\d{1,2})\)|\(([a-z])\))(?=\s+\S|\s*$)\s*(.*)$")


CARRY = re.compile(r"(?i)(?:\b(?:references?|refs?|paras?\.?|paragraphs?|enclosures?|encl|sections?|chapters?|and|or|of|the|in|to|per|from|through|one|two|three)|,)$")


def paragraphs(lines):
    """[(name, text)]. MARADMIN names (3.b.1) are taken as written. Naval order names are built from the outline."""
    out, path, name, prefix = [], [], "header", ""
    message = any("MSGID/" in l for l in lines[:12]) or not re.search(r"(?m)^\s*Subj:", "\n".join(lines)) and bool(re.search(r"(?m)^\d+\.[a-z]\.\d*", "\n".join(lines)))
    out.append(["header", ""])
    for l in lines:
        ch = re.match(r"^\s*(?:Chapter|CHAPTER|Enclosure|ENCLOSURE|Appendix|APPENDIX|Annex|ANNEX) (?:\(?(\d+|[A-Z])\)?)\s*$", l)
        if ch:
            prefix, path = f"{l.strip().lower()}, ", []
            out.append([l.strip(), ""])
            continue
        m = TOKEN.match(l)
        if m and (CARRY.search(out[-1][1]) and out[-1][0] != "header" or message and not m.group(2) and not (m.group(3) and l[:1].isdigit())):
            m = None  # a line that wraps onto "(c) and (d)" or "3.a and" is not a new paragraph
        if m:
            ind, dotted, n, a, pn, pa, rest = m.groups()
            top = n and not (len(path) >= 4 and (n == "1" or len(path) >= 5 and path[4] == str(int(n) - 1) + "."))
            if dotted:
                path, name = [], dotted.lower()
            elif n and top and out[-1][0] == "header" and re.search(r"(?i)\b(?:Ref|Encl):", out[-1][1]) and n != "1":
                m = None
            elif n:
                path = [n] if top else path[:4] + [n + "."]
            elif a:
                path = path[:5] + [a + "."] if len(path) >= 5 else path[:1] + [a]
            elif pn and out[-1][0] == "header":
                m = None
            elif pn:
                path = path[:2] + [pn] if len(path) >= 2 else path[:1] + ["", pn]
            elif pa and out[-1][0] == "header":
                m = None
            elif pa:
                path = (path + ["", "", ""])[:3] + [pa]
            if m:
                if not dotted:
                    p = [x for x in path]
                    name = p[0] if p else ""
                    if len(p) > 1 and p[1]:
                        name += "." + p[1]
                    if len(p) > 2 and p[2]:
                        name += f".({p[2]})"
                    if len(p) > 3:
                        name += f"({p[3]})"
                    name += "".join("." + x.rstrip(".") for x in p[4:])
                out.append([prefix + name, rest.strip()])
                continue
        glue = "" if re.search(r"[a-z]-$", out[-1][1]) and re.match(r"\s*[a-z]", l) else " "
        out[-1][1] = (out[-1][1] + glue + l.strip()).strip()
    return [(n, re.sub(r"\s+", " ", x)) for n, x in out if x]


def plain(s):
    return re.sub(r"[^a-z0-9$%]+", " ", s.lower()).strip()


def key(p):
    return re.sub(r"[^a-z0-9]", "", p.lower())


def fits(ref, a, n):
    """A paragraph as the reply names it (chapter or "", number) against one in the order (key, full name)."""
    ch, k = ref[0], key(ref[1])
    return a.startswith(k) and (not ch or not n.startswith("chapter") or n.startswith(f"chapter {ch},"))


def number(path, text):
    """The order's own number: from its page headers, its letterhead, or the file name."""
    top = re.findall(rf"(?m)^\s*({ID})(?: CH-?\d+)?\s*$", text)
    head = re.search(r"MARINE CORPS (?:ORDER|BULLETIN) (\S+)", text)
    if top:
        return max(top, key=top.count)
    return "MCO " + head.group(1) if head else os.path.splitext(os.path.basename(path))[0]


def main():
    if len(sys.argv) < 3 or not all(os.path.exists(p) for p in sys.argv[1:]):
        print("Usage: python3 quote_check.py <reply.md> <order> [<order> ...]. Every file has to exist")
        return 2
    docs = {}
    for p in sys.argv[2:]:
        text = load(p)
        ps = [(key(n.split(", ")[-1]), n, plain(x)) for n, x in paragraphs(body(text))]
        if not ps:
            print(f"NO TEXT in {p}. It may be a scan. Read it as pictures and check the quotes by eye")
            return 2
        docs[number(p, text)] = (ps, " ".join(x for _, _, x in ps), text)
    fails, quotes, named = [], 0, 0
    for line in flat(open(sys.argv[1], encoding="utf-8").read()).splitlines():
        if "http" in line or line.lstrip().startswith(">"):  # another source, or words the user will send
            continue
        for m in re.finditer(NAMED, line):
            if re.search("[a-z]", key(m.group(2))):
                named += 1
                if not any(fits(m.groups(), a, n) for ps, _, _ in docs.values() for a, n, _ in ps) and not any(m.group(2) in t for _, _, t in docs.values() if not m.group(1)):
                    fails.append(f"no paragraph {m.group(0)} in {' or '.join(docs)}")
        for m in re.finditer(r'"([^"]+)"', line):
            bits = [plain(b) for b in re.split(r"\.\.\.|\[[^\]]*\]", m.group(1)) if len(b.split()) > 1]
            if len(m.group(1).split()) < 3 or not bits or m.group(1).endswith("?"):
                continue
            quotes += 1
            q, after, before = m.group(1)[:70], line[m.end():].split('"')[0], line[:m.start()]
            has = [n for n, (_, whole, _) in docs.items() if all(b in whole for b in bits)]
            if not has:
                fails.append(f'not in the order: "{q}"')
                continue
            near = lambda s: sorted((x.start(), n) for n in docs for x in re.finditer(rf"(?<![\w.]){re.escape(n.split()[-1])}(?![\w/])", s))  # noqa: E731
            who = [n for _, n in near(after)[:1] or near(before)[-1:]]
            if who and who[0] not in has:
                fails.append(f'"{q}" is credited to {who[0]} and is in {has[0]}')
                continue
            refs = re.findall(NAMED, after)[:1] + re.findall(NAMED, before[-60:])[-1:]
            where = [(a, n, d) for d in (who or has) for a, n, x in docs[d][0] if bits[0] in x]
            if refs and where and not any(fits(r, a, n) for r in refs for a, n, _ in where):
                fails.append(f'"{q}" is in {where[0][2]} {where[0][1]}, not the paragraph named')
    for f in dict.fromkeys(fails):
        print("FAIL  " + f)
    print(f"-> {quotes} quotes and {named} paragraph numbers checked against {', '.join(docs)}: {len(set(fails))} to fix")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
