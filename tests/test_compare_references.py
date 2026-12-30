"""compare-references: the rule of each origin decides, what has no rule in force goes to review, and the counts are right."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "capabilities/data/engineering/compare-references"
RULES = [{"id": "A-v1", "origin": "A", "format": "v1", "ignore": ["case", "spaces", "-"], "state": "in force", "review_by": "2027-06-30"},
         {"id": "B-v1", "origin": "B", "format": "v1", "ignore": [], "state": "in force"},
         {"id": "A-v2", "origin": "A", "format": "v2", "ignore": ["case"], "state": "proposed"}]


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)

    def run_tool(self, rules, *pairs, today="2026-12-30", more=(), wants=0):
        (self.tmp / "policy.json").write_text(json.dumps({"rules": rules}), "utf-8")
        args = [a for p in pairs for a in ("--pair", *p)]
        done = subprocess.run([sys.executable, str(HERE / "tool.py"), "policy.json", *args, "--today", today, "--json", *more],
                              cwd=self.tmp, capture_output=True, encoding="utf-8", env={"PATH": os.environ["PATH"], "LC_ALL": "C.UTF-8"})
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.returncode, wants, done.stdout + done.stderr)
        return json.loads(done.stdout)

    def answers(self, rules, *pairs, **kw):
        return [(p["answer"], p["why"]) for p in self.run_tool(rules, *pairs, **kw)["pairs"]]

    def test_the_cases_of_the_first_trial(self):
        got = self.answers(RULES, ("A", "v1", "ab-001 7", "AB0017"), ("A", "v1", "AB-0017", "AB-17"), ("B", "v1", "AB-0017", "AB0017"), ("A", "v2", "AB-0017", "AB0017"))
        self.assertEqual([a for a, _ in got], ["same", "different", "different", "review"])
        self.assertIn("leading zeros", got[1][1])
        self.assertIn("“-”, which counts in B/v1", got[2][1])

    def test_a_withdrawn_rule_is_not_used_and_the_other_origins_go_on(self):
        gone = [{**r, "state": "withdrawn"} if r["id"] == "A-v1" else r for r in RULES]
        got = self.answers(gone, ("A", "v1", "ab-001 7", "AB0017"), ("B", "v1", "AB-0017", "AB0017"))
        self.assertEqual(got[0], ("review", "the rule for A/v1 is withdrawn, not in force"))
        self.assertEqual(got[1][0], "different")

    def test_what_cannot_be_checked_goes_to_review(self):
        pair = ("A", "v1", "AB-0017", "ab0017")
        self.assertEqual(self.answers(RULES, pair)[0][0], "same")
        self.assertIn("reviewed by 2027-06-30", self.answers(RULES, pair, today="2027-07-01")[0][1])
        self.assertIn("2 rules in force", self.answers(RULES + [{**RULES[0], "id": "A-v1-copy"}], pair)[0][1])
        self.assertEqual(self.answers(RULES, ("C", "v1", "x", "x"))[0], ("review", "no rule for C/v1"))
        self.assertIn("with no state", self.answers([{k: v for k, v in RULES[1].items() if k != "state"}], ("B", "v1", "x", "x"))[0][1])

    def test_what_looks_the_same_is_not_decided_by_the_text_alone(self):
        got = self.answers(RULES, ("B", "v1", "AB0017 ", "AB0017"), ("B", "v1", "AB\u200b0017", "AB0017"), ("B", "v1", "AB\u00a017", "AB 17"), ("A", "v1", "AB\u20110017", "AB0017"))
        self.assertEqual([a for a, _ in got], ["review"] * 4)
        self.assertIn("U+200B", got[1][1])
        self.assertIn("U+00A0", got[2][1])
        self.assertIn("U+2011", got[3][1])
        # A space of another kind is still a space where spaces do not count
        self.assertEqual(self.answers(RULES, ("A", "v1", "AB\u00a00017", "AB0017"))[0][0], "same")

    def test_zeros_count_unless_the_rule_says_so(self):
        loose = [{"origin": "Z", "format": "1", "ignore": ["leading zeros", "-"], "state": "in force"}]
        self.assertEqual([a for a, _ in self.answers(loose, ("Z", "1", "AB-0017", "AB17"), ("Z", "1", "AB-100", "AB-10"), ("Z", "1", "0", "000"))], ["same", "different", "same"])

    def test_it_counts_each_way_of_being_wrong(self):
        (self.tmp / "pairs.csv").write_text("origin,format,left,right,expected\nA,v1,AB-17,AB17,different\nA,v1,AB17,AB017,same\nA,v2,AB,AB,same\nB,v1,AB1,AB2,review\nA,v1,ab,AB,same\n", "utf-8")
        out = self.run_tool(RULES, more=["pairs.csv"], wants=1)
        self.assertEqual(out["expected"], {"right": 1, "of": 5, "wrong joins": 1, "wrong splits": 1, "reviews missed": 1, "reviews not needed": 1})
        self.assertEqual(len(out["policy"]["sha256"]), 64)

    def test_a_policy_it_cannot_read_stops_it(self):
        for rules, text in (([{"origin": "A"}], "needs an origin and a format"), ([{"origin": "A", "format": "1", "ignore": ["dashes"]}], "cannot leave aside")):
            (self.tmp / "policy.json").write_text(json.dumps({"rules": rules}), "utf-8")
            done = subprocess.run([sys.executable, str(HERE / "tool.py"), "policy.json", "--pair", "A", "1", "x", "y"], cwd=self.tmp, capture_output=True, encoding="utf-8")
            self.assertEqual(done.returncode, 1)
            self.assertIn(text, done.stderr)


if __name__ == "__main__":
    unittest.main()
