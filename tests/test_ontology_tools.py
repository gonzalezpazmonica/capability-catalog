"""The four tools of ontologies: what they read, what they find, and that nothing is lost on the way to a drawing and back."""
import base64, json, os, re, subprocess, sys, tempfile, time, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "capabilities" / "knowledge" / "ontology"
RDF, RDFS, OWL, XSD = "http://www.w3.org/1999/02/22-rdf-syntax-ns#", "http://www.w3.org/2000/01/rdf-schema#", "http://www.w3.org/2002/07/owl#", "http://www.w3.org/2001/XMLSchema#"
HEAD = f"""@prefix : <https://example.org/m#> .
@prefix owl: <{OWL}> .
@prefix rdfs: <{RDFS}> .
@prefix xsd: <{XSD}> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
"""
START = HEAD.count("\n")
SAME = "0 gone, 0 new, 0 changed"


def exported(graph):
    """What Sirdar Studio writes in Turtle from a diagram, as its code says at commit 3c11578."""
    rdf, out = graph["rdf"], []
    spaces = {"rdf": RDF, "rdfs": RDFS, "owl": OWL, "xsd": XSD, **{p["prefix"]: p["namespace"] for p in rdf["prefixes"]}}

    def full(name):
        prefix, _, rest = name.strip().partition(":")
        return name if re.match(r"https?://|urn:", name) else spaces[prefix] + rest if rest and prefix in spaces else rdf["baseIri"] + name.strip()

    def text(value, lang="", kind=""):
        return json.dumps(value, ensure_ascii=False) + (f"@{lang}" if lang else f"^^<{kind}>" if kind else "")

    def value(raw, kind=""):
        marked = re.fullmatch(r'"(.*)"(?:@([A-Za-z-]+)|\^\^(\S+))', raw, re.S)
        return text(marked[1], marked[2] or "", full(marked[3]) if marked[3] else "") if marked else text(raw, "", kind)

    def joined(s, p, classes):
        classes = list(dict.fromkeys(classes))
        out.append(f"<{s}> <{p}> " + (f"<{classes[0]}>" if len(classes) == 1 else f"[ a <{OWL}Class> ; <{OWL}unionOf> ( {' '.join(f'<{c}>' for c in classes)} ) ]") + " .")

    name = {n["id"]: full(n["iri"]) for n in graph["nodes"]}
    classes = {n["id"] for n in graph["nodes"] if n["layer"] == "ontology"}
    keys, joins = {}, {}
    for n in graph["nodes"]:
        s = name[n["id"]]
        out.append(f"<{s}> a <{OWL}{'Class' if n['id'] in classes else 'NamedIndividual'}> .")
        out += [f"<{s}> <{RDFS}label> {text(n['caption'], n['language'])} ."] * bool(n["caption"])
        for k, v in n["properties"].items():
            if n["id"] in classes and full(k) != RDFS + "comment":
                keys.setdefault(full(k), []).append((s, v))
    for n in graph["nodes"]:
        for k, v in n["properties"].items():
            if n["id"] not in classes or full(k) == RDFS + "comment":
                ranges = {full(r) for _, r in keys.get(full(k), ()) if r}
                out.append(f"<{name[n['id']]}> <{full(k)}> {value(v, ranges.pop() if len(ranges) == 1 else '')} .")
    for a in graph["relationships"]:
        s, p, o = name[a["fromId"]], full(a["type"]), name[a["toId"]]
        if {a["fromId"], a["toId"]} <= classes and not p.startswith((RDFS, OWL)):
            joins.setdefault(p, []).append((s, o))
        else:
            out.append(f"<{s}> <{p}> <{o}> .")
    for p, pairs in joins.items():
        out.append(f"<{p}> a <{OWL}ObjectProperty> .")
        joined(p, RDFS + "domain", [s for s, _ in pairs])
        joined(p, RDFS + "range", [o for _, o in pairs])
        its = next(x for x in rdf["objectProperties"] if full(x["name"]) == p)
        out += [f"<{p}> a <{OWL}{k.capitalize()}Property> ." for k in ("functional", "transitive", "symmetric") if its[k]]
        out += [f"<{p}> <{q}> <{full(its[k])}> ." for k, q in (("subPropertyOf", RDFS + "subPropertyOf"), ("inverseOf", OWL + "inverseOf")) if its[k]]
    for p, rows in keys.items():
        out.append(f"<{p}> a <{OWL}DatatypeProperty> .")
        joined(p, RDFS + "domain", [s for s, _ in rows])
        if any(r for _, r in rows):
            joined(p, RDFS + "range", [full(r) for _, r in rows if r])
    term = lambda t: f"<{name[t['node']]}>" if "node" in t else "_:" + t["blank"] if "blank" in t else f"<{t['iri']}>" if "iri" in t else text(t["text"], t.get("language", ""), t.get("datatype", {}).get("iri", ""))
    return "\n".join(out + [" ".join(map(term, h)) + " ." for h in rdf.get("hidden", ())]) + "\n"


