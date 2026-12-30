#!/usr/bin/env python3
"""Says what is wrong with an ontology or a vocabulary in Turtle or N-Triples, with its line and the remedy.

All the files are read as one model: give together the ontology, its shapes and its example data. First what is surely
wrong; then what is allowed and is seldom what was meant."""
import argparse
import datetime
import difflib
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

def words(*lines):
    return [space + w for space, line in lines for w in line.split()]


# What each word asks of its subject and of its object: a class (c), a property (p), a class or a datatype (t)
ROLES = dict(w.rsplit(":", 1) for w in words(
    (RDFS, "subClassOf:cc subPropertyOf:pp domain:pc range:pt"), (RDF, "type:-c"),
    (OWL, "equivalentClass:cc disjointWith:cc disjointUnionOf:c- hasKey:c- complementOf:-c onClass:-c onProperty:-p inverseOf:pp equivalentProperty:pp propertyDisjointWith:pp propertyChainAxiom:p- someValuesFrom:-t allValuesFrom:-t"),
    (SH, "class:-c targetClass:-c path:-p targetSubjectsOf:-p targetObjectsOf:-p equals:-p disjoint:-p lessThan:-p lessThanOrEquals:-p")))
AMOUNTS = words((OWL, "someValuesFrom allValuesFrom hasValue hasSelf cardinality qualifiedCardinality minCardinality minQualifiedCardinality maxCardinality maxQualifiedCardinality"))
LISTS = words((OWL, "unionOf intersectionOf oneOf disjointUnionOf members propertyChainAxiom hasKey withRestrictions"), (SH, "and or xone in languageIn ignoredProperties"))
NEEDS = AMOUNTS[0], AMOUNTS[2]
INVERSE, SHAPE, PREFERRED, BROADER, RELATED = OWL + "inverseOf", SH + "NodeShape", SKOS + "prefLabel", SKOS + "broader", SKOS + "related"

# The forms of the types of XML Schema
ZONE, DAY, HOUR = r"(Z|[+-](0\d|1[0-4]):[0-5]\d)?", r"-?\d{4,}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])", r"(([01]\d|2[0-3])(:[0-5]\d){2}(\.\d+)?|24:00:00(\.0+)?)"
NUMBER = r"[+-]?(\d+(\.\d*)?|\.\d+)"
WHOLE = {"positiveInteger": r"\+?0*[1-9]\d*", "negativeInteger": r"-0*[1-9]\d*", "nonPositiveInteger": r"-\d+|\+?0+", **dict.fromkeys("integer long int short byte".split(), r"[+-]?\d+"), **dict.fromkeys("nonNegativeInteger unsignedLong unsignedInt unsignedShort unsignedByte".split(), r"\+?\d+|-0+")}
FORMS = {**WHOLE, "boolean": "true|false|1|0", "decimal": NUMBER, **dict.fromkeys(("double", "float"), NUMBER + r"([eE][+-]?\d+)?|[+-]?INF|NaN"), "date": DAY + ZONE, **dict.fromkeys(("dateTime", "dateTimeStamp"), DAY + "T" + HOUR + ZONE), "time": HOUR + ZONE,
         "gYear": r"-?\d{4,}" + ZONE, "gYearMonth": r"-?\d{4,}-(0[1-9]|1[0-2])" + ZONE, "duration": r"-?P(?=\d|T\d)(\d+Y)?(\d+M)?(\d+D)?(T(\d+H)?(\d+M)?(\d+(\.\d+)?S)?)?", "anyURI": r"[^\s<>\"{}|\\^`]*"}
TEXTS = {"string", "normalizedString", "token", "language", "Name", "NCName", "NMTOKEN"}

