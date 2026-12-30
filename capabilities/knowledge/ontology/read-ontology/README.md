# Read an ontology without reading it whole

Prints what an ontology or a vocabulary in Turtle or N-Triples says in some forty lines: its classes or concepts as a tree with their properties, and what its documentation lacks. It also tells everything about one name, and what changed since an older version. Use it to know an ontology before using or changing it, to answer what a class has, or to review a new version (OWL, RDFS, SKOS, thesaurus, taxonomy, knowledge graph, ontology diff).

```bash
python3 tool.py FILE… [--of NAME] [--against OLD] [--lang CODE] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py clinic.ttl --lang es` prints:

```text
clinic.ttl: 91 statements, 6 classes, 6 properties, 4 things
classes
  Animal  owner “dueño” -> Person; name “nombre”: string; weight “peso en kilos”: decimal
    Dog “Perro”  [1 thing]
    Cat “Gato”
  Person “Persona”  name “nombre”: string  [1 thing]
    Vet “Veterinaria”  [1 thing]
  Visit “Consulta”  patient “paciente” -> Animal (one); seenBy “atendida por” -> Vet; date “fecha y hora”: dateTime (one); patient exactly 1 Animal  [1 thing]
it lacks
  a definition in 8 of 12: Dog, Cat, owner, patient, seenBy, name and 2 more
```

`owner -> Person` goes to a class; `name: string` is a value; `(one)`, that there is one at most; `patient exactly 1 Animal`, what the class asks of its things; `[1 thing]`, how many it has.

- **`--of NAME`** tells everything about one name, by its own or by its label: what it says, with its line, and who uses it. `python3 ../tool.py clinic.ttl --of consulta` finds `Visit`.
- **`--against OLD`** says what is gone, what is new and what changed in each name, whatever the order of the file: to review a new version, or what an expert corrected on [the drawing](../draw-ontology/). What is gone leaves whoever used it without it: retire it with `owl:deprecated` instead.
- **Not for:** knowing whether it is right: use [`check-ontology`](../check-ontology/). Nor for questions over a large graph: a store with SPARQL.
- **Keep in mind:** the tree opens from the top as far as it fits in `--limit` lines (40; 0, all), and says how many names are left under each one: go on with `--of`. What it lacks is not an error, but others will not understand it nor may use it.
- **Other formats:** an `.owl` from Protégé is usually RDF/XML: turn it into Turtle first with [`convert-rdf-xml-to-turtle`](../convert-rdf-xml-to-turtle/).
- It only reads and uses no network. `python3 tool.py --help` lists its options.