class Tests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name)

    def run_tool(self, tool, *args, wants=0):
        env = {"PATH": os.environ["PATH"], "HOME": str(self.tmp), "LC_ALL": "C.UTF-8"}
        done = subprocess.run([sys.executable, str(HERE / tool / "tool.py"), *map(str, args)], cwd=self.tmp, env=env, capture_output=True, encoding="utf-8", timeout=60)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.returncode, wants, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def write(self, name, body, head=HEAD):
        (self.tmp / name).write_text(head + body, "utf-8")
        return self.tmp / name

    def check(self, body, wants=1):
        return self.run_tool("check-ontology", self.write("m.ttl", body), "--limit", "0", wants=wants)

    def test_the_reader_is_the_same_text_in_the_three(self):
        block = lambda tool: re.search(r"# --- The reader\..*?# --- End of the reader ---", (HERE / tool / "tool.py").read_text("utf-8"), re.S)[0]
        self.assertEqual(len({block(t) for t in ("check-ontology", "read-ontology", "draw-ontology")}), 1)
        resolve = lambda tool: re.search(r"def resolve\(.*?\n\n\n", (HERE / tool / "tool.py").read_text("utf-8"), re.S)[0]
        self.assertEqual(resolve("check-ontology"), resolve("convert-rdf-xml-to-turtle"))

    def test_the_readme_shows_what_the_tool_prints(self):
        for tool, args, wants in (("check-ontology", ("broken.ttl",), 1), ("check-ontology", ("clinic.ttl",), 0), ("read-ontology", ("clinic.ttl", "--lang", "es"), 0),
                                  ("draw-ontology", ("clinic.ttl", "--lang", "es"), 0), ("convert-rdf-xml-to-turtle", ("clinic.owl",), 0)):
            with self.subTest(f"{tool} {args}"):
                sample, readme = HERE / tool / "sample" / args[0], (HERE / tool / "README.md").read_text("utf-8")
                out = self.run_tool(tool, sample, *args[1:], wants=wants)
                self.assertRegex(readme, r"```(text|mermaid|turtle)\n" + re.escape(out) + "```")
                if tool.startswith("convert"):
                    self.assertIn(f"of {len(sample.read_text('utf-8')):,} characters, `python3 ../tool.py clinic.owl` prints {len(out)}:", readme)

    def test_the_sample_can_go_to_a_reasoner(self):
        # HermiT stops at xsd:date, which OWL 2 does not have, and OWL 2 asks for this type in what is counted.
        for tool in ("read-ontology", "draw-ontology"):
            body = (HERE / tool / "sample/clinic.ttl").read_text("utf-8")
            self.assertIn('owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger', body)
            self.assertNotRegex(body, r"xsd:date\b")

    def test_every_form_of_turtle_says_the_same(self):
        long = self.write("long.ttl", """
            BASE <https://example.org/m>
            PREFIX x: <https://example.org/a/b/>
            <#Dog> a owl:Class ; rdfs:label 'Dog'@en-GB, \"\"\"El "perro"
de casa\"\"\"@es ;; rdfs:comment "a\\tb \\u00f1 \\"c\\"" .   # a comment, with <this> and "that"
            <#Dog> rdfs:subClassOf [ a owl:Class ; owl:unionOf ( :Pet <../../m#Beast> ) ], x:c\\,d, x:%20 .
            [] :says true, -5, 4.5, 1e3, "x"^^xsd:token .
            [ :of :Dog ] .
        """)
        short = self.write("short.nt", f"""
            <https://example.org/m#Dog> <{RDF}type> <{OWL}Class> .
            <https://example.org/m#Dog> <{RDFS}label> "Dog"@en-gb .
            <https://example.org/m#Dog> <{RDFS}label> "El \\"perro\\"\\nde casa"@es .
            <https://example.org/m#Dog> <{RDFS}comment> "a\\tb ñ \\"c\\"" .
            <https://example.org/m#Dog> <{RDFS}subClassOf> _:u .
            _:u <{RDF}type> <{OWL}Class> .
            _:u <{OWL}unionOf> _:l1 .
            _:l1 <{RDF}first> <https://example.org/m#Pet> .
            _:l1 <{RDF}rest> _:l2 .
            _:l2 <{RDF}first> <https://example.org/m#Beast> .
            _:l2 <{RDF}rest> <{RDF}nil> .
            <https://example.org/m#Dog> <{RDFS}subClassOf> <https://example.org/a/b/c,d> .
            <https://example.org/m#Dog> <{RDFS}subClassOf> <https://example.org/a/b/%20> .
            _:v <https://example.org/m#says> "true"^^<{XSD}boolean> .
            _:v <https://example.org/m#says> "-5"^^<{XSD}integer> .
            _:v <https://example.org/m#says> "4.5"^^<{XSD}decimal> .
            _:v <https://example.org/m#says> "1e3"^^<{XSD}double> .
            _:v <https://example.org/m#says> "x"^^<{XSD}token> .
            _:w <https://example.org/m#of> <https://example.org/m#Dog> .
        """, head="")
        self.assertIn(SAME, self.run_tool("read-ontology", long, "--against", short))

    def test_what_cannot_be_read_comes_out_at_once_with_its_line(self):
        out = self.check(':a :b "x"\n:c :d :e .\n:f foaf:name "z" .\n:h :i "ok"@es .\n:j :k "un\\q" .\n')
        for line, text in ((1, "a “.” is missing before :c"), (3, "the prefix foaf: is not declared"), (5, "\\q is not an escape")):
            self.assertIn(f"line {START + line}: {text}", out)
        self.assertIn("the rest is checked once it can be read", out)
        for body, what in ((b"\xff\xfe", "is not in UTF-8"), (b"<?xml version='1.0'?><rdf:RDF/>", "convert-rdf-xml-to-turtle"), (b'{"@context": {}}', "robot convert")):
            (self.tmp / "odd").write_bytes(body)
            self.assertIn(what, self.run_tool("check-ontology", "odd", wants=1))

    def test_a_sound_model_has_nothing_to_say(self):
        out = self.run_tool("check-ontology", HERE / "read-ontology/sample/clinic.ttl")
        self.assertIn("wrong: nothing\nto look at: nothing", out)

    def test_what_a_class_must_have_puts_it_in_a_domain(self):
        # The ice cream of the Pizza tutorial: it has a topping, only pizzas have toppings, and it is not a pizza.
        body = """:Pizza a owl:Class ; owl:disjointWith :IceCream . :Topping a owl:Class .
            :IceCream a owl:Class ; rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :has ; owl:{} :Topping ] .
            :has a owl:ObjectProperty ; rdfs:domain :Pizza ."""
        self.assertIn(":IceCream can have nothing in it", self.check(body.replace("{}", "someValuesFrom")))
        self.assertIn("wrong: nothing", self.check(body.replace("{}", "allValuesFrom"), wants=0))

    def test_a_name_that_may_come_from_an_import_is_not_taken_for_wrong(self):
        body = ":A a owl:Class ; rdfs:subClassOf :Elsewhere . :B a owl:Class . :C a owl:Class .\n"
        self.assertIn(":Elsewhere is used as a class and nothing declares it here", self.check(body, wants=0))
        self.assertIn("unless an import does", self.check(body + "<https://example.org/m> a owl:Ontology ; owl:imports <https://example.org/other> .", wants=0))
        self.assertIn(":Vetrinary?", self.check(":Vetrinary a owl:Class . :A a owl:Class ; rdfs:subClassOf :Veterinary ."))
        # Two codes that differ in a figure are two things, not a typo.
        self.assertIn("wrong: nothing", self.check(":X_0001 a owl:Class . :A a owl:Class ; rdfs:subClassOf :X_0002 .", wants=0))

    def test_values_are_measured_against_their_type_and_their_range(self):
        body = ":n a owl:DatatypeProperty ; rdfs:range xsd:{} . :x :n {} ."
        for kind, good, bad in (("nonNegativeInteger", "5", "-5"), ("decimal", "5", '"5"'), ("date", '"2024-02-29"^^xsd:date', '"2023-02-29"^^xsd:date'),
                                ("dateTime", '"2024-02-29T10:00:00Z"^^xsd:dateTime', '"2024-02-29"^^xsd:dateTime'), ("boolean", "true", '"yes"^^xsd:boolean'), ("double", "1e3", "1.5"), ("string", '"a"', '"a"@es')):
            with self.subTest(kind):
                self.assertIn("wrong: nothing", self.check(body.format(kind, good), wants=0))
                self.assertIn("wrong: 1", self.check(body.format(kind, bad)))

    def test_a_thesaurus_has_one_preferred_name_and_no_contradictions(self):
        out = self.check(""":a a skos:Concept ; skos:prefLabel "Dog"@en, "Hound"@en, "Perro"@es ; skos:broader :b ; skos:related :c .
            :b a skos:Concept ; skos:broader :c . :c a skos:Concept ; skos:prefLabl "Animal"@en .""")
        for text in (":a has 2 preferred labels in en", ":a and :c are related, and one is broader", "skos:prefLabl does not exist: skos:prefLabel?"):
            self.assertIn(text, out)

    def test_what_changed_is_said_by_name_and_not_by_line(self):
        old = self.write("old.ttl", ':Dog a owl:Class ; rdfs:label "Perro"@es . :Owner a owl:Class ; rdfs:label "Dueña"@es .\n:of a owl:ObjectProperty ; rdfs:domain :Dog ; rdfs:range [ a owl:Class ; owl:unionOf ( :Owner :Dog ) ] .')
        new = self.write("new.ttl", f'@prefix m: <https://example.org/m#> .\nm:of rdfs:range [ owl:unionOf ( m:Dog m:Keeper ) ; a owl:Class ] ; a owl:ObjectProperty .\nm:Keeper a owl:Class ; rdfs:label "Dueña"@es . m:Dog rdfs:label "Perro"@es ; a owl:Class .')
        out = self.run_tool("read-ontology", new, "--against", old)
        for text in ("1 gone, 1 new, 1 changed", "gone: Owner “Dueña”, or it is now Keeper", "- rdfs:domain Dog", "- rdfs:range (Dog or Owner)", "+ rdfs:range (Dog or Keeper)"):
            self.assertIn(text, out)
        self.assertNotIn("  Dog", out)

    def test_a_large_model_is_read_from_the_top(self):
        body = ":T a owl:Class .\n" + "".join(f":G{g} a owl:Class ; rdfs:subClassOf :T .\n" + "".join(f":C{g}_{n} a owl:Class ; rdfs:subClassOf :G{g} .\n" for n in range(40)) for g in range(8))
        out = self.run_tool("read-ontology", self.write("big.ttl", body))
        self.assertIn("    G7  (+40 under it)", out)
        self.assertLess(out.count("\n"), 60)
        self.assertIn("rdfs:subClassOf: G3", self.run_tool("read-ontology", "big.ttl", "--of", "C3_7"))
        self.assertIn("“nothing” is not here", self.run_tool("read-ontology", "big.ttl", "--of", "nothing", wants=1))
        self.assertIn("say with --of which one", self.run_tool("draw-ontology", "big.ttl", wants=1))
        self.assertIn("G3 <|-- C3_7", self.run_tool("draw-ontology", "big.ttl", "--of", "C3_7"))

    def link(self, *args):
        page = self.run_tool("draw-ontology", *args, "--page")
        return page, json.loads(base64.b64decode(re.search(r'href="https://studio\.sirdar\.se/#/import/json=([^"]+)"', page)[1]))["graph"]

    def test_nothing_is_lost_on_the_way_to_a_drawing_and_back(self):
        odd = self.write("odd.ttl", """:A a owl:Class ; skos:prefLabel "Una"@es ; rdfs:comment "said \\"so\\""@en, "dicho"@es . :B a owl:Class ; rdfs:subClassOf :A ; owl:equivalentClass :C .
            :C a owl:Class ; owl:disjointWith :A ; rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :p ; owl:minCardinality 2 ] .
            :p a owl:ObjectProperty, owl:TransitiveProperty ; rdfs:domain [ a owl:Class ; owl:unionOf ( :A :B ) ] ; rdfs:range :C ; owl:inverseOf :q ; rdfs:label "pe" .
            :q a owl:ObjectProperty ; rdfs:domain :C, :A ; rdfs:range :B .
            :r a owl:ObjectProperty ; rdfs:range :A ; rdfs:domain [ a owl:Class ; owl:unionOf ( :B [ a owl:Class ; owl:complementOf :A ] ) ] .
            :n a owl:DatatypeProperty ; rdfs:domain :A ; rdfs:range xsd:integer . :m a owl:DatatypeProperty ; rdfs:domain :A .
            :a a :A ; :n 5 ; :m "five", 5 ; :p :b . :b a :B, :C ; :n "7"^^xsd:short ; :m "cinco"@es .
            [] a owl:AllDisjointClasses ; owl:members ( :B :D ) . :D a owl:Class .""")
        # A name that only has skos:prefLabel shows it, and brings it back as rdfs:label besides.
        for file, changes in ((HERE / "draw-ontology/sample/clinic.ttl", []), (odd, ["  A", "    + rdfs:label “Una”@es"])):
            for more in ((), ("--things",), ("--things", "--lang", "es")):
                with self.subTest(f"{file.name} {more}"):
                    back = self.write("back.ttl", exported(self.link(file, *more)[1]), head="")
                    self.assertEqual(self.run_tool("read-ontology", back, "--against", file).splitlines()[2:], changes or [""])

    def test_the_page_says_when_it_is_a_part_and_what_does_not_show(self):
        file = self.write("m.ttl", ':A a owl:Class . :B a owl:Class ; rdfs:subClassOf :A . :C a owl:Class .\n:loose a owl:ObjectProperty ; rdfs:label "suelta"@es .')
        page, graph = self.link(file, "--lang", "es")
        self.assertIn("suelta", page)
        self.assertIn('<html lang="es">', page)
        self.assertTrue(graph["rdf"]["hidden"])
        page, graph = self.link(file, "--of", "B")
        self.assertIn("This is a part of the model", page)
        self.assertEqual((len(graph["nodes"]), "hidden" in graph["rdf"]), (2, False))
        self.write("m.ttl", ":A a owl:Class ; rdfs:label \"</a><script>x</script>\" .\n<https://example.org/m> a owl:Ontology ; rdfs:label \"<script>y</script>\" .")
        self.assertNotIn("<script", self.link(file)[0])

    def test_each_thing_hangs_under_its_class_and_no_line_crosses_a_box(self):
        graph = self.link(HERE / "draw-ontology/sample/clinic.ttl", "--things", "--lang", "es")[1]
        at = {n["id"]: (n["position"]["x"], n["position"]["y"]) for n in graph["nodes"]}
        name = {n["id"]: n["iri"] for n in graph["nodes"]}
        # Half sides as the editor draws them: a circle of radius 82, a table at least as tall as it is wide
        half = {n["id"]: (82, 82 if n["layer"] == "assets" else 82 + 14 * max(0, len(n["properties"]) - 2)) for n in graph["nodes"]}
        for r in graph["relationships"]:
            (a, b), (c, d) = at[r["fromId"]], at[r["toId"]]
            for z in set(at) - {r["fromId"], r["toId"]}:
                (x, y), (w, h) = at[z], half[z]
                self.assertFalse(any(abs(a + (c - a) * i / 64 - x) < w and abs(b + (d - b) * i / 64 - y) < h for i in range(65)), f"{r['type']} from {name[r['fromId']]} crosses {name[z]}")
            if r["type"] == "rdf:type":  # below its class, beside its subclasses
                self.assertLess(abs(at[r["fromId"]][0] - at[r["toId"]][0]), 400, name[r["fromId"]])
                self.assertGreater(at[r["fromId"]][1], at[r["toId"]][1])
        values = {n["iri"]: n["properties"] for n in graph["nodes"] if n["layer"] == "assets"}
        # A value with the type that its property asks for is written plain, and the editor gives it that type back
        self.assertEqual((values["rex"]["weight"], values["visit1"]["date"]), ("12.5", "2026-12-30T10:30:00"))

    def test_a_drawing_of_many_loose_classes_does_not_try_every_order(self):
        file = self.write("loose.ttl", "".join(f":C{i} a owl:Class .\n" for i in range(16)))
        started = time.time()
        self.run_tool("draw-ontology", file, "--page")
        self.assertLess(time.time() - started, 20)

    def test_rdf_xml_says_the_same_in_turtle(self):
        xml = (HERE / "convert-rdf-xml-to-turtle/sample/clinic.owl").read_text("utf-8")
        (self.tmp / "c.ttl").write_text(self.run_tool("convert-rdf-xml-to-turtle", self.write("c.owl", xml, head="")), "utf-8")
        same = self.write("same.ttl", """:Animal a owl:Class ; rdfs:label "Animal"@en ; rdfs:comment "Un paciente de la clínica."@es ; owl:equivalentClass [ a owl:Class ; owl:unionOf ( :Dog :Cat ) ] .
            :Dog a owl:Class ; rdfs:subClassOf :Animal . :Cat a owl:Class ; rdfs:subClassOf :Animal . :patient a owl:ObjectProperty . :rex a :Dog ; :weight 12.5 . <https://example.org/clinic> a owl:Ontology ; owl:versionInfo "1.1" .
            :Visit a owl:Class ; rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :patient ; owl:onClass :Animal ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ] .""", head=HEAD.replace("https://example.org/m#", "https://example.org/clinic#"))
        self.assertIn(SAME, self.run_tool("read-ontology", "c.ttl", "--against", same))

    def test_a_file_that_is_not_rdf_or_reaches_outside_is_refused_or_ignored(self):
        convert = lambda body, wants=1: self.run_tool("convert-rdf-xml-to-turtle", self.write("x.owl", body, head=""), wants=wants)
        self.assertIn("there is no RDF in this XML", convert("<html><body/></html>"))
        self.assertIn("this is OWL/XML", convert(f'<Ontology xmlns="{OWL}"/>'))
        self.assertIn("line 1 is not XML", convert("<a"))
        self.write("secret.txt", "hidden words", head="")
        out = convert(f'<!DOCTYPE r [<!ENTITY s SYSTEM "secret.txt">]>\n<rdf:RDF xmlns:rdf="{RDF}" xmlns:e="https://e.org/"><rdf:Description rdf:about="https://e.org/a"><e:b>x&s;y</e:b></rdf:Description></rdf:RDF>', wants=0)
        self.assertNotIn("hidden words", out)


if __name__ == "__main__":
    unittest.main()
