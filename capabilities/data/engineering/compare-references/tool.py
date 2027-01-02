#!/usr/bin/env python3
"""Decides whether two references are the same by a policy it is given, and says which reason decided.

The policy has one rule for each origin and version of its format: what does not count (case, spaces, separators named
one by one), what counts, whether leading zeros count, and what to do with a character it does not name. What it says
neither counts nor does not: every set of such things is tried, and if taking any of them away makes the two references
equal, a person decides. There is no
rule built in: without a policy nothing is decided. The answer is same, different or review, with a reason from a closed
list: identical, ignored-difference, counted-difference, text-differs, no-rule, rule-not-in-force, rules-conflict,
rule-expired, empty, unicode-form, unnamed-character, invisible-difference, unnamed-difference, more-than-12-unnamed (a
pair with more than 12 things the rule does not name is not tried set by set). Exit code 0 if every pair was decided;
1 if one goes to review, differs from the answer expected, or on an error."""
import argparse
import csv
import datetime
import hashlib
import itertools
import json
import os
import re
import sys
import unicodedata

ANSWERS = ("same", "different", "review")
STATES = ("in force", "proposed", "suspended", "withdrawn")
REQUIRED = ("origin", "format", "state", "ignore", "leading_zeros", "unnamed")
CHOICES = {"state": STATES, "leading_zeros": ("count", "ignore"), "unnamed": ("review", "count"), "unicode": ("NFC", "NFKC", "none")}
TEXTS = ("origin", "format", "id", "review_by", "source", "why", "note")
FORM = "Unicode form"  # as a transformation a rule may leave unsaid: NFKC without `unicode`, and full case folding
MOST = 12  # unsaid transformations in a pair whose sets are all tried (4096); with more, the pair goes to review


def shown(item):
    if len(item) > 1:
        return printable(item)
    if item.isspace() or unicodedata.category(item) in ("Cf", "Cc", "Cs"):
        return f"U+{ord(item):04X}"
    return f"“{item}”" if item.isascii() else f"“{item}” (U+{ord(item):04X})"


def printable(text):
    """The reference on one line, with what cannot be seen written out."""
    return "".join(f"<U+{ord(c):04X}>" if c != " " and (c.isspace() or unicodedata.category(c) in ("Cf", "Cc", "Cs")) else c for c in text)


def normal(text, form):
    return unicodedata.normalize(form, text) if form in ("NFC", "NFKC") else text


def space(c):
    """Python also calls the four information separators, U+001C to U+001F, spaces. They are controls."""
    return c.isspace() and not "\x1c" <= c <= "\x1f"


def shape(c):
    """What a change of case must leave as it was: whether NFC keeps the character, whether it combines (U+0345 would become
    the letter iota) and its compatibility tags (wide, circle…)."""
    parts = (unicodedata.decomposition(x) for x in unicodedata.normalize("NFD", c))
    return unicodedata.normalize("NFC", c) == c, unicodedata.combining(c), [p.split()[0] for p in parts if p.startswith("<")]


def cased(c):
    """The character without its case: one for one, in the same form. Unicode case folding also rewrites forms (K for the
    Kelvin sign, “fi” for its ligature), which `case` does not name."""
    for other in (c.casefold(), c.lower()):
        if len(other) == 1 and shape(other) == shape(c):
            return other
    return c


def written(text, fold, form, loose=False):
    """The text as a rule writes it: in its Unicode form and, if case does not count, without it. A rule names characters so.
    `loose` is full case folding: it only finds what must go to review, never what is the same."""
    text = normal(text, form)
    if not fold:
        return text
    return normal(text.casefold() if loose else "".join(map(cased, text)), form)


def apply(text, ignore, form, loose=False):
    """The reference as its rule compares it. `ignore` holds words and single characters."""
    text = written(text, "case" in ignore, form, loose)
    # What stood on both sides of a removed character meets: a letter and its mark are written as one again
    text = normal("".join(c for c in text if not (space(c) and "spaces" in ignore) and c not in ignore), form)
    return re.sub(r"(?<!\d)0+(?=\d)", "", text) if "leading zeros" in ignore else text


