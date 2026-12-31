---
name: check-law-in-force
description: "Finds the applicable rule, its text in force on the date that matters and its changes, in the BOE, EUR-Lex and regional gazettes, and cites the exact article. Use it before answering about laws, deadlines, rates or obligations in Spain or the EU (legislation, regulation)."
---

# Check the law in force

A model's memory mixes versions, drafts and countries. **Always consult the official source.**

## 1. Frame

Which country, region and municipality? Which date matters: that of the facts, today or a future one? Which subject? Who asks: company, worker, consumer?

## 2. Search at the origin

| Scope | Source |
|---|---|
| Spain | BOE, with **consolidated** legislation |
| European Union | EUR-Lex, consolidated text and original version |
| Region or province | Its official gazette |
| Taxes | Agencia Tributaria and binding rulings of the DGT |
| Collective agreements | REGCON |
| Case law | CENDOJ, Constitutional Court and CURIA |

The BOE offers an open interface without a key:

```
https://boe.es/datosabiertos/api/legislacion-consolidada/id/{BOE-A-YYYY-N}
…/texto/indice        list of articles
…/texto/bloque/{id}   one article with its versions (XML only)
…/metadatos           dates, rank and consolidation status
```

Ask for `Accept: application/xml`; index and metadata also accept `application/json`.

Three MCP servers, none of them official, do the same from an agent and add more. `es-eli-mcp` brings rulings of the Constitutional Court, DGT tax rulings, TEAC doctrine and AEPD resolutions, each with its official link; on first use it fetches a file of addresses from its repository, unless `ES_ELI_RUNTIME_URL` is empty. `consulta-boletines-oficiales` checks every citation of a pasted brief at once, and reads the gazette of the Basque Country. `MCP-BOE` brings the daily summaries. What they return is still the informative consolidated text.

## 3. Verify it is in force

1. Is it published or is it a **bill**, an announcement or a political agreement?
2. Has it **entered into force**? Look at final and transitional provisions: sometimes each article has its own date.
3. Which wording applied on the date of the facts?
4. Has it been amended, repealed, suspended or annulled? A decree-law may fail to be validated.
5. Is there a regional rule, collective agreement or contract that changes the answer?

The consolidated text is informative and may take a few days to update. For legal effects, the official publication counts.

## 4. Read what is needed in full

The article, its exceptions, the definitions and the references. “May” and “shall” do not mean the same. Compute deadlines saying whether they are working or calendar days and from when they count.

## 5. Answer

- The answer in one sentence.
- **Rule, article, version and date consulted**, with a link.
- What it says and, separately, how you interpret it.
- Which facts would change the answer.
- When to see a professional: running deadlines, sanctions, dismissals, minors, criminal matters.

For terms that are not law, such as those of a service or a contract, keep each version with its date and digest. Point out the clause that changed, apart from menus and layout, and separate **what changed** from **what it means**.

A news item or a blog helps to find the rule; it does not replace it. If sources disagree, say so.
