---
name: use-spanish-official-statistics
description: "Finds the official figure of Spain that answers a question, reads it without mistaking what it measures, and cites it: which source and table, which unit, which period, whether INE will revise it, and what it cannot say. Use it for unemployment, prices and inflation, population, wages, housing, GDP or any figure of INE and the other official producers (INE data, EPA, CPI, padrón, official statistics of Spain)."
---

# Use Spain's official statistics

The figure is rarely wrong. What goes wrong is answering with one that measures something else, belongs to another period or another base, or is an advance that INE will change next month.

## 1. Which source answers the question

| Question | Source | Do not confuse it with |
|---|---|---|
| How many people are unemployed, the unemployment rate | **EPA**, INE's quarterly survey of about 46,000 households a quarter, with definitions harmonised internationally. It counts people in main family dwellings, not in residences, barracks or convents | **Paro registrado** (SEPE), monthly: job applications still open on the last day of the month at public employment offices, leaving some groups out. **Afiliación** (Seguridad Social): workers registered, which follows the rules of registration. The three differ in level and sometimes in direction; INE publishes studies comparing them |
| Prices and inflation | **IPC**, monthly; INE publishes its annual rate. **Core inflation** (subyacente) is the general index without unprocessed food or energy. **IPCA**, the harmonised index, to compare with other countries of the EU | The base: since January 2026 the IPC is in **base 2025**, with a new classification of products; base 2021 ended in December 2025. Use the series INE publishes, never join two bases by hand |
| Updating a rent | The index the contract and the law say. Contracts signed after 26 May 2023 are revised with the **IRAV**, which INE defined under Law 12/2023 | INE gives the variation, not advice: it says it cannot interpret contracts. Its calculators are "¿Cuánto ha variado el IPC desde...?" and the IRAV page |
| How many people live in a place | **Estadística Continua de Población** (ECP), quarterly, resident population; provisional until a new census. For municipalities, the **official figures** of the Padrón at 1 January, approved each year by royal decree. The **annual census** counts by signs of life | The padrón and the census differ, among other things in children under three. The official figures exist only at 1 January |
| Comparing with other countries | Eurostat's harmonised series, beginning with the IPCA | A national series of another country, built with other rules |

Other producers are official too: ministries, Banco de España, SEPE and Seguridad Social publish their own statistics. Name which one the figure comes from.

## 2. Find the table and filter it

- **With INE's MCP server connected:** follow `ine-workflow`, its own five steps.
- **Without it:** the JSON API needs no key. `TABLAS_OPERACION/<operation>` lists the tables; `GRUPOS_TABLA/<table>` and `VALORES_GRUPOSTABLA/<table>/<group>?det=0` give the identifiers; `DATOS_TABLA/<table>?nult=N&tip=A&tv=<variable>:<value>` gives the data. Save the answer to a file and read it with `read-ine-data`.
- Ask for one year and one period more than you need, so the change a year earlier is in the file. Ask with `tip=A`, which names unit, period and type of datum.
- Do not make up identifiers: take them from the answers of the API, the server or the person.

## 3. Read it right

- **Unit and scale.** Rate, persons, thousands of persons, index, euros. A rate moves in **points**: from 10.45 to 10.18 is 0.27 points, not 2.6 %.
- **Period.** The quarter or month of reference, not the date of publication. An annual average is not the fourth quarter.
- **Type of datum.** An advance (the flash estimate of the CPI) or a provisional figure will change; say so when you give it. The definitive CPI comes the following month.
- **Seasonality.** Against the period before, a quarterly series moves with the season. Compare with the same period a year earlier, or use the adjusted series when INE publishes one, and say which.
- **Sampling error.** The EPA publishes its relative sampling errors by community. A small group or a province moves with the sample: give the margin, or stay at a level the sample sustains.
- **Breaks.** A new base, a new classification (activity tables with CNAE 2025 begin in 2026) or a new method cuts the series. Join it only through INE's links.
- **Secret.** Statistical confidentiality (Law 12/1989, chapter III) hides data that could identify someone, also by their breakdown. A secret cell is not to be worked out from the totals.

## 4. Compute with a tool, not by reading

Changes, points, percentages and the comparison a year earlier come out of `read-ine-data`, which also says whether INE will revise the value. Where INE publishes the rate itself, quote INE's rate: it comes from unrounded figures.

## 5. Cite it

- Give the source, the table or series, the filters by their names and the period in the text: "INE, EPA, table 65219, both sexes, 16 and over, third quarter of 2026". Link the table (`https://www.ine.es/jaxiT3/Tabla.htm?t=<id>`) or the series (`https://www.ine.es/consul/serie.do?s=<code>`).
- INE's open data are under CC BY 4.0. INE only authorises reusing what INE itself produces: what its site shows from other sources keeps their terms.
- An answer built with INE's MCP server ends with INE's own final message, as `ine-workflow` says.

## 6. Hand over

The figure with its unit, period, source and type; what it does not say; and, where the question admits it, the other source and why it differs ("paro registrado was X in that month; it counts something else").

## Signs of going wrong

- Mixing the EPA with paro registrado or with afiliación.
- A percentage change of a rate.
- An advance given as final.
- A provincial figure of the EPA with no margin.
- Two bases of the CPI joined by hand.
- A rent signed after May 2023 updated with the CPI.
- A figure with no table, no period or no unit.
