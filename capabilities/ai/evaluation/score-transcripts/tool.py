#!/usr/bin/env python3
"""Scores machine transcripts against references written by a person: word and
character error rates, the errors that repeat, and runs of added or missing
words. Plain text, SRT and WebVTT. Standard library only; reads, never writes."""
import argparse
import os
import re
import sys
import unicodedata
from collections import Counter

TIMING = re.compile(r"^\s*(\d+:)?\d{1,2}:\d{2}[.,]\d{1,3}\s*-->\s*(\d+:)?\d{1,2}:\d{2}[.,]\d{1,3}")
TAG = re.compile(r"<[^>\n]*>|\{\\[^}\n]*\}")
ENTITIES = {"&amp;": "&", "&lt;": "<", "&gt;": ">", "&nbsp;": " ", "&quot;": '"', "&#39;": "'"}
BRACKETS = re.compile(r"\[[^\]\n]*\]|\([^)\n]*\)")
APOSTROPHES = "'\u2019\u02bc"
POPCOUNT = getattr(int, "bit_count", None) or (lambda x: bin(x).count("1"))
CELLS = 6 * 10 ** 8  # words of the reference times words of the transcript that are aligned at once


def is_subtitles(path, text):
    if path.lower().endswith((".srt", ".vtt")):
        return True
    head = text.lstrip("\ufeff").lstrip()
    return head.startswith("WEBVTT") or any(TIMING.match(l) for l in text.splitlines()[:20])


def subtitle_text(text):
    """Keeps only what is said: no header, notes, cue numbers, timings or tags."""
    kept = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").replace("\r", "\n")):
        lines = block.strip("\n").split("\n")
        if not lines or lines[0].lstrip("\ufeff").startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        timing = next((k for k, l in enumerate(lines) if TIMING.match(l)), None)
        if timing is not None:
            kept.extend(lines[timing + 1:])
    out = TAG.sub(" ", "\n".join(kept))
    for k, v in ENTITIES.items():
        out = out.replace(k, v)
    return out


class Normaliser:
    def __init__(self, a):
        self.a = a
        self.drop = set()
        self.drop = {w for item in (a.drop or "").split(",") for w in self.words(item)}

    def text(self, s):
        a = self.a
        s = unicodedata.normalize("NFC", s)
        if a.no_brackets:
            s = BRACKETS.sub(" ", s)
        if not a.keep_case:
            s = s.casefold()
        if a.strip_accents:
            s = unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn"))
        if not a.keep_punctuation:
            out = []
            for c in s:
                cat = unicodedata.category(c)
                out.append("" if c in APOSTROPHES else " " if cat[0] == "P" else f" {c} " if cat[0] == "S" else c)
            s = "".join(out)
        return s

    def words(self, s):
        return [w for w in self.text(s).split() if w not in self.drop]

    def describe(self):
        a = self.a
        parts = ["case kept" if a.keep_case else "lower case",
                 "punctuation kept" if a.keep_punctuation else "no punctuation, symbols apart",
                 "no accents" if a.strip_accents else "accents kept"]
        if a.no_brackets:
            parts.append("no text in brackets")
        if self.drop:
            parts.append("without " + ", ".join(sorted(self.drop)))
        return "; ".join(parts)


def columns(ref, hyp, keep):
    """Myers' bit-parallel edit distance (Hyyro's form), with the top row of a global
    alignment. Returns the distance and, if keep, the vertical deltas of every column."""
    m = len(ref)
    if m == 0:
        return len(hyp), [(0, 0)] * (len(hyp) + 1)
    mask, high = (1 << m) - 1, 1 << (m - 1)
    peq = {}
    for k, w in enumerate(ref):
        peq[w] = peq.get(w, 0) | (1 << k)
    pv, mv, score = mask, 0, m
    cols = [(pv, mv)] if keep else None
    for w in hyp:
        eq = peq.get(w, 0)
        xv = eq | mv
        xh = ((((eq & pv) + pv) & mask) ^ pv) | eq
        ph = (mv | ~(xh | pv)) & mask
        mh = pv & xh
        if ph & high:
            score += 1
        elif mh & high:
            score -= 1
        ph = ((ph << 1) | 1) & mask
        mh = (mh << 1) & mask
        pv = (mh | ~(xv | ph)) & mask
        mv = ph & xv
        if keep:
            cols.append((pv, mv))
    return score, cols


def distance(ref, hyp):
    return columns(ref, hyp, False)[0]


