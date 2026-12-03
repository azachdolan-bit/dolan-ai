#!/usr/bin/env python3
"""The slide-deck gate. Checks a deck spec against its script before anything is built.

Usage: python3 deck_check.py <deck.json> [--script <script.md>] [--json] [--trace]

Fails: a slide that names no script section or one the script lacks, slides out of script order, a section
with an open gap mark that has a slide, a missing or repeated title, a title with two sentences, a closing
period, capitals, or the wrong case for the deck's title_style (sentence by default, or title), a title that reads
as a sentence in the presenter's voice (a first or second person word, a helping, linking, or past tense verb
after its first word, or over 6 words), more than four bullets, a bullet over eight words, a bullet that starts
with its subject (It, This, We, I, You, They, He, She, The tool, This tool), a slide over 40 words, paragraph text (two sentences, a closing period, a bullet that starts mid sentence), a
clause that explains, a placeholder, any field other than section, kind, title, subtitle, bullets, image, type
under 24 point, a slide or a word that does not fit at its type size, a number, a day or month, or a direction
word (up, down, not, record) the slide's section does not say, a line mostly in words the section does not use,
an image that is not a file on disk, has no alt text or no source line, comes from the web, stock, or a
generator, or a screenshot shown smaller than on the screen it came from, a dash, a semicolon, a color that is
not a plain hex value, and text contrast under 7 to 1. Lists every script section with no slide.
--trace prints every slide line beside the script sentence it comes from, for the evidence review.
Exit 0 = pass, 1 = fail, 2 = the spec or the script cannot be read."""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_lib as L  # noqa: E402

MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"
EXPLAIN = re.compile(r"(?i)\b(because|which means|this means|so that|in order to|due to the fact|this ensures|that is why|"
                     r"as a result|since(?!\s+(?:then|last|\d|" + MONTHS + r")))\b")
DASH = re.compile("[" + chr(0x2012) + chr(0x2013) + chr(0x2014) + chr(0x2015) + r"]|\s-{1,2}\s|-{2,}")
ABBR = re.compile(r"(?i)\b(a\.m|p\.m|e\.g|i\.e|etc|mr|mrs|ms|dr|st|no|vs|ave|rd|blvd|inc|co|jr|sr|vol|ch|pp|"
                  r"mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\.")
ACRONYM = re.compile(r"\b(?:[A-Za-z]\.){2,}")
PLACEHOLDER = re.compile(r"<[^>]*>|\[(?:GAP|CONFIRM|TODO|TBD)\b|\bTBD\b|\bXX+\b", re.I)
OPEN_GAP = re.compile(r"\[(?:GAP|CONFIRM|TODO|TBD)\b|\bCONFIRM:", re.I)
BAD_SOURCE = re.compile(r"(?i)\b(stock|unsplash|shutterstock|getty|pexels|pixabay|istock|clip ?art|downloaded|download|"
                        r"from the (?:web|internet)|google images|generated|generator|ai image|midjourney|dall|stable diffusion)\b")
PHOTO = re.compile(r"(?i)\bphoto(?:graph)?s?\b")
# Wording rules, the author's decision of 3 Dec 26. A title names the slide's topic ("Output types"), never a
# sentence in the presenter's voice. A bullet starts with its verb ("Writes letters", not "It writes letters").
APOS = "'" + chr(0x2019)
VOICE = re.compile(r"(?i)(?<![\w" + APOS + r"])(?:i|we|you|our|my|us|your|let[" + APOS + r"]s)(?![\w" + APOS + r"])")
# A sentence's verb, after the title's first word: a helping, linking, or modal verb, a contraction, or a past
# tense form that is never a noun or a participle. A plain present verb ("Fees rise") cannot be told from a plural
# noun without a parser, so the six word limit and the written rule hold it, not this pattern.
SENTENCE_VERB = re.compile(r"(?i)\b(?:am|is|are|was|were|be|been|being|has|have|had|will|would|could|should|shall|must|"
                           r"might|do|does|did|went|came|wrote|ran|grew|gave|knew|took|began|chose|became)\b"
                           r"|\w[" + APOS + r"](?:ll|re|ve|d)\b|n[" + APOS + r"]t\b")
