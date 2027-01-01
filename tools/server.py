"""MCP server over standard input and output, for the clients of both eras.

Since 2026-07-28 the protocol has no session: every request says which version it speaks, and is answered by itself.
Clients of earlier versions open with `initialize`. Nothing is remembered between requests in either case: what has to
last, such as the active Capabilities of a project, is kept by `evolve` and named by its folder.
"""
import json, sys

import capabilities as c
import skills

MODERN = "2026-07-28"
LEGACY = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
META = "io.modelcontextprotocol/"
INFO = {"name": "capability-catalog", "version": "0.5.0"}
CAPABILITIES = {"tools": {}, "prompts": {}, "resources": {}, "extensions": {skills.EXTENSION: {}}}
HOUR = 3_600_000
# How long an answer may be reused. What changes with the project is not to be kept; the rest, until the catalogue is updated.
KEEP = {**dict.fromkeys(("server/discover", "tools/list", "prompts/list", "resources/templates/list", "resources/read", "skills/get"),
                        {"ttlMs": HOUR, "cacheScope": "public"}),
        **dict.fromkeys(("resources/list", "skills/list"), {"ttlMs": 0, "cacheScope": "private"})}

READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}
# Not read-only: they copy the Savia base to the workspace, the first time and after an update. Nothing of the person is lost: what
# they replace or remove there came with the base and nobody has changed it.
PREPARES = {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
LOADS = {**PREPARES, "openWorldHint": True}  # and download external Capabilities from GitHub
TEXT = {"type": "string"}
TOOLS = [
    {"name": "search_capabilities", "description": "Search skills by what you want to do: debug, review code, design, manage projects, specs, security, memory, research, science, AI, cloud, marketing, law, finance… Ask in English, whatever language the person speaks: translate the task first and name it as a specialist in that trade would, which is measured to find the right one far more often. Returns identifiers for load_capability. If nothing fits, call capability_map.",
     "inputSchema": {"type": "object", "required": ["query"], "properties": {
         "query": {**TEXT, "description": "The task named as a specialist would, preferably in English (“debug intermittent error”, not the person's own words), or the name of a command, skill or agent"},
         "said": {**TEXT, "description": "The person's own words, untranslated. Together with `query` they find more than either alone"},
         "field": {**TEXT, "description": "Where a specialist would look: one or two domains of the map, separated by a comma"},
         "kind": {**TEXT, "enum": list(c.KINDS), "description": "Optional"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 8}}}, "annotations": READ_ONLY},
    {"name": "load_capability", "description": "Returns the instructions, limits and requirements of a Capability so you can follow them. Takes the identifier or the Savia name (/sprint-status, architect).",
     "inputSchema": {"type": "object", "required": ["id"], "properties": {
         "id": TEXT, "arguments": {**TEXT, "description": "Arguments of the command, if any"},
         "part": {**TEXT, "description": "Of a long method, the numbers of the parts the task needs, as “3,5”; or “all”. Without it, a long one gives its opening, its limits and the list of parts"},
         "project": {**TEXT, "description": "Folder of the project that will follow it, if it is not the current one"}}}, "annotations": LOADS},
    {"name": "read_resource", "description": "Reads a file or lists a folder: Savia workspace paths (docs/RESOLVER.md) or the absolute path of a resource of a loaded Capability.",
     "inputSchema": {"type": "object", "required": ["path"], "properties": {
         "path": TEXT, "start": {"type": "integer", "minimum": 0, "default": 0}}}, "annotations": PREPARES},
    {"name": "capability_map", "description": "What the catalogue holds, by levels. Without arguments, the domains; with `software`, the entry points of each subdomain; with `software/review`, everything in it; with an identifier, how it relates to others.",
     "inputSchema": {"type": "object", "properties": {"where": {**TEXT, "description": "Domain, domain/subdomain or identifier"}, "depth": {"type": "integer", "minimum": 1, "maximum": 4, "default": 1, "description": "With an identifier, how many relations away"}}}, "annotations": READ_ONLY},
    {"name": "evolve", "description": "Call it when a task of several steps starts and whenever the goal changes. Computes which Capabilities the intention needs, compares them with the active ones and moves to the new state: what to load and what to stop following. Where it is not certain, which is most of the time, it shows up to four candidates per job and you choose with `add` and `pick`. Changes nothing in the project and can be undone. Also: `check` before finishing, `self` to know where you are.",
     "inputSchema": {"type": "object", "properties": {
         "action": {**TEXT, "enum": ["evolve", "plan", "check", "undo", "self"], "default": "evolve", "description": "`plan` shows it without moving"},
         "intention": {**TEXT, "description": "What the person wants, in one sentence"},
         "said": {**TEXT, "description": "With a single job, the person's own words for it, untranslated: together they find more"},
         "jobs": {"type": "array", "items": TEXT, "maxItems": 4, "description": "The jobs it takes, in English, named as a specialist would, understandable without the intention and with their field in front: `law: write a dismissal letter`"},
         "done_when": {**TEXT, "description": "Observable finish line"},
         "add": {"type": "boolean", "description": "Keep what is active and add to it"},
         "pick": {"type": "array", "items": TEXT, "description": "Candidates to take: `1a`, `2c`, or identifiers"}, "without": {"type": "array", "items": TEXT, "description": "Identifiers to leave out"},
         "budget": {"type": "integer", "minimum": 1, "description": "Tokens of method that fit; 6000 if left out, or the current limit with `add`"},
         "project": {**TEXT, "description": "Folder of the project, if it is not the current one"}}},
     "annotations": {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": False}},
    {"name": "profession_capabilities", "description": "The Capabilities that serve a trade, ranked, with the jobs that trade asks for. Call it when you learn what the person does for a living, or when they ask what there is for their profession. It takes the name of the trade or their own words about their work, in English or Spanish.",
     "inputSchema": {"type": "object", "required": ["work"], "properties": {
         "work": {**TEXT, "description": "Trade, or how the person describes their work (“soy matrona”, “I fix air conditioners”)"},
         "limit": {"type": "integer", "minimum": 1, "maximum": 30, "default": 12}}}, "annotations": READ_ONLY},
    {"name": "propose_to_catalogue", "description": "When the catalogue falls short, drafts what the person may send to it: a job nobody serves (gap), a mistake with its official source, an improvement, or a change pushed to their fork. It writes nothing and sends nothing. Show the person the exact text and where it goes, and ask; only if they say yes do they open the link it returns and send it from their own account. Their own words go only if they approved that quote. With nobody there to answer, do not call it.",
     "inputSchema": {"type": "object", "required": ["kind"], "properties": {
         "kind": {**TEXT, "enum": ["gap", "mistake", "improvement", "change"]},
         "job": {**TEXT, "description": "gap: the job nobody served, in English, named as a specialist would"},
         "field": {**TEXT, "description": "gap: one or two domains of the map"},
         "said": {**TEXT, "description": "gap: the person's own words for it; they go only with approved_quote"},
         "approved_quote": {"type": "boolean", "description": "The person read that exact quote and agreed to publish it"},
         "tried": {**TEXT, "description": "gap: what was searched and what fell short"},
         "id": {**TEXT, "description": "mistake, improvement: the Capability"},
         "says": {**TEXT, "description": "mistake: what it says, and what is wrong"}, "right": {**TEXT, "description": "mistake: what would be right"},
         "source": {**TEXT, "description": "mistake, improvement: the official page where it can be checked, https"},
         "checked": {**TEXT, "description": "mistake: the day that page was read, YYYY-MM-DD"},
         "what": {**TEXT, "description": "improvement, change: what would be better, or what it changes"},
         "why": {**TEXT, "description": "improvement, change: what shows it: a case, a failure here or a source"},
         "fork": {**TEXT, "description": "change: owner:branch of the person's fork, where the change is pushed"},
         "title": {**TEXT, "description": "change: the title of the pull request"}}}, "annotations": READ_ONLY},
    {"name": "savia_status", "description": "Catalogue version, number of Capabilities and workspace path.",
     "inputSchema": {"type": "object", "properties": {}}, "annotations": PREPARES},
]
INSTRUCTIONS = ("Catalogue of skills by domain of knowledge. Search in English, naming the task as a specialist would, and pass the person's own words in `said`. To work as Savia, first load savia-context-core. If an external source is unconfirmed, show the person the command in the error; do not run it yourself. For a task of several steps, start with evolve. For a single thing, search with search_capabilities, load the chosen one with load_capability and follow its "
                "instructions with your own tools. If the person types /command, load it by that name. The server runs "
                "nothing: scripts are started from your terminal, with your permissions. If the catalogue falls short, propose_to_catalogue "
                "drafts what the person may send; nothing leaves without their yes. " + c.PERSON)
NOTICE = {"name": "use", "description": "Carry out a task with the catalogue",
         "arguments": [{"name": "task", "description": "What you want to achieve, or a command such as /sprint-status", "required": True}]}


class Refused(Exception):
    """An answer of the protocol that says no: code, message and data."""

    def __init__(self, code, message, data=None):
        super().__init__(message)
        self.error = {"code": code, "message": message, **({"data": data} if data else {})}


def call(name, a):
    if name == "search_capabilities":
        return c.find(a["query"], a.get("kind"), a.get("limit", 8), said=a.get("said"), field=a.get("field", ""))
    if name == "read_resource":
        return c.read(a["path"], int(a.get("start", 0)))
    if name == "profession_capabilities":
        return c.profession(a["work"], limit=int(a.get("limit", 12)))
    if name == "capability_map":
        return c.show_map(a.get("where", ""), a.get("depth", 1))
    if name == "evolve":
        e, action, project = c.evolution(), a.get("action", "evolve"), a.get("project")
        if action == "check":
            return e.check(project)
        if action == "undo":
            return e.undo(project)
        if action == "self":
            return e.myself(project=project)
        return e.evolve(a.get("intention", ""), a.get("jobs", ()), a.get("done_when", ""), a.get("budget"), add=a.get("add", False), pick=a.get("pick", ()),
                        avoid=a.get("without", ()), dry=action == "plan", project=project, said=a.get("said"))
    if name == "propose_to_catalogue":
        keys = ("job", "field", "said", "tried", "id", "says", "right", "source", "checked", "what", "why", "fork", "title")
        return c.proposals().draft(a.get("kind", ""), approved_quote=bool(a.get("approved_quote")), **{k: str(a.get(k, "")) for k in keys})
    if name == "savia_status":
        return c.summary()
    return c.load(a["id"], a.get("arguments", ""), project=a.get("project"), part=a.get("part", ""), ask="`load_capability` with `part`, as “3,5”")


def answer(method, p):
    """What both eras share."""
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "tools/call":
        if p.get("name") not in {t["name"] for t in TOOLS}:
            raise Refused(-32602, f"Unknown tool: {p.get('name')}")
        try:
            return {"content": [{"type": "text", "text": call(p["name"], p.get("arguments") or {})}]}
        except KeyError as e:
            return {"content": [{"type": "text", "text": f"Error: missing argument {e}"}], "isError": True}
        except (c.Failure, OSError, ValueError, TypeError) as e:
            return {"content": [{"type": "text", "text": f"Error: {e}"}], "isError": True}
    if method == "prompts/list":
        return {"prompts": [NOTICE]}
    if method == "prompts/get":
        if p.get("name") != NOTICE["name"]:
            raise Refused(-32602, f"Unknown prompt: {p.get('name')}")
        task = (p.get("arguments") or {}).get("task", "")
        return {"messages": [{"role": "user", "content": {"type": "text", "text":
                f"Carry out this task with the catalogue. Find the right Capability, load it and follow its instructions.\n\nTask: {task}"}}]}
    if method == "skills/list":
        return {"skills": skills.listed()}
    if method == "resources/list":
        return {"resources": [skills.described(s) for s in skills.listed()]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method in ("skills/get", "resources/read"):
        try:
            return {"skill": skills.get(p.get("uri"))} if method == "skills/get" else {"contents": [skills.read(p.get("uri"))]}
        except c.Failure as e:
            raise Refused(-32602, str(e)) from None
    raise Refused(-32601, f"Method not available: {method}")


def respond(m):
    method, p = m.get("method"), m.get("params") or {}
    if not isinstance(p, dict):
        raise Refused(-32602, "params has to be an object")
    meta = p.get("_meta") if isinstance(p.get("_meta"), dict) else {}
    version = meta.get(META + "protocolVersion")
    if version is None:  # a client of the earlier era
        if method == "initialize":
            v = p.get("protocolVersion")
            return {"protocolVersion": v if v in LEGACY else LEGACY[0], "capabilities": CAPABILITIES, "serverInfo": INFO, "instructions": INSTRUCTIONS}
        if method == "ping":
            return {}
        if method == "server/discover":
            raise Refused(-32602, f"{META}protocolVersion is missing in _meta")
        return answer(method, p)
    if version != MODERN:
        raise Refused(-32022, "Unsupported protocol version", {"supported": [MODERN], "requested": version})
    if not isinstance(meta.get(META + "clientCapabilities"), dict):
        raise Refused(-32602, f"{META}clientCapabilities is missing in _meta")
    r = {"supportedVersions": [MODERN], "capabilities": CAPABILITIES, "instructions": INSTRUCTIONS} if method == "server/discover" else answer(method, p)
    return {"resultType": "complete", **r, **KEEP.get(method, {}), "_meta": {META + "serverInfo": INFO}}


def reply(line):
    """The answer to one line, or None if it asks for none."""
    try:
        m = json.loads(line)
    except ValueError:
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "invalid JSON"}}
    if not isinstance(m, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "a message has to be an object"}}
    if "id" not in m or "method" not in m:
        return None
    try:
        return {"jsonrpc": "2.0", "id": m["id"], "result": respond(m)}
    except Refused as e:
        return {"jsonrpc": "2.0", "id": m["id"], "error": e.error}
    except Exception as e:  # a faulty request must not bring the server down
        return {"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32603, "message": str(e)}}


def serve():
    for line in sys.stdin.buffer:
        r = reply(line) if line.strip() else None
        if r is not None:
            sys.stdout.buffer.write(json.dumps(r, ensure_ascii=False).encode("utf-8") + b"\n")
            sys.stdout.buffer.flush()
