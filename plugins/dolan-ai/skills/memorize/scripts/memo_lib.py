"""Shared code for memorize: loading an inventory, normalizing text, and grading typed recall."""
import json, os, re

KINDS = ("acronym", "list", "sequence", "distinction", "numbers", "statement")
NUM = re.compile(r"\d+(?:[.,]\d+)?")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("&", " and ")
    s = re.sub(r"[^\w$%'.\s]", " ", s)
    s = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", s)
    s = re.sub(r"\b(the|a|an)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def flat(text):
    """Source text normalized for containment checks."""
    return norm(re.sub(r"\s+", " ", text))


def answer_list(a):
    return a if isinstance(a, list) else [a]


def is_group(it):
    return isinstance(it.get("answer"), list)


def split_typed(t, commas=True):
    parts = re.split(r"[,\n;]+" if commas else r"[\n;]+", t)
    out = []
    for p in parts:
        p = re.sub(r"^\s*(and|then)\s+", "", p.strip(), flags=re.I)
        if p:
            out.append(norm(p))
    return out


DONT_KNOW = re.compile(r"(?i)^\s*(i\s*(do\s*not|don'?t)\s*know|idk|no idea|pass|skip|\?+|tell me( the answer)?|just tell me( the answer)?)\s*[.!]*\s*$")


def sep(it):
    """Members that hold a comma are typed one per line or separated by semicolons."""
    return "semicolons" if any("," in x for x in it["answer"]) else "commas"


def missing_extra(it, typed):
    want = [norm(x) for x in it["answer"]]
    got = split_typed(typed, sep(it) == "commas")
    miss = [x for x, w in zip(it["answer"], want) if w not in got]
    extra = [g for g in got if g not in want]
    return miss, extra


STOP = {"and", "or", "of", "to", "in", "on", "at", "for", "by", "with", "is", "are", "be", "it", "its", "as",
        "from", "that", "this", "than", "per", "each", "every"}


def content(s):
    """Content words and numbers of a normalized string, in order, without repeats."""
    return list(dict.fromkeys(w.strip("'") for w in norm(s).split() if w.strip("'") and w.strip("'") not in STOP))


def near_miss(it, typed):
    """For a part right single answer: which part matched and what is missing or different. Empty when nothing matched."""
    want = content(it["answer"])
    got = content(typed)
    hit = [w for w in want if w in got]
    if not hit:
        return ""
    miss = [w for w in want if w not in got]
    extra = [w for w in got if w not in want]
    out = " You had " + ", ".join(hit) + " right."
    nums_miss = [w for w in miss if NUM.fullmatch(w)]
    nums_extra = [w for w in extra if NUM.fullmatch(w)]
    if nums_miss and nums_extra:
        out += f" The number is different: you typed {', '.join(nums_extra)}, the answer has {', '.join(nums_miss)}."
        miss = [w for w in miss if w not in nums_miss]
        extra = [w for w in extra if w not in nums_extra]
    if miss:
        out += " Missing: " + ", ".join(miss) + "."
    if extra:
        out += " Not in the answer: " + ", ".join(extra) + "."
    return out


def grade(it, typed):
    """Returns (right, slip) where slip names the first wrong position of a sequence."""
    if DONT_KNOW.match(typed or ""):
        return False, None
    if is_group(it):
        want = [norm(x) for x in it["answer"]]
        got = split_typed(typed, sep(it) == "commas")
        if it.get("ordered", it.get("kind") in ("sequence", "acronym")):
            for i, w in enumerate(want):
                if i >= len(got) or got[i] != w:
                    return False, i + 1
            return len(got) == len(want), (len(want) + 1 if len(got) != len(want) else None)
        return sorted(got) == sorted(want), None
    ok = [norm(it["answer"])] + [norm(x) for x in it.get("accept", [])]
    return norm(typed) in ok, None


def show(a):
    return ", ".join(a) if isinstance(a, list) else a
