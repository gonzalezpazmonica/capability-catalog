# Convert RDF/XML to Turtle

Turns an ontology or any other file in RDF/XML (`.owl`, `.rdf`), the format in which Protégé saves, into Turtle that people and agents can read and git can compare: the same statements, grouped, with the prefixes of the file and in a half to a fifth of its size. Use it before reading, checking or versioning an `.owl` file.

```bash
python3 tool.py FILE > FILE.ttl
```

For the [sample](sample/), an ontology of 1,711 characters, `python3 ../tool.py clinic.owl` prints 805:

```turtle
@prefix : <https://example.org/clinic#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<https://example.org/clinic> a owl:Ontology ;
    owl:versionInfo "1.1" .

:Animal a owl:Class ;
    rdfs:label "Animal"@en ;
    rdfs:comment "Un paciente de la clínica."@es ;
    owl:equivalentClass [ a owl:Class ; owl:unionOf ( :Dog :Cat ) ] .

:Dog a owl:Class ;
    rdfs:subClassOf :Animal .

:Cat a owl:Class ;
    rdfs:subClassOf :Animal .

:Visit a owl:Class ;
    rdfs:subClassOf [ a owl:Restriction ;
        owl:onProperty :patient ;
        owl:onClass :Animal ;
        owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ] .

:patient a owl:ObjectProperty .

:rex a :Dog ;
    :weight 12.5 .
```

- **Gives:** Turtle in the order of the file, with the nameless pieces and the lists in their place. It prints it: send it to a file.
- **Not for:** OWL/XML, Manchester or functional syntax, JSON-LD or OBO: use [ROBOT](https://robot.obolibrary.org/), which also goes back to RDF/XML. Protégé opens Turtle and saves it.
- **Keep in mind:** the comments of the XML are lost. It does not check that the RDF/XML is well made; the Turtle, with [`check-ontology`](../check-ontology/). A piece of XML inside a value is copied as it was written. If the file gives no base, its relative names stay relative.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
