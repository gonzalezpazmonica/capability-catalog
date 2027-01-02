"""The tools of the catalogue keep their word. This is the only place where they run."""
import hashlib, json, os, random, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import capabilities, catalog

TOOLS = {c["id"]: c for c in json.loads((ROOT / "index.json").read_text("utf-8"))["capabilities"] if c["kind"] == "tool"}


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): (p.read_bytes() if p.is_file() else None, p.stat().st_mtime_ns) for p in folder.rglob("*")}


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)

    def run_tool(self, name, *args, cwd=None):
        c = TOOLS[name]
        env = {"PATH": os.environ["PATH"], "HOME": str(self.tmp), "LC_ALL": "C.UTF-8", "TZ": "UTC"}
        cmd = [sys.executable if c["tool"]["file"].endswith(".py") else "sh", str(ROOT / c["path"] / c["tool"]["file"]), *args]
        done = subprocess.run(cmd, cwd=cwd or self.tmp, env=env, capture_output=True, timeout=60)
        self.assertNotIn(b"Traceback", done.stderr)
        return done.returncode, (done.stdout + done.stderr).decode()

    def write(self, **files):
        for name, body in files.items():
            (self.tmp / name.replace("__", ".")).write_text(body, "utf-8")

    def test_each_tool_keeps_its_word(self):
        self.assertGreaterEqual(len(TOOLS), 10)
        for name, c in TOOLS.items():
            with self.subTest(name):
                box = self.tmp / name
                source = ROOT / c["path"]
                shutil.copytree(source / "sample", box) if (source / "sample").is_dir() else box.mkdir()
                before = snapshot(box)
                first, again = (self.run_tool(name, *c["tool"]["sample"], cwd=box) for _ in range(2))
                self.assertEqual(first, (0, (source / "expected.txt").read_text("utf-8")))
                self.assertEqual(first, again)
                self.assertEqual(snapshot(box), before)
                self.assertEqual(hashlib.sha256((source / c["tool"]["file"]).read_bytes()).hexdigest(), c["tool"]["sha256"])
                self.assertLess(len(first[1]), 1600)
                self.assertEqual(self.run_tool(name, "--help")[0], 0)

    def sample(self, name):
        box = self.tmp / name
        shutil.copytree(ROOT / TOOLS[name]["path"] / "sample", box)
        return box

    def test_a_section_is_found_by_its_words_and_read_alone(self):
        docs = self.sample("find-doc-section") / "docs"
        run = lambda *a: self.run_tool("find-doc-section", str(docs), *a)
        # Singular and plural, accents and the pieces of a name in code are the same word.
        (docs / "es.md").write_text("# Máquina\n\n## Averías\n\nEl depósito gotea.\n", "utf-8")
        for said, where in (("averia", "es.md#averías"), ("depositos", "es.md#averías"), ("cartridges", "setup/install.html#water")):
            with self.subTest(said):
                self.assertTrue(run(said)[1].startswith(where), run(said)[1])
        # What looks like a heading inside code is not one, and a menu is not text.
        self.assertIn("care.md  Caring for the coffee machine (4 sections)", run()[1])
        self.assertNotIn("[without", run("connect", "tap")[1].split("\n")[1])
        self.assertIn("[without: rinse]", run("rinse", "tap", "slowly")[1])
        code, out = run("--read", "care.md#error-codes")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("[Caring for the coffee machine] Checked with firmware 3.2."))
        self.assertIn("| E4 | The filters are blocked | Rinse the filter |", out)
        self.assertNotIn("Never use soap", out)

    def test_a_long_section_says_what_was_left_and_only_its_folder_is_read(self):
        docs = self.sample("find-doc-section") / "docs"
        (docs / "long.md").write_text("# Long\n\n## One\n\n```\n" + "line of code\n" * 90 + "```\n\n### Inside\n\nEnd.\n", "utf-8")
        out = self.run_tool("find-doc-section", str(docs), "--read", "long.md#one", "--limit", "300")[1]
        self.assertEqual(out.count("```"), 2)
        self.assertRegex(out, r"cut at 300 of \d+ characters: --limit 0 prints it whole, or read one of its parts: inside\]")
        self.assertIn("### Inside", self.run_tool("find-doc-section", str(docs), "--read", "long.md#one", "--limit", "0")[1])
        (self.tmp / "secret.md").write_text("# Secret\n", "utf-8")
        for page in ("../../secret.md", str(self.tmp / "secret.md"), "nothing.md", "care.md#nothing"):
            with self.subTest(page):
                code, out = self.run_tool("find-doc-section", str(docs), "--read", page)
                self.assertEqual(code, 1)
                self.assertNotIn("# Secret", out)

    def test_a_timetable_with_a_ghost_stop_is_not_valid(self):
        box = self.sample("validate-transit-feed") / "feed"
        stops = (box / "stops.txt").read_text("utf-8")
        (box / "stops.txt").write_text(stops.replace("coruna,", "corunha,"), "utf-8")
        code, out = self.run_tool("validate-transit-feed", str(box))
        self.assertEqual(code, 1)
        self.assertIn("line 10: stop coruna does not exist", out)

    def test_six_minutes_are_not_eight(self):
        feed = str(self.sample("assess-transit-connection") / "feed")
        go = lambda *a: self.run_tool("assess-transit-connection", feed, *a)
        trip = ("--from", "plaza", "--to", "coruna", "--at", "2027-01-04 08:55")
        self.assertIn("arrives at 10:58", go(*trip, "--change", "8")[1])
        self.assertIn("6 min to change and 8 are needed", go(*trip, "--change", "8")[1])
        self.assertIn("arrives at 10:05", go(*trip, "--change", "6")[1])
        # 24:50 of a holiday is 00:50 of the day after.
        self.assertIn("arrives at 01:10", go("--from", "plaza", "--to", "est", "--at", "2027-01-07 00:10")[1])
        self.assertEqual(go("--from", "plaza", "--to", "est", "--at", "2030-01-07 00:10")[0], 1)

    def test_a_valid_book_may_still_have_barriers(self):
        box = self.sample("check-epub-accessibility") / "book"
        page = box / "OEBPS/one.xhtml"
        page.write_text(re.sub(' alt="[^"]*"', "", page.read_text("utf-8")), "utf-8")
        code, out = self.run_tool("check-epub-accessibility", str(box))
        self.assertEqual(code, 1)
        self.assertIn("0 faults in the file, 1 barriers", out)

    def test_a_lost_variable_and_a_lost_plural_are_seen(self):
        box = self.sample("check-localization-coverage") / "locales"
        (box / "gl.json").write_text((box / "gl.json").read_text("utf-8").replace(" {{amount}}", ""), "utf-8")
        (box / "pl.json").write_text((box / "pl.json").read_text("utf-8").replace("items_few", "items_two"), "utf-8")
        code, out = self.run_tool("check-localization-coverage", str(box))
        self.assertEqual(code, 1)
        self.assertIn("variables: cart.total has none", out)
        self.assertIn("plural: cart.items lacks few", out)

    def test_removing_a_column_names_who_reads_it(self):
        box = self.sample("check-data-contract-change")
        (box / "v3.yaml").write_text((box / "v2.yaml").read_text("utf-8").replace("name: shop", "name: store"), "utf-8")
        code, out = self.run_tool("check-data-contract-change", "v2.yaml", "v3.yaml", "--consumers", "consumers.csv", cwd=box)
        self.assertEqual(code, 1)
        self.assertIn("orders.shop the column is gone → monthly report", out)
        (box / "odd.yaml").write_text("a: &x 1\nb: *x\n", "utf-8")
        self.assertIn("convert the contract to JSON", self.run_tool("check-data-contract-change", "v2.yaml", "odd.yaml", cwd=box)[1])

    def test_the_saw_costs_a_bar(self):
        cut = lambda *a: self.run_tool("plan-bar-cuts", "600x2", "400x2", "--bar", "1000", *a)[1]
        self.assertTrue(cut().startswith("2 bars"))
        self.assertTrue(cut("--kerf", "3").startswith("3 bars of 1000 for 4 pieces: fewer is impossible"))

    def test_a_cancellation_frees_a_room_once(self):
        box = self.sample("reconcile-room-inventory")
        out = self.run_tool("reconcile-room-inventory", "rooms.csv", "bookings.csv", "--nights", "2", cwd=box)[1]
        self.assertIn("2027-03-05\tdouble\t3\t1\t0\t2", out)
        self.write(b__csv="booking,type,checkin,checkout,status\n" + "".join(f"X{i},single,2027-03-05,2027-03-06,confirmed\n" for i in range(3)))
        code, out = self.run_tool("reconcile-room-inventory", str(box / "rooms.csv"), str(self.tmp / "b.csv"))
        self.assertEqual((code, "OVERBOOKED" in out), (1, True))

    def test_an_amendment_is_not_another_contract(self):
        box = self.sample("reconstruct-procurement-history")
        out = self.run_tool("reconstruct-procurement-history", "releases.json", cwd=box)[1]
        self.assertIn("1 contracts; contract C1 52,000 EUR → 57,200 EUR", out)
        self.assertIn("came twice, the same: counted once", out)

    def test_portions_and_no_grams_out_of_millilitres(self):
        self.write(r__csv="ingredient;quantity;unit\nfish;250;g\n", p__csv="ingredient;price;quantity;unit;stock\nfish;12,50;1;kg;1,25\n", l__csv="ingredient;quantity;unit\nfish;300;ml\n")
        cost = lambda r: self.run_tool("cost-a-recipe", str(self.tmp / r), str(self.tmp / "p.csv"), "--portions", "1")
        self.assertIn("portions from the stock: 5, limited by fish", cost("r.csv")[1])
        self.assertEqual(cost("l.csv")[0], 1)
        self.assertIn("density", cost("l.csv")[1])

    def test_two_oclock_comes_twice_when_the_clock_goes_back(self):
        hours = ["00:00:00.000+02:00", "01:00:00.000+02:00", "02:00:00.000+02:00", "02:00:00.000+01:00", "03:00:00.000+01:00", "04:00:00.000+01:00"]
        values = [{"datetime": f"2026-10-25T{h}", "value": 10 if h.startswith("02") else 100} for h in hours]
        self.write(day__json=json.dumps({"included": [{"id": "600", "attributes": {"values": values}}]}))
        code, out = self.run_tool("find-cheap-power-hours", "day.json", "--hours", "2", "--kwh", "2")
        self.assertEqual(code, 0, out)
        self.assertIn("Cheapest 2 h in a row: Sun 25 Oct, 02:00 to 03:00, 0.0100 €/kWh", out)
        self.assertIn("The PVPC is not in the file", out)  # only the spot price: it is said, because the bill does not use it as it is
        self.assertIn("0.02 € in the cheapest, 0.20 € in the dearest", out)
        self.assertEqual(self.run_tool("find-cheap-power-hours", "day.json", "--hours", "2", "--between", "22-24")[0], 1)

    def test_one_changed_word_is_not_a_literal_quote(self):
        self.write(source__txt="1. The tenant may not sublet the flat with-\nout permission.\n\n2. The deposit is 1.5 months of rent.\n",
                   good__md="It says “The tenant may not sublet the flat without permission”, and “the deposit is 1.5 months of rent”.\n",
                   bad__md="It says “The tenant may sublet the flat without permission”, and “the deposit is 15 months of rent”.\n",
                   made_up__md="It says “the owner pays for every repair within ten days”.\n")
        code, out = self.run_tool("check-quotes", "good.md", "source.txt", "--strict")
        self.assertEqual(code, 0, out)
        self.assertIn("1 literal, 1 near", out)  # the second one only changes a capital
        code, out = self.run_tool("check-quotes", "bad.md", "source.txt", "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("it changes a negation", out)
        self.assertIn("“1.5” became “15”", out)
        code, out = self.run_tool("check-quotes", "made_up.md", "source.txt", "--strict")
        self.assertEqual(code, 1, out)
        self.assertIn("1 absent", out)

    def test_a_page_hidden_from_search_engines_is_critical_and_a_new_date_is_not(self):
        page = '<html lang="en"><head><title>Chair</title>{}<link rel="canonical" href="https://a.example/chair"></head><body><h1>Chair</h1><p>Updated on {}.</p></body></html>'
        self.write(before__html=page.format("", "3 March"), dated__html=page.format("", "29 December"),
                   hidden__html=page.format('<meta name="robots" content="noindex">', "3 March"))
        code, out = self.run_tool("compare-page-signals", "before.html", "dated.html", "--strict")
        self.assertEqual(code, 0, out)
        self.assertIn("0 critical", out)
        code, out = self.run_tool("compare-page-signals", "before.html", "hidden.html", "--strict")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, "critical .*noindex")

    def test_what_is_not_a_tool_is_refused(self):
        def broken(change):
            box = self.tmp / "count-working-days"
            shutil.rmtree(box, ignore_errors=True)
            shutil.copytree(ROOT / TOOLS["count-working-days"]["path"], box)
            decl = json.loads((box / "capability.json").read_text("utf-8"))
            change(box, decl)
            (box / "capability.json").write_text(json.dumps(decl), "utf-8")
            with self.assertRaises(catalog.Failure):
                catalog.load_folder(box)

        broken(lambda b, d: d.pop("tool"))
        broken(lambda b, d: d.update(kind="skill"))
        broken(lambda b, d: d["limits"].update(effects=["It writes files."]))
        broken(lambda b, d: (b / "tool.sh").write_text("#!/bin/sh\n"))
        broken(lambda b, d: (b / "tool.py").write_text("print(1)\n"))
        broken(lambda b, d: (b / "tool.py").write_text("#!/usr/bin/env python3\n" + "#" * 40000))
        broken(lambda b, d: (b / "expected.txt").unlink())

    def test_found_and_explained_without_its_code(self):
        for query, name in {"total by month from a csv": "query-table", "enlaces rotos en la documentación": "check-markdown-links",
                            "which tests failed": "summarise-test-results", "días laborables entre dos fechas": "count-working-days",
                            "how risky is this change": "classify-change-risk"}.items():
            self.assertEqual(capabilities.search(query, "tool")[0]["id"], name)
            self.assertIn(name, [c["id"] for c in capabilities.search(query)[:3]])
        text = capabilities.instructions("query-table", brief=True)
        self.assertIn("query-table/tool.py", text)
        self.assertNotIn("import sqlite3", text)
        self.assertIn("(tool)", capabilities.listing([TOOLS["query-table"]], brief=True))

    def test_a_query_only_reads(self):
        self.write(t__csv="a;b\n1;007\n2;x\n")
        self.assertIn("007", self.run_tool("query-table", "SELECT b FROM t WHERE a=1", "t.csv")[1])
        for sql in ("ATTACH 'z.db' AS z", "DROP TABLE t", "INSERT INTO t VALUES (1,2)", "PRAGMA database_list", "SELECT load_extension('x')"):
            code, text = self.run_tool("query-table", sql, "t.csv")
            self.assertEqual((code, "error" in text), (1, True))
        self.assertFalse((self.tmp / "z.db").exists())

    def test_failures_are_not_hidden(self):
        self.write(r__xml='<testsuite><testcase name="ok"/><testcase name="ko"><failure message="1 is not 2"/></testcase></testsuite>',
                   n__trx='<TestRun xmlns="http://x"><Results><UnitTestResult testName="Pay" outcome="Failed" duration="00:00:01.5"><Output><ErrorInfo>'
                          '<Message>Boom</Message></ErrorInfo></Output></UnitTestResult></Results></TestRun>', cut__xml="<testsuite><testc")
        code, text = self.run_tool("summarise-test-results", ".")
        self.assertEqual(code, 1)
        for part in ("2 failed", "FAILED ko: 1 is not 2", "FAILED Pay: Boom", "not read: cut.xml"):
            self.assertIn(part, text)
        (self.tmp / "r.xml").unlink(), (self.tmp / "n.trx").unlink()
        self.write(ok__xml='<testsuite><testcase name="ok"/></testsuite>')
        self.assertEqual(self.run_tool("summarise-test-results", ".")[0], 1)

    def test_a_secret_is_found_and_not_repeated(self):
        value = "k8Jq2vN9" + "xL0pZr"
        self.write(a__py=f'password = "{value}"\nurl = "postgres://app:{value}@db"\nother = os.environ["PASSWORD"]\n')
        code, text = self.run_tool("scan-secrets", ".")
        self.assertEqual((code, "2 possible secrets" in text, value in text), (1, True, False))

    def test_a_transcript_is_scored_by_its_fewest_edits(self):
        def fewest(a, b):
            prev = list(range(len(b) + 1))
            for i in range(1, len(a) + 1):
                cur = [i] + [0] * len(b)
                for j in range(1, len(b) + 1):
                    cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
                prev = cur
            return prev[-1]
        rnd = random.Random(5)
        refs = [[rnd.choice("abcde") for _ in range(rnd.randint(1, 30))] for _ in range(40)]
        hyps = [[rnd.choice("abcde") for _ in range(rnd.randint(1, 30))] for _ in range(40)]
        hyps[3] = []
        self.write(r__txt="\n".join(map(" ".join, refs)) + "\n", h__txt="\n".join(map(" ".join, hyps)) + "\n")
        out = self.run_tool("score-transcripts", "r.txt", "h.txt", "--lines")[1]
        errors = sum(fewest(a, b) for a, b in zip(refs, hyps))
        chars = sum(fewest(" ".join(a), " ".join(b)) for a, b in zip(refs, hyps)) / sum(len(" ".join(a)) for a in refs)
        m = re.search(r"(\d+) reference words: WER [\d.]+ % \((\d+) errors: (\d+) substituted, (\d+) missing, (\d+) added\), CER ([\d.]+) %", out)
        self.assertEqual((int(m[1]), int(m[2]), int(m[3]) + int(m[4]) + int(m[5])), (sum(map(len, refs)), errors, errors))
        self.assertEqual(m[6], f"{100 * chars:.1f}")
        # What a subtitle file says, without its numbers, timings, tags or notes
        self.write(ref__txt="Está lista.\n", hyp__srt="1\n00:00:00,000 --> 00:00:02,000\n<i>Está lista, eh.</i>\n\n2\n00:00:02,500 --> 00:00:04,000\n[Música]\n")
        self.assertIn("WER 0.0 %", self.run_tool("score-transcripts", "ref.txt", "hyp.srt", "--no-brackets", "--drop", "Eh")[1])
        self.assertIn("2 added", self.run_tool("score-transcripts", "ref.txt", "hyp.srt")[1])
        # A lost accent repeats, and counts unless it is asked not to
        self.write(a__txt="Está aquí y está allí.\n", b__txt="esta aquí y esta allí\n")
        self.assertIn("repeated: está → esta ×2", self.run_tool("score-transcripts", "a.txt", "b.txt")[1])
        self.assertIn("WER 0.0 %", self.run_tool("score-transcripts", "a.txt", "b.txt", "--strip-accents")[1])
        # Words nobody said, after the speech
        self.write(c__txt="hasta mañana\n", d__txt="hasta mañana gracias por ver el vídeo\n")
        code, out = self.run_tool("score-transcripts", "c.txt", "d.txt", "--max", "50")
        self.assertIn('after "hasta mañana": "gracias por ver el vídeo" (5 words)', out)
        self.assertEqual(code, 1)
        for folder, name, body in (("R", "uno.txt", "hola"), ("R", "dos.txt", "adiós"), ("H", "uno.vtt", "WEBVTT\n\n00:00.000 --> 00:01.000\nhola\n")):
            (self.tmp / folder).mkdir(exist_ok=True)
            (self.tmp / folder / name).write_text(body, "utf-8")
        code, out = self.run_tool("score-transcripts", "R", "H")
        self.assertEqual(code, 1)
        self.assertIn("no transcript for: dos", out)

    def test_a_print_costs_what_its_moves_push(self):
        # Relative extrusion: 100 mm pushed, 2 retracted and given back; then a tool change
        self.write(rel__gcode="; filament_density = 1.24\n; filament_cost = 20\nG21\nG90\nM83\nG1 X0 Y0 F6000\nG1 X60 E60 F1800\n"
                              "G1 E-2 F2100\nG1 X0 F6000\nG1 E2 F2100\nG1 X40 E40 F1800\nT1\nG1 X0 E25 F1800\n")
        out = self.run_tool("cost-a-3d-print", "rel.gcode")[1]
        mm3 = 125 * 3.141592653589793 * 1.75 ** 2 / 4
        self.assertIn(f"0.12 m of 1.75 mm filament (diameter assumed), {mm3 / 1000:.1f} cm³, {mm3 / 1000 * 1.24:.1f} g at 1.24 g/cm³ (the file)", out)
        self.assertIn("tool 1: 0.03 m", out)
        # Absolute extrusion with resets: what counts is each move's difference, not the last value
        self.write(abs__gcode=";FLAVOR:Marlin\n;TIME:3600\n;Filament used: 0.3m\nM82\nG92 E0\nG1 X10 E100 F600\nG1 E95 F2400\n"
                              "G92 E0\nG1 E5 F2400\nG1 X20 E205 F600\n")
        out = self.run_tool("cost-a-3d-print", "abs.gcode", "--density", "1", "--price", "10", "--watts", "100", "--kwh", "0.5")[1]
        self.assertIn("0.30 m of", out)
        self.assertIn("1 h 00 min by the slicer", out)
        self.assertIn("0.05 of energy, 0.100 kWh at 100 W", out)
        self.assertIn("the slicer counted 0.30 m: the same", out)
        # Without a slicer's time, the lower bound of the moves; with an edited file, the difference is said
        self.write(bare__gcode=";Filament used: 0.05m\nM83\nG1 X0 F6000\nG1 X6000 E100 F6000\n")
        out = self.run_tool("cost-a-3d-print", "bare.gcode")[1]
        self.assertIn("1 min at least, from the moves", out)
        self.assertIn("mass unknown: give --density", out)
        self.assertIn("the slicer counted 0.05 m, 100 % less", out)
        # A sliced 3MF is read from inside; binary G-code is refused
        import zipfile
        with zipfile.ZipFile(self.tmp / "plate.gcode.3mf", "w") as z:
            z.writestr("Metadata/plate_1.gcode", "M83\nG1 X10 E10 F600\n")
        self.assertIn("plate.gcode.3mf (Metadata/plate_1.gcode): 0.01 m", self.run_tool("cost-a-3d-print", "plate.gcode.3mf", "--copies", "2")[1])
        (self.tmp / "b.bgcode").write_bytes(b"GCDE\x01")
        code, out = self.run_tool("cost-a-3d-print", "b.bgcode")
        self.assertEqual(code, 1)
        self.assertIn("binary G-code", out)

    def test_a_series_of_ine_says_what_changed_and_where_to_check_it(self):
        # An index with its unit named: the change a year earlier also in percent
        point = lambda y, m, v, kind="Definitivo": {"Fecha": f"{y}-{m:02d}-01T00:00:00.000+01:00", "T3_TipoDato": kind, "T3_Periodo": f"M{m:02d}", "Anyo": y, "Valor": v}
        index = {"COD": "IPC290751", "Nombre": "Nacional. Índice general. Índice. ", "T3_Unidad": "Índice", "T3_Escala": " ",
                 "Data": [point(2025, 11, 100.943), point(2026, 10, 105.651), point(2026, 11, 105.023, "Provisional")]}
        self.write(index__json=json.dumps(index))
        out = self.run_tool("read-ine-data", "index.json")[1]
        self.assertIn("2026M11 105.023 (provisional, INE will revise it)", out)
        self.assertIn("against 2026M10 105.651: -0.628, -0.6 %", out)
        self.assertIn("against 2025M11 100.943: +4.080, +4.0 %", out)
        # A secret value is named and left out; INE's MCP server wraps the series and gives the table
        quarter = lambda when, y, q, v, secret=False: {"Fecha": when, "FK_TipoDato": 1, "FK_Periodo": 18 + q, "Anyo": y, "Valor": v, "Secreto": secret}
        rows = [quarter(1751320800000, 2025, 3, 7.5), quarter(1774994400000, 2026, 2, 7.1), quarter(1782856800000, 2026, 3, None, True)]
        wrapped = {"results": [{"table_id": "65219", "source": {}, "results": [{"COD": "EPA9", "Nombre": "Murcia. Tasa de paro. ", "T3_Unidad": "Tasas", "Data": rows}]}]}
        self.write(mcp__json=json.dumps(wrapped))
        out = self.run_tool("read-ine-data", "mcp.json")[1]
        self.assertIn("2026T2 7.1 (type of datum code 1, ask with tip=A for its name); against 2025T3 7.5: -0.4 points; no value a year earlier", out)
        self.assertIn("secret under statistical confidentiality: 2026T3", out)
        self.assertIn("the table at https://www.ine.es/jaxiT3/Tabla.htm?t=65219", out)
        # What is not a series of INE is an error, not an empty answer
        self.write(other__json='{"a": [1, 2]}')
        code, out = self.run_tool("read-ine-data", "other.json")
        self.assertEqual(code, 1)
        self.assertIn("no series with data", out)

    def test_the_measures_of_the_ens_follow_the_category_and_their_own_dimensions(self):
        # Category ALTA set by confidentiality alone; availability not affected leaves its measures out
        self.write(system__txt="# valuations\ninformation records: C=ALTO I=medio\nservice desk I=BAJO T=low A=Medio\n")
        out = self.run_tool("select-ens-measures", "system.txt")[1]
        self.assertIn("Category ALTA: C reaches ALTO.", out)
        self.assertIn("I MEDIO (records)", out)
        self.assertIn("not affected: D", out)
        self.assertIn("op.pl 1+R2 2+R1+R2+R3 3 5", out)
        self.assertIn("op.acc 1+R1(MEDIO) 2+R1(ALTO)", out)
        self.assertIn("op.pl.4 op.cont.1 op.cont.2 op.cont.3 op.cont.4", out)
        self.assertIn("a certification audit (art. 38)", out)
        # A BASICA system: self-assessment, and the measures that start at MEDIA are not asked for
        out = self.run_tool("select-ens-measures", "--system", "C=BAJO,I=BAJO,T=BAJO,A=BAJO,D=BAJO")[1]
        self.assertIn("Category BASICA", out)
        self.assertIn("Annex II asks for 52 of its 73 measures", out)
        self.assertIn("a self-assessment and a declaration of conformity", out)
        # The CSV is the draft of the Declaración de Aplicabilidad, one row per measure
        rows = self.run_tool("select-ens-measures", "--system", "D=ALTO", "--csv")[1].strip().splitlines()
        self.assertEqual(len(rows), 74)
        self.assertIn("op.cont.2,Plan de continuidad,D ALTO,applies", rows)
        self.assertIn("mp.com.2,Protección de la confidencialidad,C not affected,not required", rows)
        # Errors say what is wrong instead of guessing
        code, out = self.run_tool("select-ens-measures", "--system", "C=critico")
        self.assertEqual(code, 1)
        self.assertIn("unknown level 'critico' for C", out)
        self.write(empty__txt="service web: C=- D=no\n")
        code, out = self.run_tool("select-ens-measures", "empty.txt")
        self.assertEqual(code, 1)
        self.assertIn("no dimension has a level", out)

    def test_a_legal_deadline_follows_the_law_that_sets_it(self):
        tool = "count-a-legal-deadline-in-spain"
        # Administrative: the holidays of the residence and of the seat are both left out (art. 30.6)
        out = self.run_tool(tool, "--law", "39/2015", "--from", "2027-03-19", "--days", "10", "--region", "galicia")[1]
        self.assertIn("last day: Tue 6 Apr 2027", out)
        out = self.run_tool(tool, "--law", "39/2015", "--from", "2027-03-19", "--days", "10",
                            "--region", "galicia,cataluna")[1]
        self.assertIn("Mon 29 Mar 2027, Lunes de Pascua", out)
        self.assertIn("last day: Wed 7 Apr 2027", out)
        # A month ends on the same day, or the last of the month, and a holiday moves it on (arts. 30.4 and 30.5)
        out = self.run_tool(tool, "--law", "administrativo", "--from", "2027-01-31", "--months", "1",
                            "--region", "andalucia")[1]
        self.assertIn("skipping Mon 1 Mar 2027, Día de Andalucía", out)
        self.assertIn("last day: Tue 2 Mar 2027", out)
        # Civil courts: August does not count, and a filing may arrive until 15:00 of the next working day
        out = self.run_tool(tool, "--law", "lec", "--from", "2027-07-29", "--days", "1")[1]
        self.assertIn("last day: Fri 30 Jul 2027", out)
        self.assertIn("until 15:00 on Wed 1 Sep 2027 (LEC 135.5); skipping August", out)
        out = self.run_tool(tool, "--law", "lec", "--from", "2027-07-15", "--months", "1")[1]
        self.assertIn("the August inside it is not added", out)
        self.assertIn("last day: Wed 1 Sep 2027", out)
        # Labour courts: in a dismissal August counts, the regional holiday does not
        out = self.run_tool(tool, "--law", "lrjs", "--from", "2027-07-20", "--days", "20", "--urgent",
                            "--region", "madrid")[1]
        self.assertIn("Mon 16 Aug 2027, lunes siguiente a la Asunción", out)
        self.assertIn("last day: Wed 18 Aug 2027", out)
        # Administrative courts: August does not run, also when the notification falls in it
        out = self.run_tool(tool, "--law", "ljca", "--from", "2027-06-10", "--months", "2")[1]
        self.assertIn("August does not run (LJCA 128.2): 1 month more, Fri 10 Sep 2027", out)
        out = self.run_tool(tool, "--law", "ljca", "--from", "2027-08-15", "--months", "2")[1]
        self.assertIn("the count begins on Wed 1 Sep 2027", out)
        self.assertIn("last day: Tue 2 Nov 2027", out)
        out = self.run_tool(tool, "--law", "ljca", "--from", "2026-12-17", "--days", "10", "--urgent")[1]
        self.assertIn("last day: Thu 14 Jan 2027", out)
        self.assertIn("counted in this procedure, the last day would be Mon 4 Jan 2027", out)
        # Civil Code: calendar days, and a Sunday does not move the end; calendar days of Ley 39/2015 do move
        out = self.run_tool(tool, "--law", "cc", "--from", "2027-01-15", "--days", "30")[1]
        self.assertIn("last day: Sun 14 Feb 2027", out)
        out = self.run_tool(tool, "--law", "39/2015", "--from", "2027-03-12", "--days", "15", "--natural",
                            "--region", "cataluna")[1]
        self.assertIn("last day: Tue 30 Mar 2027", out)
        # Places with a day of their own, and a year it does not know
        out = self.run_tool(tool, "--law", "39/2015", "--from", "2027-03-26", "--days", "3", "--region", "aran")[1]
        self.assertIn("last day: Wed 31 Mar 2027", out)
        out = self.run_tool(tool, "--law", "39/2015", "--from", "2027-02-01", "--days", "1", "--region", "tenerife")[1]
        self.assertIn("Tue 2 Feb 2027, Virgen de la Candelaria", out)
        out = self.run_tool(tool, "--law", "lec", "--from", "2027-12-20", "--days", "10", "--urgent")[1]
        self.assertIn("no holiday list for 2028", out)
        # Errors say what is wrong instead of guessing
        code, out = self.run_tool(tool, "--law", "lec", "--from", "2027-07-15", "--days", "2", "--natural")
        self.assertEqual(code, 1)
        self.assertIn("natural: only for a deadline of Ley 39/2015", out)
        code, out = self.run_tool(tool, "--law", "penal", "--from", "2027-07-15", "--days", "2")
        self.assertEqual(code, 1)
        self.assertIn("law: give 39/2015", out)

    def test_a_loan_gives_its_apr_and_checks_what_the_lender_publishes(self):
        # The textbook case: 1,000 at 10 % over twelve months is an APR of 10.47 %
        out = self.run_tool("work-out-a-loan", "--amount", "1000", "--rate", "10", "--months", "12")[1]
        self.assertIn("1,000.00 over 1 year, 12 instalments every month at 10 % nominal (TIN)", out)
        self.assertIn("instalment 87.92, the last 87.87", out)
        self.assertIn("APR (TAE) 10.47 %", out)
        # A published APR that leaves a cost out is named as a difference
        self.write(offer__txt="amount: 10000\nrate: 7  # TIN\nyears: 3\nopening-fee: 2\npublished-apr: 8.60\npublished-instalment: 308.77\n")
        out = self.run_tool("work-out-a-loan", "offer.txt")[1]
        self.assertIn("APR (TAE) 8.70 %", out)
        self.assertIn("instalment 308.77 matches; APR 8.60 % differs by 0.10 points", out)
        # Keeping the term lowers the instalment; keeping the instalment ends the loan sooner and saves more
        base = ["--amount", "150000", "--rate", "2.5", "--years", "25", "--repay", "20000", "--after", "60"]
        term = self.run_tool("work-out-a-loan", *base, "--keep", "term", "--repay-fee", "2")[1]
        self.assertIn("keeping the term: the instalment becomes 566.94", term)
        self.assertIn("interest saved 5,434.60; compensation 400.00; net saving 5,034.60", term)
        sooner = self.run_tool("work-out-a-loan", *base)[1]
        self.assertIn("keeping the instalment: the loan ends 46 instalments sooner", sooner)
        self.assertIn("interest saved 11,414.49", sooner)
        code, out = self.run_tool("work-out-a-loan", "--amount", "1000", "--rate", "x", "--months", "12")
        self.assertEqual(code, 1)
        self.assertIn("rate: not a number: x", out)

    def test_dated_flows_give_the_rate_of_their_spreadsheet_functions(self):
        # The examples of the documentation of XIRR and XNPV
        self.write(xirr__csv="date,amount\n2008-01-01,-10000\n2008-03-01,2750\n2008-10-30,4250\n2009-02-15,3250\n2009-04-01,2750\n")
        out = self.run_tool("value-cash-flows", "xirr.csv", "--rate", "9")[1]
        self.assertIn("Rate of return (XIRR, effective annual, days over 365): 37.34 %", out)
        self.assertIn("Net present value at 9 %, to 2008-01-01: 2,086.65", out)
        # Two changes of sign, two rates
        self.write(two__csv="2020-01-01;-100\n2021-01-01;230\n2022-01-01;-132\n")
        out = self.run_tool("value-cash-flows", "two.csv")[1]
        self.assertIn("Rates that make the flows balance: 10.34 %, 19.26 %", out)
        self.write(one__csv="2020-01-01,-100\n2021-01-01,-50\n")
        self.assertIn("No rate of return: every flow goes the same way.", self.run_tool("value-cash-flows", "one.csv")[1])
        self.write(bad__csv="2020-13-01,-100\n2021-01-01,120\n")
        code, out = self.run_tool("value-cash-flows", "bad.csv")
        self.assertEqual(code, 1)
        self.assertIn("not a date as YYYY-MM-DD: 2020-13-01", out)

    def test_a_conversion_is_priced_against_the_ecb_rate_of_its_day(self):
        # The ECB's historical CSV: a Sunday takes the rate of the Friday before
        self.write(hist__csv="Date,USD,JPY,BGN,CZK,\n2026-12-28,1.0600,172.10,N/A,24.500,\n2026-12-24,1.0500,171.00,N/A,24.400,\n")
        out = self.run_tool("price-a-currency-conversion", "hist.csv", "--foreign", "120", "USD", "--euros", "115.80", "--on", "2026-12-27")[1]
        self.assertIn("ECB reference rate for USD on 2026-12-24: 1.0500 per euro, the latest on or before 2026-12-27", out)
        self.assertIn("120.00 USD at that rate is 114.29 euros", out)
        self.assertIn("Charged 115.80: 1.51 more, a mark-up of 1.33 % over the ECB rate", out)
        # The ECB's daily XML, and an offer to charge in euros against the bank's own mark-up
        self.write(daily__xml="<gesmes:Envelope><Cube><Cube time='2026-12-30'><Cube currency='USD' rate='1.0597'/>"
                              "<Cube currency='CZK' rate='24.489'/></Cube></Cube></gesmes:Envelope>")
        out = self.run_tool("price-a-currency-conversion", "daily.xml", "--foreign", "2450", "CZK", "--offer", "104.90", "--bank-fee", "3")[1]
        self.assertIn("Offer to charge in euros: 104.90, a mark-up of 4.85 %", out)
        self.assertIn("with your bank adding 3.00 %: 103.05. Paying in CZK costs 1.85 less.", out)
        # Money received in euros falls short of the reference
        out = self.run_tool("price-a-currency-conversion", "daily.xml", "--foreign", "500", "USD", "--euros", "465.20", "--receive")[1]
        self.assertIn("You got 465.20: 6.63 less, a mark-up of 1.43 % over the ECB rate", out)
        # A currency without a rate, or before the first date, is an error
        code, out = self.run_tool("price-a-currency-conversion", "hist.csv", "--foreign", "10", "GBP", "--euros", "12")
        self.assertEqual(code, 1)
        self.assertIn("no ECB rate for GBP", out)
        code, out = self.run_tool("price-a-currency-conversion", "hist.csv", "--foreign", "10", "USD", "--euros", "9", "--on", "2026-12-01")
        self.assertEqual(code, 1)
        self.assertIn("no ECB rate for USD on or before 2026-12-01", out)

    def test_broken_links_are_named(self):
        self.write(a__md="# Café & té\n[x](gone.md) [y](#café--té) [z](#nope) `[w](no.md)`\n```\n[v](no.md)\n```\n")
        code, text = self.run_tool("check-markdown-links", ".")
        self.assertEqual(code, 1)
        self.assertIn("3 relative links in 1 files, 2 broken", text)

    def test_the_risk_of_a_change(self):
        def risk(*paths):
            return self.run_tool("classify-change-risk", *paths)[1].split()[1].rstrip(".")
        for level, paths in {
            "low": ["docs/a.md", "tests/test_a.py", "src/cart.spec.ts"],
            "medium": ["src/author.py", "src/keyboard.ts", "package.json", "src/tokenizer.go"],
            "high": ["src/AuthService.cs", "db/migrations/1.py", ".env.local", "api/openapi.yaml", "odd.xyz"],
            "critical": [".github/workflows/ci.yml", "infra/main.tf", "AGENTS.md", ".claude/settings.json", "config/prod.json"],
        }.items():
            for path in paths:
                self.assertEqual(risk(path), level, path)
        self.assertEqual(risk("docs/a.md", "src/a.py", "infra/main.tf"), "critical")
        self.assertEqual(self.run_tool("classify-change-risk")[0], 1)

    def test_the_risk_of_a_branch_sees_both_names_and_what_is_not_committed(self):
        def git(*args):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=self.tmp, check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        (self.tmp / "auth").mkdir()
        (self.tmp / "auth/a.py").write_text("x = 1\n" * 30)
        git("add", "."), git("commit", "-qm", "a"), git("checkout", "-qb", "work"), git("mv", "auth/a.py", "plain.py"), git("commit", "-qam", "b")
        (self.tmp / "with space.md").write_text("x")
        text = self.run_tool("classify-change-risk", "--since", "main")[1]
        for part in ("risk: high", "auth/a.py (access", "plain.py (code)", "with space.md"):
            self.assertIn(part, text)
        for ref in ("nope", "--output=x"):
            self.assertNotEqual(self.run_tool("classify-change-risk", f"--since={ref}")[0], 0)
        self.assertFalse((self.tmp / "x").exists())

    def test_odd_files_do_not_break_them(self):
        self.write(null__json="null", deep__json="[" * 100000, empty__csv="", odd__cs="a(" * 5000, odd__md="[" * 60000, big__py="x = (" * 500)
        (self.tmp / "bytes.csv").write_bytes(b"\xff\xfea,b\n\x001")
        if hasattr(os, "mkfifo"):
            os.mkfifo(self.tmp / "pipe.md")
        for name in ("repo-overview", "code-outline", "check-markdown-links", "scan-secrets"):
            self.assertEqual(self.run_tool(name, ".")[0], 0, name)
        for f in ("null.json", "deep.json", "empty.csv", "bytes.csv"):
            self.run_tool("profile-table", f), self.run_tool("query-table", "SELECT 1", f), self.run_tool("compare-json", f, f)
        for args in (["2026-02-30", "3"], ["2026-01-02", "2026-01-01"], ["9999-12-30", "9"]):
            self.assertEqual(self.run_tool("count-working-days", *args)[0], 1)
        self.assertIn("2025-12-31", self.run_tool("count-working-days", "2026-01-01", "-1")[1])

    def test_a_damaged_table_is_an_error_not_a_crash(self):
        """A quote that nobody closes makes one huge field of the rest; a zero byte, a file that is not text."""
        tried = 0
        for tool in sorted(ROOT.glob("capabilities/*/*/*/tool.py")):
            sample = tool.parent / "sample"
            if "csv." not in tool.read_text("utf-8") or not sample.is_dir():
                continue
            args = json.loads((tool.parent / "capability.json").read_text("utf-8"))["tool"]["sample"]
            for name in [f.relative_to(sample) for f in sorted(sample.rglob("*")) if f.suffix in (".csv", ".txt")][:3]:
                for damage in (lambda b: b[:-2] + b"\0" + b[-2:], lambda b: b.rstrip() + b"x" * 200000 + b"\n"):
                    with tempfile.TemporaryDirectory() as t:
                        copy = Path(t) / "sample"
                        shutil.copytree(sample, copy)
                        (copy / name).write_bytes(damage((copy / name).read_bytes()))
                        done = subprocess.run([sys.executable, str(tool), *args], cwd=copy, capture_output=True)
                        self.assertNotIn(b"Traceback", done.stderr, f"{tool.parent.name}, {name}")
                        tried += 1
        self.assertGreater(tried, 20)

    def test_a_proof_counts_where_it_was_made(self):
        """`wc -m` counts 3 in “año” with LC_ALL=C.UTF-8, and 4 with LC_ALL=C."""
        there, here = "LC_ALL=C.UTF-8", "LC_ALL=C"
        claim = f"id,replaces,claim,kind,source,ref,result,where\ncount,,it counts 3,fact,tried,first run,for,{there}\n"
        seen = "case,claim,predicted,expected,observed,where\ncounting,count,3,3,{},{}\n"
        cases = lambda where, last="pass": "case,held,without,with,where\n" + "".join(f"{n},yes,{a},{b},{where}\n" for n, a, b in (("a", "pass", "pass"), ("b", "fail", last), ("c", "fail", last)))

        def run(where, claims=claim, predictions=None, compared=cases(there)):
            self.write(claims__csv=claims, cases__csv=compared, predictions__csv=predictions or "")
            return self.run_tool("check-what-was-learned", "claims.csv", "--cases", "cases.csv", "--gate",
                                 *(["--predictions", "predictions.csv"] if predictions else []), *(["--where", where] if where else []))

        # Seen 4 where 3 is demanded: it does not pass there, and the first proof is kept for where it was made.
        code, out = run(here, predictions=seen.format(4, here))
        self.assertEqual(code, 1)
        self.assertIn("demands “3” and “4” was seen", out)
        self.assertIn("1 proof kept for other conditions", out)
        self.assertEqual(run(there, predictions=seen.format(4, here))[0], 0)
        # The same mistake without writing any condition does not pass either.
        self.assertEqual(run("", claim.replace(there, ""), seen.format(4, ""), cases(""))[0], 1)
        # Corrected, it passes with its own proofs, and the old claim stays as history.
        fixed = claim + "count-2,count,with LC_ALL=C.UTF-8 set it counts 3,fact,tried,second run,for,any\n"
        code, out = run(here, fixed, seen.format(4, here), cases(here, "fail") + cases(here).split("\n", 1)[1])
        self.assertEqual(code, 0)
        self.assertIn("it counts 3 [fact]: replaced, kept as history", out)
        # A mistake of the simulation with the right result stops nothing.
        code, out = run(there, predictions=seen.format(3, there).replace("count,3,3", "count,4,3"))
        self.assertEqual(code, 0)
        self.assertIn("wrong in counting", out)
        # Something that nobody named: it stands, and it says that nobody looked.
        code, out = run(there + "; OS=Debian")
        self.assertEqual(code, 0)
        self.assertIn("nobody wrote whether OS matters", out)
        # What is missing, what was never written and two results in one place leave it pending.
        for args, why in ((("OS=Debian",), "it depends on LC_ALL"), ((here, claim.replace(there, "")), "nobody wrote down its conditions"),
                          ((there, claim, seen.format(4, there)), "same conditions and two results")):
            code, out = run(*args)
            self.assertEqual(code, 1, why)
            self.assertIn(why, out)
        # If it holds here, what was compared there stands.
        code, out = run(here, claim + f"count,,it counts 3,fact,tried,repeated here,for,{here}\n")
        self.assertEqual(code, 0)
        self.assertIn("compared under other conditions", out)
        for bad in (claim + "count,,another thing,fact,tried,x,for,any\n", claim + "n,nobody,another thing,fact,tried,x,for,any\n",
                    claim + "n,n,another thing,fact,tried,x,for,any\n", claim.replace(there, "LC_ALL")):
            self.assertEqual(run(here, bad)[0], 1)

    def test_an_incomplete_report_is_not_a_pass(self):
        self.write(one__trx='<TestRun><Results><UnitTestResult testName="pay" /></Results></TestRun>')
        code, out = self.run_tool("summarise-test-results", "one.trx")
        self.assertEqual(code, 1)
        self.assertIn("INCOMPLETE one.trx: 1 without an outcome: pay", out)
        self.write(ok__xml='<testsuite tests="1" failures="0"><testcase name="a"/></testsuite>', bad__xml='<testsuite tests="3" failures="3"/>')
        code, out = self.run_tool("summarise-test-results", ".")
        self.assertEqual(code, 1)
        self.assertIn("bad.xml: announces 3 tests and 3 failures, and details 0 and 0", out)
        (self.tmp / "nested").mkdir()
        (self.tmp / "nested/n.xml").write_text('<testsuites tests="2" failures="1"><testsuite tests="1" failures="0"><testcase name="a"/></testsuite>'
                                               '<testsuite tests="1" failures="1"><testcase name="b"><failure message="no"/></testcase></testsuite></testsuites>')
        self.assertNotIn("INCOMPLETE", self.run_tool("summarise-test-results", "nested")[1])

    def test_decimal_commas_and_wide_rows(self):
        self.write(v__csv="zone;amount\nNorth;10,50\nNorth;1.003,75\n", w__csv="zone;amount\nNorth;12;EXTRA\n", t__csv="zone;amount\nNorth;12;\n")
        ask = "SELECT SUM(amount) AS total FROM v"
        code, out = self.run_tool("query-table", ask, "v.csv")
        self.assertEqual(code, 1)
        self.assertIn("with a decimal comma: --decimal , reads them as numbers", out)
        self.assertIn("1014.25", self.run_tool("query-table", ask, "v.csv", "--decimal", ",")[1])
        self.assertIn("decimal comma", self.run_tool("profile-table", "v.csv")[1])
        for tool, args in (("query-table", ("SELECT * FROM w", "w.csv")), ("profile-table", ("w.csv",))):
            code, out = self.run_tool(tool, *args)
            self.assertEqual(code, 1)
            self.assertIn("row 2 has 3 fields", out)
        self.assertEqual(self.run_tool("profile-table", "t.csv")[0], 0)  # an empty extra field loses nothing

    def test_a_point_that_may_separate_thousands(self):
        """1.250 is 1250 in half the world. Whoever knows the file says it; the program does not guess."""
        self.write(v__csv="client;amount;weight;big\nA;1.250;1.250;1.250.000\nB;980;0.125;2.000\n", j__json='[{"a":"1.250","code":"007"},{"a":"300","code":"12"}]')
        ask = lambda sql, *more, f="v.csv": self.run_tool("query-table", sql, f, *more)
        for sql in ("SELECT sum(amount) FROM v", "SELECT client FROM v WHERE amount > 1000", "SELECT client FROM v ORDER BY amount", "SELECT v.amount*2 FROM v"):
            code, out = ask(sql)
            self.assertEqual(code, 1, sql)
            self.assertIn("1.250 can be 1250 (--decimal ,) or 1.25 (--decimal .)", out)
        self.assertIn("2230", ask("SELECT sum(amount) FROM v", "--decimal", ",")[1])
        self.assertIn("981.25", ask("SELECT sum(amount) FROM v", "--decimal", ".")[1])
        code, out = ask("SELECT client, amount FROM v")  # what is only shown, is shown as it was written
        self.assertEqual((code, "A\t1.250\n" in out, "note: `amount`" in out), (0, True, True))
        self.assertEqual(ask("SELECT count(*) FROM v")[1], "count(*)\n2\n(1 rows)\n")
        for mark in ((), ("--decimal", ","), ("--decimal", ".")):  # with 0.125 in the column there is no doubt
            self.assertIn("1.375", ask("SELECT sum(weight) FROM v", *mark)[1])
        self.assertIn("points between the thousands", ask("SELECT sum(big) FROM v", "--decimal", ".")[1])
        self.assertIn("1252000", ask("SELECT sum(big) FROM v", "--decimal", ",")[1])
        self.assertIn("1.250 can be 1250", self.run_tool("profile-table", "v.csv")[1])
        self.assertIn("1550\t007", ask("SELECT sum(a), min(code) FROM j", "--decimal", ",", f="j.json")[1])  # and a code in JSON is still a code

    def test_the_same_person_is_found_and_relatives_are_kept_apart(self):
        """Invented families: they share surname, address and telephone, and there are twins. One in three people is written down twice, with mistakes."""
        r = random.Random(3)
        first = "Ana Bruno Clara Diego Elena Fabio Gala Hugo Irene Jaime Laura Mario Nuria Oscar Paula Quim Rosa Saul Tania Ulises Vera Xavier Yago Zoe".split()
        last = "Abad Barros Castro Duran Esteve Ferro Gil Haro Iglesias Jurado Lago Mera Nieto Otero Prado Quiroga Rey Souto Tena Ulloa Vidal Yuste Zamora Aldao".split()
        day = lambda: f"{r.randint(1950, 2015)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"
        slip = lambda w, i: w[:i] + w[i + 1] + w[i] + w[i + 2:]
        people, rows = [], []
        for house in range(60):
            home = (f"Calle {r.choice(last)} {r.randint(1, 200)}", f"6{r.randrange(10**8):08d}")
            surname, twins = f"{r.choice(last)} {r.choice(last)}", day()
            births = [day(), twins, twins] if house % 5 == 0 else [day(), day(), day()]
            people += [(f"{house}-{k}", name, surname, birth, *home) for k, (name, birth) in enumerate(zip(r.sample(first, 3), births))]
        for n, (who, name, surname, birth, address, phone) in enumerate(people):
            rows.append((who, name, surname, birth, address, phone))
            if n % 3 == 0:
                y, m, d = birth.split("-")
                rows.append((who, *r.choice([(slip(name, 1), surname), (name, surname.split()[0]), (surname, name)]), f"{d}/{m}/{y}", "", "+34 " + phone))
        r.shuffle(rows)
        book = lambda rows, head: "\n".join([head, *(",".join((str(k), *row)) for k, row in enumerate(rows))]) + "\n"
        self.write(all__csv=book(rows, "n,who,name,surname,birth,address,phone"), once__csv=book(people, "n,who,name,surname,birth,address,phone"),
                   a__csv=book(people[:90], "n,who,name,surname,birth,address,phone"), b__csv=book(people[60:], "n,who,first,last,born,address,phone"))
        fields = ("--compare", "name,surname,birth:date,address,phone:digits")
        ask = lambda f, *more: self.run_tool("match-records", *f, *more, "--limit", "0")
        pairs = lambda out: {(x[0], x[1]): x[3] for x in (l.split("\t") for l in out.splitlines()) if len(x) > 4 and x[0] != "a"}
        whose = {str(k): row[0] for k, row in enumerate(rows)}
        code, out = ask(["all.csv"], *fields, "--shared", "surname,address,phone", "--id", "n")
        found = pairs(out)
        same = [p for p, verdict in found.items() if verdict == "same"]
        self.assertEqual((code, [p for p in same if whose[p[0]] != whose[p[1]]]), (0, []))
        self.assertGreaterEqual(len(same), 55)  # of the 60 that are there
        self.assertNotIn("Ana", out)  # the data of the people stay in the file
        self.assertIn(" | ", ask(["all.csv"], *fields, "--shared", "surname,address,phone", "--show")[1])
        # Without saying what families share, brothers pass for one person: it is not taken for granted, and it is seen.
        code, out = ask(["all.csv"], *fields)
        self.assertEqual(code, 1)
        self.assertIn("two brothers pass for one person", out)
        self.assertIn("if they can be relatives or colleagues", ask(["all.csv"], *fields, "--shared", "none")[1])
        # Nobody is repeated: nobody is found.
        self.assertIn("same: 0 pairs", ask(["once.csv"], *fields, "--shared", "surname,address,phone")[1])
        # Two files, with other names for the columns.
        code, out = ask(["a.csv", "b.csv"], "--compare", "name=first,surname=last,birth=born:date,address,phone:digits", "--shared", "surname,address,phone", "--id", "who", "--block", "birth,phone")
        self.assertEqual((code, sorted(p for p, verdict in pairs(out).items() if verdict == "same")), (0, sorted((x[0], x[0]) for x in people[60:90])))
        self.assertEqual(pairs(out).get(("20-1", "20-2")), "look")  # twins: somebody has to look

    def test_what_it_cannot_match_is_said(self):
        self.write(d__csv="name,birth,code\nAna Rey,03/04/1990,7\nRey Ana,1990-04-03,7\nEva Gil,no,9\n", wide__csv="a,b\n1,2\n1,2,3\n", twice__csv="a,a\n1,2\n3,4\n", one__csv="a,b\n1,2\n",
                   big__csv="a,b\n" + "".join(f"{k},{k}\n" for k in range(1800)))
        ask = lambda f, *more: self.run_tool("match-records", f, "--compare", more[0], "--shared", *(more[1:] or ("none",)))
        code, out = ask("d.csv", "name,birth:date,code:exact")
        self.assertEqual((code, "of birth, 1 could not be read" in out), (0, True))
        for f, more, said in (("wide.csv", ("a,b",), "row 3 has 3 values and the header 2"), ("twice.csv", ("a,b",), "2 columns “a”"), ("one.csv", ("a,b",), "one record"),
                              ("d.csv", ("name,age",), "no column “age”"), ("d.csv", ("name",), "two fields or more"), ("d.csv", ("name,code", "name,code"), "nothing tells one from another"),
                              ("d.csv", ("name,code:number",), "not a kind"), ("big.csv", ("a,b",), "too many to compare all")):
            code, out = ask(f, *more)
            self.assertEqual((code, said in out), (1, True), out)

    def test_values_that_only_look_the_same(self):
        self.write(m__json='[{"x":1},{"x":"1"}]', a__json='{"n":0.1234567890123456789,"k":1.0}', b__json='{"n":0.1234567890123456790,"k":1}')
        self.assertIn("2 distinct", self.run_tool("profile-table", "m.json")[1])
        out = self.run_tool("compare-json", "a.json", "b.json")[1]
        self.assertIn("1 differences", out)
        self.assertIn("0.1234567890123456789 -> 0.1234567890123456790", out)

    def test_every_agent_is_governed_the_same(self):
        for path in (".claude/settings.json", ".codex/config.toml", ".gemini/settings.json", "GEMINI.md", ".vscode/mcp.json", "opencode.json",
                     ".claude/skills/x/SKILL.md", ".claude/agents/reviewer.md", ".claude/commands/x.md"):
            self.assertIn("risk: critical", self.run_tool("classify-change-risk", path)[1], path)
        self.assertIn("risk: medium", self.run_tool("classify-change-risk", "app/config.toml")[1])
        self.assertIn("rule of this project", self.run_tool("classify-change-risk", "app/config.toml", "--rule", "critical:app/*.toml")[1])
        self.assertEqual(self.run_tool("classify-change-risk", "a.py", "--rule", "huge:a.py")[0], 2)

    def test_a_claim_is_kept_by_its_figure_and_sulphites_are_not_guessed(self):
        box = self.sample("calculate-nutrition-label")
        label = lambda *a: self.run_tool("calculate-nutrition-label", "recipe.csv", "specs.csv", *a, cwd=box)[1]
        self.assertIn("reached, at most 0.90 g", label("--compare", "salt=1.2"))  # 1.2 × 0.75, not 0.89
        self.assertIn("no more energy than the reference: not checked", label("--compare", "sugars=8"))
        specs = (box / "specs.csv").read_text("utf-8")
        (box / "specs.csv").write_text(specs.replace("5,mg,0\n", "5,mg,\n"), "utf-8")
        self.assertIn("sulphites: no figure for tomato", label())
        (box / "specs.csv").write_text("\n".join(r.rsplit(",", 1)[0] for r in specs.splitlines()) + "\n", "utf-8")
        self.assertNotIn("sulphites", label())  # without the column, sulphites are not looked at

    def test_half_a_kit_is_one_kit(self):
        self.write(r__csv="item,rate,unit,by,kg\nfirst aid kits,0.02,kit,person,4\nsoap,0.1,bar,person,0.1\n")
        out = self.run_tool("estimate-field-supplies", "r.csv", "--people", "25", "--days", "1")[1]
        self.assertIn("first aid kits: 1 kit, 4 kg", out)
        self.assertIn("soap: 3 bar", self.run_tool("estimate-field-supplies", "r.csv", "--people", "30", "--days", "1")[1])

    def test_holidays_in_another_order_are_not_skipped(self):
        self.write(off__txt="25/12/2026\n01/01/2027\n", iso__txt="# updated 01/12/2026\n2026-12-25\n2027-01-01\n2027-01-06\n", empty__txt="",
                   span__txt="2026-12-24/2026-12-26\n2027-01-01\n")
        days = lambda name: self.run_tool("count-working-days", "2026-12-21", "2027-01-08", "--off-file", name)
        code, out = days("off.txt")
        self.assertEqual(code, 1)
        self.assertIn("“25/12/2026” is not YYYY-MM-DD", out)
        self.assertEqual(days("iso.txt"), (0, "12 working days in 19 days: 4 at weekends, 3 holidays\n"))
        self.assertEqual(days("empty.txt")[0], 0)
        self.assertEqual(days("span.txt")[0], 0)  # its ISO dates are read; nothing is taken for d/m/yyyy

    def test_utc_needs_no_time_zone_database(self):
        out = self.run_tool("resolve-time-window", "el trimestre pasado", "--today", "2026-12-27")[1]
        self.assertIn(">= 2026-07-01T00:00:00+00:00 and < 2026-10-01T00:00:00+00:00", out)

    def test_a_pretraining_plan_is_sized_from_its_sources(self):
        gpt2 = ("--layers", "12", "--width", "768", "--heads", "12", "--context", "1024", "--learned-positions")
        code, out = self.run_tool("size-a-pretraining-run", *gpt2, "--json")
        got = json.loads(out)
        self.assertEqual((code, round(got["parameters"] / 1e6)), (0, 124))  # GPT-2 small, as nanoGPT counts it
        self.assertEqual(got["tokens_per_parameter"], 20.0)  # Chinchilla's smallest row, below its table
        for params, flops in (("400e6", "1.92e+19"), ("1e9", "1.21e+20")):  # Chinchilla's Table 3
            self.assertIn(f"compute: {flops} FLOPs", self.run_tool("size-a-pretraining-run", "--params", params)[1])
        # nanoGPT's own run: 295 B tokens in about four days on eight A100
        code, out = self.run_tool("size-a-pretraining-run", *gpt2, "--tokens", "294.9e9", "--gpus", "8", "--peak", "312", "--throughput", "106700")
        self.assertIn("4.0 days", out)
        self.assertIn("29 % of its peak", out)
        # Mixed precision and Adam: 16 bytes per parameter, and ZeRO 3 splits all of them
        code, out = self.run_tool("size-a-pretraining-run", *gpt2, "--gpus", "4", "--zero", "3", "--json")
        self.assertAlmostEqual(json.loads(out)["states_gb"], round(124.37376e6 * 16 / 4 / 1e9, 2), places=2)
        code, out = self.run_tool("size-a-pretraining-run", *gpt2, "--memory", "8", "--micro-batch", "16")
        self.assertEqual(code, 1)
        self.assertIn("it does not fit", out)
        self.assertIn("seen 20.2 times: it hardly helps", self.run_tool("size-a-pretraining-run", "--params", "1e9", "--unique", "1e9")[1])
        self.assertIn("give --layers and --width, or --params", self.run_tool("size-a-pretraining-run")[1])

    def test_a_waf_rule_is_judged_on_the_day_it_did_not_see(self):
        tool = "replay-a-waf-rule"
        # Too little history: matching nothing is not enough to show less than 0.1 %
        self.write(short__jsonl="".join(json.dumps({"time": f"2026-11-0{1 + i % 2}T10:00:00Z", "ip": f"10.0.0.{i}"}) + "\n"
                                        for i in range(40)))
        code, out = self.run_tool(tool, "short.jsonl", "--when", "path^/wp-")
        self.assertEqual(code, 1)
        self.assertIn("With 40 requests no rule can show less than 0.1%: it needs 3,838 or more.", out)
        # Clean over the week, not on its last day: one client on a shared exit, seen only that day
        week = [{"time": f"2026-11-0{d}T10:00:00Z", "ip": f"10.0.{i % 50}.1", "asn": 64496, "ua": "Mozilla/5.0",
                 "http": {"path": "/"}} for d in range(1, 8) for i in range(3000)]
        week += [{"time": "2026-11-07T11:00:00+01:00", "ip": "10.9.9.9", "asn": "AS13335", "ua": "curl/8.5",
                  "http": {"path": "/API/x"}}] * 12
        self.write(week__jsonl="".join(json.dumps(r) + "\n" for r in week) + "not json\n")
        rule = ["week.jsonl", "--when", "ua~CURL|wget", "--when", "http.path!^/api", "--when", "asn=AS13335|64500"]
        code, out = self.run_tool(tool, *rule)
        self.assertEqual(code, 1)
        self.assertIn('ua contains "CURL" or "wget" and http.path does not start with "/api" and asn is AS13335 or 64500',
                      out)
        self.assertIn("Left out: 1 line that could not be read", out)
        self.assertIn("Held out, 2026-11-07: 12 of 3,012; at most 0.696%", out)
        self.assertIn("Does not pass: at most 0.1% of the whole history, but up to 0.696% of the days held out.", out)
        self.assertIn("Clients reached: 1 of 51", out)
        self.assertIn("Most reached network: asn AS13335, 12 of its 12 requests, 100%", out)
        self.assertIn("Shared exit: asn 13335", out)
        code, out = self.run_tool(tool, *rule, "--holdout", "0")
        self.assertEqual(code, 0)
        self.assertIn("Passes: at most 0.1% of the whole history; no day could be held out.", out)
        # Known actors are left out before counting, and said
        out = self.run_tool(tool, *rule, "--skip", "ip=10.9.9.9")[1]
        self.assertIn("Left out: 1 line that could not be read and 12 requests by --skip", out)
        self.assertIn("Matched: 0 requests", out)
        # The prefix keeps case, as most WAF expressions do: /api/x is left out of the rule
        self.assertIn("Matched: 0 requests", self.run_tool(tool, "week.jsonl", "--when", "http.path^/api")[1])
        # CSV, grouped lines, epoch times and offsets, in UTC; the window counts clients and 4xx
        self.write(past__csv="time,ip,n,status\n1767225600,a,5000,200\n2026-01-01T00:30:00+01:00,b,3000,200\n",
                   now__csv="time,ip,n,status\n2026-01-02T10:00:00Z,c,90,404\n2026-01-02T10:00:00Z,a,10,200\n")
        out = self.run_tool(tool, "past.csv", "--when", "ip=c", "--count", "n", "--window", "now.csv")[1]
        self.assertIn("History: 8,000 requests on 2 days (2025-12-31 to 2026-01-01, UTC), 2 clients", out)
        self.assertIn("Window: 90 of 100 requests, 90%; 90 of 90 answered 4xx, 100%; 1 of 2 clients", out)
        self.assertIn("Passes: at most 0.1% of the whole history and of the days held out.", out)
        # A condition it cannot read, and a file that is not there, are errors, not a pass
        code, out = self.run_tool(tool, "week.jsonl", "--when", "ua")
        self.assertEqual(code, 2)
        self.assertIn("write FIELD=VALUE, FIELD^PREFIX or FIELD~TEXT", out)
        code, out = self.run_tool(tool, "missing.jsonl", "--when", "ua~curl")
        self.assertNotEqual(code, 0)
        self.assertIn("error: missing.jsonl", out)

    def test_a_recording_is_laid_out_from_what_local_engines_wrote(self):
        box = self.tmp / "rec"
        (box / "screen").mkdir(parents=True)
        (box / "speech-1.jsonl").write_text('{"start": 1.5, "end": 3, "text": "Hola a todos, empezamos"}\n{"start": 90, "end": 92, "text": "Adiós"}\n', "utf-8")
        (box / "frames.log").write_text("[Parsed_showinfo_1 @ 0x1] n:   0 pts:      0 pts_time:0       duration:1\n"
                                        "[Parsed_showinfo_1 @ 0x1] n:   1 pts:  75000 pts_time:75      duration:1\n", "utf-8")
        (box / "screen" / "000001.txt").write_text("Orden del día\n·\n", "utf-8")
        (box / "screen" / "000002.txt").write_text("Orden del día\nPunto 2\n", "utf-8")
        code, out = self.run_tool("build-a-recording-timeline", str(box), "--json", "--names", "1=yo")
        self.assertEqual(code, 0, out)
        self.assertEqual([(e["t"], e["kind"], e["source"], e["text"]) for e in json.loads(out)["entries"]],
                         [(0.0, "screen", "frame 000001", "Orden del día"), (1.5, "speech", "yo", "Hola a todos, empezamos"),
                          (75.0, "screen", "frame 000002", "Punto 2"), (90.0, "speech", "yo", "Adiós")])
        code, out = self.run_tool("build-a-recording-timeline", str(box), "--from", "1:00", "--to", "80")
        self.assertEqual(out.splitlines()[2:], ["[00:01:15] screen (frame 000002): Punto 2"])
        # Notes: a time where nothing happens, one after the end, a quotation nobody said; the words of one that was said, in another form.
        (self.tmp / "notes.md").write_text("- [00:00:02] «Hola a todos, empezamos»\n- [00:01:15] slide «Punto 2 del orden»\n"
                                           "- [00:00:40] «nadie dijo esto nunca»\n- [00:02:30] end\n", "utf-8")
        code, out = self.run_tool("build-a-recording-timeline", str(box), "--notes", str(self.tmp / "notes.md"))
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(), ["notes.md: 4 times and 3 quotations checked against rec; 4 do not hold",
                                            "does not hold: [00:00:40] nothing is said, shown or marked within 30 s",
                                            "does not hold: [00:02:30] is after the end of the recording (00:01:32)",
                                            'does not hold: quotation not in a transcript nor on the screen: "Punto 2 del orden"',
                                            'does not hold: quotation not in a transcript nor on the screen: "nadie dijo esto nunca"'])
        (self.tmp / "notes.md").write_text("- [00:00:02] «hola, a todos empezamos»\n", "utf-8")
        self.assertEqual(self.run_tool("build-a-recording-timeline", str(box), "--notes", str(self.tmp / "notes.md"))[0], 0)
        (box / "speech-1.jsonl").write_text('{"start": 1}\n', "utf-8")
        self.assertEqual(self.run_tool("build-a-recording-timeline", str(box)), (2, "error: speech-1.jsonl:1: a line needs start, end and text\n"))
        (self.tmp / "empty").mkdir()
        self.assertEqual(self.run_tool("build-a-recording-timeline", str(self.tmp / "empty"))[0], 1)
        self.assertEqual(self.run_tool("build-a-recording-timeline", str(self.tmp / "nowhere"))[0], 2)

    def test_a_calendar_is_read_occurrence_by_occurrence(self):
        tool = "read-an-ics-calendar"
        head = "BEGIN:VCALENDAR\r\nVERSION:2.0\r\n"
        zone = ("BEGIN:VTIMEZONE\r\nTZID:Custom Zone\r\nBEGIN:STANDARD\r\nDTSTART:16010101T030000\r\nTZOFFSETFROM:+0200\r\n"
                "TZOFFSETTO:+0100\r\nRRULE:FREQ=YEARLY;BYDAY=-1SU;BYMONTH=10\r\nEND:STANDARD\r\nBEGIN:DAYLIGHT\r\n"
                "DTSTART:16010101T020000\r\nTZOFFSETFROM:+0100\r\nTZOFFSETTO:+0200\r\nRRULE:FREQ=YEARLY;BYDAY=-1SU;BYMONTH=3\r\n"
                "END:DAYLIGHT\r\nEND:VTIMEZONE\r\n")
        weekly = ("BEGIN:VEVENT\r\nUID:w\r\nDTSTART;TZID=Europe/Madrid:20270104T090000\r\nDTEND;TZID=Europe/Madrid:20270104T093000\r\n"
                  "RRULE:FREQ=WEEKLY;COUNT=3\r\nSUMMARY:Sync\r\nEND:VEVENT\r\n")
        moved = ("BEGIN:VEVENT\r\nUID:w\r\nRECURRENCE-ID;TZID=Europe/Madrid:20270111T090000\r\n"
                 "DTSTART;TZID=Europe/Madrid:20270112T100000\r\nDTEND;TZID=Europe/Madrid:20270112T103000\r\nSUMMARY:Sync\r\nEND:VEVENT\r\n")
        tail = "END:VCALENDAR\r\n"

        def run(body, *extra):
            self.write(cal__ics=head + body + tail)
            code, out = self.run_tool(tool, "cal.ics", "--from", "2027-01-01", "--to", "2027-01-31", "--tz", "Europe/Madrid", "--json", *extra)
            self.assertEqual(code, 0, out)
            return json.loads(out)

        before = {o["recurrence_id"]: o for o in run(weekly)["occurrences"]}
        self.assertEqual(len(before), 3)  # COUNT counts the first start
        after = {o["recurrence_id"]: o for o in run(weekly + moved)["occurrences"]}
        self.assertEqual(len(after), 3)
        # A moved occurrence keeps its key and changes its revision
        rid = "20270111T080000Z"
        self.assertEqual(after[rid]["id"], before[rid]["id"])
        self.assertNotEqual(after[rid]["revision"], before[rid]["revision"])
        self.assertEqual(after[rid]["start"], "2027-01-12T10:00:00+01:00")
        # A cancelled one stays, marked, so what was prepared for it can be withdrawn
        cancel = moved.replace("SUMMARY:Sync", "STATUS:CANCELLED\r\nSUMMARY:Sync")
        self.assertEqual(run(weekly + cancel)["occurrences"][1]["status"], "cancelled")
        # A zone known only by its VTIMEZONE follows its daylight saving time
        summer = "BEGIN:VEVENT\r\nUID:s\r\nDTSTART;TZID=Custom Zone:20270715T100000\r\nDURATION:PT1H\r\nSUMMARY:Summer\r\nEND:VEVENT\r\n"
        self.write(cal__ics=head + zone + summer + tail)
        out = json.loads(self.run_tool(tool, "cal.ics", "--from", "2027-07-15", "--to", "2027-07-15", "--json")[1])
        self.assertEqual(out["occurrences"][0]["start"], "2027-07-15T08:00:00+00:00")
        # The last workday of each month, a leap day and a daily rule since 1970
        rules = ("BEGIN:VEVENT\r\nUID:l\r\nDTSTART:20270129T080000Z\r\nDURATION:PT30M\r\n"
                 "RRULE:FREQ=MONTHLY;BYDAY=MO,TU,WE,TH,FR;BYSETPOS=-1\r\nSUMMARY:Last workday\r\nEND:VEVENT\r\n"
                 "BEGIN:VEVENT\r\nUID:p\r\nDTSTART;VALUE=DATE:20240229\r\nRRULE:FREQ=YEARLY\r\nSUMMARY:Leap day\r\nEND:VEVENT\r\n"
                 "BEGIN:VEVENT\r\nUID:d\r\nDTSTART:19700101T090000Z\r\nDURATION:PT1H\r\nRRULE:FREQ=DAILY\r\nSUMMARY:Daily\r\nEND:VEVENT\r\n")
        self.write(cal__ics=head + rules + tail)
        out = json.loads(self.run_tool(tool, "cal.ics", "--from", "2028-02-28", "--to", "2028-02-29", "--json")[1])
        seen = sorted((o["title"], o["start"][:10]) for o in out["occurrences"])
        self.assertEqual(seen, [("Daily", "2028-02-28"), ("Daily", "2028-02-29"), ("Last workday", "2028-02-29"),
                                ("Leap day", "2028-02-29")])
        # What it cannot expand or resolve is said, not hidden
        odd = ("BEGIN:VEVENT\r\nUID:o\r\nDTSTART;TZID=Nowhere/Zone:20270105T100000\r\nDURATION:PT1H\r\n"
               "RRULE:FREQ=DAILY;BYHOUR=10,15\r\nSUMMARY:Odd\r\nEND:VEVENT\r\n")
        out = run(odd)
        self.assertEqual(len(out["occurrences"]), 1)
        self.assertTrue(any("Nowhere/Zone" in w for w in out["warnings"]))
        self.assertTrue(any("BYHOUR" in w for w in out["warnings"]))
        self.write(cal__ics="not a calendar\n")
        code, out = self.run_tool(tool, "cal.ics", "--from", "2027-01-01", "--to", "2027-01-02")
        self.assertNotEqual(code, 0)
        self.assertIn("not an iCalendar file", out)

    def test_underlined_headings_are_headings(self):
        self.write(a__md="First part\n===========\n\nSecond\n------\n\n[one](#first-part) [two](#second) [no](#third)\n\n- item\n---\n")
        out = self.run_tool("check-markdown-links", "a.md")[1]
        self.assertIn("3 relative links in 1 files, 1 broken", out)


if __name__ == "__main__":
    unittest.main()
