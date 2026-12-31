# Check an ontology

Says what is wrong with an ontology or a vocabulary in Turtle or N-Triples, with its line and the remedy, and nothing to install: what cannot be read, names that nobody declares, words that OWL, SKOS or SHACL do not have, classes that can have nothing in them, values that do not fit, shapes that approve everything. Use it before publishing or loading an ontology, or after writing or changing one (RDF validator, OWL, RDFS, SKOS, SHACL, knowledge graph).

```bash
python3 tool.py FILE… [--limit N]
```

Give together the ontology, its shapes and its example data: they are read as one model. First comes what is **surely wrong**. The [second file of the sample](sample/broken.ttl), `python3 ../tool.py broken.ttl`, prints:

```text
broken.ttl: 41 statements, 6 classes, 4 properties
wrong: 10
  line 8: rdfs:subclassOf does not exist: rdfs:subClassOf?
  line 20: sh:minCounts does not exist: sh:minCount?
  line 11: :Centaur can have nothing in it: it falls under :Animal and :Person, which are disjoint
  line 12: owl:unionOf asks for a list, in round brackets: ( … )
  line 15: :Vetrinarian is used as a class and nothing declares it: :Veterinarian?
  line 22: :owner of :rex is “Ana”, and it asks for a thing, not a value
  line 22: “30/12/2020” does not fit xsd:date
  line 22: :weight of :rex is “12.5”, and it asks for xsd:decimal
  line 23: :ana is :Animal because of :weight and :Person, which are disjoint
  line 24: :Animal is a class and is used as a property
to look at: nothing
```

Then, what is allowed and is **seldom what was meant**. For the [first one](sample/clinic.ttl), `python3 ../tool.py clinic.ttl` prints:

```text
clinic.ttl: 32 statements, 5 classes, 6 properties
wrong: nothing
to look at: 6
  line 10: :Cat is a class and also a thing of the class :Animal: did you mean rdfs:subClassOf?
  line 15: :owner has 2 domains, :Animal, :Visit, all at once. If either will do, join them with owl:unionOf
  line 16: :pays and :paidBy are said to be inverse, and where one has :Visit the other has :Animal
  line 19: :isA is “is a”: say rdfs:subClassOf between classes, and rdf:type from a thing to its class
  line 21: :VisitShape is applied to nothing, so it approves everything: say its sh:targetClass
  line 22: :rex is used and nothing declares it here
```

- **Gives:** each fault with its line and what to do, and exit code 1 if something is surely wrong, to stop a build. All the mistakes of syntax come out at once; the rest is checked when the file can be read.
- **Not for:** checking data against SHACL shapes ([pySHACL](https://github.com/RDFLib/pySHACL)), or everything that a reasoner deduces (HermiT or ELK, through ROBOT or Protégé, or [Open Ontologies](https://github.com/fabio-rovai/open-ontologies), which needs no Java). It deduces what classes, domains, ranges and “some” restrictions put together, not the rest of OWL.
- **Keep in mind:** it does not read what the ontology imports: it says so, and does not take for wrong a name that may come from there. Give those files too and it will check them together. What is to look at may be right: some models have a class that is also a thing, on purpose.
- **Other formats:** an `.owl` from Protégé is usually RDF/XML: turn it into Turtle first with [`convert-rdf-xml-to-turtle`](../convert-rdf-xml-to-turtle/). For the rest, ROBOT or riot.
- `--limit` says how many faults of each kind it prints: 3 by default, 0 for all.
- It only reads and uses no network. `python3 tool.py --help` lists its options.

Several of the mistakes it looks for are pitfalls of the catalogue of [OOPS!](https://oops.linkeddata.es/catalogue.jsp) (Poveda-Villalón, Gómez-Pérez and Suárez-Figueroa, 2014): circles (P06), several domains or ranges (P19), wrong inverses (P05), a relation called “is” (P03), names without a declaration (P34, P35).