def unnamed(text, rule):
    """The characters the rule does not cover: all but the letters and digits of ASCII and those it names."""
    named = set(rule["ignore"]) | set(rule.get("keep", []))
    if "case" in rule["ignore"]:
        other = {x for c in named if len(c) == 1 for x in (cased(c), c.upper()) if len(x) == 1 and cased(x) == cased(c)}
        named |= other
    return [c for c in normal(text, rule.get("unicode")) if not (c.isascii() and c.isalnum()) and c not in named and not (space(c) and "spaces" in named)]


def unsaid(left, right, rule):
    """What the rule neither ignores nor keeps and could be all that keeps two references apart: case, and each space,
    separator or sign in them. Letters, their marks and digits are not separators; `leading_zeros` is always said.
    A sign is also looked for in the text as given: NFKC writes “´” as a space and a mark, and the sign is still “´”."""
    def sign(c):
        return not c.isalnum() and unicodedata.category(c)[0] != "M"

    more = {c for c in unnamed(left, rule) + unnamed(right, rule) if sign(c)}
    # One written with letters or digits, as “™” in NFKC, differs as text
    more |= {c for c in left + right if sign(c) and unnamed(c, rule) and not any(x.isalnum() for x in normal(c, rule.get("unicode")))}
    return more if "case" in rule["ignore"] or "case" in rule.get("keep", []) else more | {"case"}


def forms_apart(left, right, ignore, form):
    """Whether only a rewriting the rule does not name makes the two equal: full case folding under any rule, and NFKC
    when the rule says nothing about forms."""
    return apply(left, ignore, form, True) == apply(right, ignore, form, True) or form is None and other_form(left, right, ignore, form)


def without(text, signs, marked=False):
    """The text as given, with these taken out before it is written in any form; if `marked`, with the marks that stand on them."""
    kept, out = [], False
    for c in text:
        out = c in signs or marked and out and unicodedata.category(c)[0] == "M"
        if not out:
            kept.append(c)
    return "".join(kept)


def alike(left, right, ignore, took, form):
    """Whether the two are equal once the transformations in `took` are applied too. They are taken with what the rule
    ignores or after it (taking a separator out first would change which zeros lead a number), or out of the texts as
    given, where a sign has not yet joined the mark that follows it: alone, or with the marks on it."""
    loose = FORM in took
    more = set(took) - {FORM}
    more |= {cased(x) for x in more if len(x) == 1}  # a sign with a case, as Ⓐ, is looked for in text without case
    both = ignore | more
    second = "NFKC" if loose and form is None else form
    ways = (lambda x: apply(x, both, form), lambda x: apply(apply(x, ignore, form), more, second, loose),
            lambda x: apply(without(x, more), both, form), lambda x: apply(without(x, more, True), both, form))
    if any(way(left) == way(right) for way in ways):
        return True
    given = (lambda x: x, lambda x: without(x, more), lambda x: without(x, more, True))
    return loose and any(forms_apart(out(left), out(right), both, form) for out in given)


def transformations(more, ignore, form):
    """What the rule leaves unsaid, each as what it takes: case, all the spaces together (a rule names them so), each
    other sign, and the form of the characters."""
    case = ["case"] if "case" in more else []
    spaces = sorted(c for c in more - {"case"} if space(c))
    out = [case, spaces, *([c] for c in sorted(more - {"case"}) if not space(c))]
    if form is None or case or "case" in ignore:
        out.append([FORM])
    return [t for t in out if t]


def enough(left, right, ignore, unsaid_ones, form):
    """The smallest set of transformations that makes the two equal, the first in order if several do; none, if no set
    does. All sets are tried: taking more away does not always keep two texts equal (a zero may stop leading a number).
    With more than MOST, they are not tried and all are given."""
    if len(unsaid_ones) > MOST:
        return [x for t in unsaid_ones for x in t]
    for n in range(1, len(unsaid_ones) + 1):
        for some in itertools.combinations(unsaid_ones, n):
            took = [x for t in some for x in t]
            if alike(left, right, ignore, took, form):
                return took
    return []