# The words of each vocabulary: any other in its space is a mistake
WORDS = defaultdict(set)
for word in [*ROLES, *LISTS, *PROPERTY, *CLASS, *AMOUNTS, *(XSD + x for x in {*FORMS, *TEXTS}), *words(
        (RDF, "Alt Bag CompoundLiteral HTML JSON List PlainLiteral Seq Statement XMLLiteral dirLangString direction first langString language nil object predicate reifies rest subject value"),
        (RDFS, "Container ContainerMembershipProperty Datatype Literal Proposition Resource comment isDefinedBy label member seeAlso"),
        (OWL, "AllDifferent AllDisjointClasses AllDisjointProperties Annotation Axiom DataRange NamedIndividual NegativePropertyAssertion Nothing Ontology Restriction Thing annotatedProperty annotatedSource annotatedTarget assertionProperty backwardCompatibleWith bottomDataProperty bottomObjectProperty datatypeComplementOf deprecated differentFrom distinctMembers imports incompatibleWith onDataRange onDatatype onProperties priorVersion rational real sameAs sourceIndividual targetIndividual targetValue topDataProperty topObjectProperty versionIRI versionInfo"),
        (XSD, "ENTITIES ENTITY ID IDREF IDREFS NMTOKENS NOTATION QName anyAtomicType anySimpleType anyType base64Binary dayTimeDuration fractionDigits gDay gMonth gMonthDay hexBinary length maxExclusive maxInclusive maxLength minExclusive minInclusive minLength pattern totalDigits whiteSpace yearMonthDuration"),
        (SKOS, "Collection Concept ConceptScheme OrderedCollection altLabel broadMatch broader broaderTransitive changeNote closeMatch definition editorialNote exactMatch example hasTopConcept hiddenLabel historyNote inScheme mappingRelation member memberList narrowMatch narrower narrowerTransitive notation note prefLabel related relatedMatch scopeNote semanticRelation topConceptOf"),
        (SH, "NodeKind NodeShape PropertyShape alternativePath closed datatype hasValue inversePath maxCount maxExclusive maxInclusive maxLength minCount minExclusive minInclusive minLength node nodeKind nodes pattern prefix prefixes property qualifiedMaxCount qualifiedMinCount qualifiedValueShape qualifiedValueShapesDisjoint targetNode uniqueLang"))]:
    WORDS[split(word)[0]].add(split(word)[1])


def fits(text, kind):
    """Whether a text is a value of that type of XML Schema."""
    kind, text = split(kind)[1] if kind.startswith(XSD) else "", text.strip()
    if kind in FORMS and not re.fullmatch(FORMS[kind], text):
        return False
    try:
        return kind[:4] != "date" or not re.match(r"(?!0000)\d{4}-", text) or bool(datetime.date.fromisoformat(text[:10]))
    except ValueError:
        return False


def serves(value, kind):
    """Whether a value is one of those that a range admits."""
    if kind in (value.type, RDFS + "Literal") or kind == RDF + "PlainLiteral" and value.type in (XSD + "string", RDF + "langString"):
        return True
    both = {split(value.type)[1], split(kind)[1]}
    return both <= TEXTS or both <= {"dateTime", "dateTimeStamp"} or both <= {"decimal", *WHOLE} and fits(value.text, kind)


def near(word, others, alike=.8):
    """What was probably meant."""
    of = {bare(o): o for o in others}
    return next((of[x] for x in difflib.get_close_matches(bare(word), of, 1, alike)), "")


def said(m, x):
    """A value, a name or a union, as somebody would say it."""
    if isinstance(x, Lit):
        return f"“{x.text[:40]}”" + (f"@{x.lang}" if x.lang else "")
    return m.title(x) if x[:2] != "_:" else f"({' or '.join(map(m.short, m.parts(x, UNION, BOTH))) or '…'})"


