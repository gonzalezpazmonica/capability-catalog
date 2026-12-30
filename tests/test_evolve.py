import hashlib, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, evolve as e

FIX = dict(intention="fix the payments bug", jobs=["debug intermittent error"], pick=["debug-root-cause"], done_when="the case passes")
SLIDES = dict(jobs=["make a slide deck for the board"], pick=["make-presentations"])


def tree(folder):
    return {str(p.relative_to(folder)): (p.lstat().st_mode, p.lstat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "")
            for p in sorted(folder.rglob("*"))}


class Evolve(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.project = self.tmp / "my project"
        self.project.mkdir()
        m = mock.patch.object(e, "HOME", self.tmp / "data/evolution")
        m.start()
        self.addCleanup(m.stop)

    def go(self, **k):
        return e.evolve(project=self.project, **{**FIX, **k})

    def active(self):
        return [a["id"] for a in e.current(self.project)["active"]]

    def test_moves_from_one_state_to_another(self):
        first = self.go()
        self.assertIn("State 0 -> 1", first)
        self.assertIn("load --brief debug-root-cause", first)
        self.assertLess(len(first), 1600)
        second = self.go(intention="show the results", **SLIDES)
        self.assertIn("Stop following: debug-root-cause", second)
        self.assertEqual(self.active(), ["make-presentations"])
        self.assertIn("already serves", self.go(intention="show the results", **SLIDES))

    def test_add_keeps_what_is_active(self):
        self.go()
        self.go(intention="", add=True, **SLIDES)
        self.assertEqual(self.active(), ["debug-root-cause", "make-presentations"])
        st = e.current(self.project)
        self.assertEqual((st["intention"], st["done_when"]), (FIX["intention"], FIX["done_when"]))

    def test_never_touches_the_project(self):
        git = lambda *a: subprocess.run(["git", "-C", str(self.project), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True)
        git("init", "-q")
        for n, t in {"package.json": "{}", "AGENTS.md": "mine", "data.db": "precious", "src/a.py": "x = 1"}.items():
            (self.project / n).parent.mkdir(exist_ok=True)
            (self.project / n).write_text(t)
        git("add", "."), git("commit", "-qm", "x")
        (self.project / "src/a.py").write_text("x = 2  # not saved in git yet")
        before = tree(self.project)
        self.go(), self.go(intention="other", jobs=["review a pull request"], pick=[]), e.loaded("review-code", self.project)
        e.check(self.project), e.outcome("fail", "test", self.project), e.undo(self.project), e.myself(project=self.project)
        self.go(dry=True), e.forget("project", self.project), e.forget("all", self.project)
        self.assertEqual(tree(self.project), before)

    def test_refuses_to_write_elsewhere(self):
        for p in (self.project / "x", e.HOME / "../../x", Path("/tmp/x"), e.HOME):
            with self.assertRaisesRegex(c.Failure, "only writes"):
                e.own(p)
        e.HOME.mkdir(parents=True)
        (e.HOME / "link").symlink_to(self.project)
        with self.assertRaisesRegex(c.Failure, "only writes"):
            e.save(e.HOME / "link/x.json", {})

    def test_undo(self):
        self.go(), self.go(intention="show the results", **SLIDES)
        self.assertIn("Follow again: debug-root-cause", e.undo(self.project))
        self.assertEqual(self.active(), ["debug-root-cause"])
        e.undo(self.project)
        self.assertEqual(self.active(), [])
        with self.assertRaisesRegex(c.Failure, "no previous"):
            e.undo(self.project)

    def test_plan_changes_nothing(self):
        self.assertIn("nothing has changed", self.go(dry=True))
        self.assertFalse(e.HOME.exists())

    def test_respects_the_budget(self):
        text = self.go(jobs=["debug intermittent error", "make a slide deck for the board"], pick=["debug-root-cause", "make-presentations"], budget=800)
        self.assertEqual(self.active(), ["debug-root-cause"])
        self.assertIn("Does not fit now: make-presentations", text)
        with self.assertRaisesRegex(c.Failure, "saturate"):
            self.go(jobs=[f"job {n}" for n in range(5)], pick=[])

    def test_says_when_nothing_fits(self):
        text = self.go(jobs=["zxqv wkjh"], pick=[])
        self.assertEqual(self.active(), [])
        self.assertIn("? ", text)
        self.assertIn("zxqv wkjh", e.gaps())

    def test_the_program_finds_and_the_model_chooses(self):
        """Certain ones enter alone. The rest is shown, a line per candidate, and chosen with a number and a letter."""
        text = self.go(jobs=["review a pull request", "write regression tests"], pick=[])
        self.assertEqual(self.active(), ["review-code"])
        line = next(x for x in text.split("\n") if " test-first (" in x)
        self.assertRegex(line, r"^   1[a-d] test-first \(~\d+.*\): \S")
        self.go(intention="", jobs=[], add=True, pick=[line.split()[0]])
        self.assertEqual(self.active(), ["review-code", "test-first"])
        self.assertEqual(e.current(self.project)["gaps"], [])
        with self.assertRaisesRegex(c.Failure, "no such candidate"):
            self.go(intention="", jobs=[], add=True, pick=["7a"])

    def test_the_right_one_is_in_sight(self):
        """Over goals with several jobs, with the count that tests/measure_evolve.py makes over every labelled case. A
        floor, not a goal."""
        sys.path.insert(0, str(ROOT / "tests"))
        import measure_evolve as m
        r = m.count(m.goals())
        self.assertGreaterEqual(r["seen"] / r["n"], .8)
        self.assertGreaterEqual(r["right"] / max(r["alone"], 1), .85)
        self.assertIn("python tests/measure_evolve.py", (ROOT / "docs/evolve.md").read_text("utf-8"))

    def test_a_right_one_in_sight_over_jobs_judged_blind(self):
        """Grades by a judge that did not know where each method came from: 2 serves, 1 helps in part, 0 does not. What
        nobody has judged does not count as right. A floor, not a goal."""
        seen = 0
        for g in json.loads((ROOT / "tests/data/jobs.json").read_text("utf-8")):
            for j in g["jobs"]:
                options, *_ = e.slate(j["job"], set(), {}, field=c.fields(j["field"]))
                seen += any(j["grades"].get(x["id"]) == 2 for x in options)
        self.assertGreaterEqual(seen, 21)

    def test_what_nobody_covers_can_be_learned(self):
        """It offers the way to learn, and does not take it by itself."""
        out = self.go(intention="control a kiln", jobs=["engineering: operate the Zorblax 9000 kiln controller"], pick=[])
        self.assertIn("load --brief learn-a-missing-capability", out)
        self.assertEqual(self.active(), [])
        self.assertNotIn("learn-a-missing-capability", self.go())

    def test_a_method_and_its_tool_take_one_place(self):
        """The method in sight names its tool, and the place it leaves goes to something else."""
        options, *_ = e.slate("food labelling and allergens", set(), {})
        ids = [x["id"] for x in options]
        self.assertEqual(ids[0], "label-a-food-product")
        self.assertNotIn("calculate-nutrition-label", ids)
        self.assertIn("with the tool calculate-nutrition-label", e.card(ids[0], {}))

    def test_a_job_can_say_its_field(self):
        self.assertEqual(e.placed("education, health: write a care plan"), (("education", "health"), "write a care plan"))
        self.assertEqual(e.placed("fix this: it fails"), ((), "fix this: it fails"))
        law = lambda field: sum(x["domain"] == "law" for x in e.slate("write the letter", set(), {}, field=field)[0])
        self.assertGreater(law(("law",)), law(()))
        with self.assertRaisesRegex(c.Failure, "no field"):
            c.fields("cookery")

    def test_only_verified_failures_lower(self):
        """It is no longer decided alone, and it says so. It stays in sight: the one who chooses knows more."""
        job, usual = "review a pull request", "review-code"
        sure = lambda: e.slate(job, set(), e.experience())[1]
        self.assertTrue(sure())
        for witness, times in (("agent", 5), ("test", 3)):
            for n in range(times):
                self.go(intention=f"{witness} {n}", jobs=[job], pick=[usual])
                e.loaded(usual, self.project)
                e.outcome("fail", witness, self.project)
            if witness == "agent":
                self.assertEqual(e.experience(), {})
                self.assertTrue(sure())
        self.assertFalse(sure())
        self.assertRegex(self.go(jobs=[job], pick=[]), r"1a review-code \(.*has failed here before")
        e.forget("experience")
        self.assertTrue(sure())

    def test_what_serves_one_product_gives_way(self):
        tied = "tanstack-ai-debug-logging"
        self.assertTrue(c.foreign(tied, "debug intermittent error"))
        self.assertFalse(c.foreign(tied, "debug logging in TanStack AI"))
        self.assertIn(tied, [x["id"] for x in c.search("debug logging in TanStack AI", limit=3)])
        self.assertFalse(any(i.startswith(("media-", "privacy-", "practice-")) for i in c.products()))

    def test_a_narrow_trade_gives_way(self):
        """Hundreds of methods for whoever structures funds also speak of revenue: they wait to be asked for."""
        fund = next(i for i, x in c.index().items() if x["subdomain"] == "investment")
        self.assertTrue(c.foreign(fund, "decompose a revenue drop by channel"))
        self.assertFalse(c.foreign(fund, "compare two investment funds"))
        self.assertFalse(c.foreign("review-code", "decompose a revenue drop by channel"))

    def test_success_gives_nothing(self):
        job = "debug intermittent error"
        self.assertEqual(e.slate(job, set(), {"debug-root-cause": {"ok": 1000, "fail": 0}}), e.slate(job, set(), {}))
        remote = next(x for x in c.index().values() if x.get("remote"))
        with mock.patch.object(c, "confirmed", lambda *a: False):
            e.save(e.HOME / "experience.json", {remote["id"]: {"ok": 1000, "fail": 0}})
            self.assertFalse(e.ready(remote))

    def test_outcome_needs_something_loaded_and_counts_once(self):
        self.go()
        with self.assertRaisesRegex(c.Failure, "nothing active was loaded"):
            e.outcome("ok", "person", self.project)
        self.assertIn("never loaded", e.check(self.project))
        e.loaded("debug-root-cause", self.project)
        self.assertIn("Never:", e.check(self.project))
        e.outcome("ok", "person", self.project)
        with self.assertRaisesRegex(c.Failure, "already noted"):
            e.outcome("ok", "person", self.project)

    def small(self):
        """A catalogue of one Capability, to change it at will."""
        card = {"limits": {"stop_conditions": ["the rate is not published"], "prohibitions": ["inventing a rate", "rounding before the end", "paying"]}, "family": {"outputs": ["the sheet", "its sources", "what is missing"]}}
        cap = {"id": "demo", "name": "demo", "version": "1.0.0", "kind": "skill", "status": "active", "license": "MIT", "purpose": "Works out a rate.", "entry": "SKILL.md", "path": "capabilities/demo",
               "entries": ["LICENSE", "README.md", "SKILL.md", "rates.csv", "scripts/rate.py"], "requirements": [], "effects": [], "exclusions": [], "related": [], "domain": "law", "subdomain": "tax"}
        for f in cap["entries"]:
            self.write(f, f"text of {f}\n")
        self.write("capability.json", json.dumps(card))
        for k, v in {"ROOT": self.tmp / "catalogue", "index": lambda: {"demo": cap}}.items():
            m = mock.patch.object(c, k, v)
            m.start()
            self.addCleanup(m.stop)
        return cap, card

    def write(self, f, text):
        p = self.tmp / "catalogue/capabilities/demo" / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, "utf-8")

    def use(self, **k):
        self.go(jobs=[], pick=["demo"], **k)
        e.loaded("demo", self.project)

    def test_a_change_in_anything_it_uses_is_noticed(self):
        """The method is not only its text: a program, a table or a limit also changes what was followed."""
        cap, card = self.small()
        self.use()
        self.assertIn("demo must leave: the sheet; its sources; what is missing. Stop", e.check(self.project))
        self.assertIn("Never: inventing a rate; rounding before the end; paying", e.check(self.project))
        for f, text in (("README.md", "for people"), ("LICENSE", "MIT, 2027")):
            self.write(f, text)
        cap["related"], cap["tags"] = ["other"], ["rates"]
        self.assertIn("must leave", e.check(self.project))  # what does not reach whoever follows it changes nothing
        for f, text, said in (("scripts/rate.py", "print(1)", "a file it brings changed"), ("rates.csv", "21", "a file it brings changed"), ("SKILL.md", "another", "its text changed"),
                              ("capability.json", json.dumps({**card, "limits": {**card["limits"], "stop_conditions": ["always"]}}), "its limits or its requirements changed")):
            self.write(f, text)
            self.assertIn(f"- demo: {said} since you loaded it. Load it again.", e.check(self.project), f)
            e.loaded("demo", self.project)  # and once it is read again, it is the edition of now
            self.assertIn("must leave", e.check(self.project), f)
        # A state kept before the files and the terms were noted says only what it knows.
        st = e.current(self.project)
        for k in ("files", "terms"):
            del st["active"][0][k]
        e.save(e.folder(self.project) / "state.json", st)
        self.write("rates.csv", "10")
        self.assertIn("must leave", e.check(self.project))

    def test_a_failure_is_of_the_method_that_led_to_it(self):
        both = lambda **k: (self.go(jobs=[], pick=["debug-root-cause", "review-code"], **k), [e.loaded(i, self.project) for i in ("debug-root-cause", "review-code")])
        both()
        with self.assertRaisesRegex(c.Failure, "which one led to it.*debug-root-cause, review-code.*blocked"):
            e.outcome("fail", "test", self.project)
        with self.assertRaisesRegex(c.Failure, "make-presentations: not active or never loaded"):
            e.outcome("fail", "test", self.project, ["make-presentations"])
        self.assertIn("Noted (test: fail) for review-code.", e.outcome("fail", "test", self.project, ["review-code"]))
        with self.assertRaisesRegex(c.Failure, "already noted"):
            e.outcome("fail", "person", self.project, ["review-code"])
        self.go(intention="", add=True, **SLIDES)  # going on with the same work does not count the same outcome twice
        self.assertIn("for debug-root-cause.", e.outcome("ok", "test", self.project))
        self.assertEqual({i: (x["ok"], x["fail"]) for i, x in e.experience().items()}, {"review-code": (0, 1), "debug-root-cause": (1, 0)})
        both(intention="another day")
        self.assertIn("Nothing is noted against debug-root-cause, review-code: it could not be tried", e.outcome("blocked", "agent", self.project))
        self.assertEqual({i: (x["ok"], x["fail"]) for i, x in e.experience().items()}, {"review-code": (0, 1), "debug-root-cause": (1, 0)})
        self.assertIn("Noted (person: ok)", e.outcome("ok", "person", self.project))  # what was stopped can still go well, or badly, later

    def test_what_an_edition_did_is_not_a_verdict_on_the_next(self):
        """Nor is it forgotten: it is said until the new one works."""
        self.small()
        told = lambda: e.doubtful("demo", e.experience())
        def goes(result, times=1):
            for n in range(times):
                self.use(intention=f"{result} {len(told())} {e.current(self.project)['revision']} {n}")
                e.outcome(result, "test", self.project)
        goes("fail", 3)
        self.assertEqual(told(), "has failed here before")
        self.write("rates.csv", "corrected")
        self.assertEqual(told(), "an earlier edition failed here")
        self.assertIn("an earlier edition failed here", e.card("demo", e.experience()))
        self.write("rates.csv", "corrected again")  # another number does not clean the record
        goes("fail")
        self.assertEqual(told(), "an earlier edition failed here")
        goes("ok")
        self.assertEqual(told(), "")
        e.save(e.HOME / "experience.json", {"demo": {"ok": 0, "fail": 3}})  # kept before the editions were
        self.assertEqual(told(), "has failed here before")

    def test_check_names_where_a_method_of_others_says_how_it_ends(self):
        self.go(jobs=[], pick=["savia-skill-spec-driven-development"])
        e.loaded("savia-skill-spec-driven-development", self.project)
        text = "# A\n\n## Steps\n\nDo it.\n\n```\n## Checklist of the example\n```\n\n## Quality checklist\n\n- [ ] Sources\n\n## Output format\n\nA table.\n"
        with mock.patch.object(c, "body", lambda t: text):
            self.assertIn("go back to its own closing checks: “Quality checklist”; “Output format”.", e.check(self.project))
        long = "# A\n\n" + "\n\n".join(f"## {t}\n\n{'word ' * 6000}" for t in ("Steps", "Text completion", "Verification", "More"))
        with mock.patch.object(c, "body", lambda t: long):
            self.assertIn("closing checks: “Verification” (`load --brief savia-skill-spec-driven-development --part 3`).", e.check(self.project))
        with mock.patch.object(c, "body", lambda t: "Just do it."):
            self.assertIn("go back to its own closing checks.", e.check(self.project))

    def test_what_is_cut_is_said(self):
        self.small()[0]["effects"] = [f"Touches {n}." for n in range(6)]
        self.assertIn("Touches 0. Touches 1. Touches 2. Touches 3. And 2 more, said when each one is loaded.", self.go(jobs=[], pick=["demo"]))

    def test_an_unconfirmed_source_is_marked(self):
        with mock.patch.object(c, "confirmed", lambda *a: False):
            self.assertRegex(self.go(jobs=["integrate Stripe payments"], pick=[]), r"stripe-\S+ \(.*unconfirmed source")

    def test_damaged_state_does_not_break_it(self):
        self.go()
        f = e.folder(self.project)
        for text in ("{", "[]", '"x"', ""):
            (f / "state.json").write_text(text)
            self.assertEqual(self.active(), [])
        self.assertIn("State 0 -> 1", self.go())

    def test_private_files(self):
        if os.name == "posix":
            self.go()
            self.assertEqual({oct(p.stat().st_mode & 0o777) for p in e.HOME.rglob("*.json")}, {"0o600"})

    def test_each_project_has_its_state(self):
        self.go()
        other = self.tmp / "other"
        other.mkdir()
        self.assertEqual(e.current(other)["active"], [])

    def test_portrait_matches_the_code(self):
        self.assertEqual(e.drift(), [])
        with mock.patch.dict(e.ANATOMY["organs"]["will"], uses=[]):
            self.assertTrue(any("does not say so" in x for x in e.drift()))
        with mock.patch.dict(e.ANATOMY["organs"]["senses"], commands=["fly"]):
            self.assertIn("command fly does not exist", e.drift())

    def test_self(self):
        text = e.myself(project=self.project)
        self.assertLess(len(text), 1400)
        self.assertIn("I cannot see", text)
        self.assertIn("Promises", e.myself("will"))
        with self.assertRaises(c.Failure):
            e.myself("soul")

    def test_from_the_client(self):
        env = {**os.environ, "CAPABILITY_DATA": str(self.tmp / "d")}
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), *a], cwd=self.project, env=env, capture_output=True, text=True)
        self.assertIn("State 0 -> 1", run("evolve", "fix a bug", "--job", "software: debug intermittent error", "--pick", "debug-root-cause").stdout)
        self.assertNotIn("(not loaded)", (run("load", "--brief", "debug-root-cause"), run("self"))[1].stdout)
        self.assertIn("Noted (test: fail) for debug-root-cause.", run("evolve", "--outcome", "fail", "--of", "debug-root-cause", "--witness", "test").stdout)
        self.assertEqual(run("evolve").returncode, 1)
        ask = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "evolve", "arguments": {"action": "check"}}})
        r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "mcp"], cwd=self.project, env=env, input=ask + "\n", capture_output=True, text=True)
        self.assertIn("must leave", r.stdout)
        self.assertEqual(list(self.project.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