SUBJECT = re.compile(r"(?i)^(?:the tool|this tool|it|this|we|i|you|they|he|she)(?!\w)")
MINOR = set("a an the and but or nor for so yet at by in of on to up as from with into via per vs".split())


def unabbr(t):
    """The text with the periods of common abbreviations removed, so 9 a.m. is not read as a sentence end."""
    t = ACRONYM.sub(lambda m: m.group(0).replace(".", ""), str(t))
    return ABBR.sub(lambda m: m.group(1).replace(".", ""), t)


def slide_texts(sl):
    out = [("title", sl.get("title", ""))]
    if sl.get("subtitle"):
        out.append(("subtitle", sl["subtitle"]))
    for i, b in enumerate(sl.get("bullets", []) or [], 1):
        out.append((f"bullet {i}", b))
    fig = sl.get("figure")
    if isinstance(fig, dict):
        out.append(("figure", f"{fig.get('value', '')} {fig.get('label', '')}".strip()))
    bars = sl.get("bars")
    if isinstance(bars, list):
        for i, b in enumerate(bars, 1):
            if isinstance(b, dict):
                out.append((f"bar {i}", f"{b.get('label', '')} {b.get('value', '')}".strip()))
    return out


def bar_value(v):
    """A bar's value as a number, from "$4,860", "31 percent", or 11."""
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(v))
    return float(m.group(0).replace(",", "")) if m else None


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", unabbr(re.sub(r"\s+", " ", text))) if s.strip()]


def best_sentence(text, section):
    """The script sentence that shares the most words and numbers with a slide line."""
    want = {L.stem(w) for w in L.content_words(text)} | L.numbers(text)
    best, score = "", -1
    for s in sentences(section):
        sc = len(want & ({L.stem(w) for w in L.content_words(s)} | L.numbers(s)))
        if sc > score:
            best, score = s, sc
    return best


def title_case(title, section):
    """True when two or more ordinary words after the first are capitalized (Plot Fees Rise), not names."""
    caps = set(re.findall(r"\b[A-Z][A-Za-z']+\b", section))
    ws = re.findall(r"[A-Za-z][A-Za-z']+", title)[1:]
    return sum(1 for w in ws if len(w) >= 3 and w[0].isupper() and not w.isupper() and w not in caps
               and w.lower() not in L.NAMES) >= 2


def not_title_case(title):
    """True when a main word of the title starts in lower case (title_style "title"). Minor words may be either."""
    toks = [t.strip(",:()\"'") for t in title.split()]
    toks = [t for t in toks if t and t[0].isalpha() and "." not in t]
    return any(t[0].islower() and (i == 0 or t.lower() not in MINOR) for i, t in enumerate(toks))


def topic_title(title):
    """Why a title reads as a sentence in the presenter's voice, or '' when it names a topic."""
    for m in VOICE.finditer(title):
        if m.group(0) != "US":
            return f"uses '{m.group(0)}', a first or second person word"
    if L.word_count(title) > L.MAX_TOPIC_WORDS:
        return f"is {L.word_count(title)} words, over {L.MAX_TOPIC_WORDS}"
    parts = title.split(None, 1)
    m = SENTENCE_VERB.search(parts[1]) if len(parts) > 1 else None
    return f"reads as a sentence ('{m.group(0)}')" if m else ""


