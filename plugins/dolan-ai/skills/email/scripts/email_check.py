#!/usr/bin/env python3
"""Check a drafted email or Teams message before the user copies it. Each flag names its rule, and the rule's words follow.

Usage:  python3 email_check.py <message.md> --reader senior|peer|junior|civilian [--notes notes.md] [--reply] [--teams]

The message file is the message as the user will paste it: To, Cc, and Subject lines, a blank line, the greeting, the
body, the closing, and the sender. A Teams message is the body alone. --notes is what the user said, saved as they said
it, and every number and name is checked against it. This script checks a file. It has no way to send one.

FAIL  breaks a rule as written, or carries a fact the notes do not.
WARN  a person decides, or does something before it goes out.

Exit 0 = no FAIL. Exit 1 = at least one.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "edit", "scripts"))
sys.dont_write_bytecode = True
from apply_edits import names, numbers, stem, words  # noqa: E402  one reading of a number and a name for both tools

RULES = os.path.join(HERE, "..", "references", "rules.md")
KEYWORDS = ("ACTION", "REQUEST", "INFO")
VAGUE = r"\b(?:asap|as soon as possible|at your (?:earliest )?convenience|when you (?:get|have) (?:a chance|time|a minute)|in the near future|sometime (?:soon|this|next)|soonest)\b"
ASK = r"\b(?:please|request|recommend|approve|can you|could you|would you|will you|may i|need (?:you|your|a|an|the|\d+|<|[a-z]+ (?:more )?by)|ask(?:ing)? (?:for|you|that|if)|your (?:decision|approval|answer)|send me|let me know|tell me)\b"
DAY = r"(?:\d|<|\[fill in|noon|midnight|today|tomorrow|tonight|close of business|(?:mon|tues|wednes|thurs|fri|satur|sun)day|end of)"
WHEN = r"\b(?:by|before|no later than|nlt|until|on|at)\s+(?:the\s+|this\s+|next\s+)?" + DAY
DEMAND = r"\b(?:you (?:must|will|need to|have to|are required to|are to)|i (?:expect|demand|need) you to|make sure you)\b"
BLAME = r"\b(?:you (?:failed|never|ignored|neglected|forgot)|you still ha(?:ve|s)n'?t|you still have not|per my last|as i (?:already|have already|previously)|once again|for the (?:second|third|last) time|i(?:'m| am) (?:tired|sick) of|unacceptable|unprofessional|embarrassing|disrespectful|bl(?:ew|own) (?:me |us |my \w+ |it )?off|lazy|incompetent|useless)\b"
THREAT = r"\b(?:or else|i(?:'ll| will) (?:take|bring|go|raise|report)\b[^.?!\n]{0,40}\b(?:chain of command|first sergeant|sergeant major|commander|co|xo|boss|supervisor|inspector general)|(?:commander|first sergeant|sergeant major|boss|supervisor) will (?:hear|know|find out))\b"
UNIT = r"\b(?:\d+(?:st|nd|rd|th|d) (?:platoon|battalion|bn|regiment|marines|squad|division)|\d+ of (?:our |the |my )?\d+ [a-z]+ (?:are |is )?(?:up|down|deadlined|mission|ready)|\d+ [a-z]+ out of (?:our )?\d+|leav(?:e|es|ing) for the (?:range|field)|(?:roll out|step off|depart|deploy|embark|convoy)\w*)\b"
CLOSE = {"v/r": "Very respectfully", "very respectfully": "Very respectfully", "r/": "Respectfully", "r": "Respectfully", "respectfully": "Respectfully",
         "sincerely yours": "Sincerely yours", "with great respect": "With great respect", "sincerely": "Sincerely yours"}
FITS = {"senior": ("Very respectfully",), "junior": ("Respectfully",), "peer": ("Respectfully", "Very respectfully"),
        "civilian": ("Sincerely yours", "With great respect")}
PRIVATE = r"\b(?:social security|ssn|edipi|dod id|date of birth|home address|limited duty|limdu|medical|diagnos\w+|njp|page 11|non-?judicial|adverse|pregnan\w+)\b"


def flat(s):
    return s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")


def rules():
    return dict(re.findall(r"^- \*\*\[(EM-X?\d+)\]\*\* ([^\n]*)", open(RULES, encoding="utf-8").read(), re.M))


def main():
    ap = argparse.ArgumentParser(description="Check a drafted email or Teams message.")
    ap.add_argument("message")
    ap.add_argument("--reader", required=True, choices=sorted(FITS), help="who reads it, next to the user")
    ap.add_argument("--notes")
    ap.add_argument("--reply", action="store_true", help="it answers an email that came in")
    ap.add_argument("--teams", action="store_true", help="a Teams or chat message")
    a = ap.parse_args()
    raw = flat(open(a.message, encoding="utf-8").read()).strip()
    out = []

    def flag(level, what, *ids):
        out.append((level, what, ids))

    # The parts
    lines, head = raw.splitlines(), {}
    while lines and (m := re.match(r"^(To|Cc|Bcc|Subject):\s*(.*)$", lines[0], re.I)):
        head[m.group(1).lower()] = m.group(2).strip()
        lines.pop(0)
    text = "\n".join(lines).strip()
    lines = text.splitlines()
    end = next((i for i in range(len(lines) - 1, -1, -1) if lines[i].strip().rstrip(",").lower() in CLOSE), None)
    close = lines[end].strip().rstrip(",") if end is not None else ""
    sender = "\n".join(lines[end + 1:]).strip() if end is not None else ""
    body = "\n".join(lines[:end]).strip() if end is not None else text
    body = re.sub(r"\A[^\n.?!]{1,60},[ \t]*\n+", "", body)  # the greeting line
    body = re.sub(r"\A(?:Good (?:morning|afternoon|evening)|Sir|Ma'am)[.,!]\s+", "", body)  # a greeting that runs on
    sents = [s for s in re.split(r"(?<=[.?!])\s+|\n+", body) if s.strip()]
    first = " ".join(sents[:2])
    subject = head.get("subject", "")

    # Subject line
    kind = ""
    if a.teams:
        if subject or close:
            flag("FAIL", "a Teams message carries no subject line, closing, or signature", "EM-X4")
        kind = "REQUEST" if re.search(ASK, body, re.I) else "INFO"
    elif not subject:
        flag("FAIL", "no subject line", "EM-X1")
    elif not a.reply:
        k = re.match(r"([A-Z]+):\s+\S", subject)
        if not k or k.group(1) not in KEYWORDS:
            flag("FAIL", f"the subject does not open with {', '.join(KEYWORDS[:-1])}, or {KEYWORDS[-1]} and a colon", "EM-X1")
        else:
            kind = k.group(1)
    topic = re.sub(r"<[^>]*>|\[[^\]]*\]", " ", re.sub(r"^(?:(?:RE|FW|FWD|[A-Z]+):\s*)+", "", subject, flags=0))
    if not a.reply:
        for w in dict.fromkeys(re.findall(r"\b[A-Z][A-Z&-]*[A-Z]\b|\b[A-Z]-\d\b", topic)):
            flag("FAIL", f"\"{w}\" in the subject line. Write the words out", "EM-3")

    # The ask
    v = re.search(VAGUE, body, re.I)
    if v:
        flag("FAIL", f"\"{v.group(0)}\" is not a date. Give the day, or leave [fill in: the day you need it]", "EM-2")
    if kind == "INFO" and not a.teams:
        told = re.sub(r"[^.?!\n]*\b(?:no (?:reply|action|response|answer)|nothing) (?:is |are )?(?:needed|required)[^.?!\n]*[.?!]?", " ", body, flags=re.I)
        if told == body:
            flag("FAIL", "an INFO message does not say that nothing is needed", "EM-X2")
        if re.search(ASK, told, re.I):
            flag("FAIL", f"an INFO message asks for something: \"{re.search(ASK, told, re.I).group(0)}\". Make it REQUEST or ACTION", "EM-X2")
    elif kind in ("ACTION", "REQUEST"):
        if not re.search(ASK, first, re.I) and not (sents and "?" in first):
            flag("FAIL", f"the ask is not in the first two sentences. They say: \"{first[:90]}\"", "EM-1")
        if not v and not re.search(WHEN, body, re.I):
            flag("FAIL", "nothing says by when", "EM-2")
        elif not v and not re.search(WHEN, " ".join(sents[:3]), re.I):
            flag("WARN", "the date the reader has to meet is not near the ask", "EM-2")
        if not v and re.search(WHEN, body, re.I) and not re.search(r"\b(?:by|before|no later than|nlt|until|due|today)\b", body, re.I):
            flag("WARN", "the only date is the event's. Say when the answer is needed", "EM-2")
        if len([s for s in sents if s.strip().endswith("?") or re.match(r"(?:please|request)\b", s.strip(), re.I)]) > 2:
            flag("WARN", "more than two asks. Number them, or send two messages", "EM-X6")

    # Facts
    if a.notes:
        given = re.sub(r"<[^>]*>", " ", flat(open(a.notes, encoding="utf-8").read()))
        plain = re.sub(r"\[fill in:[^\]]*\]|<[^>]*>", " ", topic + ".\n" + re.sub(r"(?m)^\s*\d+[.)]\s", " ", body))
        new = sorted(numbers(plain) - numbers(given))
        for x in [x for x in new if re.fullmatch(r"20\d\d", x) or x == "2" and re.search(r"\b(?:twice|two times)\b", plain, re.I)]:
            new.remove(x)
            flag("WARN", f"{'the year ' + x if len(x) == 4 else 'twice'} is added and not in the notes. Confirm it", "EM-X3")
        if new:
            flag("FAIL", f"{', '.join(x if len(x) < 9 else 'an ID number' for x in new)} is not in the notes. Take it out, or ask", "EM-X3")
        known = {w for w in words(given)} | {stem(w) for w in words(given)}
        who = [w for w in names(re.sub(r"^\s*\w+", "", plain), known) if not re.fullmatch(r"(?i)marines?|sir|ma'am|good|teams|(?:mon|tues|wednes|thurs|fri|satur|sun)day", w)]
        if who:
            flag("FAIL", f"{', '.join(who)} is not in the notes. A name comes from the user", "EM-X3")
        out_ = sorted(numbers(re.sub(r"\b\d+(?:st|nd|rd|th|d)\b", " ", given)) - numbers(plain))
        if out_:
            flag("WARN", f"in the notes and not in the message: {', '.join(x if len(x) < 9 else 'an ID number' for x in out_)}. Tell the user what was left out", "EM-X3")

    # Closing and sender
    if not a.teams:
        full = CLOSE.get(close.lower(), "")
        if not full:
            flag("FAIL", f"no closing the manual suggests. For this reader: {' or '.join(FITS[a.reader])}", "EM-4")
        else:
            if full not in FITS[a.reader]:
                flag("FAIL", f"\"{close}\" to a {a.reader} reader. The manual suggests {' or '.join(FITS[a.reader])}", "EM-4")
            if "/" in close and not a.reply:
                flag("WARN", f"\"{close}\" on a first email. Write it out: {full}. The rule is for formal e-mail", "EM-5")
            if not sender:
                flag("FAIL", "nothing under the closing says who sent it", "EM-6")

    # Length and tone
    n, cap = len(body.split()), 60 if a.teams else 150
    if n > cap:
        flag("WARN", f"{n} words, and {cap} is the aim. Cut what the reader does not need to act", "EM-7", "EM-X8")
    d = re.search(DEMAND, body, re.I)
    if d and not (a.reader == "junior" and kind == "ACTION"):
        flag("FAIL", f"\"{d.group(0)}\" demands. Ask for it", "EM-8")
    b = re.search(BLAME, body, re.I)
    if b:
        flag("FAIL", f"\"{b.group(0)}\" blames. Say what you need and by when", "EM-9")
    h = re.search(THREAT, body, re.I)
    if h:
        flag("WARN", f"\"{h.group(0)}\" reads as a threat. Keep it only if the user said it and will do it", "EM-9")
    if re.search("[\u2013\u2014]", raw):
        flag("FAIL", "a dash. Use a period, a comma, or two sentences")

    # Before it goes out
    if re.search(r"\b\d{3}-\d{2}-\d{4}\b|(?<!\d)\d{9,10}(?!\d)", raw):
        flag("FAIL", "an ID number. It stays out of this chat and out of this message", "EM-11")
    p = re.search(PRIVATE, raw, re.I)
    if p:
        flag("WARN", f"\"{p.group(0)}\" may be personal data. See the Marine card before going on", "EM-11")
    if re.search(r"\b(?:attach(?:ed|ment|ing)?|enclosed)\b", body, re.I):
        flag("WARN", "it names an attachment, so the user signs it digitally before sending", "EM-12")
    for g in dict.fromkeys(re.findall(r"\[fill in:[^\]]*\]", raw)):
        flag("WARN", f"{g} is for the user to fill in before it goes", "EM-X3")
    u = re.search(UNIT, re.sub(r"<[^>]*>", " ", raw), re.I)
    if u:
        flag("WARN", f"\"{u.group(0)}\" may be a real unit detail. If it is, it goes in as a label", "EM-X5")
    if re.search(r"<[A-Z]+ \d+>", raw):
        flag("WARN", "labels stand in for unit details. The user puts them back on a government computer", "EM-X5")

    R = rules()
    print(f"EMAIL CHECK: {a.message}, {n} words, reader: {a.reader}")
    for level in ("FAIL", "WARN"):
        for lv, what, ids in out:
            if lv == level:
                print(f"  {lv}  {what} {' '.join(f'[{i}]' for i in ids)}".rstrip())
    cited = sorted({i for o in out for i in o[2]}, key=lambda x: (len(x), x))
    if cited:
        print("\n  The rules, in their own words:")
        for i in cited:
            print(f"  {i}: {R[i]}")
    if not a.notes:
        print("  The facts were not checked: no --notes file")
    fails = sum(1 for o in out if o[0] == "FAIL")
    print(f"  -> {fails} failures, {len(out) - fails} warnings. A draft, not sent")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
