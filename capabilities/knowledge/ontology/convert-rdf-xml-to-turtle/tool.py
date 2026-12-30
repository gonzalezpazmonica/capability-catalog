#!/usr/bin/env python3
"""Turns an ontology or any other RDF/XML file (.owl, .rdf), as Protégé saves them, into Turtle that people and git can read.

It prints the same statements, grouped by what they are about and in the order of the file, with the nameless pieces and
the lists in their place."""
import argparse
import re
import sys
from collections import Counter, defaultdict, namedtuple
from pathlib import Path
from xml.parsers import expat

Lit = namedtuple("Lit", "text lang type")
W3 = "http://www.w3.org/"
XML = W3 + "XML/1998/namespace"
RDF, RDFS, OWL, XSD = W3 + "1999/02/22-rdf-syntax-ns#", W3 + "2000/01/rdf-schema#", W3 + "2002/07/owl#", W3 + "2001/XMLSchema#"
TYPE, FIRST, REST, NIL = (RDF + x for x in ("type", "first", "rest", "nil"))
SIGNS = {RDF + x for x in "about ID nodeID resource parseType datatype".split()}
HOME = "http://this.invalid/"  # what relative names hang from when the file gives no base; they are printed relative again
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


# --- Reading ------------------------------------------------------------------------------------

class Element:
    def __init__(self, name, signs, line):
        self.name, self.line, self.inside, self.text, self.starts, self.ends = name, line, [], "", None, None
        self.signs = {RDF + k if k in ("about", "ID", "resource") else k: v for k, v in signs.items()}


def elements(raw, spaces):
    """The root of the XML, each element with its line and with where its content begins and ends."""
    parser, stack = expat.ParserCreate(None, ""), [Element("", {}, 0)]

    def inside():
        if stack[-1].starts is None:
            stack[-1].starts = parser.CurrentByteIndex

    def start(name, signs):
        inside()
        stack.append(Element(name, signs, parser.CurrentLineNumber))
        stack[-2].inside.append(stack[-1])

    def end(_):
        stack.pop().ends = parser.CurrentByteIndex

    def text(piece):
        inside()
        stack[-1].text += piece

    parser.StartElementHandler, parser.EndElementHandler, parser.CharacterDataHandler = start, end, text
    parser.StartNamespaceDeclHandler = lambda name, space: spaces.setdefault(name or "", space)
    try:
        parser.Parse(raw, True)
    except expat.ExpatError as e:
        raise Wrong(f"line {e.lineno} is not XML: {expat.ErrorString(e.code)}")
    return stack[0].inside[0]


class Reader:
    """The statements of an RDF/XML file, in its order."""

    def __init__(self, raw):
        self.raw, self.spaces, self.said, self.blanks = raw, {}, {}, {}
        self.entities = dict(re.findall(rb'<!ENTITY\s+([\w.-]+)\s+"([^"]*)"', raw))
        root = elements(raw, self.spaces)
        if root.name == OWL + "Ontology" and RDF + "about" not in root.signs:
            raise Wrong("this is OWL/XML, another format: robot convert reads it")
        if RDF not in self.spaces.values():
            raise Wrong("there is no RDF in this XML")
        for e in root.inside if root.name == RDF + "RDF" else [root]:
            self.node(e, *self.scope(root, HOME, "") if e is not root else (HOME, ""))

    def say(self, s, p, o):
        self.said[s, p, o] = True

    def blank(self, label=None):
        return self.blanks.setdefault(label or len(self.blanks), f"_:b{len(self.blanks)}")

    def scope(self, e, base, lang):
        return resolve(base, e.signs[XML + "base"]) if XML + "base" in e.signs else base, e.signs.get(XML + "lang", lang)

    def named(self, e, base, sign):
        if RDF + "nodeID" in e.signs:
            return self.blank("_:" + e.signs[RDF + "nodeID"])
        if sign == "about" and RDF + "ID" in e.signs:
            return resolve(base, "#" + e.signs[RDF + "ID"])
        return resolve(base, e.signs[RDF + sign]) if RDF + sign in e.signs else self.blank()

    def signs(self, s, e, lang):
        """What an element says of its node in its attributes."""
        for k, v in e.signs.items():
            if k == TYPE:
                self.say(s, TYPE, resolve(HOME, v))
            elif ":" in k and not k.startswith(XML) and k not in SIGNS:
                self.say(s, k, Lit(v, lang, RDF + "langString" if lang else XSD + "string"))

    def node(self, e, base, lang):
        base, lang = self.scope(e, base, lang)
        s = self.named(e, base, "about")
        if e.name != RDF + "Description":
            self.say(s, TYPE, e.name)
        self.signs(s, e, lang)
        self.arcs(s, e, base, lang)
        return s

    def arcs(self, s, e, base, lang):
        count = 0
        for c in e.inside:
            count += c.name == RDF + "li"
            self.arc(s, f"{RDF}_{count}" if c.name == RDF + "li" else c.name, c, *self.scope(c, base, lang))

    def arc(self, s, p, e, base, lang):
        how = e.signs.get(RDF + "parseType")
        if how == "Resource":
            o = self.blank()
            self.arcs(o, e, base, lang)
        elif how == "Collection":
            items = [self.node(c, base, lang) for c in e.inside]
            nodes = [self.blank() for _ in items] + [NIL]
            for i, item in enumerate(items):
                self.say(nodes[i], FIRST, item)
                self.say(nodes[i], REST, nodes[i + 1])
            o = nodes[0]
        elif how:
            whole = self.raw[e.starts:e.ends] if e.starts else b""
            o = Lit(re.sub(rb"&([\w.-]+);", lambda m: self.entities.get(m[1], m[0]), whole).decode("utf-8", "replace"), "", RDF + "XMLLiteral")
        elif e.inside:
            o = self.node(e.inside[0], base, lang)
        elif not e.text.strip() and any(not k.startswith(XML) and k not in (RDF + "ID", RDF + "datatype") for k in e.signs):
            o = self.named(e, base, "resource")
            self.signs(o, e, lang)
        elif RDF + "datatype" in e.signs:
            o = Lit(e.text, "", resolve(base, e.signs[RDF + "datatype"]))
        else:
            o = Lit(e.text, lang, RDF + "langString" if lang else XSD + "string")
        self.say(s, p, o)
        if RDF + "ID" in e.signs:  # a statement with a name of its own
            whole = resolve(base, "#" + e.signs[RDF + "ID"])
            for q, x in (("type", RDF + "Statement"), ("subject", s), ("predicate", p), ("object", o)):
                self.say(whole, RDF + q, x)


