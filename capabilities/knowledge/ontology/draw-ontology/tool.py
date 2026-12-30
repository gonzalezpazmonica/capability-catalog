#!/usr/bin/env python3
"""Draws an ontology in Turtle or N-Triples for whoever knows the subject and does not read Turtle.

As a Mermaid diagram; or, with --page, as a web page that opens it in Sirdar Studio, an editor in the browser where
they correct it and give it back in Turtle."""
import argparse
import base64
import html
import json
import math
import re
import sys
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
from itertools import permutations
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

NOT_WITH, INVERSE = OWL + "disjointWith", OWL + "inverseOf"
COMMENT = RDFS + "comment"
SITE = "https://studio.sirdar.se/"
# What each restriction asks for, in a diagram
MANY = {OWL + k: v for k, v in dict(someValuesFrom="1..*", allValuesFrom="", hasValue="1", cardinality="{}", qualifiedCardinality="{}", minCardinality="{}..*", minQualifiedCardinality="{}..*", maxCardinality="0..{}", maxQualifiedCardinality="0..{}").items()}
LONGEST = 60000  # characters of a link any browser opens


def parents(m, x):
    return [y for y in dict.fromkeys(y for p in (SUB, SAME) for o in m.get(x, p) if p == SUB or o[:2] == "_:" for y in m.parts(o, BOTH)) if y not in (x, OWL + "Thing")]


def ends(m, p, side):
    """The classes on one side of a property, or what schema.org says in its place."""
    return [c for q, os in m.out[p].items() if q == side or split(q)[1] == split(side)[1] + "Includes" for o in os for c in m.parts(o, UNION)]


def asked(m, x):
    """What the restrictions of a class ask: property, class, how many."""
    for o in m.get(x, SUB, SAME):
        for r in [o, *(i for b in m.get(o, BOTH) for i in m.items(b) or ())]:
            for p in {*MANY} & {*m.out.get(r, ())}:
                for v in m.get(r, p):
                    for to in m.get(r, OWL + "onClass") if isinstance(v, Lit) else [v]:
                        for on in m.get(r, ON):
                            yield on, to, MANY[p].format(v[0])


def choose(m, wanted, limit):
    """The classes that are drawn: all, or one with what is around it."""
    joins = [(ends(m, p, DOMAIN), ends(m, p, RANGE)) for p in m.properties]
    every = list(dict.fromkeys(m.classes + [y for x in m.classes for y in parents(m, x)]))
    if wanted:
        key = wanted.lower()
        found = [x for x in every if key in (x.lower(), m.short(x).lower(), split(x)[1].lower(), m.label(x).lower())]
        if len(found) != 1:
            raise Wrong(f"“{wanted}” " + (f"may be {some(map(m.title, found))}" if found else f"is not one of its classes: {some(map(m.title, every), 12)}"))
        x = found[0]
        near = {x} | m.above[x] | {y for y in every if x in parents(m, y)} | {y for of, to in joins for here, there in ((of, to), (to, of)) if x in here for y in there} | {y for _, y, _ in asked(m, x)}
        every = [y for y in every if y in near]
    if not every:
        raise Wrong("it declares no classes to draw")
    if len(every) > limit:
        raise Wrong(f"{len(every)} classes are too many to draw: say with --of which one to draw, with what is around it. Those with most under them: " + some((m.title(x) for x, _ in Counter(y for x in every for y in m.above[x]).most_common(12)), 12))
    return every


# --- Mermaid ---

def mermaid(m, nodes):
    ids, text = {}, lambda x: re.sub(r'["\n`{}<>]', " ", x)
    for x in nodes:
        name = split(x)[1]
        ids[x] = name if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name) and name not in ids.values() and name.lower() not in "class end style note direction click".split() else f"c{len(ids)}"
    has, arrows, done = defaultdict(list), {}, []
    for p in m.properties:
        if any(p in m.get(q, INVERSE) or q in m.get(p, INVERSE) for q in done):
            continue  # its inverse is drawn already
        done.append(p)
        to = ends(m, p, RANGE)
        for c in (c for c in ends(m, p, DOMAIN) if c in ids):
            if not any(t in ids for t in to) and OBJECT not in m.kinds[p]:
                has[c].append(f"{text(m.label(p) or split(p)[1])} : {split(to[0])[1] if to else 'value'}")
            for t in to:
                if t in ids:
                    arrows[c, p, t] = '"0..1"' if ONCE in m.kinds[p] else ""
    for x in nodes:
        for p, to, many in asked(m, x):
            if to in ids:
                arrows[x, p, to] = f'"{many}"' if many else arrows.get((x, p, to), "")
    print("classDiagram")
    for x in nodes:
        label = text(m.label(x) or split(x)[1])
        print(f"  class {ids[x]}" + (f'["{label}"]' if label != ids[x] else "") + (" {" if has[x] else ""))
        print(*(f"    {row}" for row in has[x]), *["  }"] * bool(has[x]), sep="\n", end="\n" * bool(has[x]))
    for x in nodes:
        for y in parents(m, x):
            if y in ids:
                print(f"  {ids[y]} <|-- {ids[x]}")
    for (x, p, y), many in arrows.items():
        print(f"  {ids[x]} --> {many + ' ' if many else ''}{ids[y]} : {text(m.label(p) or split(p)[1])}")


