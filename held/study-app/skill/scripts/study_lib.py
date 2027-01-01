"""Shared rules for study-app: reading captured sources, finding quotes and their locators, and checking a content
spec. Standard library only."""
import datetime
import json
import os
import re

CARD_MAX = 330
QUOTE_MIN = 12
LIST_ITEM_MAX = 90
LIST_WHY_MAX = 160
SPEED_ANSWER_MAX = 40
SPEED_PROMPT_MAX = 110
SPEED_MIN = 6
PICTURE_MAX = 500_000
DRILL_TYPES = {"choice", "fill", "match", "order", "sort"}
OPEN_RIGHTS = ("public domain", "u.s. government work", "united states government work", "creative commons", "cc by",
               "cc0", "reprint permitted", "permission granted", "the user's own")
PAGE_MARK = re.compile(r"^\s*(?:<!--\s*page\s+([\w.-]+)\s*-->|\[page\s+([\w.-]+)\]|\f)\s*$", re.I | re.M)
STOP = set("""a an and are as at be been but by can could do does for from had has have he her his if in into is it its
may might more most must no not of on or our shall she should so than that the their them then there these they this those
to too up was we were what when where which while who why will with would you your about after all also any before
between both each every few how many much only other over same some such through under until very""".split())
SPELLED = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
           "nine": "9", "ten": "10", "eleven": "11", "twelve": "12", "half": "0.5"}
FOLD = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "‘": "'", "’": "'",
        "“": '"', "”": '"', "–": "-", "—": "-", " ": " ", "­": ""}


def norm(s):
    for a, b in FOLD.items():
        s = s.replace(a, b)
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def words(s):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", norm(s))


def content(s):
    return [w for w in words(s) if len(w) > 2 and w not in STOP and not w.isdigit()]


def numbers(s):
    out = re.findall(r"\d+(?:[.,]\d+)?", norm(s))
    out += [SPELLED[w] for w in words(s) if w in SPELLED]
    return [n.replace(",", "") for n in out]