def visible(text):
    """What a person sees: every space as one, without invisible characters or spaces at the ends."""
    return "".join(" " if c.isspace() else c for c in text if c.isspace() or unicodedata.category(c) not in ("Cf", "Cc")).strip()


def other_form(left, right, ignore, form):
    """Whether the two are equal once written in NFKC and fully case folded, which the rule did not ask for. What the rule
    ignores is looked for before that and also after taking it out as the rule writes it: NFKC would rewrite some of it and
    bring it back."""
    if apply(left, ignore, "NFKC", True) == apply(right, ignore, "NFKC", True):
        return True
    return apply(apply(left, ignore, form), ignore, "NFKC", True) == apply(apply(right, ignore, form), ignore, "NFKC", True)


def strict(pairs_of_keys):
    keys = [k for k, _ in pairs_of_keys]
    twice = sorted({k for k in keys if keys.count(k) > 1})
    if twice:
        raise ValueError(f"key “{twice[0]}” is written twice")
    return dict(pairs_of_keys)


def fault(rule):
    """What is wrong in a rule, or nothing."""
    if not isinstance(rule, dict):
        return "is not an object"
    unknown = sorted(set(rule) - set(REQUIRED) - set(TEXTS) - {"keep", "unicode"})
    if unknown:
        return f"has an unknown key “{unknown[0]}”"
    missing = [k for k in REQUIRED if k not in rule]
    if missing:
        return f"is missing “{missing[0]}”"
    for k in TEXTS:
        if k in rule and not (isinstance(rule[k], str) and rule[k]):
            return f"needs a text in “{k}”"
    for k, allowed in CHOICES.items():
        if k in rule and rule[k] not in allowed:
            return f"needs in “{k}” one of: {', '.join(allowed)}"
    for k, words in (("ignore", ("case", "spaces")), ("keep", ("case", "spaces"))):
        items = rule.get(k, [])
        if not isinstance(items, list):
            return f"needs a list in “{k}”"
        for x in items:
            letter = isinstance(x, str) and len(x) == 1 and (x.isalnum() and (k == "ignore" or x.isascii()) or x.isspace())
            if not isinstance(x, str) or (x not in words and (len(x) != 1 or letter)):
                return f"cannot have {json.dumps(x)} in “{k}”: say {', '.join(words)} or one separator each time"
            # A kept character covers its other case by itself; an ignored one is looked for in the folded text.
            as_text = x if x in words else written(x, k == "ignore" and "case" in rule["ignore"], rule.get("unicode"))
            if as_text != x:
                return f"cannot have {json.dumps(x)} in “{k}”: this rule writes it as {json.dumps(as_text)}, name that"
    fold = "case" in rule["ignore"]
    both = sorted(set(rule["ignore"]) & {x if len(x) > 1 else written(x, fold, rule.get("unicode")) for x in rule.get("keep", [])})
    if both:
        return f"both ignores and keeps {json.dumps(both[0])}"
    if "review_by" in rule:
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", rule["review_by"]):
                raise ValueError
            datetime.date.fromisoformat(rule["review_by"])
        except ValueError:
            return "needs in “review_by” a date as 2026-12-30"
    return ""


def read_policy(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
        policy = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=strict)
    except (OSError, ValueError, RecursionError) as e:
        sys.exit(f"error: {path} is not a policy: {e}")
    if not isinstance(policy, dict) or not isinstance(policy.get("rules"), list) or not policy["rules"]:
        sys.exit(f"error: {path} is not a policy: it needs a list of rules")
    unknown = sorted(set(policy) - {"rules", "note"})
    if unknown or not isinstance(policy.get("note", ""), str):
        sys.exit(f"error: {path}: " + (f"unknown key “{unknown[0]}”" if unknown else "“note” is a text"))
    for i, rule in enumerate(policy["rules"]):
        if fault(rule):
            sys.exit(f"error: {path}: rule {i + 1} {fault(rule)}")
    return policy["rules"], hashlib.sha256(raw).hexdigest()


