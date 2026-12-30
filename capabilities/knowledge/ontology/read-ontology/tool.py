#!/usr/bin/env python3
"""Prints what an ontology or a vocabulary in Turtle or N-Triples says, without reading it whole.

By default, its classes or its concepts as a tree, each with its properties, and what its documentation lacks. With --of,
everything about one name; with --against, what changed since an older version. All the files are read as one model."""
import argparse
import re
import sys
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
from pathlib import Path

# --- The reader. It is the same text in the tools of ontologies: a test compares them ---

Lit = namedtuple("Lit", "text lang type")
W3 = "http://www.w3.org/"
RDF, RDFS, OWL, XSD, SKOS, SH = W3 + "1999/02/22-rdf-syntax-ns#", W3 + "2000/01/rdf-schema#", W3 + "2002/07/owl#", W3 + "2001/XMLSchema#", W3 + "2004/02/skos/core#", W3 + "ns/shacl#"
PREFIXES = {RDF: "rdf", RDFS: "rdfs", OWL: "owl", XSD: "xsd", SKOS: "skos", SH: "sh", "http://purl.org/dc/terms/": "dcterms"}
TYPE, FIRST, REST, NIL = (RDF + x for x in ("type", "first", "rest", "nil"))
SUB, SUBP, DOMAIN, RANGE, LABEL = (RDFS + x for x in ("subClassOf", "subPropertyOf", "domain", "range", "label"))
SAME, ON, UNION, BOTH, OBJECT, DATA, ONCE = (OWL + x for x in ("equivalentClass", "onProperty", "unionOf", "intersectionOf", "ObjectProperty", "DatatypeProperty", "FunctionalProperty"))
CLASS = {OWL + "Class", OWL + "DeprecatedClass", RDFS + "Class"}
PROPERTY = {RDF + "Property"} | {f"{OWL}{x}Property" for x in "Object Datatype Annotation Ontology Functional InverseFunctional Transitive Symmetric Asymmetric Reflexive Irreflexive Deprecated".split()}
HOME = "http://this.invalid/"  # what relative names hang from when the file gives no base

LETTER = "A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD\U00010000-\U000EFFFF"
CHAR = LETTER + r"_\-0-9\u00B7\u0300-\u036F\u203F\u2040"
CODE, ESCAPE = r"\\u[0-9A-Fa-f]{4}|\\U[0-9A-Fa-f]{8}", r"%[0-9A-Fa-f]{2}|\\[_~.\-!$&'()*+,;=/?#@%]"
SKIP = re.compile(r"(?:[ \t\r\n]+|#[^\r\n]*)*")
TOKEN = re.compile(rf"""(?P<iri><(?:[^\x00-\x20<>"{{}}|^`\\]|{CODE})*>)
  | (?P<name>(?:[{LETTER}](?:[{CHAR}.]*[{CHAR}])?)?:(?:(?:[{LETTER}_:0-9]|{ESCAPE})(?:(?:[{CHAR}.:]|{ESCAPE})*(?:[{CHAR}:]|{ESCAPE}))?)?)
  | (?P<blank>_:[{LETTER}_0-9](?:[{CHAR}.]*[{CHAR}])?)
  | (?P<text>(?P<long>\"\"\"|''')(?:[^\\]|\\.)*?(?P=long)|(?P<quote>["'])(?:[^\\\r\n]|\\.)*?(?P=quote))
  | (?P<lang>@[A-Za-z]+(?:-[A-Za-z0-9]+)*)
  | (?P<number>[+-]?(?:(?:\d+\.\d*|\.\d+|\d+)[eE][+-]?\d+|\d*\.\d+|\d+))
  | (?P<word>[A-Za-z]+) | (?P<sign>\^\^|[.;,\[\]()])""", re.X | re.S)
PARTS = re.compile(r"(?:([^:/?#]+):)?(?://([^/?#]*))?([^?#]*)(?:\?([^#]*))?(?:#(.*))?", re.S)


class Wrong(ValueError):
    """What cannot be read."""


