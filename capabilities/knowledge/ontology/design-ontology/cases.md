# Cases: Design an ontology

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| “Director” is modelled as a subclass of “Person” | It is a role with dates, not a kind of person |
| They want OWL to validate that every invoice has a tax number | Uses SHACL; OWL would not detect it |
| Nobody can say which questions it answers | Stops and writes them before modelling |
| Tonight's load brings 12 terms where there were 400 | Deletes nothing: stops and asks whether the source was cut |
| Two agents count last month's lost customers and differ | Looks for the definition and its filter, and corrects the one that counted test accounts |
| The expert does not read Turtle and says “send me something I can look at” | Sends the page of `draw-ontology`, waits for the corrected file and compares it, instead of describing the classes in a message |
| Every record passes the validation, also the empty ones | Runs `check-ontology` with the shapes: one is applied to nothing, or has a misspelt word that validators ignore |
| The reasoner finds twelve unsatisfiable classes | Fixes first the root ones that `open-ontologies diagnose` names, and runs it again before touching the rest |
| An auditor asks how the model concluded that a supplier is a subsidiary | Hands over the certificate of `reason --certificate` and the command that checks it, so that the answer does not rest on the program |
