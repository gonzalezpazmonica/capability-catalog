"""What a person's agent proposes to this catalogue: a job nobody serves, a mistake, an improvement or a change.

A proposal is drafted here and sent by the person. This module writes nothing and sends nothing: it checks the draft
and prints it with the link that opens it on GitHub, where the person reads it again and sends it from their own
account. An issue carries a gap, a mistake or an improvement; a change that the agent could finish and check comes as a
pull request from the person's fork. The protocol is in docs/contribute.md.
"""
import datetime, re, urllib.parse

import capabilities as c

UPSTREAM = "gonzalezpazmonica/open-capability-catalog"
KINDS = ("gap", "mistake", "improvement", "change")
LONGEST = 6000  # characters of a link that GitHub and the browsers open whole
LICENCE = "Whoever sends it agrees that it is published under the licence of the part it touches: MIT, or CC BY 4.0 for the thesis."
DRAFTED = "An agent drafted it; the person read it and sent it."
WHAT = {"gap": "a job nobody serves", "mistake": "a mistake in a Capability", "improvement": "an improvement of a Capability",
        "change": "a change, as a pull request from the person's fork"}
FORM = {"gap": "gap.yml", "mistake": "mistake.yml", "improvement": "improvement.yml"}


def _iban(m):
    """An IBAN counts only if its check digits add up, so a code of letters and digits that looks like one does not stop the draft."""
    s = re.sub(r"\s", "", m.group(0)).upper()
    digits = "".join(str(int(x, 36)) for x in s[4:] + s[:4])
    return 15 <= len(s) <= 34 and int(digits) % 97 == 1


def _card(m):
    """A card number counts only if it passes the Luhn check."""
    d = [int(x) for x in re.sub(r"\D", "", m.group(0))]
    return 13 <= len(d) <= 19 and (sum(d[-1::-2]) + sum(sum(divmod(2 * x, 10)) for x in d[-2::-2])) % 10 == 0


def _dni(m):
    """A Spanish DNI or NIE counts only if its letter is the right one for its number."""
    s = m.group(0).upper()
    return "TRWAGMYFPDXBNJZSQVHLCKE"[int(s[:-1].replace("X", "0").replace("Y", "1").replace("Z", "2")) % 23] == s[-1]


# What looks like personal data or a secret. Whatever matches stops the draft: the message names the field and the kind,
# never the value. The last value says whether it is also looked for inside links, where long numbers are usually
# identifiers of a page. Names of people, clients or private projects cannot be told by a pattern: the person reads the draft.
PRIVATE = (
    ("a link with credentials", re.compile(r"https?://[^\s/@:]+:[^\s/@]+@|[?&](?:token|key|apikey|api_key|access_token|password|secret|sig|signature)=[^&\s]+", re.I), None, True),
    ("an email address", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), None, True),
    ("a phone number", re.compile(r"(?<![\w+])\+\d{1,3}(?:[ .-]?\d){7,12}(?!\d)|(?<![\d.,/-])[6789]\d{2}(?:(?:[ -]?\d{3}){2}|(?: \d{2}){3})(?![\d.,/-]*\d)"), None, False),
    ("a bank account", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,4})?\b", re.I), _iban, False),
    ("a card number", re.compile(r"(?<![\d-])\d(?:[ -]?\d){12,18}(?![\d-])"), _card, False),
    ("an identity number", re.compile(r"\b(?:\d{8}|[XYZ]\d{7})[A-Z]\b", re.I), _dni, False),
    ("a key or a token", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{50,}|AKIA[0-9A-Z]{16}|sk-(?:ant-|proj-)?[\w-]{20,}|xox[abposr]-[\w-]{10,}"
                                    r"|AIza[\w-]{35}|eyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
                                    r"|\b(?:password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S{6,}", re.I), None, True),
    ("a path of the person's computer", re.compile(r"(?:/home/|/Users/|\b[A-Za-z]:\\Users\\)[\w.-]+"), None, False),
    ("an address of a private network", re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"), None, True),
)
LINK = re.compile(r"https?://\S+")