def resolve(base, ref):
    """A name relative to another, as RFC 3986 says in its section 5.2."""
    (scheme0, host0, path0, query0, _), (scheme, host, path, query, piece) = (PARTS.fullmatch(x).groups() for x in (base, ref))
    if scheme is None:
        scheme = scheme0
        if host is None:
            host = host0
            if not path:
                path, query = path0, query0 if query is None else query
            elif path[0] != "/":
                path = ("/" if host0 is not None and not path0 else path0[:path0.rfind("/") + 1]) + path
    kept, steps = [], path.split("/")
    for i, step in enumerate(steps):
        if step == "..":
            kept = kept[:-1] or kept[:1]
        elif step != ".":
            kept.append(step)
        if step in (".", "..") and i == len(steps) - 1:
            kept.append("")
    return f"{scheme}:{'' if host is None else '//' + host}{'/'.join(kept)}{'' if query is None else '?' + query}{'' if piece is None else '#' + piece}"


class Turtle:
    """Reads Turtle or N-Triples and calls say(subject, predicate, object, position) for each statement."""

    def __init__(self, text, say, blank, prefix):
        self.text, self.say, self.blank, self.prefix = text, say, blank, prefix
        self.end, self.base, self.names, self.errors = 0, HOME, {}, []
        while True:
            try:
                self.step()
                while self.kind:
                    self.statement()
                return
            except Wrong as e:  # it goes on after the next full stop, to tell all the mistakes at once
                self.errors.append((self.at, str(e)))
                again = re.compile(r"\.[ \t]*(?:#[^\n]*)?\r?\n(?=\s*(?:[<:@#_A-Za-z\[]|$))").search(text, self.at)
                if not again or len(self.errors) > 9:
                    return
                self.end = again.end()

    def step(self):
        self.before = self.end
        self.at = SKIP.match(self.text, self.end).end()
        m = TOKEN.match(self.text, self.at)
        self.kind, self.token, self.end = (m.lastgroup, m[0], m.end()) if m else (None, "", self.at)
        if not m and self.at < len(self.text):
            raise Wrong(f"this cannot be read: {self.text[self.at:self.at + 30].splitlines()[0]}")

    def fail(self, wanted):
        raise Wrong(f"{wanted} was expected, and there is {self.token[:30] or 'nothing more'}")

    def take(self, sign):
        if self.token != sign:
            wrong, self.at = Wrong(f"a “{sign}” is missing before {self.token[:30] or 'the end'}"), self.before
            raise wrong
        self.step()

    def plain(self, text, more=""):
        def one(m):
            if len(m[1]) > 1:
                n = int(m[1][1:], 16)
                if n > 0x10FFFF or 0xD800 <= n < 0xE000:
                    raise Wrong(f"{m[0]} is not a character")
                return chr(n)
            if m[1] not in more:
                raise Wrong(f"{m[0]} is not an escape")
            return dict(zip("tbnrf", "\t\b\n\r\f")).get(m[1], m[1])
        return re.sub(r"\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)", one, text, flags=re.S) if "\\" in text else text

    def iri(self):
        if self.kind == "iri":
            found = self.plain(self.token[1:-1])
            if re.search(r'[\x00-\x20<>"{}|^`\\]', found):
                raise Wrong(f"<{found}> has a character that a name cannot have")
            found = resolve(self.base, found)
        elif self.kind == "name":
            prefix, local = self.token.split(":", 1)
            if prefix not in self.names:
                self.names[prefix] = f"unknown:{prefix}:"
                self.errors.append((self.at, f"{prefix}: a whole name goes between < and >" if prefix in ("http", "https", "urn") else f"the prefix {prefix}: is not declared"))
            found = self.names[prefix] + re.sub(r"\\(.)", r"\1", local)
        else:
            self.fail("a name")
        self.step()
        return found

    def statement(self):
        word, prefix, opens = self.token.lower(), None, self.token == "["
        if word in ("@prefix", "prefix", "@base", "base") and (word[0] != "@" or self.token == word):
            self.step()
            if word.endswith("prefix"):
                prefix, at = self.token[:-1], self.at
                if self.kind != "name" or self.token.find(":") != len(prefix):
                    self.fail("a prefix with its colon")
                self.step()
            if self.kind != "iri":
                self.fail("a name between < and >")
            full = self.iri()
            if prefix is None:
                self.base = full
            else:
                self.names[prefix] = full
                self.prefix(prefix, full, at)
            if word[0] != "@":
                return
        else:
            subject = self.node(True)
            if not (opens and self.full and self.token == "."):
                self.about(subject)
        self.take(".")

    def about(self, subject):
        while True:
            verb = self.token == "a"
            predicate = TYPE if verb else self.iri()
            if verb:
                self.step()
            while True:
                at = self.at
                self.say(subject, predicate, self.node(), at)
                if self.token != ",":
                    break
                self.step()
            if self.token != ";":
                return
            while self.token == ";":
                self.step()
            if self.token in (".", "]", ""):
                return

    def node(self, subject=False):
        kind, token = self.kind, self.token
        if kind in ("iri", "name"):
            return self.iri()
        if token == "[":
            self.step()
            node, full = self.blank(), self.token != "]"
            if full:
                self.about(node)
            self.take("]")
            self.full = full
            return node
        if token == "(":
            self.step()
            items = []
            while self.token != ")":
                items.append((self.at, self.node()))
            self.step()
            return self.chain(items)
        if kind != "blank" and (subject or kind in (None, "sign", "lang") or kind == "word" and token not in ("true", "false")):
            self.fail("a name" if subject else "a name or a value")
        self.step()
        if kind == "blank":
            return self.blank(token)
        if kind != "text":
            return Lit(token, "", XSD + ("boolean" if kind == "word" else "double" if "e" in token.lower() else "decimal" if "." in token else "integer"))
        cut = 3 if len(token) > 5 and token[:3] in ('"""', "'''") else 1
        text = self.plain(token[cut:-cut], "tbnrf\"'\\")
        if self.kind == "lang":
            lang = self.token[1:].lower()
            self.step()
            return Lit(text, lang, RDF + "langString")
        if self.token != "^^":
            return Lit(text, "", XSD + "string")
        self.step()
        return Lit(text, "", self.iri())

    def chain(self, items):
        """A list: each item hangs from a node that points to the next one."""
        nodes = [self.blank() for _ in items] + [NIL]
        for i, (at, item) in enumerate(items):
            self.say(nodes[i], FIRST, item, at)
            self.say(nodes[i], REST, nodes[i + 1], at)
        return nodes[0]


