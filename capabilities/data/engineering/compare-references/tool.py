#!/usr/bin/env python3
"""Decides whether two references are the same by the rule that their origin keeps for its format, and says which rule decided.

A rule says what does not count in the references of one origin and format: case, spaces, some characters, or the zeros
in front of a number. Whatever it does not name counts, so the zeros are kept unless it says otherwise. A pair goes to
review when no rule is in force for it, when its review date has passed, or when the two differ only in what cannot be
seen. With an expected answer for each pair, it counts wrong joins, wrong splits and reviews that were not needed."""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import unicodedata

WORDS = ("case", "spaces", "leading zeros")  # what a rule can leave aside, besides single characters
ANSWERS = ("same", "different", "review")


def say(things):
    things = list(things)
    return things[0] if len(things) == 1 else ", ".join(things[:-1]) + " and " + things[-1]


def shown(item):
    return item if item in WORDS else f"“{item}”" if item.isascii() else f"“{item}” (U+{ord(item):04X})"


def apply(text, ignore):
    """The reference as its rule compares it."""
    text = unicodedata.normalize("NFC", text)
    if "case" in ignore:
        text = text.casefold()
    text = "".join(c for c in text if not (c.isspace() and "spaces" in ignore) and c not in ignore)
    return re.sub(r"(?<!\d)0+(?=\d)", "", text) if "leading zeros" in ignore else text


def visible(text):
    """What a person sees: every space as one, without invisible characters or spaces at the ends."""
    return "".join(" " if c.isspace() else c for c in text if c.isspace() or unicodedata.category(c) not in ("Cf", "Cc")).strip()


def odd(text):
    return [f"U+{ord(c):04X}" for c in text if c != " " and (c.isspace() or unicodedata.category(c) in ("Cf", "Cc"))]


def read_policy(path):
    try:
        raw = open(path, "rb").read()
        rules = json.loads(raw)["rules"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"error: {path} is not a policy with a list of rules: {e}")
    for i, rule in enumerate(rules):
        if not isinstance(rule, dict) or not all(isinstance(rule.get(k), str) and rule[k] for k in ("origin", "format")):
            sys.exit(f"error: rule {i + 1} of {path} needs an origin and a format")
        bad = [x for x in rule.get("ignore", []) if not isinstance(x, str) or (len(x) != 1 and x not in WORDS)]
        if bad or not isinstance(rule.get("ignore", []), list):
            sys.exit(f"error: rule {i + 1} cannot leave aside {bad or rule.get('ignore')}: say {', '.join(WORDS)} or one character each time")
    return rules, hashlib.sha256(raw).hexdigest()


def judge(rules, origin, form, left, right, today):
    """The answer, the rule that gave it, and why."""
    name = f"{origin}/{form}"
    mine = [r for r in rules if (r["origin"], r["format"]) == (origin, form)]
    live = [r for r in mine if r.get("state") == "in force"]
    if not live:
        states = sorted({str(r.get("state", "with no state")) for r in mine})
        return "review", "", f"no rule for {name}" if not mine else f"the rule for {name} is {say(states)}, not in force"
    if len(live) > 1:
        return "review", "", f"{len(live)} rules in force for {name}: {say(r.get('id', '?') for r in live)}"
    rule = live[0]
    due, ignore = rule.get("review_by", ""), set(rule.get("ignore", []))
    if due and due < today:
        return "review", rule.get("id", name), f"the rule for {name} was to be reviewed by {due}"
    a, b = apply(left, ignore), apply(right, ignore)
    if a == b:
        aside = sorted(ignore, key=lambda x: (x not in WORDS, x))
        aside = [x for x in aside if apply(left, ignore - {x}) != apply(right, ignore - {x})] or aside
        if left == right or not aside:
            return "same", rule.get("id", name), "the same text" if left == right else "the same text, written in another Unicode form"
        return "same", rule.get("id", name), f"{say(map(shown, aside))} {'do' if len(aside) > 1 else 'does'} not count in {name}"
    if apply(visible(left), ignore) == apply(visible(right), ignore):
        marks = odd(left) + odd(right) or ["a space at one end"]
        return "review", rule.get("id", name), f"they differ only in what cannot be seen: {say(sorted(set(marks)))}"
    loose = [w for w in WORDS if w not in ignore] + sorted({c for c in left + right if not c.isalnum() and not c.isspace()} - ignore)
    for some in [[x] for x in loose] + [[x, y] for i, x in enumerate(loose) for y in loose[i + 1:]] + [loose]:
        if apply(left, ignore | set(some)) == apply(right, ignore | set(some)):  # what would have to stop counting
            if all(len(x) == 1 and not x.isascii() and unicodedata.category(x)[0] in "PSZ" for x in some):
                return "review", rule.get("id", name), f"they differ only in {say(map(shown, some))}, which the rule for {name} does not name: say whether it counts"
            return "different", rule.get("id", name), f"they differ only in {say(map(shown, some))}, which {'counts' if some in (['case'], *([c] for c in loose if len(c) == 1)) else 'count'} in {name}"
    return "different", rule.get("id", name), f"they are not the same reference in {name}"