def private(text):
    """The kind of personal data or secret the text seems to hold, or nothing."""
    text = text or ""
    plain = LINK.sub(" ", text)
    for kind, pattern, check, links in PRIVATE:
        if any(check is None or check(m) for m in pattern.finditer(text if links else plain)):
            return kind
    return ""


def need(value, what):
    value = (value or "").strip()
    if not value:
        raise c.Failure(f"it needs {what}")
    return value


def official(source, required):
    """A source is a page of the web that anyone can open."""
    source = (source or "").strip()
    if not source:
        if required:
            raise c.Failure("a mistake needs --source, the official page where what is right can be checked, and --checked, the day it was read")
        return ""
    if not re.fullmatch(r"https://[^\s]+", source):
        raise c.Failure("--source has to be an address that starts with https://")
    return source


def day(checked):
    try:
        d = datetime.date.fromisoformat(need(checked, "--checked, the day the source was read, as YYYY-MM-DD"))
    except ValueError:
        raise c.Failure("--checked is a date written YYYY-MM-DD")
    if d > datetime.date.today():
        raise c.Failure("--checked cannot be a day that has not come")
    return d.isoformat()


def capability(ident):
    """The Capability a proposal is about, and what happens to a correction of it."""
    cap = c.index()[c.resolve_id(need(ident, "--id, the Capability it is about"))]
    if cap.get("remote") or (cap.get("origin") or {}).get("repository"):
        fate = ("It is the text of another author: a correction becomes an amendment here, with its source and its date "
                "(docs/amendments.md), and their repository is not touched.")
    elif cap["id"].startswith("savia-"):
        fate = "It came from Savia: it is corrected in its text in shared/savia/ and its card is written again."
    else:
        fate = "It is of this catalogue: a correction becomes a new edition of it."
    if cap.get("status") != "active":
        fate += " It is withdrawn, so say whether what is proposed would bring it back."
    return cap, fate


def gap(a):
    job = need(a.get("job"), "--job, the job nobody served, named as a specialist would")
    field = tuple(x.strip() for x in (a.get("field") or "").split(",") if x.strip())
    said = (a.get("said") or "").strip()
    options, _, why = c.evolution().slate(job, set(), {}, said or None, field)
    if why not in c.evolution().UNSERVED:
        if options:
            raise c.Failure(f"the catalogue already serves this job with {options[0]['id']}: load it first, and if it falls short, "
                            f"propose an improvement of it with `propose improvement --id {options[0]['id']}` and what was missing")
        raise c.Failure("that is not a job: say what has to be done")
    close = ", ".join(x["id"] for x in options[:3])
    tried = "; ".join(x for x in ((a.get("tried") or "").strip(), f"what came close: {close}" if close else "") if x)
    fields = [("job", "Job", job), ("field", "Field", ", ".join(field))]
    notes = []
    if said and a.get("approved_quote"):
        fields.append(("said", "How it was asked, quoted with their yes", said))
    elif said:
        notes.append("Their own words were left out. Show them that exact quote, and add --approved-quote only if they agree to publish it.")
    fields += [("tried", "What was searched and what fell short", tried), ("drafted", "Drafted by", DRAFTED)]
    checked = "the catalogue has nothing that serves it" if why == c.evolution().NOTHING else f"the catalogue has only a weak match ({close})"
    return f"Gap: {job}", fields, [checked], notes


def mistake(a):
    cap, fate = capability(a.get("id"))
    source = official(a.get("source"), True)
    fields = [("capability", "Capability", f"{cap['id']} {cap['version']}"),
              ("wrong", "What it says, and what is wrong", need(a.get("says"), "--says, what it says and what is wrong")),
              ("right", "What would be right", need(a.get("right"), "--right, what would be right")),
              ("source", "Where it is official", f"{source}, read on {day(a.get('checked'))}"),
              ("drafted", "Drafted by", DRAFTED)]
    return f"Mistake in {cap['id']}", fields, ["it carries its official source and the day it was read"], [fate]