def align(ref, hyp):
    """Operations of one alignment of least cost: '=', 's', 'd' (missing), 'i' (added).
    Among equal costs it prefers a substitution, then a missing word."""
    score, cols = columns(ref, hyp, True)

    def value(j, i):
        pv, mv = cols[j]
        low = (1 << i) - 1
        return j + POPCOUNT(pv & low) - POPCOUNT(mv & low)

    def delta(j, i):
        pv, mv = cols[j]
        bit = 1 << (i - 1)
        return 1 if pv & bit else -1 if mv & bit else 0

    i, j, cur = len(ref), len(hyp), score
    left = value(j - 1, i) if j else None
    ops = []
    while i or j:
        if i and j:
            diag = left - delta(j - 1, i)
            if (ref[i - 1] == hyp[j - 1] and diag == cur) or diag + 1 == cur:
                ops.append(("=" if ref[i - 1] == hyp[j - 1] and diag == cur else "s", i - 1, j - 1))
                i, j, cur = i - 1, j - 1, diag
                left = value(j - 1, i) if j else None
                continue
        if i and cur - delta(j, i) + 1 == cur:
            if j:
                left -= delta(j - 1, i)
            ops.append(("d", i - 1, None))
            i, cur = i - 1, cur - 1
            continue
        ops.append(("i", None, j - 1))
        j, cur = j - 1, left
        left = value(j - 1, i) if j else None
    ops.reverse()
    return score, ops


class Score:
    def __init__(self, name):
        self.name, self.words, self.chars = name, 0, 0
        self.errors = self.cerrors = 0
        self.counts = Counter()
        self.pairs = Counter()
        self.runs = []
        self.aligned = True
        self.lines = []

    def add(self, ref, hyp, run, line=None):
        self.words += len(ref)
        rc, hc = " ".join(ref), " ".join(hyp)
        self.chars += len(rc)
        self.cerrors += distance(rc, hc)
        if len(ref) * len(hyp) > CELLS:
            self.errors += distance(ref, hyp)
            self.aligned = False
            return
        cost, ops = align(ref, hyp)
        self.errors += cost
        if line is not None:
            self.lines.append((cost, line, " ".join(ref), " ".join(hyp)))
        k = 0
        while k < len(ops):
            op = ops[k][0]
            if op == "s":
                self.counts["s"] += 1
                self.pairs[(ref[ops[k][1]], hyp[ops[k][2]])] += 1
            elif op in "di":
                end = k
                while end < len(ops) and ops[end][0] == op:
                    end += 1
                self.counts[op] += end - k
                for o in ops[k:end]:
                    self.pairs[(ref[o[1]], None) if op == "d" else (None, hyp[o[2]])] += 1
                if end - k >= run:
                    before = [ref[o[1]] for o in ops[:k] if o[1] is not None][-3:]
                    said = [ref[o[1]] for o in ops[k:end]] if op == "d" else [hyp[o[2]] for o in ops[k:end]]
                    self.runs.append((op, line, before, said))
                k = end
                continue
            k += 1

    def merge(self, other):
        for f in ("words", "chars", "errors", "cerrors"):
            setattr(self, f, getattr(self, f) + getattr(other, f))
        self.counts.update(other.counts)
        self.pairs.update(other.pairs)
        self.aligned = self.aligned and other.aligned

    def wer(self):
        return 100.0 * self.errors / self.words if self.words else (0.0 if not self.errors else float("inf"))

    def cer(self):
        return 100.0 * self.cerrors / self.chars if self.chars else (0.0 if not self.cerrors else float("inf"))


def pct(x):
    return "inf" if x == float("inf") else f"{x:.1f} %"


def read(path, n, a):
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
    except UnicodeDecodeError:
        raise SystemExit(f"error: {path} is not UTF-8 text")
    except OSError as e:
        raise SystemExit(f"error: cannot read {path}: {e.strerror}")
    if is_subtitles(path, text):
        if a.lines:
            raise SystemExit(f"error: {path} is a subtitle file; --lines needs one sentence per line")
        text = subtitle_text(text)
    if a.lines:
        lines = text.replace("\r\n", "\n").split("\n")
        while lines and not lines[-1].strip():
            lines.pop()
        return [n.words(l) for l in lines]
    return n.words(text)


def stems(folder):
    found = {}
    for name in sorted(os.listdir(folder)):
        p = os.path.join(folder, name)
        if name.startswith(".") or not os.path.isfile(p):
            continue
        stem = os.path.splitext(name)[0]
        if stem in found:
            raise SystemExit(f"error: {folder} has two files named {stem}: {os.path.basename(found[stem])} and {name}")
        found[stem] = p
    return found


def pairs(a):
    if os.path.isdir(a.reference) != os.path.isdir(a.hypothesis):
        raise SystemExit("error: give two files or two folders")
    if not os.path.isdir(a.reference):
        for p in (a.reference, a.hypothesis):
            if not os.path.isfile(p):
                raise SystemExit(f"error: {p} does not exist")
        return [(os.path.splitext(os.path.basename(a.hypothesis))[0], a.reference, a.hypothesis)], [], []
    refs, hyps = stems(a.reference), stems(a.hypothesis)
    both = [(s, refs[s], hyps[s]) for s in refs if s in hyps]
    return both, [s for s in refs if s not in hyps], [s for s in hyps if s not in refs]


def word(w):
    return "(missing)" if w is None else w


