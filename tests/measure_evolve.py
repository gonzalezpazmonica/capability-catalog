#!/usr/bin/env python3
"""How often evolve decides alone, and how often it is right then, over the labelled cases of the repository.

The count behind docs/evolve.md, about five minutes: python tests/measure_evolve.py; with --misses, also the cases it
decided alone and wrong. A case is right when the first
candidate is one of its answers: an identifier or its prefix or, as in the search tests, its domain/subdomain. The
build keeps a floor on tests/data/goals.json with the same count. held_out is reported, never used to choose a rule."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import evolve  # noqa: E402

# What the note of tests/data/queries.json says about each group
TUNED, IN_SIGHT = {"tuning", "colloquial", "intents"}, {"known", "symptoms", "jobs"}
KEYS = ("n", "alone", "right", "deferred", "first", "near", "seen")


def goals():
    return [(job, good, ()) for g in json.loads((ROOT / "tests/data/goals.json").read_text("utf-8")) for job, good in g["jobs"]]


def groups():
    found = json.loads((ROOT / "tests/data/queries.json").read_text("utf-8"))
    return {name: [(q, good, tuple(more[0]) if more else ()) for q, good, *more in rows if good] for name, rows in found.items() if isinstance(rows, list)}


def count(cases, misses=None):
    got = dict.fromkeys(KEYS, 0)
    for job, good, places in cases:
        options, sure, _ = evolve.slate(job, set(), {})
        hit = [x["id"].startswith(tuple(good)) or bool(places) and f"{x['domain']}/{x['subdomain']}".startswith(places) for x in options]
        first = bool(hit) and hit[0]
        got["n"] += 1
        got["seen"] += any(hit)
        got["alone" if sure else "deferred"] += 1
        got["right" if sure else "first"] += first
        got["near"] += not sure and any(hit)
        if misses is not None and sure and not first:
            misses.append(f"“{job}” wants {', '.join(good + list(places))}; it chose {options[0]['id']}")
    return got


def lowest(k, n, z=1.96):
    """Where the 95 % interval of k in n starts (Wilson)."""
    if not n:
        return 0.0
    p = k / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def line(name, r):
    alone = f"{r['right']} of {r['alone']} ({100 * r['right'] / r['alone']:.0f} %, from {100 * lowest(r['right'], r['alone']):.0f})" if r["alone"] else "none"
    return f"{name:22} {r['n']:4}  {alone:24} {r['deferred']:4}  {r['first']:4}  {r['near']:4}"


def main():
    misses = [] if sys.argv[1:] == ["--misses"] else None
    print(f"{'':22} {'cases':>4}  {'alone, right of them':24} {'else':>4}  {'1st':>4}  {'seen':>4}")
    print(line("goals.json", count(goals(), misses)))
    total, clean = dict.fromkeys(KEYS, 0), dict.fromkeys(KEYS, 0)
    for name, cases in groups().items():
        r = count(cases, misses)
        print(line(f"{name}{', tuned' if name in TUNED else ', in sight' if name in IN_SIGHT else ''}", r))
        for k in KEYS:
            total[k] += r[k]
            clean[k] += r[k] * (name not in TUNED | IN_SIGHT)
    print(line("queries.json", total))
    print(line("  neither tuned nor seen", clean))
    print("else: it did not decide alone; 1st: then the first candidate was right; seen: then a right one was among them."
          "\ntuned: used to tune search; in sight: written with the routes or the ways of asking in view (tests/data/queries.json)")
    if misses is not None:
        print(f"\ndecided alone and wrong, {len(misses)}:", *misses, sep="\n  ")

if __name__ == "__main__":
    main()
