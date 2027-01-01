"""compare-references: every combination of what a policy does not say is tried, against a brute force of its own.

The oracle below shares no code with the tool. It knows only the characters of the walk, and says for each pair:
same only by what `ignore` names; review if taking some of the unnamed transformations too makes the two equal (the
smallest set of them is named); different only if none of the sets does.
"""
import functools, importlib.util, itertools, re, unicodedata, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "capabilities/data/engineering/compare-references"
_spec = importlib.util.spec_from_file_location("compare_references_walked", HERE / "tool.py")
TOOL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOOL)
# `apply` only depends on what it is given, and the walk gives it the same texts over and over: the tool is judged
# with its answers kept, only to take less
_apply = TOOL.apply
_kept = functools.lru_cache(maxsize=None)(lambda text, ignore, form, loose: _apply(text, ignore, form, loose))
TOOL.apply = lambda text, ignore, form, loose=False: _kept(text, frozenset(ignore), form, loose)

FORM = "Unicode form"
SIGNS = "-./"
# Two cases, a zero and another digit, a space, three separators and a wide A, which NFKC writes as A
ALPHABET = ("a", "A", "0", "1", " ", "-", ".", "/", "\uff21")
NARROW = ("1", "0", "/", " ")  # longer texts: what stands before a zero decides whether it leads a number


def texts(alphabet, most):
    return ["".join(p) for n in range(most + 1) for p in itertools.product(alphabet, repeat=n)]


def pairs(walk):
    """Short texts of the whole alphabet, each with every shorter or equal one; or longer texts of a narrow one."""
    if walk == "alphabet":
        short, long = texts(ALPHABET, 2), texts(ALPHABET, 3)
        return [(a, b) for i, a in enumerate(long) for b in short[:i + 1]]
    return list(itertools.product(texts(NARROW, 3), texts(NARROW, 5)))


# An orthogonal array, L18: every two of these columns meet in every combination of what each can say
ARRAY = ("11111111 11222222 11333333 12112233 12223311 12331122 13121323 13232131 13313212 "
         "21133221 21211332 21322113 22123132 22231213 22312321 23132312 23213123 23321231").split()


def policies():
    said = ("ignore", "keep", None)
    out = []
    for row in ARRAY:
        zeros, *things, form, unnamed = (int(x) - 1 for x in row)
        states = dict(zip(("case", "spaces", "/", "-", "."), (said[x] for x in things)))
        out.append((("ignore", "count")[zeros], states, ("NFKC", "none", None)[form], ("count", "count", "review")[unnamed]))
    # And the rules that say the least, where every combination is open
    nothing = dict.fromkeys(("case", "spaces", "/", "-", "."))
    out += [(zeros, nothing, form, "count") for zeros in ("ignore", "count") for form in (None, "NFC")]
    return out


def rule_of(zeros, states, form, unnamed):
    rule = {"origin": "A", "format": "v1", "state": "in force", "leading_zeros": zeros, "unnamed": unnamed,
            "ignore": [x for x, s in states.items() if s == "ignore"], "keep": [x for x, s in states.items() if s == "keep"]}
    return rule if form is None else {**rule, "unicode": form}


@functools.lru_cache(maxsize=None)
def seen(text, ops, nfkc, zeros):
    """The text once these transformations are applied; the zeros are taken off last."""
    if nfkc or FORM in ops:
        text = unicodedata.normalize("NFKC", text)
    if "case" in ops:
        text = text.lower()
    text = "".join(c for c in text if not (c == " " and "spaces" in ops) and not (c in SIGNS and c in ops))
    return re.sub(r"(?<![0-9])0+(?=[0-9])", "", text) if zeros else text