def improvement(a):
    cap, fate = capability(a.get("id"))
    source = official(a.get("source"), False)
    fields = [("capability", "Capability", f"{cap['id']} {cap['version']}"),
              ("what", "What would be better", need(a.get("what"), "--what, what would be better")),
              ("why", "What shows it", need(a.get("why"), "--why, what shows it: a case, a failure here or a source")),
              ("source", "Where it can be checked", source), ("drafted", "Drafted by", DRAFTED)]
    return f"Improvement of {cap['id']}", fields, [], [fate]


def change(a):
    fork = need(a.get("fork"), "--fork, the person's fork and branch as owner:branch")
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38}):[\w][\w./-]{0,99}", fork) or ".." in fork:
        raise c.Failure("--fork is owner:branch, as in “ana:fix-a-deadline”")
    fields = [("what", "What changes", need(a.get("what"), "--what, what it changes")),
              ("why", "Why, and where it can be checked", need(a.get("why"), "--why, why and where it can be checked"))]
    notes = [f"Before the person opens it: the branch {fork} must be pushed to their fork, and `python tools/catalog.py index` and "
             "`python tests/run.py` must pass there. Pushing and opening are done with the person's account, and each needs their yes.",
             "The boxes of the pull request are theirs to tick: the licence, and that they read the whole change."]
    return need(a.get("title"), "--title, the title of the pull request"), fields, [], notes


def body(fields):
    """The text of a pull request, with the boxes that only the person ticks."""
    parts = [f"## {label}\n\n{text}" for _, label, text in fields]
    parts.append("## Checklist\n\n- [ ] I read the whole change before opening this pull request\n"
                 "- [ ] `python tools/catalog.py index` and `python tests/run.py` pass\n"
                 "- [ ] Nothing private: no personal data, secrets or names of private repositories\n"
                 f"- [ ] I agree that this contribution is published under the licence of the part it touches: MIT, or CC BY 4.0 for the thesis")
    return "\n\n".join(parts) + f"\n\n{DRAFTED}\n"


def draft(kind, **a):
    """The draft of a proposal, checked, with the link that opens it. It raises c.Failure saying what to change."""
    if kind not in KINDS:
        raise c.Failure(f"the kinds are {', '.join(KINDS)}")
    title, fields, checks, notes = {"gap": gap, "mistake": mistake, "improvement": improvement, "change": change}[kind](a)
    for name, text in [("title", title)] + [(label, text) for _, label, text in fields]:
        found = private(text)
        if found:
            raise c.Failure(f"“{name}” seems to hold {found}. Take it out and draft it again: the proposal goes to a public page")
    title = title if len(title) <= 120 else title[:117] + "…"
    if kind == "change":
        owner, branch = a["fork"].split(":", 1)
        query = {"quick_pull": "1", "title": title, "body": body(fields)}
        link = f"https://github.com/{UPSTREAM}/compare/main...{owner}:{urllib.parse.quote(branch, safe='/')}?" + urllib.parse.urlencode(query, quote_via=urllib.parse.quote)
        where = f"a public pull request to {UPSTREAM}, from the branch {a['fork']} of the person's fork"
    else:
        query = {"template": FORM[kind], "title": title, **{name: text for name, _, text in fields if text}}
        link = f"https://github.com/{UPSTREAM}/issues/new?" + urllib.parse.urlencode(query, quote_via=urllib.parse.quote)
        where = f"a public issue in {UPSTREAM}, sent by the person from their own account"
    if len(link) > LONGEST:
        raise c.Failure(f"the draft is too long for a link ({len(link)} characters, at most {LONGEST}): shorten it, or bring it as a pull request")
    lines = [f"Draft of {WHAT[kind]}. Nothing was sent or written.", f"Goes to: {where}.", f"Licence: {LICENCE}", "", f"Title: {title}"]
    lines += [f"{label}: {text}" for _, label, text in fields if text]
    lines += ["", "Checked: " + "; ".join(["no personal data or secrets found"] + checks) + "."] + notes
    lines += ["", "Show the person this text and where it goes, and ask. Only if they say yes, they open this link, read it again and send it:", link]
    return "\n".join(lines)