def names(m):
    """Words that do not exist, and names that nobody declares."""
    seen = {x: key for x, key in m.seen.items() if isinstance(x, str) and x[:2] != "_:" and split(x)[1]}
    for x, key in seen.items():
        space, word = split(x)
        if space in WORDS and word not in WORDS[space] and not re.fullmatch(r"_\d+", word):
            better = near(word, WORDS[space])
            if better or space != SH:
                yield 1, key, f"{PREFIXES[space]}:{word} does not exist" + (f": {PREFIXES[space]}:{better}?" if better else "")
    core = lambda x: re.sub(r"^https?:|[#/]+$", "", x.lower())
    for name, (space, place) in m.spaces.items():
        right = next((s for s in WORDS if core(s) == core(space) and s != space), "")
        if (right or space[-1:].isalnum() and name != "xml") and any(x.startswith(space) and x != space for x in seen):
            yield 1, place, f"{name}: is <{space}> and " + (f"should be <{right}>" if right else "lacks # or / at its end: its names come out stuck to it")
    used, kinds = {}, {"c": ("class", {*m.classes}), "p": ("property", {*m.properties}), "t": ("class or datatype", {*m.classes}), "-": ("", m.kinds)}
    for key in m.place:
        s, p, o = key
        for x, role in ((p, "p"), *zip((s, o), ROLES.get(p, "--"))):
            if x in seen:
                used.setdefault((x, role), key)
    told, all_ = Counter(split(s)[0] for s in m.kinds), Counter(split(x)[0] for x in seen)
    titles = [s.rstrip("#/") for s, k in m.kinds.items() if OWL + "Ontology" in k]
    own = {x for x, n in told.items() if x not in WORDS and (x == m.home or n >= .6 * all_[x] or x.rstrip("#/") in titles)}
    away, lost = any(o.rstrip("#/") not in titles for _, o in m.uses[OWL + "imports"]), set()
    for (x, role), key in used.items():
        (what, there), (other, those) = kinds[role], kinds["c" if role == "p" else "p"]
        if split(x)[0] in own and x not in lost:
            if x not in m.out:
                lost.add(x)
                better = "" if re.search(r"\d{3}", x) else near(split(x)[1], [split(y)[1] for y in there if split(y)[0] == split(x)[0]], .85)
                yield bool(better), key, f"{m.short(x)} is used{' as a ' + what if what else ''} and nothing declares it" + (f": {m.short(split(x)[0] + better)}?" if better else ", unless an import does: they are not read" if away else " here")
            elif what and x not in there and x in those:
                yield 1, key, f"{m.short(x)} is a {other} and is used as a {what}"
            elif what and TYPE not in m.out[x] and not away:
                yield 0, key, f"{m.short(x)} is used as a {what} and is not declared as one"


def classes(m):
    """Circles, contradictions and classes taken for things."""
    q = m.short
    for step, up in ((SUB, m.above), (SUBP, m.higher), (BROADER, m.wider)):
        done = set()
        for x in up:
            ring = {y for y in up[x] if x in up[y]} if x in up[x] and x not in done else ()
            link = next((o for o in m.get(x, step) if o in ring and o != x), None)
            if link:
                done |= ring
                yield 1, (x, step, link), f"{some(map(q, sorted(ring)))} go in a circle"
    apart = defaultdict(set)
    for group in [*m.uses[OWL + "disjointWith"], *(m.items(o) or () for _, o in m.uses[OWL + "disjointUnionOf"]), *(m.items(o) or () for s, o in m.uses[OWL + "members"] if OWL + "AllDisjointClasses" in m.get(s, TYPE))]:
        for x in group:
            apart[x] |= {*group} - {x}
    whole = lambda kinds: {y for k in kinds for y in {k} | m.above[k]}

    def clash(kinds):
        full = whole(kinds)
        for r in [r for k in full for r in m.get(k, SUB) if m.get(r, *NEEDS)]:  # what it must have puts it in a domain too
            full |= whole(d for p in m.get(r, ON) for o in m.get(p, DOMAIN) for d in m.parts(o, BOTH))
        return next(((x, y) for x in sorted(full & {*apart}) for y in sorted(apart[x] & full)), None)

    empty = {x for x in m.above if clash([x])}
    for x in empty:
        if not empty & (m.above[x] - {x}):
            yield 1, next((x, p, o) for p, os in m.out[x].items() for o in os), "{} can have nothing in it: it falls under {} and {}, which are disjoint".format(m.title(x), *map(q, clash([x])))
    for x, kinds in m.kinds.items() if apart else ():
        why = dict.fromkeys(kinds, "")
        for p, side in [(p, DOMAIN) for p in m.out[x]] + [(p, RANGE) for _, p in m.into[x]]:
            for d in (d for r in {p} | m.higher[p] for o in m.get(r, side) for d in m.parts(o, BOTH)):
                why.setdefault(d, f" because of {q(p)}")
        pair = clash(why) if len(why) > 1 and not kinds & CLASS else None
        if pair:
            a, b = (next(k for k in why if z in whole([k])) for z in pair)
            yield 1, (x, TYPE, m.get(x, TYPE)[0]), f"{m.title(x)} is {q(a)}{why[a]} and {q(b)}{why[b]}, which are disjoint"
    below = {y for up in m.above.values() for y in up}
    for x in m.classes:
        for o in {*m.get(x, TYPE)} & below & {*m.classes}:
            if not CLASS & m.above[o]:
                yield 0, (x, TYPE, o), f"{q(x)} is a class and also a thing of the class {q(o)}: did you mean rdfs:subClassOf?"