# --- Sirdar Studio ---

STYLE = {"font-family": "Nunito Sans", "node-color": "#EEF2F5", "border-width": 2, "border-color": "#73879A", "radius": 80, "caption-font-size": 20, "arrow-width": 2, "arrow-color": "#8A93A6"}


def tangle(spots, size, arrows, t=None):
    """Lines over boxes not at their ends, far above their length; with t, what t changes."""
    def cross(a, b, z):
        c, (w, h) = complex(*spots[z]), size[z]
        return any(abs(d.real) < w and abs(d.imag) < h for d in (a + (b - a) * i / 32 - c for i in range(33)))
    return sum(abs(a - b) + 1e4 * sum(cross(a, b, z) for z in (spots if t in (None, x, y) else [t]) if z not in (x, y)) for x, y in arrows if x in spots and y in spots for a, b in [(complex(*spots[x]), complex(*spots[y]))])


def places(m, nodes, things, height, width, size, arrows):
    """Trees side by side in rows, each thing under its class, in the order where fewest lines cross a box."""
    kids, seen, blocks = defaultdict(list), set(), []
    for x in things + nodes:  # its things before its subclasses, which bring their own
        for y in (parents(m, x) if x in nodes else [c for c in nodes if c in m.kinds[x]])[:1]:
            kids[y].append(x)

    def grow(x, at, top, block):
        seen.add(x)
        left = at
        for y in kids[x]:
            if y not in seen:
                at = grow(y, at, top + height(x) + 170, block)
        wide = max(at - left, width(x))
        block[x] = left + wide / 2, top + height(x) / 2
        return left + wide
    for x in [x for x in nodes if not set(parents(m, x)) & set(nodes)] + nodes:
        if x not in seen:
            block = {}
            blocks.append((grow(x, 0, 0, block), max(y + height(z) / 2 for z, (_, y) in block.items()), block))
    row = max(1300, *(w for w, _, _ in blocks), (sum(w * (h + 150) for w, h, _ in blocks) * 1.8) ** .5)

    def pack(order):
        found, x, y, tall = {}, 0, 0, 0
        for wide, high, block in order:
            if x and x + wide > row:
                x, y, tall = 0, y + tall + 200, 0
            found.update({z: (x + a, y + b) for z, (a, b) in block.items()})
            x, tall = x + wide + 60, max(tall, high)
        return found
    return min(map(pack, permutations(blocks) if math.factorial(len(blocks)) * (len(arrows) + 1) * len(size) < 1e5 else [blocks]), key=lambda f: tangle(f, size, arrows))


