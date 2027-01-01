"""compare-references: the policy that is given decides, what it does not cover goes to review, and the published cases hold."""
import importlib.util, itertools, json, os, re, subprocess, sys, tempfile, unicodedata, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "capabilities/data/engineering/compare-references"
BASE = {"origin": "A", "format": "v1", "ignore": ["case", "spaces", "-"], "keep": ["/"], "leading_zeros": "count",
        "unnamed": "review", "unicode": "NFC", "state": "in force"}
_spec = importlib.util.spec_from_file_location("compare_references_tool", HERE / "tool.py")
TOOL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOOL)

# Each thing that can make two texts equal: two texts that differ only in it, and what a rule says to name it
APART = {"NFC": ("\u00e9", "e\u0301"), "NFKC": ("\ufb01", "fi"), "case": ("Q", "q"), "spaces": ("W W", "WW"),
         "separators": ("T-T", "TT"), "leading zeros": ("X07", "X7")}

# What is answered when the rule does not name what makes them differ: with `unnamed: count`, and with `unnamed: review`.
# The zeros have no such state: `leading_zeros` is required, so every rule names them
COUNTED, NOT_COVERED, FORM = ("different", "counted-difference"), ("review", "unnamed-character"), ("review", "unicode-form")
UNSAID = ("review", "unnamed-difference")
UNNAMED = {"NFC": (FORM, FORM), "NFKC": (FORM, FORM), "case": (UNSAID, UNSAID), "spaces": (UNSAID, NOT_COVERED),
           "separators": (UNSAID, NOT_COVERED), "leading zeros": (COUNTED, COUNTED)}
# What a rule says to name each thing as something that counts
KEPT = {"case": {"keep": ["case"]}, "spaces": {"keep": ["spaces"]}, "separators": {"keep": ["-"]}, "NFC": {"unicode": "none"},
        "NFKC": {"unicode": "none", "keep": ["case"]}, "leading zeros": {"leading_zeros": "count"}}

# The rows of that table in the README: two texts and what the rule says besides naming nothing
ROWS = {"capital letters": ("ab1", "AB1", None), "a space inside": ("A B1", "AB1", None), "a separator": ("A-B1", "AB1", None),
        "a zero in front": ("X07", "X7", None), "a space at one end": ("AB1 ", "AB1", None), "\u00df for ss": ("\u00df1", "ss1", None),
        "another form, no `unicode`": ("\ufb011", "fi1", None), "another form, `unicode: NFC`": ("\uff211", "A1", "NFC"),
        "a sign that `unicode: NFKC` rewrites": ("AB\u00b41", "AB1", "NFKC"), "a letter": ("AB\u00f1", "AB", None)}


def judged(left, right, **change):
    rule = {k: v for k, v in {**BASE, **change}.items() if v is not None}
    answer, _, reason, _ = TOOL.judge([rule], "A", "v1", left, right, "2026-12-30")
    return answer, reason


