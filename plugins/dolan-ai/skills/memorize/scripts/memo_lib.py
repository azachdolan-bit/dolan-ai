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
