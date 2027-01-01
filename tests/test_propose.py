import ast, datetime, os, subprocess, sys, tempfile, unittest, urllib.parse
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities as c, propose as p

UNSERVED = "tune the quilled plectra of a harpsichord"
NOBODY = ([], False, "nothing close")


def link(text):
    return text.strip().splitlines()[-1]


def fields(text):
    return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(link(text)).query))


class Propose(unittest.TestCase):
    def test_it_writes_and_sends_nothing(self):
        # Nothing in the module can open a connection, run a program or write: it only builds text.
        imported = {a.name for n in ast.walk(ast.parse((ROOT / "tools/propose.py").read_text("utf-8"))) if isinstance(n, ast.Import) for a in n.names}
        self.assertEqual(imported, {"datetime", "re", "urllib.parse", "capabilities"})
        with tempfile.TemporaryDirectory() as t:
            data, project = Path(t) / "data", Path(t) / "project"
            data.mkdir(), project.mkdir()
            r = subprocess.run([sys.executable, str(ROOT / "tools/capabilities.py"), "propose", "gap", "--job", UNSERVED],
                               cwd=project, env={**os.environ, "CAPABILITY_DATA": str(data)}, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Nothing was sent or written", r.stdout)
            self.assertTrue(link(r.stdout).startswith(f"https://github.com/{p.UPSTREAM}/issues/new?template=gap.yml&"))
            self.assertEqual((list(data.iterdir()), list(project.iterdir())), ([], []))
        self.assertIn(p.LICENCE, r.stdout)

    def test_personal_data_stops_the_draft(self):
        found = {"ana.garcia@example.com": "an email address", "llámame al 600 123 456": "a phone number", "+34 612345678": "a phone number",
                 "ES91 2100 0418 4502 0005 1332": "a bank account", "4111 1111 1111 1111": "a card number", "12345678Z": "an identity number",
                 "ghp_" + "a" * 36: "a key or a token", "password=hunter22": "a key or a token", "https://u:p@example.com/x": "a link with credentials",
                 "https://example.org/?token=abc123": "a link with credentials", "/home/ana/proyecto": "a path of the person's computer",
                 "192.168.1.20": "an address of a private network"}
        for value, kind in found.items():
            with self.subTest(value=value), self.assertRaises(c.Failure) as e:
                p.draft("improvement", id="debug-root-cause", what="Say how to keep the failing case", why=f"It happened to me: {value}")
            self.assertIn(f"“What shows it” seems to hold {kind}", str(e.exception))
            self.assertNotIn(value, str(e.exception))
        # What a correction usually carries is not taken for personal data.
        for clean in ("BOE-A-2026-21872, art. 49.1.m", "2,000 euros up to 15,000", "bind it to 127.0.0.1", "read on 2026-12-31",
                      "https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724#a268", "https://x.com/u/status/1798740352551003", "a token: the word"):
            with self.subTest(clean=clean):
                self.assertIn("Nothing was sent", p.draft("improvement", id="debug-root-cause", what="Say how to keep the failing case", why=clean))

    def test_their_words_need_their_yes(self):
        with mock.patch.object(c.evolution(), "slate", return_value=NOBODY):
            left = p.draft("gap", job=UNSERVED, said="quiero ajustar los plectros de mi clave")
            kept = p.draft("gap", job=UNSERVED, said="quiero ajustar los plectros de mi clave", approved_quote=True)
        self.assertNotIn("said", fields(left))
        self.assertIn("add --approved-quote only if they agree", left)
        self.assertEqual(fields(kept)["said"], "quiero ajustar los plectros de mi clave")

    def test_a_served_job_is_not_a_gap(self):
        with self.assertRaises(c.Failure) as e:
            p.draft("gap", job="debug an intermittent error", field="software")
        self.assertIn("propose improvement --id debug-root-cause", str(e.exception))
        with self.assertRaises(c.Failure):
            p.draft("gap", job="hola")

    def test_a_correction_needs_its_source(self):
        ok = dict(id="count-a-legal-deadline-in-spain", says="It leaves out a holiday", right="It is a holiday in Madrid",
                  source="https://www.boe.es/buscar/doc.php?id=BOE-A-2026-21254", checked="2026-12-31")
        text = p.draft("mistake", **ok)
        self.assertEqual(fields(text)["source"], "https://www.boe.es/buscar/doc.php?id=BOE-A-2026-21254, read on 2026-12-31")
        self.assertIn("a new edition of it", text)
        tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
        for wrong in ({"source": ""}, {"source": "http://www.boe.es"}, {"checked": ""}, {"checked": "31/12/2026"}, {"checked": tomorrow}):
            with self.subTest(wrong=wrong), self.assertRaises(c.Failure):
                p.draft("mistake", **{**ok, **wrong})
        # The text of another author is corrected here with an amendment, never in its repository.
        self.assertIn("docs/amendments.md", p.draft("mistake", **{**ok, "id": "spanish-law-consumo-consulta"}))

    def test_the_forms_have_the_fields_it_fills(self):
        import yaml
        with mock.patch.object(c.evolution(), "slate", return_value=NOBODY):
            drafts = {"gap.yml": p.draft("gap", job=UNSERVED, field="music", said="plectros", approved_quote=True, tried="search"),
                      "mistake.yml": p.draft("mistake", id="debug-root-cause", says="x", right="y", source="https://example.org", checked="2026-12-31"),
                      "improvement.yml": p.draft("improvement", id="debug-root-cause", what="x", why="y", source="https://example.org")}
        for form, text in drafts.items():
            body = yaml.safe_load((ROOT / ".github/ISSUE_TEMPLATE" / form).read_text("utf-8"))["body"]
            ids = {x["id"] for x in body if "id" in x}
            self.assertLessEqual(set(fields(text)) - {"template", "title"}, ids, form)
            # The licence is a box that only the person ticks: a link cannot tick it for them.
            self.assertTrue(any(x["id"] == "licence" and x["attributes"]["options"][0]["required"] for x in body if "id" in x), form)

    def test_a_change_comes_from_the_fork(self):
        text = p.draft("change", fork="ana-dev:holidays-2028", title="Holidays of 2028", what="Adds them", why="The resolution of the BOE")
        self.assertTrue(link(text).startswith(f"https://github.com/{p.UPSTREAM}/compare/main...ana-dev:holidays-2028?quick_pull=1&"))
        self.assertIn("- [ ] I agree that this contribution is published", fields(text)["body"])
        for fork in ("ana dev:x", "ana", "ana:../main"):
            with self.subTest(fork=fork), self.assertRaises(c.Failure):
                p.draft("change", fork=fork, title="t", what="w", why="y")
        with self.assertRaises(c.Failure):
            p.draft("improvement", id="debug-root-cause", what="x" * p.LONGEST, why="y")


if __name__ == "__main__":
    unittest.main()
