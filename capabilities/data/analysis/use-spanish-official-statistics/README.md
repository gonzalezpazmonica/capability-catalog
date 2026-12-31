# Use Spain's official statistics

Finds the official figure of Spain that answers a question, reads it without mistaking what it measures, and cites it: which source and table, which unit, which period, whether INE will revise it, and what it cannot say. Use it for unemployment, prices and inflation, population, wages, housing, GDP or any figure of INE and the other official producers (INE data, EPA, CPI, padrón, official statistics of Spain).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** The figure with its unit, period, source, table and type of datum, what it does not say and how to check it.

**Do not use it for:** Interpreting a contract that refers to an index. Statistics of other countries, except to compare through Eurostat.

The data come from INE's own server, with `ine-workflow`, or from its API read with the tool `read-ine-data`.