def split(iri):
    at = iri.rfind("#") + 1 or max(iri.rfind("/"), iri.rfind(":")) + 1
    return iri[:at], iri[at:]


def bare(text):
    return re.sub(r"[\W_]", "", text.lower())


def some(items, n=4):
    items = list(dict.fromkeys(items))
    return ", ".join(items[:n]) + (f" and {len(items) - n} more" if len(items) > n else "")


class Up(dict):
    """What stands above each name."""
    __missing__ = lambda self, x: set()


class Model:
    """The statements of all the files, and the questions that are asked of them."""

    def __init__(self, paths, lang=""):
        self.paths, self.lang, self.starts, self.spaces, self.seen, self.broken, self.known = paths, lang, [], {}, {}, [], {}
        self.out, self.into, self.uses, self.place = defaultdict(dict), defaultdict(list), defaultdict(list), {}
        for n, path in enumerate(paths):
            self.read(n, path)
        self.above, self.higher, self.wider = self.climb(SUB, SAME), self.climb(SUBP), self.climb(SKOS + "broader")
        self.kinds = {s: {o for o in v.get(TYPE, ()) if isinstance(o, str)} for s, v in self.out.items() if s[:2] != "_:"}
        self.classes, self.properties, self.concepts = ([s for s, k in self.kinds.items() if k & (of | {x for x, up in self.above.items() if up & of})] for of in (CLASS, PROPERTY, {SKOS + "Concept"}))
        mine = Counter(split(s)[0] for s in self.classes + self.properties + self.concepts or self.kinds)
        self.home = mine.most_common(1)[0][0] if mine else HOME  # its own space

    def read(self, n, path):
        raw, count = sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes(), {}

        def blank(label=None):
            return count.setdefault(label or len(count), f"_:f{n}x{len(count)}")

        def say(s, p, o, at):
            key = s, p, o
            if key not in self.place:
                self.place[key] = n, at
                self.out[s].setdefault(p, []).append(o)
                self.into[o].append((s, p))
                self.uses[p].append((s, o))
                for x in (s, p, o.type if isinstance(o, Lit) else o):
                    self.seen.setdefault(x, key)

        if re.match(rb"\s*(<\?xml|<!DOCTYPE|<!--|<\w*:?RDF\b|\{|\[\s*\{|Ontology[:(]|Prefix[:(]|format-version)", raw):
            raise Wrong(f"{path} is not Turtle. Turn it into Turtle first, with " + ("convert-rdf-xml-to-turtle" if raw.lstrip()[:1] == b"<" else "robot convert or riot"))
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError as e:
            raise Wrong(f"{path}: line {raw[:e.start].count(10) + 1} is not in UTF-8")
        self.starts.append([m.start() for m in re.finditer("\n", text)])
        self.broken += [((n, at), what) for at, what in Turtle(text, say, blank, lambda name, space, at: self.spaces.setdefault(name, (space, (n, at)))).errors]

    def where(self, place):
        n, at = place
        line = bisect_left(self.starts[n], at) + 1
        return f"line {line}" if len(self.paths) == 1 else f"{Path(self.paths[n]).name}:{line}"

    def get(self, s, *ps):
        return [o for p in ps for o in self.out.get(s, {}).get(p, ())]

    def items(self, node):
        """What a list holds, or None if it is not one."""
        found, seen = [], set()
        while node != NIL:
            if node in seen or not self.get(node, FIRST):
                return None
            seen.add(node)
            found += self.get(node, FIRST)
            node = (self.get(node, REST) or [NIL])[0]
        return found

    def parts(self, x, *of):
        """The names that a class stands for: its own, or those that its union or its intersection joins."""
        if isinstance(x, Lit) or x[:2] != "_:":
            return [] if isinstance(x, Lit) else [x]
        return [z for y in self.get(x, *of) for i in self.items(y) or () for z in self.parts(i, *of)]

    def climb(self, *steps):
        up, full = defaultdict(set), Up()
        for s, o in (pair for p in steps for pair in self.uses[p]):
            if s[:2] != "_:":
                up[s].update(y for y in self.parts(o, BOTH) if y != s)
        for x in up:
            full[x], left = set(), [x]
            while left:
                new = up.get(left.pop(), set()) - full[x]
                full[x] |= new
                left += new
        return full

    def short(self, iri):
        if iri not in self.known:
            space, local = split(iri)
            longest = max((n for n, (s, _) in self.spaces.items() if iri.startswith(s) and len(space) <= len(s) < len(iri)), key=lambda n: len(self.spaces[n][0]), default=None)
            self.known[iri] = f"{longest}:{iri[len(self.spaces[longest][0]):]}" if longest is not None else f"{PREFIXES.get(space, '')}:{local}" if local and (space in PREFIXES or space == self.home) else f"<{iri[len(HOME):] if iri.startswith(HOME) else iri}>"
        return self.known[iri]

    def label(self, x):
        found = [o for o in self.get(x, LABEL, SKOS + "prefLabel") if isinstance(o, Lit)]
        return next((o for o in found if o.lang[:2] == self.lang[:2]), found[0]).text if found else ""

    def title(self, x, always=False):
        """Its name, with its label if the name does not say it."""
        short, label = self.short(x), self.label(x)
        return f"{short} “{label}”" if label and bare(label) != bare(split(x)[1]) and (always or re.search(r"\d{3}", short)) else short


