#!/usr/bin/env python3
"""The structure pass: find the sentences that do not say what the writer meant.

Usage:  python3 precision_check.py <draft.md|draft.txt> [--directive] [--target-words N]

  --directive     the document tells someone to do something (a procedure, instructions, a policy,
                  a plan with assigned tasks). Ambiguity that changes what the reader must do
                  becomes a failure instead of a warning.
  --target-words  average sentence length target, default 20 (plainlanguage.gov: average 15 to 20
                  words, never longer than 40).

Exit 0 = passes (warnings allowed); 1 = ambiguity that changes what the reader must do, in a
directive document.

What it finds, and why each one is here:
  center embedding      Federal Plain Language Guidelines: keep the subject, verb, and object close
                        together. A long clause wedged between a subject and its verb splits them.
  sentence length       plainlanguage.gov: sentences average 15 to 20 words and never run past 40
  long paragraphs       digital.gov plain language guide: no more than 150 words in three to eight
                        sentences
  soft quantifiers      "several", "significant", "as required": the reader cannot comply with them
  actorless directives  "will be conducted" by whom
  hidden verbs          "conduct an inspection of" for "inspect"
  mixed modals          must / will / should used interchangeably for requirements
  loose pronouns        a sentence opening with This/These/It/They and no noun
  undefined acronyms    first use with no expansion
  and/or                permits three readings (Federal Plain Language Guidelines: do not use slashes)
  vague deadlines       "as soon as possible" is not a time

Prescribed text (a form's required wording, a quoted rule, a template's fixed lines) is not
the writer's to fix. Put it between lines reading  <!-- prescribed -->  and  <!-- /prescribed -->
and this script skips it.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SOFT = [
    "several", "many", "numerous", "various", "a number of", "significant", "significantly",
    "substantial", "some", "most", "frequently", "regularly", "periodically", "as required",
    "as necessary", "as appropriate", "in a timely manner", "adequate", "adequately", "sufficient",
    "minimal", "the majority of", "a variety of", "multiple", "routinely", "on a regular basis",
]
VAGUE_DEADLINE = r"\b(?:as soon as possible|asap|at the earliest|expeditiously|in the near future|shortly|in due course)\b"
MODALS = ("must", "shall", "will", "should", "may")
HIDDEN_VERB = r"\b(?:conduct|performance|perform|provide|provision|make|give|take|carry out|effect|undertake)\s+(?:of\s+)?(?:an?\s+|the\s+)?(\w+(?:tion|ment|ance|ence|sion|ing))\b"
# A claim about the whole product that no pass in the check establishes. Measured failure: a draft
# asserting every gap was marked shipped with 25 unsupported facts, and the blind reviewer chose
# the competing draft for exactly that reason.
COVERAGE_CLAIM = [
    (r"\beach (?:missing item|gap|blank) is\b", "claims every gap is marked"),
    (r"\bevery (?:gap|blank|assumption|missing item) is (?:marked|bracketed|listed|noted|captured)\b", "claims every gap is marked"),
    (r"\bthe one assumption (?:this|the) \w+ cannot carry\b", "claims to have enumerated the assumptions"),
    (r"\ball (?:other )?(?:gaps|assumptions|facts) (?:are|have been) (?:marked|verified|confirmed|checked)\b", "claims coverage"),
    (r"\b(?:otherwise|else) (?:complete|verified|confirmed|checked)\b", "claims coverage"),
    (r"\bnothing else is (?:assumed|missing|unmarked)\b", "claims coverage"),
    (r"\bI (?:have )?verified the (?:numbers|facts)\b", "says verified without saying which, against what"),
]
ACRONYM = r"\b([A-Z]{2,6}(?:-[A-Z0-9]{1,4})?)\b"
KNOWN = {
    "AM", "PM", "US", "USA", "UK", "EU", "UN", "ID", "PDF", "URL", "FAQ", "CEO", "HR", "IT", "AI", "TV",
    "PII", "SOP", "POC", "TBD", "ETA", "RSVP", "FYI", "ASAP", "OK", "DIY", "GPA", "SAT", "ACT", "PhD",
    "I", "A", "II", "III", "IV", "V", "VI", "AND", "OR", "THE",
}
FINITE = r"(?:is|are|was|were|has|have|had|will|shall|must|should|may|can|does|do|did|remains?|becomes?|provides?|requires?|ensures?|reflects?|serves?|carries|carry|\w+(?:s|ed))\b"


def sentences(text):
    out = []
    for para_i, para in enumerate(text.split("\n\n")):
        body = " ".join(l for l in para.splitlines() if not l.strip().startswith(("#", "|", "-", "*", ">")) or len(l.split()) > 6)
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", body):
            s = s.strip()
            if len(s.split()) >= 3 and not s.startswith(("|", "#")):
                out.append((para_i, s))
    return out


def strip_prescribed(text):
    return re.sub(r"<!--\s*prescribed\s*-->.*?<!--\s*/prescribed\s*-->", "", text, flags=re.S | re.I)


def center_embedded(s):
    """A long clause between two commas, followed by a finite verb: the subject and its verb are split."""
    m = re.match(r"^([A-Z][^,]{2,60}),\s+([^,]{35,}),\s+(" + FINITE + r")", s)
    if m and len(m.group(2).split()) >= 8:
        return m.group(2)
    return None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    directive = "--directive" in sys.argv
    target = int(sys.argv[sys.argv.index("--target-words") + 1]) if "--target-words" in sys.argv else 20
    raw = open(path, encoding="utf-8").read()
    text = strip_prescribed(raw)
    fails, warns = [], []
    def warn(kind, msg):
        warns.append((kind, msg))
    sents = sentences(text)
    if not sents:
        print(f"PRECISION CHECK: {path}\n  no prose sentences found")
        return 0

    lengths = [len(s.split()) for _, s in sents]
    avg = sum(lengths) / len(lengths)

    for _, s in sents:
        short = s[:64] + ("..." if len(s) > 64 else "")
        n = len(s.split())
        if n > 40:
            warn("long sentence", f"{n} words, over 40, the plain language ceiling: {short}")
        elif n > target + 5:
            warn("long sentence", f"{n} words against a {target} word target: {short}")
        ce = center_embedded(s)
        if ce:
            warn("center embedding", f"center embedded clause ({len(ce.split())} words) splits the subject from its verb: {short}")
        low = s.lower()
        soft = [w for w in SOFT if re.search(r"\b" + re.escape(w) + r"\b", low)]
        if soft:
            has_number = bool(re.search(r"\d", s))
            msg = f"soft quantifier {', '.join(repr(w) for w in soft)}{' beside a number, so say which' if has_number else ''}: {short}"
            (fails.append(msg) if directive and not has_number else warn("soft quantifier", msg))
        if re.search(r"\b(?:will|shall|is to|are to)\s+be\s+\w+(?:ed|en)\b", s) and not re.search(r"\bby\s+(?:the\s+)?[A-Za-z]", s):
            (fails.append(f"directive in the passive with no actor: {short}") if directive else warn("actorless passive", f"passive with no actor: {short}"))
        m = re.search(HIDDEN_VERB, s, re.I)
        if m:
            warn("hidden verb", f"hidden verb '{m.group(0)}': {short}")
        if re.search(VAGUE_DEADLINE, s, re.I):
            (fails.append(f"vague deadline: {short}") if directive else warn("vague deadline", f"vague deadline: {short}"))
        if re.search(r"\band/or\b", s, re.I):
            (fails.append(f"'and/or' permits three readings; say which: {short}") if directive else warn("and/or", f"'and/or' permits three readings: {short}"))
        if re.match(r"^(This|These|Those|That|It|They)\s+(" + FINITE + r")", s):
            warn("loose pronoun", f"opens with a pronoun and no noun: {short}")

    if directive:
        used = {m for m in MODALS if re.search(r"\b" + m + r"\b", text, re.I)}
        req = used & {"must", "shall", "will"}
        if len(req) > 1 and "should" in used:
            warn("mixed modals", f"mixed modals for requirements ({', '.join(sorted(used))}); pick one for what is required and use 'may' only for what is optional")

    seen = set()
    for m in (re.finditer(ACRONYM, text) if directive else []):
        a = m.group(1)
        if a in KNOWN or a in seen or a.isdigit():
            continue
        seen.add(a)
        expanded = re.search(r"\(\s*" + re.escape(a) + r"\s*\)", text) or re.search(re.escape(a) + r"\s*\([A-Za-z][^)]{6,}\)", text)
        if not expanded:
            warn("acronym", f"acronym '{a}' never expanded")

    # A coverage claim is not a style defect. It is a false statement to the person who signs, and
    # it lands in the delivered product. It fails at every tier.
    for pat, why in COVERAGE_CLAIM:
        m = re.search(pat, text, re.I)
        if m:
            fails.append(f"coverage claim ({why}): \"{m.group(0)}\"; say what was checked, never that everything else was")

    for i, para in enumerate(text.split("\n\n")):
        lines = [l for l in para.splitlines() if l.strip()]
        if not lines or any(l.strip().startswith(("|", "-", "*", "#")) for l in lines):
            continue
        nw = len(" ".join(lines).split())
        ns = len(re.findall(r"[.!?](?:\s|$)", " ".join(lines)))
        if nw > 150 or ns > 8:
            warn("long paragraph", f"paragraph {i + 1} runs {nw} words in {ns} sentences against 150 words and eight sentences")

    print(f"PRECISION CHECK: {path}  {len(sents)} sentences, average {avg:.1f} words (target {target}){', directive' if directive else ''}")
    from collections import defaultdict
    grouped = defaultdict(list)
    for kind, msg in warns:
        grouped[kind].append(msg)
    for kind in sorted(grouped, key=lambda k: -len(grouped[k])):
        msgs = grouped[kind]
        for msg in msgs[:3]:
            print(f"  WARN  {msg}")
        if len(msgs) > 3:
            print(f"  WARN  ... and {len(msgs) - 3} more of {kind}")
    for f in fails:
        print(f"  FAIL  {f}")
    if not warns and not fails:
        print("  clean")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    if avg > target + 8:
        print(f"  NOTE  the average sentence is {avg:.1f} words. Plain language guidance asks for 15 to 20.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