def judge(rules, origin, form, left, right, today):
    """The answer, the rule that gave it, the reason and what it is about."""
    mine = [r for r in rules if (r["origin"], r["format"]) == (origin, form)]
    live = [r for r in mine if r["state"] == "in force"]
    if not mine:
        return "review", "", "no-rule", []
    if not live:
        return "review", "", "rule-not-in-force", sorted({r["state"] for r in mine})
    if len(live) > 1:
        return "review", "", "rules-conflict", [r.get("id", "?") for r in live]
    rule = live[0]
    mark = rule.get("id", f"{origin}/{form}")
    if rule.get("review_by", today) < today:
        return "review", mark, "rule-expired", [rule["review_by"]]
    uni = rule.get("unicode")
    ignore = set(rule["ignore"]) | ({"leading zeros"} if rule["leading_zeros"] == "ignore" else set())
    a, b = apply(left, ignore, uni), apply(right, ignore, uni)
    if not any(c.isalnum() for c in a) or not any(c.isalnum() for c in b):
        return "review", mark, "empty", []
    # What only an unnamed rewriting makes equal is neither the same nor different
    if a != b and forms_apart(left, right, ignore, uni):
        return "review", mark, "unicode-form", []
    if rule["unnamed"] == "review":
        loose = sorted(set(unnamed(left, rule) + unnamed(right, rule)))
        if loose:
            return "review", mark, "unnamed-character", loose
    if a == b:
        if left == right:
            return "same", mark, "identical", []
        aside = [x for x in ("case", "spaces", "leading zeros") if x in ignore] + sorted(x for x in ignore if len(x) == 1)
        aside = [x for x in aside if apply(left, ignore - {x}, uni) != apply(right, ignore - {x}, uni)]
        return "same", mark, "ignored-difference", aside or ["Unicode form"]
    if apply(visible(left), ignore, uni) == apply(visible(right), ignore, uni):
        return "review", mark, "invisible-difference", sorted({c for c in left + right if c != " " and (c.isspace() or unicodedata.category(c) in ("Cf", "Cc"))}) or ["a space at one end"]
    # Nor is it different while some set of what the rule does not say would make the two equal
    more = unsaid(left, right, rule)
    open_ = transformations(more, ignore, uni)
    took = enough(left, right, ignore, open_, uni)
    if took:
        # Named as the rule writes them, which is what its owner can name
        about = [y for x in took for y in (unnamed(x, rule) if len(x) == 1 else [x])]
        why = f"more-than-{MOST}-unnamed" if len(open_) > MOST else "unnamed-difference"
        return "review", mark, why, sorted(set(about), key=lambda x: (x != "case", x == FORM, x))
    # A difference that counts is left: the reason names only what the rule says
    ignore |= more
    left, right = without(left, more), without(right, more)
    counted = [w for w in ("case", "spaces", "leading zeros", "Unicode form") if w not in ignore]
    counted += sorted({c for c in normal(left, uni) + normal(right, uni) if not c.isalnum() and not c.isspace()} - ignore)

    def equal_without(more):
        if "Unicode form" in more:
            return other_form(left, right, ignore | more, uni)
        return apply(left, ignore | more, uni) == apply(right, ignore | more, uni)

    if equal_without(set(counted)):
        return "different", mark, "counted-difference", [x for x in counted if not equal_without(set(counted) - {x})] or counted
    return "different", mark, "text-differs", []


def pairs(path, more):
    rows = []
    if path:
        try:
            with (sys.stdin if path == "-" else open(path, encoding="utf-8-sig", newline="")) as f:
                rows = list(csv.DictReader(f))
        except (OSError, UnicodeDecodeError, csv.Error) as e:
            sys.exit(f"error: {path}: {e}")
        if rows and not {"origin", "format", "left", "right"} <= set(rows[0]):
            sys.exit(f"error: {path} needs the columns origin, format, left and right; it has {', '.join(filter(None, rows[0]))}")
    return rows + [dict(zip(("origin", "format", "left", "right"), p)) for p in more]


class Parser(argparse.ArgumentParser):
    def error(self, message):  # 1 on any error, as the other tools do
        sys.exit(f"error: {message}. The policy is always given: no rule is built in")