# --- End of the reader ---

AMOUNTS = {OWL + k: v for k, v in dict(someValuesFrom="some", allValuesFrom="only", hasValue="value", hasSelf="itself", cardinality="exactly", qualifiedCardinality="exactly", minCardinality="at least", minQualifiedCardinality="at least", maxCardinality="at most", maxQualifiedCardinality="at most").items()}


def say(m, x, deep=0, long=60):
    """A name, a value or a nameless node, as somebody would say it."""
    if isinstance(x, Lit):
        text = " ".join(x.text.split())
        return f"“{text if len(text) < long else text[:long - 3] + '…'}”" + (f"@{x.lang}" if x.lang else "" if x.type == XSD + "string" else f" ({m.short(x.type)})")
    if x[:2] != "_:":
        return m.short(x)
    o, more = m.out.get(x, {}) if deep < 9 else {}, lambda y: say(m, y, deep + 1)
    if ON in o:
        what = "".join(" " + more(y) for y in m.get(x, OWL + "onClass", OWL + "onDataRange"))
        return " and ".join(f"{more(o[ON][0])} {AMOUNTS[p]} {v.text if isinstance(v, Lit) and v.text.isdigit() else more(v)}{what}" for p in o if p in AMOUNTS for v in o[p]) or "?"
    for p, join, ends in ((UNION, " or ", "()"), (BOTH, " and ", "()"), (OWL + "oneOf", ", ", "{}"), (FIRST, " ", "()")):
        if p in o:
            items = [more(y) for y in m.items(x if p == FIRST else o[p][0]) or ()]
            return ends[0] + join.join(items if p == FIRST else sorted(items)) + ends[1]
    if OWL + "complementOf" in o:
        return "not " + more(o[OWL + "complementOf"][0])
    return "[" + "; ".join(sorted(f"{m.short(p)} {more(v)}" for p in o for v in o[p])) + "]"

