# Read data from Spain's statistics institute

Reads what the API of Spain's statistics institute (INE) returns and prints, for each series, its latest value, the change against the period before and against the same period a year earlier, and where to check it, without a model. Use it for EPA, CPI, population or any INE table downloaded with curl or taken from INE's MCP server (INE data, Tempus API, official statistics of Spain).

```bash
python3 tool.py FILE... [--table ID] [--all]
```

The [sample](sample/) is three answers of the API saved on 31 December 2026: the unemployment rate of the EPA by sex for the last five quarters, and the CPI as annual rate and as index, the last thirteen months. `python3 ../tool.py paro-epa.json ipc-tasa.json ipc-indice.json` prints:

```text
EPA423474 Total Nacional. Tasa de paro de la población. Ambos sexos. Total. (Tasas)
  2026T3 10.18; against 2026T2 9.87: +0.31 points; against 2025T3 10.45: -0.27 points
EPA423488 Total Nacional. Tasa de paro de la población. Hombres. Total. (Tasas)
  2026T3 9.2; against 2026T2 8.84: +0.36 points; against 2025T3 8.97: +0.23 points
EPA423501 Total Nacional. Tasa de paro de la población. Mujeres. Total. (Tasas)
  2026T3 11.28; against 2026T2 11.02: +0.26 points; against 2025T3 12.11: -0.83 points
IPC290750 Nacional. Índice general. Variación anual. (Tasas)
  2026M12 3.5 (advance estimate, INE will revise it); against 2026M11 4.0: -0.5 points; against 2025M12 2.9: +0.6 points
IPC290751 Nacional. Índice general. Índice. (unit code 133, ask with tip=A for its name)
  2026M11 105.023 (type of datum code 1, ask with tip=A for its name); against 2026M10 105.651: -0.628; against 2025M11 100.943: +4.080
5 series. Check each one at https://www.ine.es/consul/serie.do?s=<code>.
Source: INE, Instituto Nacional de Estadística. Changes come from the rounded values above; where INE publishes the rate, quote its rate.
```

## Getting the data

The API needs no key. Each call is a URL; save the answer and pass the file:

```bash
curl -s 'https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/IPC290750?nult=13&tip=A' > ipc-tasa.json
curl -s 'https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/65219?nult=5&tip=A&tv=357:10559' > paro-epa.json
python3 tool.py paro-epa.json --table 65219
```

- `DATOS_SERIE/<code>` gives one series; `DATOS_TABLA/<table>` gives every series of a table, filtered with `tv=<FK_Variable>:<Id>`, repeated for each variable. `GRUPOS_TABLA/<table>` and `VALORES_GRUPOSTABLA/<table>/<group>?det=0` give those identifiers. `TABLAS_OPERACION/<operation>` lists the tables of an operation such as `EPA` or `IPC`.
- `nult=N` asks for the last N periods; `date=aaaammdd:aaaammdd` for a range. Ask for one year and one period more than you need, so the change a year earlier is in the file.
- `tip=A` names the unit, the period and the type of datum. Without it the answer carries codes, and the tool says so instead of guessing.
- With INE's MCP server connected, its fifth tool returns the same series inside its own answer; the tool reads that too and takes the table from it.

## What it gives and what it does not

- **Gives:** the latest value of each series, the change against the period before and against the same period a year earlier, whether INE marks it as advance or provisional, and the page where each series and table can be checked.
- **Not for:** downloading the data, or choosing which statistic answers a question: `use-spanish-official-statistics` does that, and `ine-workflow` drives INE's own server.
- **Rates and levels.** When the unit is a rate or a percentage, the change is given in points. When it is another unit, also in percent. When the unit is not named, only the difference.
- **Rounding.** Changes come from the values the file holds, which INE rounds. With its unit named, the CPI index of the sample gives +4.0 % from November to November, from 105.023 and 100.943; INE's annual rate for that month is also 4.0, but rounded indices can put it a tenth away: quote INE's rate where it publishes one.
- **Secret and empty values** are named and left out of the changes. A value is secret when statistical confidentiality hides it.
- It only reads and uses no network. `python3 tool.py --help` lists its options. The data are INE's, under CC BY 4.0: cite INE and the table or series.
