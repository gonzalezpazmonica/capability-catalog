"""Takes the harness from its current state to the one a new intention needs, and knows itself well enough to do it.

The model only says what it wants and which jobs that takes. The rest is computed: what is already active, what fits,
what it costs, what is missing. Nothing here calls a model, runs a command of the project or writes in it: the state
lives in the data folder of the catalogue, one per project, and every change can be undone.
"""
import ast
import contextlib
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path

import capabilities as c
import intent
import taxonomy

HOME = c.DATA / "evolution"
BUDGET, JOBS, KEPT = 6000, 4, 20  # tokens of method, jobs per intention, states that can be undone
SLATE = 4  # candidates put in sight for a job
AHEAD = .35  # how far ahead of the next one the first has to be for the program to decide alone
ENOUGH_FAILURES, TRUST = 3, .4  # when a Capability stops being proposed first
OUTCOMES, WITNESSES = ("ok", "fail", "blocked"), ("person", "test", "agent")
PIECES = {"digest": "its text", "files": "a file it brings", "terms": "its limits or its requirements"}  # what makes an edition, as `edition` keeps it
HOSTS = (("CLAUDECODE", "Claude Code"), ("CODEX_SANDBOX", "Codex"), ("CODEX_THREAD_ID", "Codex"), ("OPENCODE", "OpenCode"),
         ("CURSOR_AGENT", "Cursor"), ("GEMINI_CLI", "Gemini CLI"), ("COPILOT_CLI", "GitHub Copilot"))
PROGRAMS = ("git", "gh", "python3", "node", "docker", "kubectl", "terraform", "dotnet", "java", "go", "cargo", "ffmpeg", "blender")
MARKERS = {"package.json": "Node", "pyproject.toml": "Python", "requirements.txt": "Python", "go.mod": "Go", "Cargo.toml": "Rust",
           "pom.xml": "Java", "build.gradle": "Java", "composer.json": "PHP", "Gemfile": "Ruby", "Dockerfile": "Docker", "main.tf": "Terraform"}
ENDINGS = {".sln": ".NET", ".slnx": ".NET", ".csproj": ".NET", ".tf": "Terraform", ".ipynb": "notebooks"}
RULES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules")


# --- Its own files ------------------------------------------------------------------------------

def own(path):
    """Refuses any path outside its folder. Every write goes through here."""
    p = Path(path)
    if HOME.resolve() not in (p.parent.resolve() / p.name).parents:
        raise c.Failure(f"evolve only writes in {HOME}")
    return p