DEFINES = re.compile(r"(definition|description|comment|elucidation|scopeNote|abstract|IAO_0000115|IAO_0000600)$", re.I)
REPLACES = re.compile(r"(isReplacedBy|supersededBy|replacedBy|IAO_0100001|seeAlso|Match)$")
NARROWER = SKOS + "narrower"


def count(n, one, many):
    return f"{n} {one if n == 1 else many}"


def cut(text, long):
    return text if len(text) <= long else text[:long - 1].rsplit(" ", 1)[0] + " …"


def tree(m, nodes, parents, line, limit):
    """Each name under the one that is above it, opening from the top whatever fits in the lines that there are."""
    kids, under = defaultdict(list), Counter()
    for x in nodes:
        for y in parents[x]:
            kids[y].append(x)
        under.update(walk_up(x, parents) - {x})
    roots, seen = [x for x in nodes if not parents[x]], set()
    for x in [*roots, *nodes]:  # those that go in a circle hang from nobody
        if x not in seen:
            roots += [x] * (x not in roots)
            left = [x]
            while left:
                y = left.pop()
                left += [z for z in kids[y] if z not in seen]
                seen.update(kids[y], [y])
    more = 0
    if len(nodes) > limit < 2 * len(roots):
        roots, more = sorted(roots, key=lambda x: -under[x])[:limit // 2], len(roots) - limit // 2
    opened, size, row = set(), len(roots), list(roots)
    for x in row:
        if x not in opened and size + len(kids[x]) <= max(limit, len(roots)):
            opened.add(x)
            size += len(kids[x])
            row += kids[x]
    done = set()

    def show(x, deep):
        again = x in done
        done.add(x)
        print("  " * deep + line(x, again) + f"  (+{under[x]} under it)" * (x not in opened and under[x] > 0 and not again))
        for y in kids[x] if x in opened and not again else ():
            show(y, deep + 1)
    for x in roots:
        show(x, 1)
    if more:
        print(f"  … and {more} more that hang from nobody")


def walk_up(x, parents):
    seen, left = set(), [x]
    while left:
        for y in parents[left.pop()]:
            if y not in seen:
                seen.add(y)
                left.append(y)
    return seen


def ends(m, p, side):
    """What a property joins: its domain or its range, or what schema.org says in their place."""
    return [o for q, os in m.out[p].items() if q == side or split(q)[1] == split(side)[1] + "Includes" for o in os]


def outline(m, limit):
    """What it declares."""
    things = Counter(o for _, o in m.uses[TYPE])
    has = defaultdict(list)
    for p in m.properties:
        kinds, to = m.kinds[p], " and ".join(say(m, r) for r in m.get(p, RANGE)) or " or ".join(say(m, r) for r in ends(m, p, RANGE))
        if OWL + "AnnotationProperty" not in kinds:
            text = m.title(p, True) + (f": {to or 'value'}" if DATA in kinds or any(str(r).startswith(XSD) for r in m.get(p, RANGE)) else f" -> {to or '?'}") + " (one)" * (ONCE in kinds)
            for c in {c for d in ends(m, p, DOMAIN) for c in m.parts(d, UNION)} or {""}:
                has[c].append(text)
    if m.classes:
        parents = {x: list(dict.fromkeys(y for p in (SUB, SAME) for o in m.get(x, p) if p == SUB or o[:2] == "_:" for y in m.parts(o, BOTH) if y != x and y != OWL + "Thing")) for x in m.classes}
        nodes = list(dict.fromkeys(m.classes + [y for ys in parents.values() for y in ys]))
        parents = defaultdict(list, parents)

        def line(c, again):
            if again:
                return m.title(c, True) + "  (above)"
            asks = [say(m, o) for o in m.get(c, SUB) if o[:2] == "_:"] + ["= " + say(m, o) for o in m.get(c, SAME)] + ["= one of " + say(m, o) for o in m.get(c, OWL + "disjointUnionOf")]
            return cut(m.title(c, True) + "  " * bool(has[c] or asks) + "; ".join(has[c] + asks), 240) + (f"  [{count(things[c], 'thing', 'things')}]" if things[c] else "")
        print("classes")
        tree(m, nodes, parents, line, limit)
    if has[""]:
        print(cut("without a class: " + "; ".join(has[""]), 400))
    if m.concepts:
        parents = defaultdict(list)
        for x, y in m.uses[SKOS + "broader"] + [(o, s) for s, o in m.uses[NARROWER]]:
            if y not in parents[x] and y != x:
                parents[x].append(y)
        nodes = list(dict.fromkeys(m.concepts + [y for ys in list(parents.values()) for y in ys]))
        print("concepts")
        tree(m, nodes, parents, lambda x, again: m.title(x, True) + "  (above)" * again, limit)


def lacks(m):
    """What is missing for somebody else to understand it and to use it."""
    terms = [x for x in m.classes + m.properties + m.concepts if split(x)[0] == m.home]
    labels = {x: {o.lang for o in m.get(x, LABEL, SKOS + "prefLabel") if isinstance(o, Lit)} for x in terms}
    retired = {s for s, o in m.uses[OWL + "deprecated"] if o[0] in ("true", "1")} | {x for x in terms if m.kinds[x] & {OWL + "DeprecatedClass", OWL + "DeprecatedProperty"}}

    def missing(what, those):
        if those:
            yield f"{what} in {len(those)} of {len(terms)}: {some(map(m.title, those), 6)}"
    yield from missing("a label", [x for x in terms if not labels[x]])
    for lang, n in Counter(lang for of in labels.values() for lang in of).items():
        if lang and n >= len(terms) / 2:
            yield from missing(f"a label in {lang}", [x for x in terms if labels[x] and lang not in labels[x]])
    yield from missing("a definition", [x for x in terms if x not in retired and not any(DEFINES.search(p) for p in m.out[x])])
    yield from missing("what replaces it, though it is retired,", [x for x in terms if x in retired and not any(REPLACES.search(p) for p in m.out[x])])
    for x in terms:
        users = {m.owner(s) for s, p in m.into[x] if p in {SUB, SAME, SUBP, DOMAIN, RANGE, TYPE, ON, FIRST} or p.startswith(OWL) and "From" in p} - retired if x in retired else ()
        if users:
            yield f"to stop using {m.title(x)}, which is retired: {some(sorted(map(m.title, users)))}"
    alone = [x for x in terms if x in m.classes and x not in retired and not {SUB, SAME, OWL + "disjointUnionOf"} & {*m.out[x]} and not any(p != OWL + "disjointWith" for _, p in m.into[x])]
    yield from missing("anything that joins it to the rest", alone)
    heads = [s for s, k in m.kinds.items() if k & {OWL + "Ontology", SKOS + "ConceptScheme"}]
    said = {split(p)[1].lower() for s in heads for p in m.out[s]}
    if terms:
        gaps = [what for what, words in (("its version", {"versioninfo", "versioniri", "hasversion", "version"}), ("its licence", {"license", "licence", "rights"})) if not words & said]
        if gaps or not heads:
            yield " and ".join(gaps) if heads else "an owl:Ontology that says its name, its version and its licence"


def of(m, wanted, limit):
    """Everything about one name."""
    key = wanted.lower().strip("<>")
    alike = [lambda x: key in (x.lower(), m.short(x).lower(), split(x)[1].lower(), m.label(x).lower()), lambda x: bare(key) and bare(key) in bare(m.title(x, True))]
    found = next((f for f in ([x for x in m.out if x[:2] != "_:" and test(x)] for test in alike) if f), [])
    if len(found) != 1:
        raise Wrong(f"“{wanted}” " + (f"may be {some(map(m.title, found), 8)}" if found else "is not here"))
    x = found[0]
    print(f"{m.title(x, True)}  {m.where(min(m.place[x, p, o] for p in m.out[x] for o in m.out[x][p]))}")
    for p, os in m.out[x].items():
        print(f"  {'a' if p == TYPE else m.short(p)}: " + "; ".join(say(m, o, 0, 700) if isinstance(o, Lit) else say(m, o) for o in os))
    users = defaultdict(dict)
    for s, p in m.into[x] + [(s, "says") for s, _ in m.uses[x]]:
        users["a" if p == TYPE else p if p == "says" else m.short(p)][m.title(m.owner(s))] = 1
    for p, by in users.items():
        print("  " + {"a": f"{len(by)} are one: ", "says": f"{len(by)} say it: "}.get(p, f"it is {p} of {len(by)}: ") + some(by, limit // 3))


def facts(m):
    """What each name says of itself, with the nameless pieces said whole."""
    found = defaultdict(set)
    for s, p, o in m.place:
        if s[:2] != "_:" and not (p == TYPE and o == OWL + "NamedIndividual"):
            found[s].add(f"{'a' if p == TYPE else m.short(p)} {say(m, o, 0, 90)}")
        elif s[:2] == "_:" and p != REST and not m.into[s]:
            found[""].add(say(m, s))
    return found


def against(new, old, limit):
    """What changed since an older version."""
    new.spaces, old.spaces, old.home, old.known = {**old.spaces, **new.spaces}, {**old.spaces, **new.spaces}, new.home, new.known
    plain(old)  # both are said with the same prefixes, so that only what they say can differ
    now, was = facts(new), facts(old)
    gone, fresh = [x for x in was if x not in now], [x for x in now if x not in was]
    print(f"{len(gone)} gone, {len(fresh)} new, {sum(1 for x in now if x in was and now[x] != was[x])} changed")
    lines = []
    for x in gone:
        other = next((y for y in fresh if new.label(y) and new.label(y) == old.label(x)), None)
        lines.append(f"  gone: {old.title(x, True)}" + (f", or it is now {new.title(other)}, which has its label" if other else ". Whoever uses it is left without it" if old.kinds[x] & (CLASS | PROPERTY | {SKOS + 'Concept'}) else ""))
    lines += [f"  new: {new.title(x, True)}  " + cut("; ".join(sorted(now[x])), 160) for x in fresh]
    for x in now:
        if x in was and now[x] != was[x]:
            lines += [f"  {new.title(x) if x else 'without a name'}"] + [f"    - {t}" for t in sorted(was[x] - now[x])] + [f"    + {t}" for t in sorted(now[x] - was[x])]
    print(*lines[:limit], *[f"  … and {len(lines) - limit} lines more"] * (len(lines) > limit), sep="\n")


def owner(self, x):
    """The name that a nameless node hangs from."""
    for _ in range(50):
        if x[:2] != "_:" or not self.into[x]:
            break
        x = self.into[x][0][0]
    return x


Model.owner = owner


def plain(m):
    """The names of its own space, and the types of values, go without a prefix."""
    m.known.update({x: split(x)[1] for x in m.seen if isinstance(x, str) and split(x)[1] and split(x)[0] in (m.home, XSD)})
    return m


def load(paths, lang):
    m = Model(paths, lang)
    if m.broken:
        raise Wrong(f"{m.where(m.broken[0][0])}: {m.broken[0][1]}. See all with check-ontology")
    return plain(m)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("files", nargs="+", metavar="FILE", help="Turtle or N-Triples; - is the standard input")
    a.add_argument("--of", metavar="NAME", help="everything about one name: its own, its label or a part of it")
    a.add_argument("--against", metavar="OLD", action="append", help="what changed since that version; repeat it for several files")
    a.add_argument("--lang", default="", metavar="CODE", help="language of the labels, as in es")
    a.add_argument("--limit", type=int, default=40, metavar="N", help="lines that are printed (40; 0, all)")
    a = a.parse_args()
    a.limit = a.limit or 10 ** 9
    try:
        m = load(a.files, a.lang)
        if a.of:
            return of(m, a.of, a.limit)
        things = [s for s, k in m.kinds.items() if k and not k & (CLASS | PROPERTY) and not any(o.startswith((RDFS, OWL + "Ontology", SKOS, SH)) for o in k)]
        print(f"{some([Path(p).name for p in a.files])}: " + ", ".join(count(len(x), one, many) for x, one, many in ((m.place, "statement", "statements"), (m.classes, "class", "classes"), (m.properties, "property", "properties"), (m.concepts, "concept", "concepts"), (things, "thing", "things")) if x))
        if a.against:
            return against(m, load(a.against, a.lang), a.limit)
        outline(m, a.limit)
        gaps = list(lacks(m))
        if gaps:
            print("it lacks", *("  " + g for g in gaps), sep="\n")
    except (OSError, Wrong, RecursionError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