def values(m):
    """Values that do not fit, and what each property asks for and does not get."""
    q, thing = m.short, lambda s: "something" if s[:2] == "_:" else m.title(s)
    for key in m.place:
        if isinstance(key[2], Lit) and not fits(key[2].text, key[2].type):
            yield 1, key, f"“{key[2].text[:40]}” does not fit {q(key[2].type)}"
    for p in m.properties:
        kinds, ranges = m.kinds[p], [r for x in {p} | m.higher[p] for r in m.get(x, RANGE) if isinstance(r, str)]
        types = [r for r in ranges if r.startswith(XSD) or r in (RDFS + "Literal", RDF + "langString", RDF + "PlainLiteral")]
        shown = next(((p, side, o) for side in (RANGE, TYPE) for o in m.get(p, side)), None)
        if {OBJECT, DATA} <= kinds:
            yield 1, shown, f"{q(p)} is an object property and a datatype property at once"
        elif OBJECT in kinds and types or DATA in kinds and {*ranges} & {*m.classes}:
            yield 1, shown, f"{q(p)} is {'an object' if OBJECT in kinds else 'a datatype'} property and its range is {some(said(m, r) for r in ranges)}"
        for s, o in m.uses[p]:
            bad = [r for r in types if not serves(o, r)] if isinstance(o, Lit) else ()
            if bad or (DATA if isinstance(o, str) else OBJECT) in kinds:
                yield 1, (s, p, o), f"{q(p)} of {thing(s)} is {said(m, o)}, and it asks for {q(bad[0]) if bad else 'a thing, not a value' if OBJECT in kinds else 'a value, not a thing'}"
        for s, n in Counter(s for s, _ in m.uses[p]).items() if ONCE in kinds else ():
            if n > 1:
                yield DATA in kinds, (s, p, m.get(s, p)[1]), f"{thing(s)} has {n} {q(p)} and can only have one" + ("" if DATA in kinds else ": they will be taken for the same thing")
        for side in (DOMAIN, RANGE):
            up = {x: set.intersection(*[{z} | m.above[z] for z in m.parts(x, UNION)] or [set()]) for x in m.get(p, side) if isinstance(x, str)}
            all_ = [x for x in up if not any(x in up[y] and y not in up[x] for y in up)]
            if len(all_) > 1:
                yield 0, (p, side, all_[1]), f"{q(p)} has {len(all_)} {split(side)[1]}s, {some(said(m, x) for x in all_)}, all at once. If either will do, join them with owl:unionOf"
        for r in m.get(p, INVERSE):
            for a, b in ((m.get(p, DOMAIN), m.get(r, RANGE)), (m.get(p, RANGE), m.get(r, DOMAIN))):
                if len(a) == len(b) == 1 and a != b and {*a, *b} <= {*m.classes} and a[0] not in m.above[b[0]] and b[0] not in m.above[a[0]]:
                    yield 0, (p, INVERSE, r), "{} and {} are said to be inverse, and where one has {} the other has {}".format(*map(q, (p, r, *a, *b)))
        if split(p)[0] not in WORDS and bare(split(p)[1]) in "is isa isan type typeof istypeof kindof iskindof subclassof instanceof isinstanceof esun esuna".split():
            yield 0, shown, f"{q(p)} is “is a”: say rdfs:subClassOf between classes, and rdf:type from a thing to its class"