def save(path, data):
    p = own(path)
    p.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    new = own(p.with_name(f".{p.name}.{os.getpid()}"))
    with os.fdopen(os.open(new, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(new, p)


def recall(path, default):
    try:
        d = json.loads(Path(path).read_text("utf-8"))
        return d if isinstance(d, type(default)) else default
    except (OSError, ValueError):
        return default


@contextlib.contextmanager
def alone():
    """One change at a time, also between harnesses."""
    HOME.mkdir(parents=True, exist_ok=True, mode=0o700)
    f, limit = own(HOME / ".lock"), time.time() + 10
    while True:
        try:
            os.close(os.open(f, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            with contextlib.suppress(OSError):
                if time.time() - f.stat().st_mtime > 30:
                    f.unlink()
                    continue
            if time.time() > limit:
                raise c.Failure("another session is changing the state; try again")
            time.sleep(.05)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            f.unlink()


# --- Knowing the place --------------------------------------------------------------------------

def git(project, *a):
    """Reads Git without touching its index."""
    try:
        r = subprocess.run(["git", "-C", str(project), *a], capture_output=True, text=True, timeout=5,
                           env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def root_of(project=None):
    p = Path(project or os.getcwd()).expanduser().resolve()
    if not p.is_dir():
        raise c.Failure(f"{p} is not a folder")
    top = git(p, "rev-parse", "--show-toplevel")
    return Path(top) if top else p


def folder(project):
    return HOME / hashlib.sha256(str(project).encode("utf-8", "surrogateescape")).hexdigest()[:16]


def place(project):
    """What the project looks like from its first level: names only, never contents."""
    found, rules, skills = set(), [], set()
    with contextlib.suppress(OSError):
        with os.scandir(project) as it:
            for n, e in enumerate(it):
                if n > 2000:
                    break
                if e.name in MARKERS:
                    found.add(MARKERS[e.name])
                found |= {v for k, v in ENDINGS.items() if e.name.endswith(k)}
                if e.name in RULES:
                    rules.append(e.name)
    for base in (project / ".claude/skills", project / ".agents/skills", Path.home() / ".claude/skills", Path.home() / ".agents/skills"):
        with contextlib.suppress(OSError):
            skills |= {x.name for x in base.iterdir() if (x / "SKILL.md").is_file()}
    changes = git(project, "status", "--porcelain", "--untracked-files=no")
    return {"kinds": sorted(found), "rules": sorted(rules), "skills": sorted(skills),
            "changes": None if changes is None else len(changes.splitlines())}


def host():
    return next((name for var, name in HOSTS if os.environ.get(var)), None)


# --- Its state ----------------------------------------------------------------------------------

EMPTY = {"revision": 0, "intention": "", "done_when": "", "active": [], "gaps": [], "later": [], "waiting": []}


def current(project):
    return {**EMPTY, **recall(folder(project) / "state.json", {})}


def keep(project, new, why):
    """Moves to the new state and keeps the previous one so it can be undone."""
    f, old = folder(project), current(project)
    new = {**new, "revision": old["revision"] + 1, "project": str(project), "why": why}
    past = recall(f / "past.json", [])
    save(f / "past.json", (past + [old])[-KEPT:])
    save(f / "state.json", new)
    return new


def experience():
    return recall(HOME / "experience.json", {})


def tally(e, mark):
    """(outcomes of this edition, the ones of the earlier editions). Once an edition works, what came before it no longer counts."""
    own, before = {k: e.get(k, 0) for k in ("ok", "fail")}, e.get("before", {})
    if e.get("edition") in (None, mark):
        return own, before
    return {"ok": 0, "fail": 0}, own if own["ok"] else {k: n + before.get(k, 0) for k, n in own.items()}


def doubtful(ident, seen):
    """What verified failures say against proposing it first, or nothing. Successes never raise it: they only offset failures.
    What an earlier edition did is a precedent and not a verdict: it is said until the one of now works once."""
    if ident not in seen or ident not in c.index():
        return ""
    bad = lambda t: t.get("fail", 0) >= ENOUGH_FAILURES and (1 + t["ok"]) / (2 + t["ok"] + t["fail"]) < TRUST
    own, before = tally(seen[ident], stamp(edition(c.index()[ident])))
    return "has failed here before" if bad(own) else "an earlier edition failed here" if bad(before) and not own["ok"] else ""


def whole(cap):
    """Tokens of the method, roughly. The size is known without downloading or preparing anything."""
    if cap.get("remote"):
        size = c.contents(cap)[cap["entry"]]["size"]
    else:
        f = (c.ROOT / "shared/savia" / cap["entry"]) if cap.get("origin") else c.ROOT / cap["path"] / cap["entry"]
        size = f.stat().st_size if f.is_file() else 4000
    return max(1, size // 4)


def cost(cap):
    """What it takes to start with it: a long one is given by parts."""
    n = whole(cap)
    return c.parts.FIRST if n > c.parts.LONG and cap["id"] != c.CORE else n


def edition(cap):
    """What tells one edition of a Capability from another: its text, the files it brings and its terms, each with its digest to say
    which one changed. What does not reach whoever follows it, such as its search words or its relations, does not make an edition."""
    files = c.pieces(cap)
    terms = {k: cap.get(k) for k in ("license", "requirements", "effects", "exclusions", "determinism")}
    if not cap.get("remote"):
        card = json.loads((c.ROOT / cap["path"] / "capability.json").read_text("utf-8"))
        terms.update(limits=card["limits"], outputs=card["family"]["outputs"])
    short = lambda x: hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    return {"version": cap["version"], "digest": files.pop(cap["entry"], "")[:16], "files": short(files), "terms": short(terms)}


def stamp(a):
    return ".".join(a.get(k, "") for k in PIECES)


def changed(a, now):
    """What is no longer as it was when it was read. An older state kept only the digest of the text, and the rest is not guessed."""
    return [said for k, said in PIECES.items() if a.get(k, now[k]) != now[k]]


def gone(ident):
    """Why it can no longer be followed, or None if it can."""
    cap = c.index().get(ident)
    if cap is None:
        return "it is no longer in the catalogue"
    if cap["status"] != "active":
        return "withdrawn: " + ((cap.get("withdrawal") or {}).get("reason") or "no reason given")
    return None


def jobs_of(a):
    return a.get("jobs") or [a["job"]]


def ready(cap):
    return c.usable(cap)


# --- Evolving -----------------------------------------------------------------------------------

def slate(job, avoid, seen, said=None, field=()):
    """(candidates, whether the first one needs no judgement, why). The program finds; it does not judge.

    It decides alone only when two signals that do not look at each other, the words and the meaning, put the same one
    first, well ahead of the next. Over the labelled queries of tests/data/queries.json that was right 9 times in 10; the
    rest of the time the first one was right in 6, and a right one was in sight in 8 (tests/measure_evolve.py counts it).
    There, whoever reads the task chooses: a line per candidate costs less than loading a method that does not serve.
    """
    if intent.idle(job):
        return [], False, "nothing to start"
    c.index()
    found = [x for x in c.search(job, limit=SLATE + 3, said=said, field=field) if x["kind"] not in ("guard", "context")]
    scores, (words, meaning, named) = c._cache.get("scores", {}), c._cache.get("firsts", (None, None, ()))
    options, spare = [], []
    for x in found:
        if x["id"] not in avoid:
            # A method already in sight names its own tool: together they would take two places for one answer.
            told = x["kind"] == "tool" and any(x["id"] in y.get("related", ()) for y in options)
            (spare if told else options).append(x)
    options = (options + spare)[:SLATE]
    if not options:
        return [], False, "all the candidates were left out" if found else NOTHING
    first, of = options[0], lambda x: scores.get(x["id"], 0)
    ahead = of(first) - (of(options[1]) if len(options) > 1 else 0)
    sure = first["id"] in named or words == meaning == first["id"] and ahead >= AHEAD
    sure = sure and not doubtful(first["id"], seen) and not c.foreign(first["id"], job)
    return options, sure, "" if of(first) >= c.WEAK else FAINT


NOTHING, FAINT = UNSERVED = ("nothing close", "weak match: perhaps none")
LETTERS = "abcdefgh"
OPENING = re.compile(r"^(use (this skill )?(when|for|to|whenever)( the user (asks?|wants?|needs?) (to|for))?|this skill (should be used|is used|helps?|provides?)( when( the user (asks?|wants?) (to|for))?)?)[: ]+", re.I)


def chosen(pick, gaps):
    """(identifiers, {identifier: jobs it was chosen for}). `2b` is the second candidate of the second pending job."""
    out, meant = [], {}
    for p in pick:
        m = re.fullmatch(r"(\d+)([a-h])", p.strip().lower())
        if m:
            n, k = int(m[1]) - 1, LETTERS.index(m[2])
            if not 0 <= n < len(gaps) or k >= len(gaps[n]["candidates"]):
                raise c.Failure(f"{p}: there is no such candidate among what is pending. `evolve --add` shows it")
            ident = gaps[n]["candidates"][k]
            meant.setdefault(ident, []).append(gaps[n]["job"])
        else:
            ident = c.resolve_id(p)
        out.append(ident)
    return list(dict.fromkeys(out)), meant


def card(ident, seen):
    """One line to choose by: what it is for, what it costs and what to know before loading it."""
    cap = c.index()[ident]
    first, all_ = cost(cap), whole(cap)
    marks = [f"~{first}" + (f" of {all_}, by parts" if first < all_ else "")] + (["tool"] if cap["kind"] == "tool" or (cap.get("determinism") or {}).get("tools") else []) \
        + ([] if ready(cap) else ["unconfirmed source"]) + [x for x in [doubtful(ident, seen)] if x] \
        + ([c.amended(cap).strip(" ()")] if cap.get("amended") else [])
    if cap["kind"] != "tool":
        marks += [f"with the tool {x}" for x in cap.get("related", ()) if c.index().get(x, {}).get("kind") == "tool"][:1]
    return f"{ident} ({', '.join(marks)}): {c.taxonomy.brief(OPENING.sub('', cap['purpose']), 100)}"


def placed(job):
    """(fields, job) of “education, health: write a care plan”. Anything else before a colon belongs to the job."""
    before, colon, after = job.partition(":")
    names = [n.strip().lower() for n in before.split(",")]
    return (tuple(names), after.strip()) if colon and after.strip() and all(n in taxonomy.DOMAINS for n in names) else ((), job)


def limit_of(budget, old, add):
    """The budget asked for, or the one already agreed when only adding, or the usual one."""
    if budget is None:
        return (old.get("budget") if add else None) or BUDGET
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 1:
        raise c.Failure("the budget is a whole number of tokens, from 1 up")
    return budget


def plan(project, intention, jobs=(), done_when="", budget=None, add=False, pick=(), avoid=(), said=None):
    """The state the intention needs, without moving to it."""
    intention = " ".join(intention.split())[:400]
    old, seen, caps = current(project), experience(), c.index()
    if not intention and not add:
        raise c.Failure("say what you want to achieve")
    budget = limit_of(budget, old, add)
    where = dict((job, field) for field, job in (placed(" ".join(j.split())[:200]) for j in jobs if j.strip()))
    jobs = list(where)
    todo = jobs or ([] if pick or not intention else [intention])
    if len(todo) > JOBS:
        raise c.Failure(f"{len(todo)} jobs at once saturate the context: leave the first {JOBS} and evolve again when they are done")
    todo = list(dict.fromkeys(todo))
    # What was pending stays pending until it is served or somebody drops it, by identifier or by its own words.
    pending = [x["job"] for k in ("later", "waiting", "gaps") for x in old[k]] if add else []
    dropped = {j for j in pending for x in avoid if " ".join(x.split()).lower() == j.lower()}
    pick, meant = chosen(pick, old["gaps"] if add else [])
    avoid = {c.resolve_id(i) for i in avoid if " ".join(i.split()).lower() not in {j.lower() for j in dropped}}
    both = [i for i in pick if i in avoid]
    if both:
        raise c.Failure(f"{', '.join(both)}: asked for and left out at the same time")
    for i in pick:
        if gone(i):
            raise c.Failure(f"{i} cannot be chosen, {gone(i)}")
    active, gaps, later, waiting, notes = [], [], [], [], []
    for a in old["active"] if add else []:
        if a["id"] in avoid:
            continue
        if gone(a["id"]):
            notes.append(f"{a['id']} is no longer followed, {gone(a['id'])}")
            todo += [j for j in jobs_of(a) if j not in todo and j != "chosen by name"]
        else:
            active.append(a)
    used = sum(a["tokens"] for a in active)
    before = {a["id"]: a for a in old["active"]}

    def enter(cap, job):
        nonlocal used
        mine = next((a for a in active if a["id"] == cap["id"]), None)
        if mine:
            if job not in jobs_of(mine):
                mine["jobs"] = [*jobs_of(mine), job]
            return
        if not ready(cap) and cap["id"] not in pick:
            waiting.append({"id": cap["id"], "job": job, "source": cap["remote"].replace("+", "/")})
            return
        tokens = cost(cap)
        if used + tokens > budget:
            later.append({"id": cap["id"], "job": job, "tokens": tokens})
            return
        used += tokens
        same = before.get(cap["id"], {})
        now = edition(cap)
        active.append({"id": cap["id"], "job": job, "jobs": [job], "tokens": tokens, **now, "loaded": bool(same.get("loaded")) and not changed(same, now)})

    slates = {job: slate(job, avoid, seen, said if len(todo) == 1 else None, where.get(job, ())) for job in todo}
    for job, (options, *_) in slates.items():  # whoever names one of its candidates has already chosen for that job
        for i in [x["id"] for x in options if x["id"] in pick][:1]:
            meant.setdefault(i, []).append(job)
    for i in pick:
        for job in meant.get(i) or [next((x["job"] for k in ("waiting", "later") for x in old[k] if add and x["id"] == i), None)
                                    or next((g["job"] for g in old["gaps"] if add and i in g["candidates"]), "chosen by name")]:
            enter(caps[i], job)
    settled = {j for jobs_ in meant.values() for j in jobs_}
    for job, (options, sure, why) in slates.items():
        if job in settled:
            continue
        if why == "nothing to start":
            if not notes:
                notes.append("nothing to start here: a greeting, a pause or only what not to do. If there is a job, say what has to be done")
        elif sure:
            enter(options[0], job)
        else:
            gaps.append({"job": job, "why": why, "candidates": [x["id"] for x in options]})
    if foreign := [j for j in todo if intent.not_english(j)]:
        notes.append(f"TRANSLATE FIRST: {'; '.join(foreign)}. The catalogue is in English: name each job in English as a specialist would and evolve again; "
                     "with a single job, give the person's own words in --said")
    if add:
        served = {j for a in active for j in jobs_of(a)} | {x["job"] for x in later + waiting + gaps} | dropped
        for x in old["later"]:
            if (x["job"], x["id"]) not in {(y["job"], y["id"]) for y in later} and x["job"] not in served - {"chosen by name"} and x["id"] not in avoid \
                    and x["id"] not in {a["id"] for a in active} and not gone(x["id"]):
                enter(caps[x["id"]], x["job"])  # it waited for room, and there may be some now
        waiting += [x for x in old["waiting"] if x["job"] not in served and x["id"] not in avoid and not gone(x["id"])]
        gaps += [x for x in old["gaps"] if x["job"] not in served]
    state = {"intention": intention or old["intention"], "done_when": " ".join(done_when.split())[:300] or (old["done_when"] if add else ""),
             "active": active, "gaps": gaps, "later": later, "waiting": waiting, "budget": budget, "used": used}
    return old, state, notes


def difference(old, new):
    a, b = [x["id"] for x in old["active"]], [x["id"] for x in new["active"]]
    return [i for i in b if i not in a], [i for i in b if i in a], [i for i in a if i not in b]


def report(old, new, notes, moved):
    caps = c.index()
    enter, stay, leave = difference(old, new)
    of = {a["id"]: a for a in new["active"]}
    n = f"State {old['revision']} -> {new['revision']}" if moved else f"Plan from state {old['revision']}; nothing has changed"
    out = [f"{n} · {new['used']} of {new['budget']} tokens of method"]
    out += [f"+ {i} (~{of[i]['tokens']}) for: {'; '.join(jobs_of(of[i]))}" for i in enter]
    out += [f"= {i}{'' if of[i]['loaded'] else ' (not loaded yet)'}" for i in stay]
    if leave:
        out.append(f"- Stop following: {', '.join(leave)}")
    out += [f"~ Does not fit now: {x['id']} (~{x['tokens']}) for: {x['job']}. "
            + (f"It is larger than the whole budget: give it to a subagent, or accept it with --budget {x['tokens']}."
               if x["tokens"] > new["budget"] else "Give it to a subagent, or evolve again when the rest is done.") for x in new["later"]]
    out += [f"* {x['id']} fits: {x['job']}. Its source is unconfirmed, so it waits: the person decides with `trust {x['source']}`. Nothing else as good is available." for x in new["waiting"]]
    open_, seen = [g for g in new["gaps"] if g["candidates"]], experience()
    for n, g in enumerate(new["gaps"], 1):
        out.append(f"{n}? {g['job']}" + (f" ({g['why']})" if g["why"] else "") + ("" if g["candidates"] else ". Work without a Capability, or name the job in technical words."))
        out += [f"   {n}{LETTERS[k]} {card(i, seen)}" for k, i in enumerate(g["candidates"]) if i in caps]
    if open_:
        out.append("You choose: for each job, the one that does exactly that, or none. `evolve --add --pick 1a --pick 2c`; to drop a job, `--without \"<job>\"`.")
    if any(g["why"] in UNSERVED for g in new["gaps"]):
        out.append("If none does it and it will come back, or it is a program you do not know: load --brief learn-a-missing-capability.")
    out += [f"! {x}" for x in notes]
    some = lambda what: " ".join(what[:4]) + (f" And {len(what) - 4} more, said when each one is loaded." if len(what) > 4 else "")
    missing = sorted({m for i in of for m in c.missing(caps[i]) if not m.startswith("`.claude")})
    if missing:
        out.append("Missing here: " + some(missing))
    unready = [i for i in of if not ready(caps[i])]
    if unready:
        out.append(f"Unconfirmed source, the person decides: {', '.join(unready)}")
    effects = list(dict.fromkeys(e for i in enter for e in caps[i]["effects"] if not e.startswith("Follows third-party")))
    if effects:
        out.append("What it may touch (this grants no permission): " + some(effects))
    if new["done_when"]:
        out.append(f"Done when: {new['done_when']}")
    elif moved and new["active"]:
        out.append("No finish line set: agree on one and pass it with --done-when.")
    pending = [i for i in of if not of[i]["loaded"]]
    if moved and pending:
        elsewhere = "" if new["project"] == str(root_of()) else f" --project {shlex.quote(new['project'])}"  # a server keeps no memory of it
        out.append(f"Next: load --brief {pending[0]}{elsewhere}. Load the others when their step arrives. Before finishing: evolve --check{elsewhere}.")
    return "\n".join(out)


def shape(st):
    """Everything that makes two states the same one: what is followed and for what, what is pending and the limit."""
    return (st["intention"], st["done_when"], st.get("budget"), [(a["id"], stamp(a), sorted(jobs_of(a))) for a in st["active"]],
            *[sorted((x.get("id", ""), x["job"]) for x in st[k]) for k in ("later", "waiting", "gaps")])


def pending_text(st):
    said = [f"{x['job']} ({why}{': ' + x['id'] if x.get('id') else ''})" for k, why in
            (("later", "did not fit"), ("waiting", "source to confirm"), ("gaps", "no method")) for x in st[k]]
    return " Still pending: " + "; ".join(said) + "." if said else ""


def evolve(intention="", jobs=(), done_when="", budget=None, add=False, pick=(), avoid=(), dry=False, project=None, said=None):
    project = root_of(project)
    if dry:
        old, new, notes = plan(project, intention, jobs, done_when, budget, add, pick, avoid, said)
        return report(old, new, notes, False)
    with alone():
        old, new, notes = plan(project, intention, jobs, done_when, budget, add, pick, avoid, said)
        if intent.idle(intention) and not (jobs or pick or add):
            return "Nothing to start, so nothing has changed: a greeting, a pause or only what not to do. If there is a job, say what has to be done."
        if old["revision"] and shape(old) == shape(new):
            return f"State {old['revision']} already serves this. " + (f"Active: {', '.join(a['id'] for a in old['active'])}." if old["active"] else "Nothing is active.") + pending_text(new)
        new = keep(project, new, "evolve")
        if new["gaps"]:
            missed = recall(HOME / "gaps.json", {})
            for g in new["gaps"]:
                missed[g["job"]] = missed.get(g["job"], 0) + 1
            save(HOME / "gaps.json", dict(list(missed.items())[-500:]))
    return report(old, new, notes, True)


def undo(project=None):
    project = root_of(project)
    with alone():
        f = folder(project)
        past, now = recall(f / "past.json", []), current(project)
        if not past:
            raise c.Failure("there is no previous state")
        back = {**EMPTY, **past[-1]}
        lost = [(a, gone(a["id"])) for a in back["active"] if gone(a["id"])]
        if lost:  # what was withdrawn since then does not come back: its jobs stay as pending
            ids = {a["id"] for a, _ in lost}
            back["active"] = [a for a in back["active"] if a["id"] not in ids]
            back["gaps"] = back["gaps"] + [{"job": j, "why": f"{a['id']} {why}", "candidates": []} for a, why in lost for j in jobs_of(a)]
        save(f / "state.json", {**back, "revision": now["revision"] + 1, "why": f"undo {now['revision']}"})
        save(f / "past.json", past[:-1])
    enter, _, leave = difference(now, back)
    return (f"Back to state {back['revision']}" + (f": {back['intention']}" if back["intention"] else ", empty") + "."
            + (f" Follow again: {', '.join(enter)}." if enter else "") + (f" Stop following: {', '.join(leave)}." if leave else "")
            + "".join(f" {a['id']} does not come back, {why}." for a, why in lost)
            + " Only what is active has changed; the files of the project are as they were.")


def loaded(ident, project=None):
    """The client says which one has been read, and it is the edition of now, so that `check` can tell what was never opened
    and what has changed since. Never gets in the way."""
    with contextlib.suppress(Exception):
        if not HOME.is_dir():
            return
        project = root_of(project)
        with alone():
            st = current(project)
            read = {**edition(c.index()[ident]), "loaded": True}
            hit = [a for a in st["active"] if a["id"] == ident and any(a.get(k) != v for k, v in read.items())]
            if hit:
                hit[0].update(read)
                save(folder(project) / "state.json", st)


def check(project=None):
    """What must hold before saying it is done. Read at the end, when instructions loaded long ago weigh least."""
    st, caps = current(root_of(project)), c.index()
    if not (st["active"] or st["later"] or st["waiting"] or st["gaps"]):
        return "Nothing is active: there is no method to check against."
    out = [f"Intention: {st['intention']}", f"Done when: {st['done_when'] or 'nobody has said; ask before calling it finished'}"]
    for a in st["active"]:
        cap, lost = caps.get(a["id"]), gone(a["id"])
        if lost:
            out.append(f"- {a['id']}: stop following it, {lost}. Evolve again for: {'; '.join(jobs_of(a))}.")
            continue
        if not a["loaded"]:
            out.append(f"- {a['id']}: active and never loaded. Load it or say why it was not needed.")
            continue
        if odd := changed(a, edition(cap)):
            out.append(f"- {a['id']}: {' and '.join(odd)} changed since you loaded it. Load it again.")
            continue
        if cap.get("remote") or cap.get("origin"):
            out.append(f"- {a['id']}: go back to its own closing checks{ending(cap)}.")
            continue
        d = json.loads((c.ROOT / cap["path"] / "capability.json").read_text("utf-8"))
        out.append(f"- {a['id']} must leave: {'; '.join(d['family']['outputs'])}. Stop and ask a person if: {'; '.join(x.rstrip('.') for x in d['limits']['stop_conditions'])}"
                   + (f". Never: {'; '.join(d['limits']['prohibitions'])}" if d["limits"]["prohibitions"] else ""))
    out += [f"- NOT DONE: {x['job']}. {x['id']} did not fit." for x in st["later"]]
    out += [f"- NOT DONE: {x['job']}. {x['id']} waits for a person to confirm {x['source']}." for x in st["waiting"]]
    out += [f"- NOT DONE by any method: {x['job']}. Say how it was solved." for x in st["gaps"]]
    return "\n".join(out + ["Show the evidence for each line. Then note how it went, one by one with --of if they differ: evolve --outcome ok|fail|blocked --witness person|test."])


def ending(cap):
    """Where a method of others says how it is checked, read from the copy that was loaded. Without network, and in silence if it says nothing."""
    with contextlib.suppress(OSError, KeyError):
        base = c.place(cap) if cap.get("remote") else c.POOL
        found = c.parts.closing(c.body((base / cap["entry"]).read_text("utf-8", "replace"))) if cap["entry"].endswith(".md") else []
        ask = ",".join(n for n, _ in found if n)
        return (": " + "; ".join(f"“{t}”" for _, t in found) if found else "") + (f" (`load --brief {cap['id']} --part {ask}`)" if ask else "")
    return ""


def outcome(result, witness="agent", project=None, of=()):
    """Notes how it went, for each Capability it is said of. Only a person or a test counts, and only to lower: it never grants anything.

    A failure belongs to the method that led to it: with several loaded, it has to be named. What a permission, the network or a
    missing program did not let happen is `blocked`: it has no outcome yet. Each one is counted once, in the edition that was read."""
    if result not in OUTCOMES or witness not in WITNESSES:
        raise c.Failure("outcome: ok, fail or blocked; witness: person, test or agent")
    project, of = root_of(project), [c.resolve_id(i) for i in of]
    with alone():
        st = current(project)
        used = [a for a in st["active"] if a["loaded"]]
        if not used:
            raise c.Failure("nothing active was loaded: there is nothing to learn from")
        if odd := [i for i in of if i not in [a["id"] for a in used]]:
            raise c.Failure(f"{', '.join(odd)}: not active or never loaded, so there is nothing to learn from")
        free = [a for a in used if (not of or a["id"] in of) and not a.get("noted") and st.get("noted") != st["revision"]]
        if not free:
            raise c.Failure("that outcome is already noted")
        ids = [a["id"] for a in free]
        if result == "blocked":
            return f"Nothing is noted against {', '.join(ids)}: it could not be tried. Tell the person what was missing, and note how it goes when it can be."
        if result == "fail" and len(free) > 1 and not of:
            raise c.Failure(f"which one led to it? Say it with --of: {', '.join(ids)}. If a permission, the network or a missing program got in the way, it is --outcome blocked")
        if witness == "agent":
            return "Not noted: an agent is no witness of its own work. Bring a test that ran or the word of the person."
        seen = experience()
        for a in free:
            own, before = tally(seen.get(a["id"], {}), stamp(a))
            seen[a["id"]] = {**own, result: own[result] + 1, "edition": stamp(a), **({"before": before} if before else {})}
            a["noted"] = True
        save(HOME / "experience.json", seen)
        save(folder(project) / "state.json", st)
    worse = [i for i in ids if doubtful(i, seen)]
    return f"Noted ({witness}: {result}) for {', '.join(ids)}." + (f" From now on another candidate goes before {', '.join(worse)} if there is one." if worse else "")


def forget(what, project=None):
    """`project`, `experience`, `gaps` or `all`. Only its own files."""
    where = {"project": [folder(root_of(project))], "experience": [HOME / "experience.json"], "gaps": [HOME / "gaps.json"], "all": [HOME]}
    if what not in where:
        raise c.Failure("forget: project, experience, gaps or all")
    for p in where[what]:
        if p != HOME:
            own(p)
        if p.is_dir() and not p.is_symlink():
            for f in sorted(p.rglob("*"), reverse=True):
                f.rmdir() if f.is_dir() and not f.is_symlink() else f.unlink()
            p.rmdir()
        elif p.exists():
            p.unlink()
    return f"Forgotten: {what}."


def gaps():
    """Jobs nobody serves. They stay on this machine; a person decides whether they become an entry or a route."""
    missed = recall(HOME / "gaps.json", {})
    return "\n".join(f"{n} × {j}" for j, n in sorted(missed.items(), key=lambda x: -x[1])[:40]) or "No gaps noted."


# --- Knowing itself -----------------------------------------------------------------------------

ANATOMY = json.loads((taxonomy.MAP / "self.json").read_text("utf-8"))


def modules():
    """{module: other modules of the catalogue it imports}, read from the code."""
    names, out = {p.stem for p in (c.ROOT / "tools").glob("*.py")}, {}
    for n in sorted(names):
        found = set()
        for node in ast.walk(ast.parse((c.ROOT / "tools" / f"{n}.py").read_text("utf-8"))):
            if isinstance(node, ast.Import):
                found |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module:
                found.add(node.module)
        out[n] = sorted(found & names - {n})
    return out


def commands():
    """Commands the client really offers, read from the code."""
    tree = ast.parse((c.ROOT / "tools/capabilities.py").read_text("utf-8"))
    return {n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_parser" and n.args}


def tests():
    return {f"{p.stem}.{n.name}" for p in (c.ROOT / "tests").glob("test_*.py") for n in ast.walk(ast.parse(p.read_text("utf-8")))
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}


def drift():
    """Where the portrait in map/self.json no longer matches the code. Empty if it is faithful."""
    organs, out = ANATOMY["organs"], []
    of = {}
    for name, o in organs.items():
        for m in o["modules"]:
            if m in of:
                out.append(f"module {m} is in {of[m]} and in {name}")
            of[m] = name
    real, offered, known = modules(), commands(), tests()
    out += [f"module {m} belongs to no organ" for m in real if m not in of] + [f"{of[m]}: module {m} does not exist" for m in of if m not in real]
    for m, uses in real.items():
        for u in uses:
            a, b = of.get(m), of.get(u)
            if a and b and a != b and b not in organs[a]["uses"]:
                out.append(f"{a} uses {b} ({m} imports {u}) and does not say so")
    said = [x for o in organs.values() for x in o["commands"]]
    out += [f"command {x} belongs to no organ" for x in offered if x not in said] + [f"command {x} does not exist" for x in said if x not in offered]
    for name, o in organs.items():
        out += [f"{name}: uses {u}, which is not an organ" for u in o["uses"] if u not in organs]
        out += [f"{name}: promise without a test, “{p['says']}”" for p in o["promises"] if p["test"] not in known]
    return out


def portrait():
    """The anatomy as a map for agents and as a diagram for people."""
    organs = ANATOMY["organs"]
    lines = [f"{n} — {o['does']}. Uses: {', '.join(o['uses']) or 'nothing else'}. Writes: {o['writes']}" for n, o in organs.items()]
    nodes = [f'  {n}["{n}<br/><small>{o["short"]}</small>"]' for n, o in organs.items()]
    arrows = [f"  {n} --> {u}" for n, o in organs.items() for u in o["uses"]]
    return "\n".join(lines) + "\n", "\n".join(["flowchart LR", *nodes, *arrows])


def myself(organ=None, project=None):
    """Who it is, where it is, what is active and what it cannot know. Computed each time, so it does not go stale."""
    organs = ANATOMY["organs"]
    if organ:
        if organ not in organs:
            raise c.Failure(f"organs: {', '.join(organs)}")
        o = organs[organ]
        return "\n".join([f"{organ}: {o['does']}.", f"Code: {', '.join(f'tools/{m}.py' for m in o['modules']) or o.get('place', '')}",
                          f"Commands: {', '.join(o['commands']) or 'none'}", f"Uses: {', '.join(o['uses']) or 'nothing else'}. Used by: {', '.join(n for n, x in organs.items() if organ in x['uses']) or 'nobody'}",
                          f"Writes: {o['writes']}", *[f"Promises: {p['says']} ({p['test']})" for p in o["promises"]]])
    project = root_of(project)
    st, p, caps = current(project), place(project), c.index()
    known = sorted(set(p["skills"]) & (set(caps) | {x["name"] for x in caps.values()}))
    e = experience()
    low = [i for i in e if doubtful(i, e)]
    changes = "" if p["changes"] is None else f"; {p['changes']} files with uncommitted changes" if p["changes"] else "; no uncommitted changes"
    return "\n".join(x for x in [
        f"I am the Open Capability Catalog: {len(caps)} Capabilities, organs {', '.join(organs)}.",
        f"Host: {host() or 'unknown'}. Programs here: {', '.join(x for x in PROGRAMS if shutil.which(x)) or 'none known'}.",
        f"Project: {project.name}" + (f" ({', '.join(p['kinds'])})" if p["kinds"] else "") + changes + (f". Its rules come first: {', '.join(p['rules'])}" if p["rules"] else "") + ".",
        f"Skills already installed: {len(p['skills'])}" + (f"; also here: {', '.join(known[:6])}" if known else "") + "." if p["skills"] else "",
        f"State {st['revision']}: {st['intention']}" if st["intention"] else "State: nothing active.",
        "Active: " + ", ".join(a["id"] + (" (stop: it was withdrawn)" if gone(a["id"]) else "" if a["loaded"] else " (not loaded)") for a in st["active"]) if st["active"] else "",
        pending_text(st).strip(),
        f"Done when: {st['done_when']}" if st["done_when"] else "",
        f"With repeated failures: {', '.join(low[:6])}." if low else "",
        "I cannot see: your model, how full your context is, your permissions, or whether you follow what you load.",
    ] if x)