# --- Writing ------------------------------------------------------------------------------------

PLAIN = {"integer": r"[+-]?\d+", "decimal": r"[+-]?\d*\.\d+", "double": r"[+-]?(\d+(\.\d*)?|\.\d+)[eE][+-]?\d+", "boolean": "true|false"}
ESCAPES = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}


class Writer:
    def __init__(self, said, spaces):
        self.about, self.uses = defaultdict(lambda: defaultdict(list)), Counter()
        for s, p, o in said:
            self.about[s][p].append(o)
            self.uses[o] += 1
        self.spaces = {name: space for name, space in spaces.items() if name != "xml" and re.fullmatch(r"([^\W\d_]([\w.-]*[\w-])?)?", name)}
        for name, space in (("rdf", RDF), ("rdfs", RDFS), ("owl", OWL), ("xsd", XSD)):
            if space not in self.spaces.values():
                self.spaces.setdefault(name, space)
        self.used, self.done = set(), set()

    def name(self, iri):
        for prefix, space in sorted(self.spaces.items(), key=lambda x: -len(x[1])):
            local = iri[len(space):]
            if iri.startswith(space) and re.fullmatch(r"([^\W\d_]|[_:0-9])([\w.:-]*[\w:-])?|", local) and not re.search(r"[^\w.:-]|[²³¹¼-¾]", local):
                self.used.add(prefix)
                return f"{prefix}:{local}"
        short = iri[len(HOME):] if iri.startswith(HOME) else iri
        return "<" + re.sub(r'[\x00-\x20<>"{}|^`\\]', lambda m: f"\\u{ord(m[0]):04X}", short) + ">"

    def text(self, x):
        kind = x.type[len(XSD):] if x.type.startswith(XSD) else ""
        if kind in PLAIN and re.fullmatch(PLAIN[kind], x.text):
            return x.text
        long = "\n" in x.text and "\r" not in x.text
        body = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", lambda m: f"\\u{ord(m[0]):04X}", "".join(c if long and c in '\n\t' else ESCAPES.get(c, c) for c in x.text))
        mark = '"""' if long else '"'
        return mark + body + mark + (f"@{x.lang}" if x.lang else "" if kind == "string" else f"^^{self.name(x.type)}")

    def items(self, node):
        """What a list holds, if it can be written between brackets."""
        found, first = [], True
        while node != NIL:
            its = self.about.get(node, {})
            if node[:2] != "_:" or not first and self.uses[node] != 1 or set(its) != {FIRST, REST} or len(its[FIRST]) != 1 or len(its[REST]) != 1 or len(found) > 9999:
                return None
            found.append((node, its[FIRST][0]))
            node, first = its[REST][0], False
        return found

    def term(self, x, deep):
        if isinstance(x, Lit):
            return self.text(x)
        if x[:2] != "_:":
            return self.name(x)
        if self.uses[x] != 1 or x in self.done or deep > 60:
            return x
        self.done.add(x)
        items = self.items(x)
        if items is not None:
            self.done.update(node for node, _ in items)
            texts = [self.term(y, deep + 1) for _, y in items]
            return f"( {(' ' if sum(map(len, texts)) < 100 else chr(10) + '    ' * (deep + 2)).join(texts)} )"
        return f"[ {self.body(x, deep + 1)} ]" if self.about.get(x) else "[]"

    def body(self, s, deep):
        its = self.about[s]
        order = sorted(its, key=lambda p: p != TYPE)
        lines = [f"{'a' if p == TYPE else self.name(p)} {', '.join(self.term(o, deep) for o in its[p])}" for p in order]
        whole = " ; ".join(lines)
        return whole if deep and len(whole) < 100 else (" ;\n" + "    " * (deep + 1)).join(lines)

    def whole(self):
        first = [s for s in self.about if s[:2] != "_:" or self.uses[s] != 1]
        blocks = [f"{self.name(s) if s[:2] != '_:' else s if self.uses[s] else '[]'} {self.body(s, 0)} ." for s in first]
        for s in self.about:  # the nameless ones that nobody above has written: they hang from each other in a circle
            if s[:2] == "_:" and self.uses[s] == 1 and s not in self.done:
                self.done.add(s)
                blocks.append(f"{s} {self.body(s, 0)} .")
        head = [f"@prefix {p}: <{s}> ." for p, s in self.spaces.items() if p in self.used]
        return "\n".join(head) + "\n\n" + "\n\n".join(blocks) + "\n"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("file", metavar="FILE", help="RDF/XML; - is the standard input")
    a = a.parse_args()
    try:
        r = Reader(sys.stdin.buffer.read() if a.file == "-" else Path(a.file).read_bytes())
    except (OSError, Wrong, RecursionError) as e:
        sys.exit(f"error: {a.file}: {e}")
    print(Writer(r.said, r.spaces).whole(), end="")


if __name__ == "__main__":
    main()