def pieces(m):
    """Lists, restrictions, shapes and concepts that are not what they seem."""
    q = m.short
    for p in LISTS:
        for s, o in m.uses[p]:
            if m.items(o) is None:
                yield 1, (s, p, o), f"{q(p)} asks for a list, in round brackets: ( … )"
    for s, o in m.uses[TYPE]:
        if o == OWL + "Restriction" and not (m.get(s, ON, OWL + "onProperties") and {*AMOUNTS} & {*m.out[s]}):
            yield 1, (s, TYPE, o), "this restriction lacks owl:onProperty, or what it asks of it"
        if o == SHAPE and s not in m.classes and split(s)[0] not in WORDS and not any(p.startswith(SH + "target") for p in m.out[s]) and not any(p.startswith(SH) or p == FIRST for _, p in m.into[s]):
            yield 0, (s, TYPE, o), f"{q(s)} is applied to nothing, so it approves everything: say its sh:targetClass"
    for x in m.concepts:
        labels = [o for o in m.get(x, PREFERRED) if isinstance(o, Lit)]
        for lang, n in Counter(o.lang for o in labels).items():
            if n > 1:
                yield 1, (x, PREFERRED, labels[1]), f"{q(x)} has {n} preferred labels in {lang or 'no language'}: leave one, the rest as skos:altLabel"
        for o in m.get(x, RELATED):
            if o in m.wider[x] or x in m.wider[o]:
                yield 1, (x, RELATED, o), f"{q(x)} and {q(o)} are related, and one is broader than the other: leave one of the two"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("files", nargs="+", metavar="FILE", help="Turtle or N-Triples; - is the standard input")
    a.add_argument("--limit", type=int, default=3, metavar="N", help="faults of each kind that are printed (3; 0, all)")
    a = a.parse_args()
    try:
        m = Model(a.files)
    except (OSError, Wrong, RecursionError) as e:
        sys.exit(f"error: {e}")
    found = [(1, place, text) for place, text in m.broken] or [(sure, m.place.get(at, at), text) for check in (names, classes, values, pieces) for sure, at, text in check(m)]
    print(f"{some([Path(p).name for p in a.files])}: " + ", ".join(f"{len(x)} {what}" for x, what in ((m.place, "statements"), (m.classes, "classes"), (m.properties, "properties"), (m.concepts, "concepts")) if x))
    for sure, title in ((1, "wrong"), (0, "to look at")):
        kinds = defaultdict(dict)
        for _, place, text in sorted(x for x in found if bool(x[0]) == bool(sure)):
            kinds[re.sub(r"“.*?”|\S*:\S+|\d+", "", text)[:50]][f"  {m.where(place)}: {text}"] = 1
        print(f"{title}: {sum(map(len, kinds.values())) or 'nothing'}")
        for lines in kinds.values():
            print(*list(lines)[:a.limit or None], sep="\n")
            if 0 < a.limit < len(lines):
                print(f"    and {len(lines) - a.limit} more like this one")
        if m.broken:
            print("the rest is checked once it can be read")
            break
    sys.exit(any(sure for sure, _, _ in found))


if __name__ == "__main__":
    main()