def sirdar(m, nodes, things):
    """The model as that editor keeps it, and what it keeps without drawing."""
    known = {space: name for space, name in PREFIXES.items() if name in "rdf rdfs owl xsd".split()}
    named = {name: space for name, (space, _) in m.spaces.items() if re.fullmatch(r"[A-Za-z][\w-]*", name) and name not in known.values() and space not in known and re.fullmatch(r"[A-Za-z][\w+.-]*:[^\s<>\"{}|^`\\]+[/#:]", space)}
    names = {**{space: name for name, space in named.items()}, **known}

    def tag(iri):
        """The name as that editor writes it, or nothing."""
        space, local = split(iri)
        if space not in names and space != m.home or not re.fullmatch(r"[\w.-]+", local):
            return iri if re.match(r"https?://|urn:", iri) else ""
        return local if space == m.home else f"{names[space]}:{local}"

    ids, drawn, arrows, rows, settings, left = {x: f"n{i}" for i, x in enumerate([*nodes, *things])}, set(), [], defaultdict(dict), [], []

    def side(p, which):
        """A domain or range said once: a class, or a union of classes, that are drawn."""
        said = m.get(p, which)
        if len(said) != 1 or said[0] in ids:
            return said if len(said) == 1 else []
        joined = m.items(m.get(said[0], UNION)[0]) if {*m.out.get(said[0], ())} == {TYPE, UNION} else None
        return joined if joined and all(x in ids for x in joined) else []

    def take(s, p, o):
        """It comes back from the drawing, with its union."""
        drawn.add((s, p, o))
        if isinstance(o, str) and o[:2] == "_:":
            for q in m.out[o]:
                for z in m.out[o][q]:
                    take(o, q, z)
    for p in m.properties:
        kinds, of, to, name, ranges = m.kinds[p], side(p, DOMAIN), side(p, RANGE), tag(p), m.get(p, RANGE)
        if OBJECT in kinds and of and to and name and len(of) * len(to) <= 12:
            arrows += [(name, x, y) for x in of for y in to]
            flags = {k: f"{OWL}{k.capitalize()}Property" for k in "functional transitive symmetric".split()}
            links = {k: next((o for o in m.get(p, q) if tag(o)), "") for k, q in (("subPropertyOf", SUBP), ("inverseOf", INVERSE))}
            settings.append({"name": name, **{k: x in kinds for k, x in flags.items()}, **{k: o and tag(o) for k, o in links.items()}})
            keep = [(TYPE, OBJECT), *((TYPE, x) for x in flags.values() if x in kinds), (SUBP, links["subPropertyOf"]), (INVERSE, links["inverseOf"])]
        elif DATA in kinds and of and name and (not ranges or len(ranges) == 1 and str(ranges[0]).startswith(XSD)):
            for x in of:
                rows[x][name] = tag(ranges[0]) if ranges else ""
            keep = [(TYPE, DATA)]
        else:
            left.append(m.label(p) or split(p)[1])
            continue
        for q, o in keep + [(q, o) for q in (DOMAIN, RANGE) for o in m.get(p, q)]:
            take(p, q, o)
    for x in nodes:
        drawn.add((x, TYPE, OWL + "Class"))
        for q, name in ((SUB, "rdfs:subClassOf"), (SAME, "owl:equivalentClass"), (NOT_WITH, "owl:disjointWith")):
            for y in m.get(x, q):
                if y in nodes and x != y:
                    arrows.append((name, x, y))
                    drawn.add((x, q, y))
    for x in things:
        drawn.add((x, TYPE, OWL + "NamedIndividual"))
        for p, os in m.out[x].items():
            for y in os:
                if y in ids and (tag(p) if split(p)[0] not in PREFIXES else p == TYPE):
                    arrows.append(("rdf:type" if p == TYPE else tag(p), x, y))
                    drawn.add((x, p, y))
            if len(os) == 1 and isinstance(os[0], Lit) and split(p)[0] not in PREFIXES and tag(p):
                o = os[0]
                kind = next(filter(None, (rows[c].get(tag(p)) for c in nodes)), "xsd:string")
                rows[x][tag(p)] = f'"{o.text}"@{o.lang}' if o.lang else o.text if kind == tag(o.type) and not o.text.startswith('"') else f'"{o.text}"^^{tag(o.type)}'
                drawn.add((x, p, o))
    labels = {}
    for x in ids:
        for p in (LABEL, SKOS + "prefLabel", COMMENT):
            said = [o for o in m.get(x, p) if isinstance(o, Lit) and o.text.strip()]
            o = next((o for o in said if o.lang[:2] == m.lang[:2]), said[0] if said else None)
            if o and p == COMMENT:
                rows[x] = {"rdfs:comment": f'"{o.text}"@{o.lang}' if o.lang else o.text, **rows[x]}
            elif o:
                labels.setdefault(x, o)
            if p.startswith(RDFS):  # the other comes back as rdfs:label, so keep its own
                drawn.add((x, p, o))
    height = lambda x: 164 if x in things else max(160, 40 + 28 * len(rows[x]) + 20 * -(-len(rows[x].get("rdfs:comment", "")) // 13))
    width = lambda x: 320 if x in nodes else min(700, max(300, 130 + 18 * max(map(len, (f"{k}: {v}" for k, v in rows[x].items())), default=0)))  # with its values beside it
    size = {x: (92, 12 + height(x) / 2) for x in ids}
    spots = places(m, nodes, things, height, width, size, [(x, y) for _, x, y in arrows])

    def term(x):
        if isinstance(x, Lit):
            return {"text": x.text, **({"language": x.lang} if x.lang else {} if x.type == XSD + "string" else {"datatype": {"iri": x.type}})}
        return {"node": ids[x]} if x in ids else {"blank": x[2:]} if x[:2] == "_:" else {"iri": x}
    hidden = [[term(x) for x in key] for key in m.place if key not in drawn]
    graph = {"notation": "RDF", "style": STYLE, "rdf": {"baseIri": m.home, "prefixes": [{"prefix": n, "namespace": s} for n, s in named.items()], "objectProperties": settings, "followsClassStyle": True, "nodeLabels": True, "classTables": True},
             "nodes": [{"id": n, "position": {"x": round(spots[x][0]), "y": round(spots[x][1])}, "caption": (o := labels.get(x, Lit("", "", ""))).text, "language": o.lang, "iri": tag(x) or x, "layer": "assets" if x in things else "ontology", "properties": rows[x]} for x, n in ids.items()],
             "relationships": [{"id": f"r{i}", "type": name, "fromId": ids[x], "toId": ids[y]} for i, (name, x, y) in enumerate(arrows)]}
    return graph, hidden, left


SAYS = {"en": ("Open the drawing", "It opens in Sirdar Studio, a free editor in the browser, with no account. The drawing goes inside the link.",
               "To correct it, change what is wrong, then Download / Export, Turtle, and send back the file.",
               "Not drawn, but kept with it: ", "This is a part of the model: say what is wrong. What you export from it is only this part."),
        "es": ("Abrir el dibujo", "Se abre en Sirdar Studio, un editor gratuito en el navegador, sin cuenta. El dibujo va dentro del enlace.",
               "Para corregirlo, cambia lo que esté mal, después Download / Export, Turtle, y devuelve el fichero.",
               "No se dibuja, pero va guardado con él: ", "Esto es una parte del modelo: di qué está mal. Lo que exportes de aquí es solo esta parte.")}


def page(m, nodes, things, title, site, part):
    graph, hidden, out = sirdar(m, nodes, things)
    link = lambda graph: site.rstrip("/") + "/#/import/json=" + base64.b64encode(json.dumps({"graph": graph, "diagramName": title}, ensure_ascii=False, separators=(",", ":")).encode()).decode()
    if not part:
        graph["rdf"]["hidden"] = hidden
        part = len(link(graph)) > LONGEST
        if part:
            del graph["rdf"]["hidden"]
    if len(link(graph)) > LONGEST:
        raise Wrong("it does not fit in a link: say with --of which class to draw")
    button, where, back, left, only = SAYS.get(m.lang[:2], SAYS["en"])
    notes = [only] if part else [back] + ([left + some(out, 12) + "."] if out else [])
    print(f"""<!doctype html>
<html lang="{m.lang[:2] or 'en'}"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{html.escape(title)}</title>
<style>body{{font:17px/1.6 system-ui;max-width:34em;margin:12vh auto;padding:0 1em}}a{{padding:.6em 1em;border-radius:.5em;background:#2f4858;color:#fff;text-decoration:none}}</style>
<h1>{html.escape(title)}</h1>
<p><a href="{link(graph)}" target="_blank" rel="noopener">{button}</a></p>
<p>{where}</p>""", *(f"<p>{html.escape(n)}</p>" for n in notes), "</html>", sep="\n")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add = a.add_argument
    add("files", nargs="+", metavar="FILE", help="Turtle or N-Triples; - is the standard input")
    add("--of", metavar="CLASS", help="only that class, with what is around it")
    add("--lang", default="", metavar="CODE", help="language of the labels and of the page, as in es")
    add("--page", action="store_true", help="a page for Sirdar Studio instead of Mermaid, to send to a file")
    add("--things", action="store_true", help="with --page, also the things of each class")
    add("--site", default=SITE, metavar="URL", help="with --page, another copy of Sirdar Studio, as http://localhost:4200")
    add("--limit", type=int, default=60, metavar="N", help="classes and things that a drawing takes (60)")
    a = a.parse_args()
    try:
        m = Model(a.files, a.lang)
        if m.broken:
            raise Wrong(f"{m.where(m.broken[0][0])}: {m.broken[0][1]}. See all with check-ontology")
        nodes = choose(m, a.of, a.limit)
        if not a.page:
            return mermaid(m, nodes)
        things = [x for x, k in m.kinds.items() if k & set(nodes) and x not in nodes and not k & (CLASS | PROPERTY)][:max(0, a.limit - len(nodes))] if a.things else []
        titles = [o for x, k in m.kinds.items() if OWL + "Ontology" in k for p in m.out[x] if split(p)[1] in ("title", "label") for o in m.out[x][p] if isinstance(o, Lit)]
        title = next((o.text for o in titles if o.lang[:2] == a.lang[:2]), titles[0].text if titles else Path(a.files[0]).stem)
        page(m, nodes, things, title, a.site, bool(a.of))
    except (OSError, Wrong, RecursionError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