def stem(w):
    for suf in ("ing", "ies", "es", "ed", "ly", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


class Source:
    """A captured source: its normalized text, and for each position its heading, paragraph, and page."""

    def __init__(self, path):
        raw = open(path, encoding="utf-8").read()
        self.path = path
        self.segments = []   # (start, end, heading, paragraph, page) over the normalized text
        parts, heading, para, page = [], "", 0, None
        pos = 0
        for block in re.split(r"\n\s*\n", raw):
            for line in block.splitlines():
                m = PAGE_MARK.match(line)
                if m:
                    page = m.group(1) or m.group(2) or (str(int(page) + 1) if page and page.isdigit() else page)
                    parts.append("␞")   # a page break no quote may cross
                    pos += 2
            text = PAGE_MARK.sub("", block).strip()
            if not text:
                continue
            h = re.match(r"^(#{1,4})\s+(.+)$", text)
            if h and "\n" not in text:
                heading, para = h.group(2).strip(), 0
                parts.append(norm(text))
                pos += len(parts[-1]) + 1
                continue
            para += 1
            n = norm(text)
            self.segments.append((pos, pos + len(n), heading, para, page))
            parts.append(n)
            pos += len(n) + 1
        self.text = " ".join(parts)

    def find(self, quote):
        q = norm(quote)
        i = self.text.find(q)
        return i

    def locate(self, i):
        for s, e, h, p, pg in self.segments:
            if s <= i < e:
                loc = f"{h}, paragraph {p}" if h else f"paragraph {p}"
                return f"page {pg}, {loc}" if pg else loc
        return ""


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def items(spec):
    for u in spec.get("units", []):
        for c in u.get("cards", []):
            yield u, "card", c
        for d in u.get("drills", []):
            yield u, "drill", d


def quotes_of(x):
    q = x.get("quotes") if "quotes" in x else ([x["quote"]] if x.get("quote") else [])
    return [q for q in q if isinstance(q, dict)]


def covered(needles, haystack_words):
    hs = {stem(w) for w in haystack_words}
    return [w for w in needles if stem(w) not in hs]


def card_text(c):
    """Everything a card teaches: its body, its nested list, and its side by side panel."""
    out = [c.get("body", "")]
    for it in c.get("list") or []:
        out += [it.get("item", ""), it.get("why", "")]
    for side in (c.get("compare") or {}).values():
        out += [side.get("name", ""), side.get("text", "")]
    return " ".join(out)


def image_kind(path):
    """The picture's real type from its first bytes, or None."""
    head = open(path, "rb").read(512)
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if b"<svg" in head:
        return "svg"
    return None


def check_pictures(spec, source_dir):
    """Every thing studied has a checked photo with its credit, or says why there is none."""
    probs, pics = [], {}
    for p in spec.get("pictures") or []:
        pid = p.get("id")
        if not pid or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(pid)) or not str(p.get("name", "")).strip():
            probs.append(f"picture {pid or '?'}: needs a name and an id of lower case letters, digits, and hyphens")
            continue
        if pid in pics:
            probs.append(f"picture {pid}: id used twice")
        pics[pid] = p
        if not p.get("file"):
            if not str(p.get("none", "")).strip():
                probs.append(f"picture {pid}: no file, and no line under none saying why there is no picture")
            continue
        path = os.path.realpath(os.path.join(source_dir, p["file"]))
        if not path.startswith(os.path.realpath(source_dir) + os.sep) or not os.path.isfile(path):
            probs.append(f"picture {pid}: {p['file']} is not in {source_dir}")
            continue
        if not image_kind(path):
            probs.append(f"picture {pid}: {p['file']} is not a PNG, JPEG, WebP, or SVG picture")
        if os.path.getsize(path) > PICTURE_MAX:
            probs.append(f"picture {pid}: {os.path.getsize(path) // 1000} KB, limit {PICTURE_MAX // 1000} KB (compress it, keep its proportions)")
        if not str(p.get("author", "")).strip():
            probs.append(f"picture {pid}: no author")
        if not any(r in str(p.get("license", "")).lower() for r in OPEN_RIGHTS):
            probs.append(f"picture {pid}: the license line does not show the picture may be used")
        if not str(p.get("checked", "")).strip():
            probs.append(f"picture {pid}: no checked line (who looked at it, and when, to confirm it is the right type)")
    return probs, pics