def naming(*names):
    """A rule that names these and nothing else."""
    return {"ignore": [x for n, x in (("case", "case"), ("spaces", "spaces"), ("separators", "-")) if n in names], "keep": [],
            "leading_zeros": "ignore" if "leading zeros" in names else "count", "unnamed": "count",
            "unicode": "NFKC" if "NFKC" in names else "NFC" if "NFC" in names else None}


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)

    def tool(self, *args, cwd=None, env=()):
        done = subprocess.run([sys.executable, str(HERE / "tool.py"), *args], cwd=cwd or self.tmp, capture_output=True,
                              encoding="utf-8",
                              env={"PATH": os.environ["PATH"], "LC_ALL": "C.UTF-8", **dict(env)})
        self.assertNotIn("Traceback", done.stderr)
        return done.returncode, done.stdout + done.stderr

    def run_json(self, rules, *args, today="2026-12-30"):
        (self.tmp / "policy.json").write_text(json.dumps({"rules": rules}), "utf-8")
        code, out = self.tool("policy.json", *args, "--today", today, "--json")
        return code, json.loads(out)

    def one(self, left, right, origin="A", rules=None, **change):
        """The answer and its reason for one pair, under the base rule with what `change` says; None takes a key away."""
        rule = {k: v for k, v in {**BASE, **change}.items() if v is not None}
        code, out = self.run_json(rules or [rule], "--pair", origin, "v1", left, right)
        pair = out["pairs"][0]
        self.assertEqual(code, 1 if pair["answer"] == "review" else 0)
        return pair["answer"], pair["reason"]

    def test_the_published_cases_give_their_exact_output(self):
        for policy, pairs, published, wants in (("other-policy.json", "pairs.csv", "other-policy.txt", 0), ("after.json", "pairs.csv", "after.txt", 1),
                                                ("policy.json", "review.csv", "review.txt", 1), ("broken-policy.json", "pairs.csv", "broken-policy.txt", 1)):
            with self.subTest(published):
                got = self.tool(policy, pairs, "--today", "2026-12-30", cwd=HERE / "sample")
                self.assertEqual(got, (wants, (HERE / "sample" / published).read_text("utf-8")))

    def test_the_card_does_not_say_that_every_reference_is_normalised(self):
        sources = json.loads((HERE / "capability.json").read_text("utf-8"))["sources"]
        unicode_annex = next(s for s in sources if "tr15" in s.get("url", ""))
        self.assertIn("only if its rule says so", unicode_annex["contributes"])

    def test_without_a_policy_nothing_is_decided(self):
        for args in ((), ("--pair", "A", "v1", "x", "x")):
            code, out = self.tool(*args)
            self.assertEqual(code, 1, out)
            self.assertTrue(out.startswith("error:"), out)

    def test_the_policy_is_closed_and_nothing_is_assumed(self):
        bad = [{**BASE, "extra": 1}, {**BASE, "ignore": "-"}, {**BASE, "ignore": ["dashes"]}, {**BASE, "ignore": ["a"]}, {**BASE, "ignore": ["é"]},
               {**BASE, "ignore": [" "]}, {**BASE, "keep": ["7"]}, {**BASE, "keep": ["-"]}, {**BASE, "leading_zeros": False},
               {**BASE, "unnamed": "ignore"}, {**BASE, "unicode": "NFD"}, {**BASE, "state": "live"}, {**BASE, "review_by": "2027-13-01"},
               {**BASE, "review_by": 2027}, {**BASE, "review_by": "20270101"}, {**BASE, "origin": ""}, "a rule"]
        bad += [{k: v for k, v in BASE.items() if k != gone} for gone in ("origin", "format", "state", "ignore", "leading_zeros", "unnamed")]
        texts = [json.dumps({"rules": [r]}) for r in bad]
        texts += ['{"rules": []}', '{"rules": {}}', "[]", "{", json.dumps({"rules": [BASE], "default": "same"}), '{"rules": [], "rules": []}']
        texts += ['{"rules": [], "rules": %s}' % json.dumps([BASE]),
                  '{"rules": [{"origin": "B", %s]}' % json.dumps(BASE)[1:]]
        for text in texts:
            with self.subTest(text):
                (self.tmp / "policy.json").write_text(text, "utf-8")
                code, out = self.tool("policy.json", "--pair", "A", "v1", "x", "x")
                self.assertEqual(code, 1)
                self.assertTrue(out.startswith("error: policy.json"), out)

    def test_one_pair_takes_one_line(self):
        (self.tmp / "policy.json").write_text(json.dumps({"rules": [BASE]}), "utf-8")
        code, out = self.tool("policy.json", "--pair", "A", "v1", "ab-17", "AB17")
        self.assertEqual((code, out.count("\n")), (0, 1))
        self.assertTrue(out.startswith("same ignored-difference: case, “-”  (A/v1, policy "), out)

    def test_a_character_the_policy_does_not_cover_is_never_decided(self):
        for left, right in (("AB_17", "AB17"), ("AB_17", "AB_17"), ("AB_17", "CD99"), ("AB\u201117", "AB17"), ("\u0410B17", "AB17"), ("AB\u200b17", "AB17")):
            with self.subTest(left=left, right=right):
                self.assertEqual(self.one(left, right), ("review", "unnamed-character"))
        # `unnamed: count` does not say that a separator sets two references apart; naming it in `keep` does
        self.assertEqual(self.one("AB_17", "AB17", unnamed="count"), ("review", "unnamed-difference"))
        self.assertEqual(self.one("AB_17", "AB17", unnamed="count", keep=["_"]), ("different", "counted-difference"))

    def test_empty_or_only_separators_goes_to_review(self):
        for left, right in (("", ""), ("", "AB1"), ("- -", "- -"), (" - ", "/"), ("#", "#")):
            with self.subTest(left=left, right=right):
                self.assertEqual(self.one(left, right, unnamed="count"), ("review", "empty"))

    def test_the_forms_of_a_character(self):
        composed, apart = "Ñ1", unicodedata.normalize("NFD", "Ñ1")
        wide = "\uff21\uff221"
        keep = ["ñ", "\u0303", "\uff21", "\uff22"]
        self.assertEqual(self.one(composed, apart, keep=keep, unicode=None), ("review", "unicode-form"))
        self.assertEqual(self.one(wide, "AB1", keep=keep, unicode=None), ("review", "unicode-form"))
        self.assertEqual(self.one(composed, apart, keep=keep), ("same", "ignored-difference"))
        self.assertEqual(self.one(wide, "AB1", keep=keep), ("different", "counted-difference"))
        self.assertEqual(self.one(wide, "AB1", unicode="NFKC"), ("same", "ignored-difference"))
        self.assertEqual(self.one(composed, apart, keep=keep, unicode="none"), ("different", "counted-difference"))

    def test_a_rule_names_each_character_as_it_writes_the_text(self):
        # NFC, NFKC and case rewrite the text: a name they would rewrite could never match it
        for change in ({"ignore": ["\u2011"], "unicode": "NFKC"}, {"ignore": ["\u0387"]}, {"keep": ["\u2011"], "unicode": "NFKC"},
                       {"keep": ["\u212b"]}, {"ignore": ["\u2026"], "unicode": "NFKC"}, {"ignore": ["case", "\u24b6"]},
                       {"ignore": ["case", "\u24d0"], "keep": ["\u24b6"]}):
            with self.subTest(change):
                (self.tmp / "policy.json").write_text(json.dumps({"rules": [{**BASE, **change}]}), "utf-8")
                code, out = self.tool("policy.json", "--pair", "A", "v1", "x", "x")
                self.assertEqual(code, 1)
                self.assertTrue(out.startswith("error: policy.json: rule 1 "), out)
        # Named as it is written, it reaches the other spellings of the text
        self.assertEqual(self.one("AB\u201117", "AB17", ignore=["\u2010"], unicode="NFKC"), ("same", "ignored-difference"))

    def test_another_form_does_not_bring_back_what_the_rule_ignores(self):
        wide = "\uff21B17"
        for name in ("\u2011", "\u2026"):
            with self.subTest(name):
                self.assertEqual(self.one(f"AB{name}17", wide, ignore=["case", name], unicode=None, unnamed="count"), ("review", "unicode-form"))
        self.assertEqual(self.one("AB\u201117", "AB17", unicode="none", unnamed="count", keep=["\u2011"]), ("different", "counted-difference"))

    def test_text_that_is_not_utf8_gets_an_answer(self):
        (self.tmp / "policy.json").write_text(json.dumps({"rules": [BASE]}), "utf-8")
        pair = ("--pair", "A", "v1", "AB\udcff17", "AB17")  # the byte 0xFF, as the system hands it over
        strict = {"PYTHONIOENCODING": "utf-8:strict"}  # as in most locales; C.UTF-8 would let the byte through
        code, out = self.tool("policy.json", *pair, env=strict)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("review unnamed-character: U+DCFF  "), out)
        code, out = self.tool("policy.json", *pair, "--json", env=strict)
        self.assertEqual((code, json.loads(out)["pairs"][0]["reason"]), (1, "unnamed-character"))
        # The name of the policy file is printed too
        (self.tmp / "p\udcff.json").write_text(json.dumps({"rules": [BASE]}), "utf-8")
        code, out = self.tool("p\udcff.json", *pair, *pair, env=strict)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("p\\udcff.json, sha256 "), out)

    def test_what_cannot_be_seen_is_not_decided_by_the_text_alone(self):
        keep = ["spaces", "/", "-"]
        for left, right in (("AB17 ", "AB17"), ("AB\u00a017", "AB 17")):
            self.assertEqual(self.one(left, right, ignore=[], keep=keep), ("review", "invisible-difference"))

    def test_a_long_id_takes_no_second_line(self):
        rules = [{**BASE, "id": "one\ntwo"}, {**BASE, "id": "other"}]
        (self.tmp / "policy.json").write_text(json.dumps({"rules": rules}), "utf-8")
        code, out = self.tool("policy.json", "--pair", "A", "v1", "x", "x")
        self.assertEqual((code, out.count("\n")), (1, 1), out)
        self.assertTrue(out.startswith("review rules-conflict: one<U+000A>two, other  "), out)

    def test_spaces_of_every_kind_are_ignored_together(self):
        for space in ("\u00a0", "\u2003", "\t"):
            with self.subTest(repr(space)):
                self.assertEqual(self.one(f"AB{space}17", "AB17"), ("same", "ignored-difference"))

    def test_case_does_not_join_two_forms_of_a_character(self):
        # Kelvin, angstrom, the fi ligature, the micro sign, the long s: case folding rewrites their form as well
        pairs = (("K\u212a7", "Kk7"), ("\u212b1", "\u00c51"), ("\ufb011", "fi1"), ("\u00b51", "\u03bc1"), ("\u017f1", "s1"))
        for left, right in pairs:
            for change in ({"unicode": None, "unnamed": "count"}, {"unicode": "none", "unnamed": "count"},
                           {"unicode": None, "keep": [c for c in left + right if not c.isascii() and c in "\u00b5\u03bc\u00c5"]}):
                with self.subTest(left=left, change=change):
                    self.assertEqual(self.one(left, right, **change), ("review", "unicode-form"))
        # Named, the form is no longer a reason to stop
        self.assertEqual(self.one("\ufb011", "FI1", unicode="NFKC"), ("same", "ignored-difference"))

    def test_no_two_forms_of_any_character_are_the_same_unless_the_rule_says_the_form(self):
        wrong = []
        for c in map(chr, range(0x80, sys.maxunicode + 1)):
            forms = {f: unicodedata.normalize(f, c) for f in ("NFC", "NFD", "NFKC", "NFKD")}
            for form, other in forms.items():
                if other == c:
                    continue
                left, right = f"1{c}", f"1{other}"
                said = [None, "none"]
                if unicodedata.normalize("NFC", c) != unicodedata.normalize("NFC", other):
                    said.append("NFC")  # only NFKC joins them
                wrong += [(f"U+{ord(c):04X}", form, uni) for uni in said
                          if judged(left, right, ignore=["case"], keep=[], unnamed="count", unicode=uni)[0] == "same"]
        self.assertEqual(wrong, [])

    def test_case_writes_one_character_for_one(self):
        for left, right in (("\u00df1", "ss1"), ("\u1fb31", "\u03b1\u03b91"), ("\u01f01", "J\u030c1")):
            with self.subTest(left=left):
                self.assertEqual(self.one(left, right, unicode=None, unnamed="count"), ("review", "unicode-form"))
        for left, right in (("\u1e9e1", "\u00df1"), ("\u03a31", "\u03c21"), ("\u24b61", "\u24d01"), ("\uff211", "\uff411"), ("\u00c91", "\u00e91")):
            with self.subTest(left=left):
                self.assertEqual(self.one(left, right, unicode=None, unnamed="count"), ("same", "ignored-difference"))

    def test_a_character_covered_through_case_has_the_same_form(self):
        # Naming the micro sign does not name the Greek letter mu, nor its capital
        self.assertEqual(self.one("\u039c1", "\u03bc1", keep=["\u00b5"], unicode=None), ("review", "unnamed-character"))
        self.assertEqual(self.one("\u039c1", "\u039c1", keep=["\u00b5"], unicode=None), ("review", "unnamed-character"))

    def test_case_does_not_turn_a_mark_into_a_letter(self):
        # U+0345, the iota written under a letter, folds to the letter iota
        for left, right, uni in (("1\u03b1\u0345", "1\u03b1\u03b9", None), ("1\u03b1\u0345", "1\u03b1\u03b9", "none"),
                                 ("\u0345A", "\u03b9A", "NFC"), ("\u0345A", "\u03b9A", "NFKC")):
            with self.subTest(left=left, unicode=uni):
                self.assertNotEqual(judged(left, right, ignore=["case"], keep=[], unnamed="count", unicode=uni)[0], "same")

    def test_case_joins_only_characters_that_stand_in_the_same_place(self):
        # Taken apart, so that what a composed character hides is compared too: a mark goes with a mark of its class
        def places(text):
            return [(unicodedata.category(x)[0] == "M", unicodedata.combining(x)) for x in text]

        wrong = []
        for c in map(chr, range(sys.maxunicode + 1)):
            for d in {c.casefold(), c.lower(), c.upper()} - {c}:
                left, right = (unicodedata.normalize("NFD", f"1{x}") for x in (c, d))
                if places(left) != places(right) and judged(left, right, ignore=["case"], keep=[], unnamed="count", unicode=None)[0] == "same":
                    wrong.append((f"U+{ord(c):04X}", ascii(d)))
        self.assertEqual(wrong, [])

    def test_the_order_of_a_pair_changes_nothing(self):
        pieces = ("1", "a", "A", "<", "=", "\u0338", "\u0301", "e", "-", " ", "0")
        texts = ["".join(p) for n in (1, 2) for p in itertools.product(pieces, repeat=n)]
        for uni in ("NFC", None):
            rule = {k: v for k, v in {**BASE, "unnamed": "count", "unicode": uni}.items() if v is not None}
            judge = lambda a, b: TOOL.judge([rule], "A", "v1", a, b, "2026-12-30")
            self.assertEqual([(a, b) for a, b in itertools.combinations(texts, 2) if judge(a, b) != judge(b, a)][:5], [], uni)

    def test_a_control_character_is_not_a_space(self):
        for control in "\x1c\x1d\x1e\x1f":
            with self.subTest(repr(control)):
                self.assertEqual(self.one(f"AB{control}17", "AB17"), ("review", "unnamed-character"))
                self.assertEqual(self.one(f"AB{control}17", "AB17", unnamed="count")[0], "review")

    def test_only_what_the_policy_names_makes_two_texts_the_same(self):
        for named, other in itertools.permutations(APART, 2):
            with self.subTest(named=named, unnamed=other):
                left, right = (f"{APART[named][i]}Z{APART[other][i]}" for i in (0, 1))
                if (named, other) == ("NFKC", "NFC"):  # NFKC does all NFC does
                    self.assertEqual(judged(left, right, **naming(named))[0], "same")
                    continue
                answer, reason = judged(left, right, **naming(named))
                self.assertNotEqual(answer, "same", reason)
                # A form is left unsaid only by a rule without `unicode`, so a rule that names NFC or NFKC does count it
                said = naming(named)["unicode"] is not None and other in ("NFC", "NFKC")
                if (named, other) == ("NFC", "NFKC"):  # full case folding opens the ligature too, so `case` has to be said
                    self.assertEqual((answer, reason), UNSAID)
                    answer, reason = judged(left, right, **{**naming(named), "keep": ["case"]})
                self.assertEqual((answer, reason), COUNTED if said else UNNAMED[other][0])
                self.assertEqual(judged(left, right, **naming(named, other))[0], "same")
        # And each alone, under a rule that names all the others
        for other in APART:
            with self.subTest(only_missing=other):
                rest = [n for n in APART if n != other and not (other == "NFC" and n == "NFKC")]
                answer, reason = judged(*APART[other], **naming(*rest))
                self.assertNotEqual(answer, "same", reason)
                # The sharp case: the rest names a form, so only a form still left out goes to review
                # (the ligature also with NFC said, because full case folding opens it)
                for unnamed, expected in zip(("count", "review"), UNNAMED[other]):
                    covered = {**naming(*rest), "unnamed": unnamed, "keep": ["\u00e9", "\u0301", "\ufb01"]}
                    self.assertEqual(judged(*APART[other], **covered), expected, unnamed)

    def test_case_the_rule_does_not_name_is_not_decided(self):
        for unnamed in ("count", "review"):
            for change, expected in (({"ignore": []}, ("review", "unnamed-difference")),
                                     ({"ignore": [], "keep": ["case"]}, ("different", "counted-difference")),
                                     ({"ignore": ["case"]}, ("same", "ignored-difference"))):
                with self.subTest(unnamed=unnamed, change=change):
                    self.assertEqual(self.one("ab17", "AB17", unnamed=unnamed, **{"keep": [], **change}), expected)
        # A rule cannot say both
        (self.tmp / "policy.json").write_text(json.dumps({"rules": [{**BASE, "keep": ["case"]}]}), "utf-8")
        self.assertEqual(self.tool("policy.json", "--pair", "A", "v1", "x", "x"),
                         (1, 'error: policy.json: rule 1 both ignores and keeps "case"\n'))

    def test_what_is_named_is_ignored_or_counted_and_what_is_not_goes_to_review(self):
        for what, (left, right) in APART.items():
            nothing = {"ignore": [], "keep": [], "leading_zeros": "count", "unnamed": "count", "unicode": None}
            with self.subTest(what, named="ignore"):
                self.assertEqual(judged(left, right, **{**naming(what), "keep": []}), ("same", "ignored-difference"))
            with self.subTest(what, named="keep"):
                self.assertEqual(judged(left, right, **{**nothing, **KEPT[what]}), COUNTED)
            if what != "leading zeros":
                with self.subTest(what, named="no"):
                    self.assertEqual(judged(left, right, **nothing), UNNAMED[what][0])

    def test_a_named_difference_decides_and_only_it_is_given_as_the_reason(self):
        answer, _, reason, about = TOOL.judge([{**BASE, "ignore": [], "keep": ["-"]}], "A", "v1", "ab-1", "AB1", "2026-12-30")
        self.assertEqual((answer, reason, about), ("different", "counted-difference", ["-"]))
        answer, _, reason, about = TOOL.judge([{**BASE, "ignore": [], "keep": [], "unnamed": "count"}], "A", "v1", "a-b 1", "AB1", "2026-12-30")
        self.assertEqual((answer, reason, about), ("review", "unnamed-difference", ["case", " ", "-"]))
        # Zeros that only an unnamed separator keeps apart
        self.assertEqual(judged("1-05", "15", ignore=[], keep=[], leading_zeros="ignore", unnamed="count"), ("review", "unnamed-difference"))

    def test_a_sign_that_has_a_case_is_still_a_sign(self):
        # Ⓐ is not a letter: taking case away writes it ⓐ, which is the same sign nobody named
        for change in ({"ignore": []}, {"ignore": ["case"]}, {"ignore": [], "keep": ["case"]}):
            with self.subTest(change):
                self.assertEqual(judged("\u24b61", "1", **{"keep": [], "unnamed": "count", **change}), ("review", "unnamed-difference"))

    def test_a_sign_that_a_form_rewrites_is_still_a_sign_nobody_named(self):
        # NFKC writes the acute accent \u00b4 as a space and a mark, and NFC writes some musical signs as a sign and marks.
        # Every sign of Unicode that a form rewrites without a letter or a digit is tried, so a new one is tried as well
        wrong, tried = [], {"NFC": 0, "NFKC": 0}
        for c in map(chr, range(sys.maxunicode + 1)):
            if unicodedata.category(c)[0] not in "PSZ":
                continue
            for uni in tried:
                wrote = unicodedata.normalize(uni, c)
                if wrote == c or any(x.isalnum() for x in wrote):  # with letters or digits, the texts do differ
                    continue
                tried[uni] += 1
                for ignore in ([], ["spaces"], ["case"], ["case", "spaces"]):
                    for left, right in ((f"AB{c}17", "AB17"), (f"A{c}1", "A1"), (f"A{c}B{c}1", "AB1"), (f"1{c}05", "105")):
                        if judged(left, right, ignore=ignore, keep=[], unnamed="count", unicode=uni)[0] == "different":
                            wrong.append((f"U+{ord(c):04X}", uni, ignore, left == f"AB{c}17"))
        self.assertGreater(min(tried.values()), 10)
        self.assertEqual((len(wrong), wrong[:5]), (0, []))

    def test_a_rewritten_sign_counts_once_the_rule_keeps_what_it_is_written_as(self):
        rule = {**BASE, "ignore": [], "keep": [], "unnamed": "count", "unicode": "NFKC"}
        answer, _, reason, about = TOOL.judge([rule], "A", "v1", "AB\u00b417", "AB17", "2026-12-30")
        self.assertEqual((answer, reason, about), ("review", "unnamed-difference", [" ", "\u0301"]))
        self.assertEqual(judged("AB\u00b417", "AB17", ignore=[], keep=["spaces", "\u0301"], unnamed="count", unicode="NFKC"), COUNTED)

    def test_taking_a_character_out_leaves_the_text_in_the_form_of_the_rule(self):
        # A separator between a letter and its mark: without it they are one character again, as on the other side
        for uni in ("NFC", "NFKC"):
            for sign, ignore in (("-", ["-"]), (" ", ["spaces"]), ("_", ["_"])):
                with self.subTest(unicode=uni, sign=sign):
                    left, right = f"A{sign}\u03031", "A\u03031"
                    self.assertEqual(judged(left, right, ignore=ignore, keep=[], unicode=uni, unnamed="count"), ("same", "ignored-difference"))
                    self.assertEqual(judged(left, right, ignore=[], keep=[], unicode=uni, unnamed="count")[0], "review")
        self.assertEqual(judged("A-\u03031", "\u00c31", ignore=["-"], keep=[], unicode=None, unnamed="count"), FORM)

    def test_a_text_with_one_more_unnamed_sign_is_never_different(self):
        # Wherever the sign stands, also before a mark that a form joins to it or writes twice
        pieces = ("1", "0", "e", "<", "\u0301", "\u0303", "\u0338")
        signs = (" ", "-", "\u00b4", "\u02dc", "\u1ffe", "\ufe65")
        texts = ["".join(p) for n in (1, 2, 3) for p in itertools.product(pieces, repeat=n)]
        wrong = []
        for uni, ignore, zeros in itertools.product(("NFC", "NFKC", None), ([], ["case", "spaces"]), ("count", "ignore")):
            for text in texts:
                for sign, at in itertools.product(signs, range(len(text) + 1)):
                    with_it = text[:at] + sign + text[at:]
                    if judged(text, with_it, ignore=ignore, keep=[], leading_zeros=zeros, unnamed="count", unicode=uni)[0] == "different":
                        wrong.append((ascii(text), ascii(with_it), uni, ignore, zeros))
        self.assertEqual((len(wrong), wrong[:5]), (0, []))

    def test_a_mark_on_an_unnamed_sign_goes_with_the_sign(self):
        for uni in ("NFC", "NFKC", None):
            for sign, mark in itertools.product(("-", "\u00a8", "\u1ffe", "\u2add"), ("\u0300", "\u0338", "\u0342")):
                with self.subTest(unicode=uni, sign=ascii(sign + mark)):
                    for left, right in (("e1", f"e{sign}{mark}1"), ("e1", f"{sign}{mark}e1")):
                        self.assertNotEqual(judged(left, right, ignore=[], keep=[], unnamed="count", unicode=uni)[0], "different")

    def test_a_sign_answers_the_same_composed_or_taken_apart(self):
        # Canonically equivalent texts, for every sign of Unicode that NFD takes apart
        wrong, tried = [], 0
        for c in map(chr, range(sys.maxunicode + 1)):
            apart = unicodedata.normalize("NFD", c)
            if apart == c or unicodedata.category(c)[0] not in "PSZ":
                continue
            tried += 1
            for uni in ("NFC", "NFKC"):
                said = [judged("AB1", f"AB{x}1", ignore=[], keep=[], unnamed="count", unicode=uni) for x in (c, apart)]
                if said[0] != said[1]:
                    wrong.append((f"U+{ord(c):04X}", uni, said))
        self.assertGreater(tried, 10)
        self.assertEqual((len(wrong), wrong[:3]), (0, []))

    def test_a_sign_written_with_letters_or_digits_differs_as_text(self):
        for sign in ("\u2122", "\u2105", "\u339d"):
            with self.subTest(ascii(sign)):
                self.assertEqual(judged(f"AB{sign}17", "AB17", ignore=[], keep=[], unnamed="count", unicode="NFKC")[0], "different")

    def test_the_reason_names_a_sign_as_it_was_given(self):
        rule = {**BASE, "ignore": [], "keep": ["/"], "unnamed": "count", "unicode": "NFKC"}
        answer, _, reason, about = TOOL.judge([rule], "A", "v1", "AB\u00b4/17", "AB17", "2026-12-30")
        self.assertEqual((answer, reason, about), ("different", "counted-difference", ["/"]))

    def test_an_unnamed_letter_or_mark_counts(self):
        # They are not separators: with `unnamed: count` they set two references apart, and the guide says so
        for left, right, uni in (("AB\u00f1", "AB", None), ("e\u03011", "e1", "none")):
            with self.subTest(left=left):
                self.assertEqual(judged(left, right, ignore=[], keep=[], unnamed="count", unicode=uni)[0], "different")
                self.assertEqual(judged(left, right, ignore=[], keep=[], unnamed="review", unicode=uni), NOT_COVERED)
        guide = (HERE / "README.md").read_text("utf-8")
        self.assertIn("A letter, a digit or a mark is not a separator: with `unnamed: count` it counts though the rule does not name it", guide)
        self.assertIn("A mark that follows a sign stands on that sign and goes with it", guide)

    def test_the_card_states_the_rule_of_what_may_make_two_texts_the_same(self):
        limits = json.loads((HERE / "capability.json").read_text("utf-8"))["limits"]
        self.assertIn("Answering same or different because of something the policy does not say: two texts that only another "
                      "form of a character, case, spaces or separators keep apart go to review unless the rule names it, in "
                      "`ignore`, in `keep` or in `unicode`", limits["prohibitions"])

    def test_the_guide_says_what_is_answered_when_the_rule_names_nothing(self):
        rows = {}
        for line in (HERE / "README.md").read_text("utf-8").splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if line.startswith("|") and cells[0] in ROWS:
                rows[cells[0]] = cells[1:]
        self.assertEqual(set(rows), set(ROWS))
        for what, (left, right, uni) in ROWS.items():
            said = [judged(left, right, ignore=[], keep=[], unnamed=u, unicode=uni) for u in ("count", "review")]
            with self.subTest(what):
                self.assertEqual(rows[what], [f"`{left}` `{right}`"] + [f"{a} `{r}`" for a, r in said])

    def test_the_outputs_in_the_guide_are_the_published_ones(self):
        guide = (HERE / "README.md").read_text("utf-8")
        published = [(HERE / name).read_text("utf-8") for name in
                     ("expected.txt", "sample/other-policy.txt", "sample/review.txt", "sample/broken-policy.txt", "sample/after.txt")]
        self.assertEqual(re.findall(r"^```text\n(.*?)^```$", guide, re.M | re.S), published)
        _, line = self.tool("policy.json", "--pair", "A", "v1", "ab-17", "AB17", cwd=HERE / "sample")
        self.assertIn(f"`{line.strip()}`", guide)

    def test_zeros_are_taken_off_after_what_is_ignored(self):
        self.assertEqual(self.one("1-02", "1-2", leading_zeros="ignore"), ("different", "text-differs"))
        self.assertEqual(self.one("1/02", "1/2", leading_zeros="ignore"), ("same", "ignored-difference"))

    def test_a_part_of_what_is_unnamed_is_enough_to_send_to_review(self):
        rule = {**BASE, "ignore": [], "keep": [], "leading_zeros": "ignore", "unnamed": "count"}
        # Without the space, the zero leads a number again; without the slash too, it does not
        for left, right in (("12/7", "12/0 7"), ("12/0 7", "12/7")):
            answer, _, reason, about = TOOL.judge([rule], "A", "v1", left, right, "2026-12-30")
            self.assertEqual((answer, reason, about), ("review", "unnamed-difference", [" "]))

    def test_zeros_after_an_unnamed_hyphen_are_leading_zeros(self):
        self.assertEqual(judged("1-02", "1-2", ignore=[], keep=[], leading_zeros="ignore", unnamed="count"), ("same", "ignored-difference"))
        guide = (HERE / "README.md").read_text("utf-8")
        self.assertIn("With `-` unnamed and `unnamed: count`, `1-02` and `1-2` are `same ignored-difference: leading zeros`", guide)

    def test_more_unnamed_things_than_it_tries_are_never_different(self):
        signs = "!#$%&*+,.:;=?"
        self.assertEqual(judged(f"1{signs}", "2", ignore=[], keep=[], unnamed="count"), ("review", "more-than-12-unnamed"))

    def edge(self, left, right):
        """The answer under a rule that names nothing, how many transformations it leaves unsaid and how many sets were tried."""
        rule = {**BASE, "ignore": [], "keep": [], "unnamed": "count"}
        del rule["unicode"]
        unsaid = len(TOOL.transformations(TOOL.unsaid(left, right, rule), set(), None))
        tried, real = [], TOOL.alike
        TOOL.alike = lambda *a: tried.append(1) or real(*a)
        try:
            answer, _, reason, about = TOOL.judge([rule], "A", "v1", left, right, "2026-12-30")
        finally:
            TOOL.alike = real
        return (answer, reason), about, unsaid, len(tried)

    def test_with_12_unnamed_things_every_set_is_tried(self):
        signs = list('!#$%&*+,.:')  # and case and the form of the characters: 12
        text = "1" + "".join(signs)
        # No set makes them equal: all 4095 are tried before they are different
        said, _, unsaid, tried = self.edge(text, "2" + text[1:])
        self.assertEqual((said[0], unsaid, tried), ("different", 12, 4095))
        # Only the largest set of signs makes them equal, and it is found
        said, about, unsaid, _ = self.edge(text, "1")
        self.assertEqual((said, about, unsaid), (("review", "unnamed-difference"), signs, 12))

    def test_with_13_unnamed_things_the_answer_is_review_and_nothing_is_tried(self):
        text = "1" + "!#$%&*+,.:;"
        # Without the limit: one sign or all of them would make the first two pairs equal, and nothing the third
        for other in (text[:-1], "1", "2" + text[1:]):
            with self.subTest(other):
                for left, right in ((text, other), (other, text)):
                    said, about, unsaid, tried = self.edge(left, right)
                    self.assertEqual((said, unsaid, tried), (("review", "more-than-12-unnamed"), 13, 0))
                    self.assertEqual(len(about), 13)
                most = TOOL.MOST
                TOOL.MOST = 13
                try:
                    said = self.edge(text, other)[0]
                finally:
                    TOOL.MOST = most
                self.assertEqual(said[0], "different" if other[0] == "2" else "review")
        # Nothing is left to try when what the rule names already makes them equal: the limit is not reached
        self.assertEqual(self.edge(text, text)[::3], (("same", "identical"), 0))
        self.assertEqual(judged(text, text.replace("1", "1 "), ignore=["spaces"], keep=[], unnamed="count"), ("same", "ignored-difference"))

    def test_the_card_and_the_guide_state_the_limit_and_who_accepted_it(self):
        limits = " ".join(json.loads((HERE / "capability.json").read_text("utf-8"))["limits"]["prohibitions"])
        guide = (HERE / "README.md").read_text("utf-8")
        for text in (limits, guide):
            for said in (f"more than {TOOL.MOST}", f"`more-than-{TOOL.MOST}-unnamed`", "doubles", "accepted by the maintainer on 1 January 2027"):
                self.assertIn(said, text)

    def test_a_sign_and_the_marks_on_it_are_taken_out_of_the_text_as_given(self):
        # U+0344 writes itself as two marks, one of them kept: only taking it with the hyphen makes them equal
        said = judged("\u00e9", "-\u0344\u00e9", ignore=[], keep=["case", "spaces", "\u0301"], unnamed="count")
        self.assertEqual(said, UNSAID)

    def test_a_sign_alone_is_taken_out_of_the_text_as_given(self):
        # NFKC writes the acute accent as a space and a mark: only taking it out before leaves the mark after it for the e
        said = judged("\u00e9", "e\u00b4\u0301", ignore=[], keep=["case", "\u0301"], unnamed="count", unicode="NFKC")
        self.assertEqual(said, UNSAID)

    def test_another_form_is_looked_for_once_a_sign_is_out_of_the_text_as_given(self):
        # The ligature is another form of fi, behind a sign that NFKC would rewrite before it could be taken out
        said = judged("\ufb01", "\u00b4\u0338fi", ignore=["case"], keep=[], unnamed="count", unicode=None)
        self.assertEqual(said, UNSAID)

    def test_the_spaces_are_one_transformation_as_a_rule_names_them(self):
        # Taking only the no-break space would make them equal, and no rule can say that: it names all spaces or none
        left, right = "12 7", "12 0\u00a07"
        self.assertEqual(judged(left, right, ignore=[], keep=[], leading_zeros="ignore", unnamed="count")[0], "different")

    def test_folded_text_is_written_in_the_form_of_the_rule_again(self):
        # Case folding takes ǰ apart: unless NFC puts it together again, ignoring the caron would leave a plain j
        self.assertEqual(self.one("\u01f01", "j1", ignore=["case", "\u030c"], unnamed="count")[0], "different")

    def test_what_cannot_be_seen_in_a_reference_is_written_out(self):
        (self.tmp / "policy.json").write_text(json.dumps({"rules": [BASE]}), "utf-8")
        code, out = self.tool("policy.json", "--pair", "A", "v1", "AB\u200b17", "AB\n17", "--pair", "A", "v1", "x", "x")
        self.assertEqual(code, 1)
        self.assertIn("A/v1  “AB<U+200B>17” “AB<U+000A>17”  review ", out)

    def test_the_date_of_a_run_is_a_date(self):
        (self.tmp / "policy.json").write_text(json.dumps({"rules": [BASE]}), "utf-8")
        for today in ("30/12/2026", "20261230", "2026-13-01", "soon"):
            with self.subTest(today):
                code, out = self.tool("policy.json", "--pair", "A", "v1", "x", "x", "--today", today)
                self.assertEqual((code, out), (1, "error: --today takes a date as 2026-12-30\n"))

    def test_zeros_count_unless_the_policy_says_so(self):
        self.assertEqual(self.one("AB-0017", "AB17"), ("different", "counted-difference"))
        for left, right, answer in (("AB-0017", "AB17", "same"), ("AB-100", "AB-10", "different"), ("0", "000", "same")):
            self.assertEqual(self.one(left, right, leading_zeros="ignore")[0], answer)

    def test_a_rule_that_cannot_be_used_sends_to_review(self):
        self.assertEqual(self.one("x1", "x1", origin="C"), ("review", "no-rule"))
        self.assertEqual(self.one("x1", "x1", state="withdrawn"), ("review", "rule-not-in-force"))
        self.assertEqual(self.one("x1", "x1", rules=[BASE, BASE]), ("review", "rules-conflict"))
        self.assertEqual(self.one("x1", "x1", review_by="2026-12-29"), ("review", "rule-expired"))
        self.assertEqual(self.one("x1", "x1", review_by="2026-12-30"), ("same", "identical"))

    def test_it_counts_each_way_of_being_wrong(self):
        (self.tmp / "pairs.csv").write_text("origin,format,left,right,expected\nA,v1,AB-17,AB17,different\nA,v1,AB17,AB017,same\n"
                                            "B,v1,AB,AB,same\nA,v1,AB1,AB2,review\nA,v1,ab,AB,same\n", "utf-8")
        code, out = self.run_json([BASE], "pairs.csv")
        self.assertEqual(code, 1)
        self.assertEqual(out["expected"], {"right": 1, "of": 5, "wrong joins": 1, "wrong splits": 1, "reviews missed": 1, "reviews not needed": 1})
        self.assertEqual(len(out["policy"]["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
