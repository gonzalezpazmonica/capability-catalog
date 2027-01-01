import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = [sys.executable, str(ROOT / "tools/capabilities.py")]


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._t = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._t.cleanup)
        cls.tmp = Path(cls._t.name)
        cls.space = cls.tmp / "folder with spaces"
        cls.env = {**os.environ, "SAVIA_WORKSPACE": str(cls.space), "HOME": str(cls.tmp)}

    def cli(self, *a, entry=None, cwd=None):
        return subprocess.run([*CLI, *a], text=True, capture_output=True, env=self.env, input=entry, cwd=cwd or self.tmp, encoding="utf-8")

    def mcp(self, *messages):
        r = self.cli("mcp", entry="\n".join(m if isinstance(m, str) else json.dumps(m) for m in messages) + "\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        return [json.loads(l) for l in r.stdout.splitlines()]

    def test_search(self):
        cases = {"estado del sprint": "savia-command-sprint-status", "/spec-generate": "savia-command-spec-generate",
                 "guardar una decisión en memoria": "savia-command-memory-save", "redactar un contrato": "savia-skill-legal-document-drafter",
                 "análisis de flujo de caja": "savia-skill-finance-cash-flow-analyst", "programar en C#": "savia-agent-dotnet-developer",
                 "threat model": "savia-command-threat-model"}
        for q, expected in cases.items():
            shown = self.cli("search", q).stdout.split("which find less:\n")[-1]  # after the notice to translate, if any
            self.assertIn(expected, "\n".join(shown.splitlines()[:3]), q)

    def test_map(self):
        top = self.cli("map").stdout
        self.assertLess(len(top), 2000)
        self.assertIn("software (", top)
        self.assertIn("review-code — ", self.cli("map", "software").stdout)
        self.assertIn("review-code — ", self.cli("map", "software/review").stdout)
        self.assertIn("in: software/review", self.cli("map", "review-code").stdout)
        self.assertNotEqual(self.cli("map", "nowhere-at-all").returncode, 0)

    def test_all_load(self):
        sys.path.insert(0, str(ROOT / "tools"))
        os.environ["SAVIA_WORKSPACE"] = str(self.space)
        import capabilities as c
        c.WORKSPACE = self.space
        for i, cap in c.index().items():
            if cap.get("remote"):
                continue  # downloaded; tests/test_external.py checks that path without network
            text = c.load(i)
            self.assertIn("## Instructions", text, i)
            self.assertGreater(len(text), 300, i)

    def test_mcp(self):
        r = self.mcp({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                     {"jsonrpc": "2.0", "method": "notifications/initialized"}, "rubbish",
                     {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                     {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "load_capability", "arguments": {"id": "/sprint-status", "arguments": "alpha"}}},
                     {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "load_capability", "arguments": {"id": "does-not-exist"}}},
                     {"jsonrpc": "2.0", "id": 5, "method": "nothing"})
        self.assertEqual(r[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(r[1]["error"]["code"], -32700)
        self.assertEqual(len(r[2]["result"]["tools"]), 8)
        hints = {t["name"]: t["annotations"] for t in r[2]["result"]["tools"]}
        # They write under ~/.capability-catalog; loading also downloads. A client may approve read-only tools unasked.
        self.assertEqual([n for n in ("load_capability", "read_resource", "savia_status") if hints[n]["readOnlyHint"]], [])
        self.assertTrue(hints["load_capability"]["openWorldHint"])
        self.assertEqual([n for n, h in hints.items() if h["destructiveHint"]], [])  # none loses anything of the person
        self.assertTrue(hints["propose_to_catalogue"]["readOnlyHint"])  # a draft writes nothing and sends nothing
        self.assertIn("alpha", r[3]["result"]["content"][0]["text"])
        self.assertTrue(r[4]["result"]["isError"])
        self.assertEqual(r[5]["error"]["code"], -32601)

    def test_confined_reads(self):
        self.assertIn("RESOLVER", self.cli("read", "docs/RESOLVER.md").stdout.upper())
        for path in ("/etc/passwd", "../../../../etc/passwd"):
            self.assertNotEqual(self.cli("read", path).returncode, 0)

    def test_real_script_keeps_state(self):
        self.cli("status")
        run = lambda *a: subprocess.run(["bash", "scripts/memory-store.sh", *a], cwd=self.space, env=self.env, text=True, capture_output=True, encoding="utf-8")
        self.assertEqual(run("save", "--type", "decision", "--title", "Sample fact", "--content", "x", "--source", "user:explicit").returncode, 0)
        self.assertIn("Sample fact", run("search", "Sample").stdout)

    def test_keeps_local_changes(self):
        other = self.tmp / "other"
        env = {**self.env, "SAVIA_WORKSPACE": str(other)}
        run = lambda: subprocess.run([*CLI, "status"], env=env, text=True, capture_output=True, encoding="utf-8").stdout
        run()
        state = json.loads((other / ".capability-state.json").read_text())
        (other / "CRITERIO.md").write_text("my criterion")
        state["edition"] = "previous"
        (other / ".capability-state.json").write_text(json.dumps(state))
        self.assertIn("CRITERIO.md", run())
        self.assertEqual((other / "CRITERIO.md").read_text(), "my criterion")

    def test_guards(self):
        for cmd, code in (("ls -la", 0), ("git status", 0), ("git push --force origin main", 2), ("rm -rf /", 2)):
            self.assertEqual(self.cli("guard", "--command", cmd).returncode, code, cmd)
        self.assertEqual(self.cli("guard", entry="not json").returncode, 2)

    def test_unreadable_guards_block(self):
        other = self.tmp / "broken guards"
        env = {**self.env, "SAVIA_WORKSPACE": str(other)}
        subprocess.run([*CLI, "status"], env=env, capture_output=True)
        # Any code but 2 lets the action through in Claude Code.
        for broken in ("not json", "[]", '{"hooks": []}', '{"hooks": {"PreToolUse": [{"matcher": "(", "hooks": []}]}}'):
            (other / ".claude/settings.json").write_text(broken)
            r = subprocess.run([*CLI, "guard", "--command", "ls -la"], env=env, text=True, capture_output=True, encoding="utf-8")
            self.assertEqual(r.returncode, 2, broken)
            self.assertNotIn("Traceback", r.stderr, broken)
            self.assertIn(str(other / ".claude/settings.json"), r.stderr)  # which file to repair

    def test_connect_keeps_existing_config(self):
        p = self.tmp / "project"
        p.mkdir()
        (p / ".mcp.json").write_text('{"mcpServers": {"other": {"command": "x"}}}')
        for h in ("claude", "codex"):
            for _ in range(2):
                self.assertEqual(self.cli("connect", h, "--project", str(p), "--guards").returncode, 0)
        self.assertEqual(set(json.loads((p / ".mcp.json").read_text())["mcpServers"]), {"other", "capability-catalog"})
        self.assertEqual((p / ".codex/config.toml").read_text().count("[mcp_servers.capability-catalog]"), 1)
        settings = lambda: json.loads((p / ".claude/settings.json").read_text())["hooks"]["PreToolUse"]
        self.assertEqual([h["onFailure"] for g in settings() for h in g["hooks"]], ["block"])
        self.assertNotIn("onFailure", (p / ".codex/hooks.json").read_text())  # Codex does not know it
        for before, after in ((None, "block"), ("continue", "continue")):  # the one installed by an earlier version, and what the person chose
            groups = settings()
            groups[0]["hooks"][0].pop("onFailure") if before is None else groups[0]["hooks"][0].update(onFailure=before)
            (p / ".claude/settings.json").write_text(json.dumps({"hooks": {"PreToolUse": groups}}))
            self.assertEqual(self.cli("connect", "claude", "--project", str(p), "--guards").returncode, 0)
            self.assertEqual([h["onFailure"] for g in settings() for h in g["hooks"]], [after])
        sys.path.insert(0, str(ROOT / "tools"))
        import capabilities as c, server
        # However the agent arrives, it is told that a person validates and answers.
        for f in (p / ".claude/skills/capability-catalog/SKILL.md", ROOT / ".claude/skills/capability-catalog/SKILL.md",
                  ROOT / ".agents/skills/capability-catalog/SKILL.md", ROOT / "AGENTS.md"):
            self.assertIn(c.PERSON, f.read_text("utf-8"), f)
        self.assertIn(c.PERSON, server.INSTRUCTIONS)
        (p / "opencode.json").write_text("{ // comment\n}")
        self.assertNotEqual(self.cli("connect", "opencode", "--project", str(p)).returncode, 0)
        self.assertEqual((p / "opencode.json").read_text(), "{ // comment\n}")

    def test_link(self):
        p = self.tmp / "real"
        p.mkdir(exist_ok=True)
        self.assertEqual(self.cli("link", "demo", str(p)).returncode, 0)
        self.assertEqual((self.space / "projects/demo").resolve(), p.resolve())
        self.assertNotEqual(self.cli("link", "../outside", str(p)).returncode, 0)


QUERIES = json.loads((ROOT / "tests/data/queries.json").read_text("utf-8"))
FLOORS = {"tuning": .95, "known": .95, "technical": .95, "colloquial": .75, "symptoms": .85, "intents": .58, "requests": .68, "held_out": .8, "trades": .8, "jobs": .75}


class Emergencies(unittest.TestCase):
    apart = True

    def test_an_emergency_goes_first(self):
        """What somebody says when a life is at risk leads to first aid before anything else, in both languages."""
        sys.path.insert(0, str(ROOT / "tools"))
        import capabilities as c
        for said in ("le duele mucho el pecho y suda", "mi abuelo tiene la cara torcida y no habla bien", "ha tomado demasiadas pastillas", "no respira y no responde",
                     "le ha picado una avispa y se le hincha la garganta", "me he cortado y no para de sangrar", "mi bebé tiene convulsiones", "se está ahogando con un trozo de carne",
                     "she has chest pain and is sweating", "my father's face is drooping and he slurs his words", "the baby is not breathing", "she fell and is not waking up"):
            self.assertEqual(c.search(said, limit=1)[0]["id"], "first-aid", said)


class Quality(unittest.TestCase):
    """Floors, not goals: they catch a change that makes search worse. One test per group of queries."""
    apart = True

    def test_search_quality(self):
        self.assertEqual(set(QUERIES) - {"note"}, set(FLOORS))
        self.assertTrue(all(hasattr(self, f"test_{group}") for group in FLOORS))

    def holds(self, group):
        sys.path.insert(0, str(ROOT / "tools"))
        import capabilities as c
        asked = [x for x in QUERIES[group] if x[1]]
        hits = 0
        for query, expected, *places in asked:
            places = tuple(places[0]) if places else ()
            hits += any(x["id"].startswith(tuple(expected)) or (places and f"{x['domain']}/{x['subdomain']}".startswith(places))
                        for x in c.search(query, limit=3))
        self.assertGreaterEqual(hits / len(asked), FLOORS[group], group)


for name in FLOORS:
    setattr(Quality, f"test_{name}", lambda self, name=name: self.holds(name))


if __name__ == "__main__":
    unittest.main()