def check(spec, spec_dir, script_path=None, trace=None):
    fails, warns, rows = [], [], []
    script_path = script_path or spec.get("script")
    if not script_path:
        return ["the spec names no script. The script comes first, as a text file"], warns, rows, []
    sp = script_path if os.path.isabs(script_path) else os.path.join(spec_dir, script_path)
    if not os.path.exists(sp):
        return [f"the script {script_path} is not on disk. The script comes first, as a text file"], warns, rows, []
    h1, secs = L.read_script(sp)
    if not secs:
        return ["the script has no ## section headings. Add one above each part, change no other word"], warns, rows, []
    index = {}
    for i, (h, t) in enumerate(secs):
        k = L.norm_heading(h)
        if k in index:
            fails.append(f"the script has two sections that read as '{h}'. Give each section its own heading")
        index.setdefault(k, (i, h, t))
    whole = "\n".join(t for _, t in secs)

    for k in spec:
        if k not in L.DECK_KEYS:
            fails.append(f"the deck has a field '{k}'. A deck carries {', '.join(sorted(L.DECK_KEYS))}")
    style = spec.get("title_style", "sentence")
    if style not in L.TITLE_STYLES:
        fails.append(f"title_style '{style}' is not one of {', '.join(L.TITLE_STYLES)}. Sentence case is the default")
        style = "sentence"
    tpt, bpt = spec.get("title_pt", L.TITLE_PT), spec.get("body_pt", L.BODY_PT)
    if not isinstance(tpt, (int, float)) or tpt < L.FLOOR_PT:
        fails.append(f"title type {tpt} point is under the {L.FLOOR_PT} point floor")
        tpt = L.TITLE_PT
    if not isinstance(bpt, (int, float)) or bpt < L.FLOOR_PT:
        fails.append(f"bullet type {bpt} point is under the {L.FLOOR_PT} point floor")
        bpt = L.BODY_PT
    given = spec.get("colors") or {}
    bad_hex = [k for k, v in given.items() if k not in L.COLORS or not L.HEX.match(str(v))]
    if bad_hex:
        fails.append(f"colors {', '.join(bad_hex)}: use text, background, and accent as plain hex values such as #111111")
    else:
        colors = dict(L.COLORS, **given)
        c = L.contrast(colors["text"], colors["background"])
        if c < L.MIN_TEXT_CONTRAST:
            fails.append(f"text on background is {c:.1f} to 1, under {L.MIN_TEXT_CONTRAST:g} to 1")
        a = L.contrast(colors["accent"], colors["background"])
        if a < L.MIN_ACCENT_CONTRAST:
            fails.append(f"the accent rule on background is {a:.1f} to 1, under {L.MIN_ACCENT_CONTRAST:g} to 1")

    slides = spec.get("slides") or []
    if not slides:
        fails.append("the deck has no slides")
    seen_titles, shown, last_pos = {}, set(), -1
    for n, sl in enumerate(slides, 1):
        tag = f"slide {n}"
        for k in sl:
            if k not in L.SLIDE_KEYS:
                fails.append(f"{tag} has a field '{k}'. A slide carries only a title, bullets, and one image. Words for the speaker go in the script")
        kind = sl.get("kind", "point")
        if kind not in L.KINDS:
            fails.append(f"{tag} kind '{kind}' is not one of {', '.join(L.KINDS)}")
        sec = L.norm_heading(sl.get("section", ""))
        src = ""
        if not sec:
            fails.append(f"{tag} names no script section. Every slide traces to one section")
        elif sec not in index:
            fails.append(f"{tag} names section '{sl.get('section')}', which the script does not have. Script sections: {', '.join(h for h, _ in secs)}")
        else:
            pos, head, src = index[sec]
            shown.add(sec)
            if pos < last_pos:
                fails.append(f"{tag} ({head}) comes before a slide from an earlier section. Slides follow the script's order")
            last_pos = max(last_pos, pos)
            if OPEN_GAP.search(src):
                fails.append(f"{tag}: its section '{head}' has an open gap mark. Close it in the script, with the user, before the slide is made")
        trace_src = src + ("\n" + h1 if kind == "title" else "")

        title = str(sl.get("title", "")).strip()
        tl = L.wrap_lines(title, L.title_cpl(tpt)) if title else 1
        if not title:
            fails.append(f"{tag} has no title. The title states the slide's one point")
        else:
            key = title.lower()
            if key in seen_titles:
                fails.append(f"{tag} repeats the title of slide {seen_titles[key]}. Each slide has its own title")
            seen_titles.setdefault(key, n)
            plain = unabbr(title)
            if re.search(r"[.!?]\s+\S", plain) or re.search(r"[a-z]\.[A-Z]", plain):
                fails.append(f"{tag} title holds two sentences. One point per slide, so split it into two slides")
            if plain.endswith("."):
                fails.append(f"{tag} title ends in a period. A plain title has none")
            why = topic_title(title)
            if why:
                fails.append(f"{tag} title {why}. A title names the slide's topic in a few words, such as 'Output types', "
                             "never a sentence in the presenter's voice")
            letters = re.sub(r"[^A-Za-z]", "", title)
            if len(letters) > 6 and letters.isupper():
                fails.append(f"{tag} title is in capitals. Write it in {style} case")
            elif style == "title":
                if not_title_case(title):
                    fails.append(f"{tag} title is not in title case, which the deck's title_style sets. Capitalize each main word")
            elif src and title_case(title, trace_src):
                fails.append(f"{tag} title is in title case. Write it in sentence case, or set title_style to title in the override")
            if tl > 2:
                fails.append(f"{tag} title runs {tl} lines at {tpt:g} point, over 2. Cut words or split the slide, never shrink the type")

        bullets = sl.get("bullets", []) or []
        if not isinstance(bullets, list):
            fails.append(f"{tag} bullets must be a list of short phrases")
            bullets = []
        if kind == "title" and (bullets or sl.get("image")):
            fails.append(f"{tag} is a title slide. It carries a title and one subtitle line only")
        sub = str(sl.get("subtitle", "") or "")
        if sub and kind != "title":
            fails.append(f"{tag} has a subtitle. Only the title slide carries one")
        if sub and L.word_count(sub) > L.MAX_TITLE_WORDS:
            fails.append(f"{tag} subtitle is {L.word_count(sub)} words, over {L.MAX_TITLE_WORDS}")
        if len(bullets) > L.MAX_BULLETS:
            fails.append(f"{tag} has {len(bullets)} bullets, over {L.MAX_BULLETS}. Split the slide")
        for i, b in enumerate(bullets, 1):
            b = str(b).strip()
            plain = unabbr(b)
            wc = L.word_count(b)
            if wc > L.MAX_BULLET_WORDS:
                fails.append(f"{tag} bullet {i} is {wc} words, over {L.MAX_BULLET_WORDS}. Key words only, the sentence stays in the script")
            if re.search(r"[.!?]\s+\S", plain) or re.search(r"[a-z]\.[A-Z]", plain):
                fails.append(f"{tag} bullet {i} holds two sentences. That is paragraph text, so keep one phrase")
            elif plain.endswith("."):
                fails.append(f"{tag} bullet {i} ends in a period. A bullet is a phrase, the sentence stays in the script")
            m = SUBJECT.match(b)
            if m:
                fails.append(f"{tag} bullet {i} starts with its subject ('{m.group(0)}'). Start with the verb: 'Writes letters', not 'It writes letters'")
            if b and b[0].islower():
                fails.append(f"{tag} bullet {i} starts in lower case, so it continues a sentence. Each bullet stands alone")
            letters = re.sub(r"[^A-Za-z]", "", b)
            if len(letters) > 6 and letters.isupper():
                fails.append(f"{tag} bullet {i} is in capitals. Write it in sentence case")

        total = sum(L.word_count(t) for _, t in slide_texts(sl))
        if total > L.MAX_SLIDE_WORDS:
            fails.append(f"{tag} carries {total} words, over {L.MAX_SLIDE_WORDS}. Cut words or split the slide")

        img = sl.get("image")
        fp = None
        if img is not None:
            if not isinstance(img, dict):
                fails.append(f"{tag} image must give file, alt, and source")
                img = {}
            for k in img:
                if k not in L.IMAGE_KEYS:
                    fails.append(f"{tag} image has a field '{k}'. An image carries {', '.join(sorted(L.IMAGE_KEYS))}")
            f = str(img.get("file", ""))
            if re.match(r"(?i)^[a-z]+://", f) or f.lower().startswith("www."):
                fails.append(f"{tag} image is a web address. Use a screenshot or photo saved in the working folder")
            elif not f or not os.path.exists(f if os.path.isabs(f) else os.path.join(spec_dir, f)):
                fails.append(f"{tag} image file '{f}' is not on disk")
            elif not f.lower().endswith(L.IMAGE_EXT):
                fails.append(f"{tag} image '{f}' is not a PNG, JPEG, or GIF file")
            else:
                fp = f if os.path.isabs(f) else os.path.join(spec_dir, f)
                if os.path.isabs(f) or f.startswith(".."):
                    warns.append(f"{tag} image '{f}' sits outside the spec's folder. Save it with the deck")
            alt = str(img.get("alt", "")).strip()
            if L.word_count(alt) < 4:
                fails.append(f"{tag} image has no alt text that says what it shows")
            elif re.match(r"(?i)^(an? )?(image|picture|photo|screenshot) of\b", alt):
                warns.append(f"{tag} alt text starts '{alt.split(' of')[0]} of'. Say what it shows")
            source = str(img.get("source", "")).strip()
            if not source:
                fails.append(f"{tag} image has no source line (what it is and who made it). Real screenshots and photos only")
            else:
                m = BAD_SOURCE.search(source + " " + alt)
                if m:
                    fails.append(f"{tag} image source says '{m.group(0)}'. Only a screenshot or photo the user took or was given goes on a slide")
            dens = img.get("density", 1)
            if not isinstance(dens, (int, float)) or not 1 <= dens <= 4:
                fails.append(f"{tag} image density must be 1 to 4 (2 for a high density screen)")
                dens = 1

        fig, bars = sl.get("figure"), sl.get("bars")
        shown_ev = [k for k in L.EVIDENCE if sl.get(k)]
        if len(shown_ev) > 1:
            fails.append(f"{tag} carries {' and '.join(shown_ev)}. One image, figure, or set of bars to a slide")
        if shown_ev and kind == "title":
            fails.append(f"{tag} is a title slide. It carries a title and one subtitle line only")
        if fig is not None:
            if not isinstance(fig, dict) or not str(fig.get("value", "")).strip() or not str(fig.get("label", "")).strip():
                fails.append(f"{tag} figure must give a value (the number) and a label (what it counts)")
            else:
                v = str(fig["value"]).strip()
                if not re.search(r"\d", v) or len(v) > L.MAX_FIGURE_CHARS or len(v.split()) > 1:
                    fails.append(f"{tag} figure value '{v}' must be one number of {L.MAX_FIGURE_CHARS} characters at most, such as $4,860 or 31%")
                if L.word_count(fig["label"]) > L.MAX_BULLET_WORDS:
                    fails.append(f"{tag} figure label is over {L.MAX_BULLET_WORDS} words")
                for k in fig:
                    if k not in ("value", "label"):
                        fails.append(f"{tag} figure has a field '{k}'. A figure carries value and label")
        if bars is not None:
            if not isinstance(bars, list) or not 2 <= len(bars) <= L.MAX_BARS:
                fails.append(f"{tag} bars must be a list of 2 to {L.MAX_BARS} items, each with a label and a value")
            else:
                for i, b in enumerate(bars, 1):
                    if not isinstance(b, dict) or not str(b.get("label", "")).strip() or bar_value(b.get("value")) is None:
                        fails.append(f"{tag} bar {i} must give a label and a number as its value")
                    elif len(str(b["value"]).strip()) > L.MAX_FIGURE_CHARS:
                        fails.append(f"{tag} bar {i} value '{b['value']}' is over {L.MAX_FIGURE_CHARS} characters and would run off the slide. Put the unit in the label")
                    elif L.word_count(b["label"]) > L.MAX_BAR_LABEL_WORDS:
                        fails.append(f"{tag} bar {i} label is over {L.MAX_BAR_LABEL_WORDS} words")
                    elif bar_value(b.get("value")) < 0:
                        fails.append(f"{tag} bar {i} value is negative. Bars start at zero")
        side = bool(shown_ev)
        lines = [L.wrap_lines(str(b), L.bullet_cpl(bpt, side)) for b in bullets]
        for i, ln in enumerate(lines, 1):
            if ln > 2:
                fails.append(f"{tag} bullet {i} runs {ln} lines at {bpt:g} point, over 2. Cut words or split the slide, never shrink the type")
        for where, t, cpl in [("title", title, L.title_cpl(tpt))] + [(f"bullet {i}", str(b), L.bullet_cpl(bpt, side)) for i, b in enumerate(bullets, 1)]:
            long = [w for w in t.split() if len(w) > cpl]
            if long:
                fails.append(f"{tag} {where}: '{long[0]}' is longer than a line at this size and would be cut off. Shorten it or say it aloud")
        need, have = L.bullets_height(lines, bpt), L.body_height_available(min(tl, 2), tpt)
        if need > have + 0.01:
            fails.append(f"{tag} does not fit: its bullets need {need:.1f} inches and the slide has {have:.1f}. Split the slide, never shrink the type")
        scale = None
        if fp:
            scale = L.image_scale(fp, bool(bullets), min(tl, 2), tpt, dens)
            if scale is not None and scale < L.MIN_IMAGE_SCALE:
                msg = (f"{tag} image shows at {round(scale * 100)} percent of its size on screen, so the text in it reads smaller than on screen. "
                       "Crop it to the part the section talks about, give it a slide of its own, or set density 2 for a high density screenshot")
                (warns if PHOTO.search(str(img.get("source", ""))) else fails).append(msg)

        nums = set()
        for where, t in slide_texts(sl):
            if DASH.search(t):
                fails.append(f"{tag} {where} has a dash. Rewrite it with a comma or a colon")
            if ";" in t:
                fails.append(f"{tag} {where} has a semicolon")
            if PLACEHOLDER.search(t):
                fails.append(f"{tag} {where} carries a placeholder or a label. Another person's name is said aloud, never shown")
            m = EXPLAIN.search(t)
            if m:
                fails.append(f"{tag} {where} explains ('{m.group(0)}'). The slide states the point, the speaker gives the reason")
            if not src:
                continue
            run = L.copied_run(t, src)
            if run >= L.MAX_RUN and kind != "title":
                fails.append(f"{tag} {where} copies {run} words in a row from the script. A slide carries key words, the sentence stays with the speaker")
            for num in L.numbers(t):
                nums.add(num)
                if num not in L.numbers(trace_src):
                    if num in L.numbers(whole):
                        fails.append(f"{tag} {where} says {num}, which the script says in another section, not in '{sl.get('section')}'")
                    else:
                        fails.append(f"{tag} {where} says {num}, which the script does not say. Add it to the script first or cut it")
            for nm in sorted(L.names(t) - L.names(trace_src)):
                fails.append(f"{tag} {where} says {nm.title()}, which its section does not say")
            for g in sorted(L.polarity(t) - L.polarity(trace_src)):
                fails.append(f"{tag} {where} uses a '{g}' word its section does not use. Keep the script's direction and wording")
            share, miss = L.traced(t, trace_src)
            if share < 0.5:
                fails.append(f"{tag} {where} is mostly in words its section does not use ({', '.join(miss)}). Use the script's words, or add it to the script first")
            if trace is not None:
                trace.append((n, where, t, best_sentence(t, trace_src)))
        rows.append({"n": n, "section": sl.get("section", ""), "title": title, "bullets": len(bullets),
                     "words": total, "numbers": sorted(nums), "image": bool(img), "evidence": shown_ev,
                     "image_scale": round(scale, 2) if scale else None})
    unshown = [h for h, _ in secs if L.norm_heading(h) not in shown]
    return fails, warns, rows, unshown


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("--"):
        sys.exit(__doc__)
    try:
        spec = L.load(a[0])
    except Exception as e:
        print(f"Cannot read the spec {a[0]}: {e}")
        sys.exit(2)
    script = a[a.index("--script") + 1] if "--script" in a else None
    tr = [] if "--trace" in a else None
    fails, warns, rows, unshown = check(spec, os.path.dirname(os.path.abspath(a[0])), script, tr)
    if "--json" in a:
        print(json.dumps({"pass": not fails, "fails": fails, "warnings": warns, "slides": rows, "said_not_shown": unshown}, indent=1))
        sys.exit(1 if fails else 0)
    if tr is not None:
        print("Every slide line beside the script sentence it comes from:")
        for n, where, t, s in tr:
            print(f"  {n} {where}: {t}\n      script: {s}")
    print(f"Deck check: {len(rows)} slides")
    for r in rows:
        print(f"  {r['n']}. [{r['section']}] {r['title']} ({r['words']} words{', image' if r['image'] else ''})")
    if unshown:
        print("Said, not shown (no slide): " + ", ".join(unshown))
    for w in warns:
        print(f"WARN  {w}")
    for f in fails:
        print(f"FAIL  {f}")
    print("PASS" if not fails else f"{len(fails)} failures. Nothing is built until the check passes")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