def check(spec, source_dir, prior=None, shared=None):
    """Return (problems, located) where located maps an item id to its quote locators."""
    probs, located, ids = [], {}, {}
    srcs = {}
    for s in spec.get("sources", []):
        key = s.get("key")
        if not key or not s.get("file"):
            probs.append(f"source {key or '?'}: needs key and file")
            continue
        p = os.path.join(source_dir, s["file"])
        if not os.path.isfile(p):
            probs.append(f"source {key}: {s['file']} is not in {source_dir}")
            continue
        srcs[key] = Source(p)
        if not str(s.get("rights", "")).strip():
            probs.append(f"source {key}: no rights line (who owns it and what sharing it allows)")
        if not str(s.get("date", "")).strip():
            probs.append(f"source {key}: no date (the edition or the date it was read)")
        if (shared if shared is not None else spec.get("shared")) and not any(r in str(s.get("rights", "")).lower() for r in OPEN_RIGHTS):
            probs.append(f"source {key}: the app is marked shared and the rights line does not show the source may be shared")
    pic_probs, pics = check_pictures(spec, source_dir)
    probs += pic_probs
    minutes = (spec.get("final") or {}).get("minutes")
    if minutes is not None and (isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or not 1 <= minutes <= 60):
        probs.append("final: minutes is a number from 1 to 60")
    if spec.get("test_date"):
        try:
            datetime.date.fromisoformat(str(spec["test_date"]))
        except ValueError:
            probs.append("test_date is written YYYY-MM-DD")
    goal = spec.get("goal")
    if goal is not None and (isinstance(goal, bool) or not isinstance(goal, int) or not 5 <= goal <= 60):
        probs.append("goal is a whole number of questions a day, from 5 to 60")
    speed = [d for u in spec.get("units") or [] for d in u.get("drills") or [] if d.get("speed")]
    if speed and len(speed) < SPEED_MIN:
        probs.append(f"{len(speed)} speed items, at least {SPEED_MIN} (a speed drill that repeats at once is not recall)")
    if not spec.get("title"):
        probs.append("no title")
    units = spec.get("units") or []
    if not units:
        probs.append("no units")
    choice_slots = []
    for u in units:
        uid = u.get("id", "?")
        cards, drills = u.get("cards") or [], u.get("drills") or []
        if not u.get("title"):
            probs.append(f"unit {uid}: no title")
        if len(cards) < 3:
            probs.append(f"unit {uid}: {len(cards)} learn cards, at least 3 (learn first)")
        if sum(1 for d in drills if d.get("type") in ("choice", "fill")) < 3:
            probs.append(f"unit {uid}: fewer than 3 choice or fill items")
        if not any(d.get("type") in ("match", "order", "fill", "sort") for d in drills):
            probs.append(f"unit {uid}: nothing hands on (add a match, order, fill, or sort drill)")
        body_words = [w for c in cards for w in words(card_text(c))]
        body_nums = {n for c in cards for n in numbers(card_text(c))}
        groups = {norm(c["group"]): {norm(i.get("item", "")) for i in c.get("list") or []} for c in cards if c.get("group")}
        slots = []
        for kind, x in [("card", c) for c in cards] + [("drill", d) for d in drills]:
            xid = x.get("id")
            if not xid:
                probs.append(f"unit {uid}: a {kind} with no id")
                continue
            if xid in ids:
                probs.append(f"{xid}: id used twice")
            ids[xid] = uid
            qs = quotes_of(x)
            if not qs:
                probs.append(f"{xid}: no quote")
            qtext, locs = "", []
            for q in qs:
                src, t = q.get("source"), q.get("text", "")
                if src not in srcs:
                    probs.append(f"{xid}: quote names unknown source '{src}'")
                    continue
                if len(re.sub(r"[^A-Za-z0-9]", "", t)) < QUOTE_MIN:
                    probs.append(f"{xid}: quote under {QUOTE_MIN} letters and digits ('{t[:30]}')")
                    continue
                i = srcs[src].find(t)
                if i < 0:
                    probs.append(f"{xid}: quote not found word for word in {src} ('{t[:50]}')")
                    continue
                if "␞" in norm(srcs[src].text[i:i + len(norm(t))]):
                    probs.append(f"{xid}: quote crosses a page break")
                locs.append(f"{src}: {srcs[src].locate(i)}")
                qtext += " " + t
            located[xid] = locs
            qwords, qnums = words(qtext), set(numbers(qtext))

            def carried(label, text):
                for n in numbers(text):
                    if n not in qnums:
                        probs.append(f"{xid}: number {n} in {label} is not in its quotes")
                miss = covered(content(text), qwords)
                if qs and len(miss) > max(1, len(content(text)) // 4):
                    probs.append(f"{xid}: {label} says more than its quotes carry ({', '.join(miss[:6])})")

            pic = x.get("picture")
            if pic and pic not in pics:
                probs.append(f"{xid}: picture '{pic}' is not in the pictures list")
            if x.get("why"):
                carried("the why line", x["why"])
            if kind == "card":
                body = x.get("body", "")
                if len(body) > CARD_MAX:
                    probs.append(f"{xid}: card body {len(body)} characters, limit {CARD_MAX}")
                if not body.strip():
                    probs.append(f"{xid}: empty card body")
                key = x.get("key", "")
                if not key or norm(key) not in norm(body):
                    probs.append(f"{xid}: key phrase missing or not in the card body")
                for n in numbers(body):
                    if n not in qnums:
                        probs.append(f"{xid}: number {n} in the card is not in its quotes")
                miss = covered(content(body), qwords)
                if qs and len(miss) > max(2, len(content(body)) // 4):
                    probs.append(f"{xid}: card says more than its quotes carry ({', '.join(miss[:6])})")
                if not pic:
                    for pid, p in pics.items():
                        if re.search(rf"(?<!\w){re.escape(norm(p['name']))}(?!\w)", norm(card_text(x))):
                            probs.append(f"{xid}: names {p['name']} and has no picture line (add \"picture\": \"{pid}\")")
                lst = x.get("list")
                if x.get("group") and not lst:
                    probs.append(f"{xid}: group '{x['group']}' with no list of what belongs in it")
                if lst is not None:
                    if not 2 <= len(lst) <= 8:
                        probs.append(f"{xid}: {len(lst)} list items, use 2 to 8")
                    for it in lst:
                        name, why = it.get("item", ""), it.get("why", "")
                        if not name or norm(name) not in norm(qtext):
                            probs.append(f"{xid}: list item '{name[:40]}' not found in its quotes")
                        if len(name) > LIST_ITEM_MAX or len(why) > LIST_WHY_MAX:
                            probs.append(f"{xid}: list item '{name[:40]}' is too long (item {LIST_ITEM_MAX}, why {LIST_WHY_MAX} characters)")
                        if why:
                            carried(f"the why under '{name[:40]}'", why)
                cmp_ = x.get("compare")
                if cmp_ is not None:
                    if set(cmp_) != {"left", "right"} or any(not s.get("name") or not s.get("text") for s in cmp_.values()):
                        probs.append(f"{xid}: compare needs a left and a right, each with a name and a text")
                    else:
                        for s in cmp_.values():
                            carried(f"the {s['name']} side", s["text"])
                continue
            t = x.get("type")
            if t not in DRILL_TYPES:
                probs.append(f"{xid}: type '{t}', one of {sorted(DRILL_TYPES)}")
                continue
            if pic and pic in pics:
                if not pics[pic].get("file"):
                    probs.append(f"{xid}: a picture question on '{pic}', which has no picture")
                if norm(pics[pic]["name"]) in norm(x.get("prompt", "")):
                    probs.append(f"{xid}: the prompt names what is in the picture")
            if x.get("speed"):
                if t not in ("choice", "fill"):
                    probs.append(f"{xid}: only a choice or fill item can be a speed item")
                elif x.get("options") and isinstance(x.get("answer"), int) and 0 <= x["answer"] < len(x["options"]):
                    if len(x["options"][x["answer"]]) > SPEED_ANSWER_MAX or len(x.get("prompt") or x.get("text") or "") > SPEED_PROMPT_MAX:
                        probs.append(f"{xid}: too long for a speed item (question {SPEED_PROMPT_MAX}, answer {SPEED_ANSWER_MAX} characters)")
            if t in ("choice", "fill"):
                opts, a = x.get("options") or [], x.get("answer")
                if not 3 <= len(opts) <= 4:
                    probs.append(f"{xid}: {len(opts)} options, use 3 or 4")
                    continue
                if not isinstance(a, int) or not 0 <= a < len(opts):
                    probs.append(f"{xid}: answer index out of range")
                    continue
                if len({norm(o) for o in opts}) < len(opts):
                    probs.append(f"{xid}: two options the same")
                lens = [len(o) for o in opts]
                if lens[a] == max(lens) and lens.count(max(lens)) == 1:
                    probs.append(f"{xid}: the right answer is the longest option (write a longer distractor)")
                why_not = x.get("not")
                if why_not is not None:
                    if not isinstance(why_not, list) or len(why_not) != len(opts) or any(not isinstance(w, str) for w in why_not):
                        probs.append(f"{xid}: \"not\" needs one line per option, with an empty one for the right answer")
                    else:
                        if why_not[a].strip():
                            probs.append(f"{xid}: \"not\" explains the right answer. Leave that one empty")
                        for o, w in zip(opts, why_not):
                            if len(w) > LIST_WHY_MAX:
                                probs.append(f"{xid}: the reason '{o[:40]}' is wrong runs over {LIST_WHY_MAX} characters")
                            if w:
                                carried(f"the reason '{o[:40]}' is wrong", w)
                slots.append(a)
                choice_slots.append(a)
                right = opts[a]
                if t == "fill":
                    if "___" not in x.get("text", ""):
                        probs.append(f"{xid}: fill text has no ___ blank")
                    elif norm(x["text"].replace("___", right)) not in norm(qtext):
                        probs.append(f"{xid}: the filled sentence is not in its quote")
                else:
                    for n in numbers(right):
                        if n not in qnums:
                            probs.append(f"{xid}: number {n} in the right answer is not in its quote")
                    miss = covered(content(right), qwords)
                    if miss:
                        probs.append(f"{xid}: right answer has words its quote lacks ({', '.join(miss[:5])})")
                if [n for n in numbers(right) if n not in body_nums] or len(covered(content(right), body_words)) > len(content(right)) // 2:
                    probs.append(f"{xid}: the right answer is not taught in this unit's cards (learn first)")
            elif t == "match":
                pairs = x.get("pairs") or []
                if len(pairs) < 4:
                    probs.append(f"{xid}: {len(pairs)} match pairs, at least 4")
                for p in pairs:
                    if len(p) != 2 or any(norm(s) not in norm(qtext) for s in p):
                        probs.append(f"{xid}: pair {p} not found in its quotes")
                    elif len(covered(content(" ".join(p)), body_words)) > len(content(" ".join(p))) // 2:
                        probs.append(f"{xid}: pair {p} is not taught in this unit's cards (learn first)")
            elif t == "sort":
                bins, its = x.get("bins") or [], x.get("items") or []
                if not 2 <= len(bins) <= 4 or len({norm(b) for b in bins}) < len(bins):
                    probs.append(f"{xid}: {len(bins)} groups, use 2 to 4 different ones")
                if not 4 <= len(its) <= 12:
                    probs.append(f"{xid}: {len(its)} items to sort, use 4 to 12")
                if drills and drills[0] is x:
                    probs.append(f"{xid}: a sort drill cannot open the unit's drills (put an easier drill first)")
                if any(len(i) != 2 or not isinstance(i[1], int) or not 0 <= i[1] < len(bins) for i in its):
                    probs.append(f"{xid}: each item is its text and the number of its group, counted from 0")
                    continue
                if len({norm(i[0]) for i in its}) < len(its):
                    probs.append(f"{xid}: an item appears twice")
                for k, b in enumerate(bins):
                    if not any(i[1] == k for i in its):
                        probs.append(f"{xid}: nothing belongs in '{b}'")
                    if norm(b) not in groups:
                        probs.append(f"{xid}: no card in this unit lists what belongs in '{b}' (add a card with that group and a list)")
                        continue
                    for i in its:
                        if i[1] == k and norm(i[0]) not in groups[norm(b)]:
                            probs.append(f"{xid}: '{i[0]}' is not on the '{b}' card's list (learn first)")
                for i in its:
                    if norm(i[0]) not in norm(qtext):
                        probs.append(f"{xid}: item '{i[0]}' not found in its quotes")
            elif t == "order":
                steps = x.get("steps") or []
                if len(steps) < 3:
                    probs.append(f"{xid}: {len(steps)} steps, at least 3")
                at = -1
                for s in steps:
                    j = norm(qtext).find(norm(s), at + 1)
                    if j < 0:
                        probs.append(f"{xid}: step '{s[:40]}' not found after the step before it in its quotes")
                        break
                    at = j
                    if len(covered(content(s), body_words)) > len(content(s)) // 2:
                        probs.append(f"{xid}: step '{s[:40]}' is not taught in this unit's cards (learn first)")
        if len(slots) >= 3 and len(set(slots)) == 1:
            probs.append(f"unit {uid}: the right answer is always in slot {slots[0] + 1}")
    if len(choice_slots) >= 6:
        top = max(set(choice_slots), key=choice_slots.count)
        if choice_slots.count(top) / len(choice_slots) > 0.5:
            probs.append(f"the right answer sits in slot {top + 1} in {choice_slots.count(top)} of {len(choice_slots)} items")
    if prior:
        for u, kind, x in items(prior):
            xid = x.get("id")
            if xid and xid not in ids:
                probs.append(f"{xid}: in the earlier spec and gone (saved progress keys are permanent; keep the id)")
            elif xid and ids.get(xid) != u.get("id"):
                probs.append(f"{xid}: moved from unit {u.get('id')} to {ids.get(xid)} (saved progress keys are permanent)")
    return probs, located
