"""compare-references: the policy that is given decides, what it does not cover goes to review, and the published cases hold."""
import json, os, subprocess, sys, tempfile, unicodedata, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "capabilities/data/engineering/compare-references"
BASE = {"origin": "A", "format": "v1", "ignore": ["case", "spaces", "-"], "keep": ["/"], "leading_zeros": "count",
        "unnamed": "review", "unicode": "NFC", "state": "in force"}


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
               {**BASE, "review_by": 2027}, {**BASE, "origin": ""}, "a rule"]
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
        # The policy may instead say that what it does not name counts
        self.assertEqual(self.one("AB_17", "AB17", unnamed="count"), ("different", "counted-difference"))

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
        self.assertEqual(self.one("AB\u201117", "AB17", unicode="none", unnamed="count"), ("different", "counted-difference"))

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

    def test_zeros_are_taken_off_after_what_is_ignored(self):
        self.assertEqual(self.one("1-02", "1-2", leading_zeros="ignore"), ("different", "text-differs"))
        self.assertEqual(self.one("1/02", "1/2", leading_zeros="ignore"), ("same", "ignored-difference"))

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