def main():
    p = argparse.ArgumentParser(
        description="Scores transcripts against references: WER, CER, the errors that repeat and runs of added "
                    "or missing words. Give two files, or two folders whose files pair by name.",
        epilog="Exit 1 if WER is above --max, or a reference has no transcript.")
    p.add_argument("reference", help="file or folder written by a person")
    p.add_argument("hypothesis", help="file or folder from the engine (text, SRT or WebVTT)")
    p.add_argument("--lines", action="store_true", help="one sentence per line in both: line N with line N")
    p.add_argument("--keep-case", action="store_true", help="do not lower the case")
    p.add_argument("--keep-punctuation", action="store_true", help="punctuation counts")
    p.add_argument("--strip-accents", action="store_true", help="compare without accents (also turns ñ into n)")
    p.add_argument("--no-brackets", action="store_true", help="remove text in [ ] and ( ), such as [music]")
    p.add_argument("--drop", metavar="WORDS", help="comma-separated words removed from both, such as fillers")
    p.add_argument("--run", type=int, default=4, metavar="N", help="report runs of N or more added or missing words (4)")
    p.add_argument("--top", type=int, default=8, metavar="N", help="how many repeated errors to show (8)")
    p.add_argument("--max", type=float, metavar="PERCENT", help="exit 1 if the total WER is above it")
    a = p.parse_args()
    if a.run < 1 or a.top < 0:
        p.error("--run must be 1 or more and --top 0 or more")
    n = Normaliser(a)
    both, lonely, extra = pairs(a)
    total, rows = Score("total"), []
    for stem, rp, hp in both:
        ref, hyp = read(rp, n, a), read(hp, n, a)
        s = Score(stem)
        if a.lines:
            if len(ref) != len(hyp):
                raise SystemExit(f"error: {stem} has {len(ref)} lines in the reference and {len(hyp)} in the transcript")
            for k, (r, h) in enumerate(zip(ref, hyp), 1):
                s.add(r, h, a.run, k)
        else:
            s.add(ref, hyp, a.run)
        rows.append(s)
        total.merge(s)
    if not rows:
        raise SystemExit("error: no reference has a transcript with the same name")
    c = total.counts
    what = "recording" if len(rows) == 1 else "recordings"
    rate = f"WER {pct(total.wer())}" if total.words else "WER undefined, the reference is empty"
    print(f"{len(rows)} {what}, {total.words} reference words: {rate} ({total.errors} error{'' if total.errors == 1 else 's'}"
          + (f": {c['s']} substituted, {c['d']} missing, {c['i']} added" if total.aligned else "")
          + f"), CER {pct(total.cer())}")
    print(f"compared with: {n.describe()}")
    if len(rows) > 1:
        width = max(9, max(len(s.name) for s in rows))
        print(f"  {'recording':<{width}} {'words':>6} {'WER':>8} {'CER':>8} {'sub':>4} {'mis':>4} {'add':>4}")
        for s in rows:
            k = s.counts
            print(f"  {s.name:<{width}} {s.words:>6} {pct(s.wer()):>8} {pct(s.cer()):>8} {k['s']:>4} {k['d']:>4} {k['i']:>4}")
    if not total.aligned:
        print("not broken down: a recording is too long to align at once; split it to see its errors")
    repeated = [(pair, k) for pair, k in total.pairs.most_common() if k > 1][:a.top]
    if repeated:
        print("repeated: " + ", ".join(
            (f"{r} missing" if h is None else f"{h} added" if r is None else f"{r} → {h}") + f" ×{k}"
            for (r, h), k in repeated))
    for op, label in (("i", "added runs of {} words or more, maybe text that was never said:"),
                      ("d", "missing runs of {} words or more, maybe speech that was skipped:")):
        found = [(s.name, r) for s in rows for r in s.runs if r[0] == op]
        if found:
            print(label.format(a.run))
            for name, (_, line, before, said) in found[:10]:
                where = f"line {line}" if line else (f'after "{" ".join(before)}"' if before else "at the start")
                shown = " ".join(said[:12]) + (" …" if len(said) > 12 else "")
                print(f'  {name}, {where}: "{shown}" ({len(said)} words)')
            if len(found) > 10:
                print(f"  and {len(found) - 10} more")
    if a.lines:
        worst = sorted((x for s in rows for x in [(e, s.name, ln, r, h) for e, ln, r, h in s.lines] if x[0]),
                       key=lambda x: -x[0])[:5]
        if worst:
            print("worst lines:")
            for e, name, ln, r, h in worst:
                print(f'  {name} line {ln}, {e} errors: "{r}" → "{h}"')
    if extra:
        print("no reference for: " + ", ".join(extra))
    code = 0
    if lonely:
        print("no transcript for: " + ", ".join(lonely))
        code = 1
    if a.max is not None:
        over = total.wer() > a.max
        print(f"{'above' if over else 'within'} the limit of {a.max:g} %")
        code = 1 if over else code
    return code


if __name__ == "__main__":
    sys.exit(main())