def pairs(path, more):
    rows = []
    if path:
        try:
            with (sys.stdin if path == "-" else open(path, encoding="utf-8-sig", newline="")) as f:
                rows = list(csv.DictReader(f))
        except (OSError, UnicodeDecodeError, csv.Error) as e:
            sys.exit(f"error: {path}: {e}")
        if rows and not {"origin", "format", "left", "right"} <= set(rows[0]):
            sys.exit(f"error: {path} needs the columns origin, format, left and right; it has {', '.join(rows[0])}")
    return rows + [dict(zip(("origin", "format", "left", "right"), p)) for p in more]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("policy", metavar="POLICY", help="JSON with the rules of each origin and format")
    a.add_argument("pairs", nargs="?", metavar="PAIRS", help="CSV with origin, format, left, right, and if you like expected and id; - is the standard input")
    a.add_argument("--pair", nargs=4, action="append", default=[], metavar=("ORIGIN", "FORMAT", "LEFT", "RIGHT"), help="one pair, without a file")
    a.add_argument("--today", default=datetime.date.today().isoformat(), metavar="YYYY-MM-DD", help="the date against which review dates are read (today)")
    a.add_argument("--json", action="store_true", help="everything as JSON, for a program")
    a.add_argument("--limit", type=int, default=40, metavar="N", help="pairs it prints, wrong ones first (40; 0, all)")
    a = a.parse_intermixed_args()  # the pairs may come after the options
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.today):
        sys.exit("error: --today takes a date as 2026-12-30")
    rules, digest = read_policy(a.policy)
    done = []
    for row in pairs(a.pairs, a.pair):
        answer, rule, why = judge(rules, row["origin"], row["format"], row["left"], row["right"], a.today)
        wanted = (row.get("expected") or "").strip().lower()
        if wanted and wanted not in ANSWERS:
            sys.exit(f"error: expected is one of {', '.join(ANSWERS)}, not “{wanted}”")
        done.append({**{k: row.get(k) or "" for k in ("id", "origin", "format", "left", "right")}, "answer": answer, "rule": rule, "why": why, "expected": wanted})
    if not done:
        sys.exit("error: no pairs: give a CSV or --pair")
    counts = {k: sum(d["answer"] == k for d in done) for k in ANSWERS}
    checked = [d for d in done if d["expected"]]
    kinds = {("same", "different"): "wrong joins", ("same", "review"): "wrong joins", ("different", "same"): "wrong splits",
             ("different", "review"): "reviews missed", ("review", "same"): "reviews not needed", ("review", "different"): "reviews not needed"}
    errors = {k: sum(kinds.get((d["answer"], d["expected"])) == k for d in checked) for k in dict.fromkeys(kinds.values())}
    right = sum(d["answer"] == d["expected"] for d in checked)
    head = {"file": a.policy, "sha256": digest, "rules": len(rules), "in force": sum(r.get("state") == "in force" for r in rules)}
    if a.json:
        print(json.dumps({"policy": head, "today": a.today, "pairs": done, "counts": counts, **({"expected": {"right": right, "of": len(checked), **errors}} if checked else {})}, ensure_ascii=False, indent=1))
    else:
        print(f"{a.policy}, sha256 {digest[:12]}: {len(rules)} rules, {head['in force']} in force")
        order = sorted(done, key=lambda d: d["expected"] in ("", d["answer"]))
        for d in order[:a.limit or None]:
            miss = f"  ← expected {d['expected']}" if d["expected"] not in ("", d["answer"]) else ""
            print(f"{d['id'] + '  ' if d['id'] else ''}{d['origin']}/{d['format']}  “{d['left']}” “{d['right']}”  {d['answer']}: {d['why']}{miss}")
        if a.limit and len(done) > a.limit:
            print(f"… and {len(done) - a.limit} more")
        print(", ".join(f"{k} {v}" for k, v in counts.items()))
        if checked:
            print(f"against what was expected, {right} of {len(checked)} right: " + ", ".join(f"{v} {k}" for k, v in errors.items()))
    sys.exit(1 if checked and right < len(checked) else 0)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # whoever reads stopped reading, as head does
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(1)