def oracle(left, right, zeros, states, form, unnamed):
    ignore = frozenset(x for x, s in states.items() if s == "ignore")
    strip, nfkc = zeros == "ignore", form == "NFKC"
    a, b = (seen(x, ignore, nfkc, strip) for x in (left, right))

    def equal(took):
        together = [seen(x, ignore | took, nfkc, strip) for x in (left, right)]
        after = [seen(x, took, False, False) for x in (a, b)]
        return together[0] == together[1] or after[0] == after[1]

    if not all(any(c.isalnum() for c in x) for x in (a, b)):
        return "review", "empty", None
    if a != b and form is None and equal(frozenset([FORM])):
        return "review", "unicode-form", None
    if unnamed == "review":
        written = unicodedata.normalize("NFKC", left + right) if nfkc else left + right
        for c in written:
            if not (c.isascii() and c.isalnum()) and states.get("spaces" if c == " " else c) is None:
                return "review", "unnamed-character", None
    if a == b:
        return "same", "identical" if left == right else "ignored-difference", None
    if seen(left.strip(" "), ignore, nfkc, strip) == seen(right.strip(" "), ignore, nfkc, strip):
        return "review", "invisible-difference", None
    both = left + right
    open_ = [x for x, there in (("case", True), ("spaces", " " in both), *((s, s in both) for s in SIGNS), (FORM, form is None))
             if there and states.get(x) is None]
    for n in range(1, len(open_) + 1):
        for took in itertools.combinations(open_, n):
            if equal(frozenset(took)):
                return "review", "unnamed-difference", [" " if x == "spaces" else x for x in took]
    return "different", None, None


def discrepancies(walk, policy):
    rule = rule_of(*policy)
    wrong = []
    for left, right in pairs(walk):
        wanted, reason, about = oracle(left, right, *policy)
        answer, _, given, named = TOOL.judge([rule], "A", "v1", left, right, "2026-12-30")
        if answer != wanted or reason and given != reason or about and named != about:
            wrong.append((left, right, (wanted, reason, about), (answer, given, named)))
    return wrong


class Walk(unittest.TestCase):
    apart = True  # each method in its own process: they are long

    def walk(self, walk, chosen):
        for policy in chosen:
            with self.subTest(policy):
                wrong = discrepancies(walk, policy)
                seen.cache_clear()
                _kept.cache_clear()
                self.assertEqual((len(wrong), wrong[:5]), (0, []))

    def test_the_policies_say_each_thing_in_each_way(self):
        for thing in ("case", "spaces", "/", "-", "."):
            self.assertEqual({p[1][thing] for p in policies()}, {"ignore", "keep", None}, thing)
        self.assertEqual({p[0] for p in policies()}, {"ignore", "count"})
        self.assertEqual({p[2] for p in policies()}, {"NFKC", "NFC", "none", None})
        self.assertEqual({p[3] for p in policies()}, {"count", "review"})


class PastTheLimit(unittest.TestCase):
    apart = True

    def test_no_path_past_the_limit_answers_same_or_different_by_trying_less(self):
        """With the limit at nothing, every pair of the walk that has something unsaid is past it: whatever way it goes
        through the tool, it is same only where the oracle says same, and different only with nothing unsaid."""
        most, TOOL.MOST = TOOL.MOST, 0
        self.addCleanup(setattr, TOOL, "MOST", most)
        reached = 0
        for policy in policies()[:18:3] + policies()[18:]:
            rule = rule_of(*policy)
            ignore = set(rule["ignore"]) | ({"leading zeros"} if rule["leading_zeros"] == "ignore" else set())
            wrong = []
            for left, right in pairs("alphabet")[::5]:
                wanted = oracle(left, right, *policy)[0]
                answer, _, reason, _ = TOOL.judge([rule], "A", "v1", left, right, "2026-12-30")
                reached += reason == "more-than-0-unnamed"
                uni = rule.get("unicode")
                if ((answer == "same") != (wanted == "same") or reason == "unnamed-difference" or answer == "different"
                        and (wanted != "different" or TOOL.transformations(TOOL.unsaid(left, right, rule), ignore, uni))):
                    wrong.append((left, right, wanted, answer, reason))
            seen.cache_clear()
            _kept.cache_clear()
            with self.subTest(policy):
                self.assertEqual((len(wrong), wrong[:5]), (0, []))
        self.assertGreater(reached, 1000)


def _method(walk, chosen):
    return lambda self: self.walk(walk, chosen)


PARTS = 6
for _i in range(PARTS):
    setattr(Walk, f"test_short_texts_of_the_whole_alphabet_{_i}", _method("alphabet", policies()[_i::PARTS]))
# The longer texts, under the rules that leave the slash and the space unsaid
_OPEN = [p for p in policies() if p[1]["/"] is None and p[1]["spaces"] is None and p[3] == "count"]
for _i in range(len(_OPEN)):
    setattr(Walk, f"test_longer_texts_of_digits_and_separators_{_i}", _method("narrow", _OPEN[_i:_i + 1]))


if __name__ == "__main__":
    unittest.main()
