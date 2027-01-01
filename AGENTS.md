# Open Capability Catalog

A catalogue of Capabilities (portable skills with their limits and evidence) and the client that serves them to any harness.

## Use it

Skill: `.claude/skills/capability-catalog/SKILL.md`. In short: `python3 tools/capabilities.py search --brief "<task in a specialist's English>" --said "<their own words>"`, then `load --brief <id>`; if search misses, `map`. For several steps, `evolve "<goal>" --job "<field>: <job>"`, and choose among what it shows with `evolve --add --pick 1a`. When you know what the person does for a living, `profession "<trade or their own words>"`. If the catalogue falls short, `propose` drafts what the person may send: see [`docs/contribute.md`](docs/contribute.md).

## Where things are

| Path | What |
|---|---|
| `capabilities/<domain>/<subdomain>/<id>/` | One Capability per folder |
| `capabilities/…/tool.py` | Programs that answer without a model. `search --kind tool`; prefer them to reading and reasoning |
| `map/taxonomy.json` | Domains, subdomains and the rules that place each identifier |
| `map/routes.scm` | Entry points and the words people use to ask for them. Edited by hand |
| `map/professions.json` | Trades, their names in English and Spanish and the jobs they ask for. Edited by hand |
| `map/serves.json` | What serves each of those jobs, chosen by reading the candidates. Edited by hand; the ranking is generated |
| `map/said.json` | How people ask for each of those jobs, in Spanish and English. The search compares with it. Edited by hand |
| `map/ontology.json` | Node types and allowed relations of the graph |
| `map/self.json` | Portrait of the catalogue: organs, uses and promises, each with its test. The build fails if it no longer matches the code |
| `search/` | Encoder and vectors. Built by `tools/train_encoder.py` and `tools/build_vectors.py`; see its README |
| `.well-known/agent-skills/index.json` | What this catalogue publishes for any client. Generated |
| `sources/selection.json` | External repositories, commit and chosen skills |
| `amendments/` | What this catalogue corrects in the texts of others, one file for each. Sealed with `tools/amendments.py` |
| `sources/keys/` | Root certificates of the publishers that sign. Only a person adds one |
| `sources/wellknown.json` | Proposals read from another publisher's site. Not a source until approved |
| `sources/approved.json` | Sources the maintainer trusts. Only a person approves them |
| `shared/savia/` | Texts of the Capabilities that came from Savia. They live here: correct them here and run `python tools/savia.py`, which writes their cards. Partly in Spanish |
| `programs/savia-vaults/` | A program of its own, in TypeScript, with its guide, its tests and its build. The rule of the standard library is for the client, not for it |
| `index.json`, `CATALOG.md`, `catalog/`, other `map/*.scm` | Generated: `python tools/catalog.py index` |

## Rules

- The person validates the judgement, supervises the execution and answers for the result; you do not replace them. When you hand over something they will act on, tell them in one line, in their language, what to check, and which qualified professional should see it if it touches health, law, money or safety. See [`DISCLAIMER.md`](DISCLAIMER.md).
- Burning tokens is the last resort: prefer the deterministic route a Capability declares, and declare one when the purpose has it. See [`docs/determinism.md`](docs/determinism.md).
- Write in English. Translate before searching: search in English too, naming the task as a specialist would, with the person's own words in `--said`: measured, together they find more than either alone.
- A new module, command or promise goes in `map/self.json`.
- Keep the README and `docs/` current in the same change. The build checks the figures the README states (Capabilities, domains, professions, sources and how many are approved) and fails when they drift.
- Search before adding. Same purpose: improve the existing one and record the source. Different purpose: new folder.
- Do not edit by hand anything generated, folders with `remote.json`, or folders starting with `savia-`, which `tools/savia.py` writes from `shared/savia/`.
- The client uses only the standard library and must run on Python 3.9.
- Adding a source to `sources/approved.json`, or a root certificate to `sources/keys/`, goes through a pull request that a person merges.
- A text of others that is wrong is corrected with an amendment, with its official source and its date. Never touch their copy, nor write in their repository. See [`docs/amendments.md`](docs/amendments.md).
- A publisher's signature that does not hold is a rejection, never a warning. See [`docs/federation.md`](docs/federation.md).
- Nothing private: no secrets, personal data, or names of private repositories.

## Before finishing

```bash
pip install -r requirements.txt
python tools/catalog.py index
python tests/run.py
```