def main():
    # A byte that is not UTF-8 arrives as a surrogate, which no output can encode: it is written as \udcff (in JSON, its escape)
    sys.stdout.reconfigure(errors="backslashreplace")
    a = Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("policy", metavar="POLICY", help="JSON with the rules of each origin and format")
    a.add_argument("pairs", nargs="?", metavar="PAIRS", help="CSV with origin, format, left, right, and if you like expected and id; - is the standard input")
    a.add_argument("--pair", nargs=4, action="append", default=[], metavar=("ORIGIN", "FORMAT", "LEFT", "RIGHT"), help="one pair, without a file")
    a.add_argument("--today", default=datetime.date.today().isoformat(), metavar="YYYY-MM-DD", help="the date against which review dates are read (today)")
    a.add_argument("--json", action="store_true", help="everything as JSON, for a program")
    a.add_argument("--limit", type=int, default=40, metavar="N", help="pairs it prints, wrong ones first (40; 0, all)")
    a = a.parse_intermixed_args()  # the pairs may come after the options
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.today):
            raise ValueError
        datetime.date.fromisoformat(a.today)
    except ValueError:
        sys.exit("error: --today takes a date as 2026-12-30")
    rules, digest = read_policy(a.policy)
    done = []
    for row in pairs(a.pairs, a.pair):
        origin, form, left, right = (row.get(k) or "" for k in ("origin", "format", "left", "right"))
        answer, rule, reason, about = judge(rules, origin, form, left, right, a.today)
        wanted = (row.get("expected") or "").strip().lower()
        if wanted and wanted not in ANSWERS:
            sys.exit(f"error: expected is one of {', '.join(ANSWERS)}, not “{wanted}”")
        done.append({"id": row.get("id") or "", "origin": origin, "format": form, "left": left, "right": right,
                     "answer": answer, "rule": rule, "reason": reason, "about": about, "expected": wanted})
    if not done:
        sys.exit("error: no pairs: give a CSV or --pair")
    counts = {k: sum(d["answer"] == k for d in done) for k in ANSWERS}
    checked = [d for d in done if d["expected"]]
    kinds = {("same", "different"): "wrong joins", ("same", "review"): "wrong joins", ("different", "same"): "wrong splits",
             ("different", "review"): "reviews missed", ("review", "same"): "reviews not needed", ("review", "different"): "reviews not needed"}
    errors = {k: sum(kinds.get((d["answer"], d["expected"])) == k for d in checked) for k in dict.fromkeys(kinds.values())}
    right = sum(d["answer"] == d["expected"] for d in checked)
    head = {"file": a.policy, "sha256": digest, "rules": len(rules), "in force": sum(r["state"] == "in force" for r in rules)}

    def verdict(d):
        about = ", ".join(map(shown, d["about"]))
        return f"{d['answer']} {d['reason']}" + (f": {about}" if about else "")

    if a.json:
        print(json.dumps({"policy": head, "today": a.today, "pairs": done, "counts": counts, **({"expected": {"right": right, "of": len(checked), **errors}} if checked else {})}, ensure_ascii=False, indent=1))
    elif len(done) == 1 and not checked:
        d = done[0]
        print(f"{verdict(d)}  ({printable(d['origin'])}/{printable(d['format'])}, policy {digest[:12]})")
    else:
        print(f"{a.policy}, sha256 {digest[:12]}: {len(rules)} rules, {head['in force']} in force")
        order = sorted(done, key=lambda d: d["expected"] in ("", d["answer"]))
        for d in order[:a.limit or None]:
            miss = f"  ← expected {d['expected']}" if d["expected"] not in ("", d["answer"]) else ""
            mark, origin, form, left, other = (printable(d[k]) for k in ("id", "origin", "format", "left", "right"))
            print(f"{mark + '  ' if mark else ''}{origin}/{form}  “{left}” “{other}”  {verdict(d)}{miss}")
        if a.limit and len(done) > a.limit:
            print(f"… and {len(done) - a.limit} more")
        print(", ".join(f"{k} {v}" for k, v in counts.items()))
        if checked:
            print(f"against what was expected, {right} of {len(checked)} right: " + ", ".join(f"{v} {k}" for k, v in errors.items()))
    sys.exit(1 if counts["review"] or right < len(checked) else 0)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # whoever reads stopped reading, as head does
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(1)
