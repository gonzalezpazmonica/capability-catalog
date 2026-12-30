# Draw an ontology for whoever knows the subject

Draws an ontology in Turtle or N-Triples for people who know the subject and do not read Turtle: as a Mermaid diagram, or as a web page with a link that opens it in Sirdar Studio, a free editor in the browser where they correct it by drawing and give it back in Turtle. Use it to go over a model with a domain expert, or to put its picture in the documentation (class diagram, OWL, RDF visualisation).

```bash
python3 tool.py FILE… [--of CLASS] [--lang CODE] [--page [--things] [--site URL]] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py clinic.ttl --lang es` prints a diagram that GitHub and many chats show drawn:

```mermaid
classDiagram
  class Animal {
    nombre : string
    peso en kilos : decimal
  }
  class Dog["Perro"]
  class Cat["Gato"]
  class Person["Persona"] {
    nombre : string
  }
  class Vet["Veterinaria"]
  class Visit["Consulta"] {
    fecha y hora : dateTime
  }
  Animal <|-- Dog
  Animal <|-- Cat
  Person <|-- Vet
  Animal --> Person : dueño
  Visit --> "1" Animal : paciente
  Visit --> Vet : atendida por
```

With `--page` it prints a web page with one button. **Keep it in a file without reading it**, because the whole drawing goes inside its link, and send the file to whoever knows the subject:

```bash
python3 tool.py clinic.ttl --lang es --page --things > clinic.html
```

They open it, change what is wrong and export it as Turtle. Then [`read-ontology`](../read-ontology/) says what they changed: `read-ontology corrected.ttl --against clinic.ttl`. Bring those changes to your file by hand instead of replacing it: the export keeps what the file said, not its order nor its comments.

- **Gives:** classes with their properties, relations, hierarchy and, in Mermaid, how many each class asks for. With `--things`, also the example things of each class, each one under its class, with its values written as they are when their type is the one its property asks for. The page places the trees of classes in the order where fewest lines cross a box.
- **Not for:** drawing anything else: use [`draw-diagrams`](../../../content/diagrams/draw-diagrams/).
- **Keep in mind:** what has no place in the drawing, such as restrictions or a property without a class, is kept inside the page and comes back when it is exported; the page names those properties. The export also declares as classes the names of other vocabularies that were drawn, and adds the label that was shown. If it does not all fit in a link, or with `--of`, the page says that it is only a part.
- **What nobody outside may see:** [Sirdar Studio](https://github.com/nemegrod/sirdar-studio) (Niklas Emegård, Apache-2.0) opens the link in the browser, and what goes after `#` in an address is not sent to the server. Even so, it is a site of others: for a confidential model run a copy of your own and give its address with `--site http://localhost:4200`, or use Mermaid.
- **Large ontologies:** it draws up to 60 classes (`--limit`). Beyond that, `--of CLASS` draws one with what is around it. In a model with many relations some lines will cross boxes whatever the order: `--of` too.
- **Other formats:** an `.owl` from Protégé is usually RDF/XML: turn it into Turtle first with [`convert-rdf-xml-to-turtle`](../convert-rdf-xml-to-turtle/).
- It only reads and uses no network. `python3 tool.py --help` lists its options.
