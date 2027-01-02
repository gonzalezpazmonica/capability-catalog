# Open Capability Catalog

**Portable, versioned skills for any AI agent, with their limits and evidence declared.** 12,075 Capabilities in 25 domains and 216 professions, loaded one at a time from Claude Code, Codex, Copilot, any other harness or none.

**[Without a terminal: the site, in Spanish and English](https://gonzalezpazmonica.github.io/open-capability-catalog/)** · [Quick start](#use-it-from-any-harness) · [Browse the catalogue](CATALOG.md) · [Map for agents](map/INDEX.scm) · [`index.json`](index.json) · [Contribute](CONTRIBUTING.md) · [Proposals from your agent](docs/contribute.md)

A **Capability** is a versioned representation of a practice that another system can take in, put to the test and withdraw without changing the parameters of its model.

It is the practical side of the thesis [*Exogenous Training*](docs/thesis/Exogenous_Training_EN_revision_2026-12-26.md) (Mónica González Paz, 2026) and of its exchange profile, OCTP.

> **Status: research draft.** The `octp/0.2-draft` schema is provisional. Being listed does not prove that a Capability works: none has acquisition evidence yet. Read its evidence and try it in your environment.

> [!IMPORTANT]
> **A person decides and answers for the result.** This catalogue gives method and information. It is not professional advice, and in no case does it replace a human who validates the judgement and supervises the execution. It is provided as is; as far as the law allows, its authors are not liable for its use, its content or the consequences. Read the [full disclaimer](DISCLAIMER.md) · [aviso legal en español](DISCLAIMER.es.md).

## What is inside

Classified by 25 domains and 191 subdomains of knowledge, and reachable by [profession](catalog/professions.md):

| Build | Run | Know | Organise | Make | Work on site |
|---|---|---|---|---|---|
| [Software](catalog/software.md) · [Testing](catalog/testing.md) · [Product and delivery](catalog/delivery.md) · [AI agents](catalog/agents.md) · [AI models](catalog/ai.md) · [Data](catalog/data.md) | [Operations](catalog/operations.md) · [Cloud](catalog/cloud.md) · [Security](catalog/security.md) | [Knowledge and research](catalog/knowledge.md) · [Science](catalog/science.md) · [Education](catalog/education.md) · [Health and care](catalog/health.md) | [Business](catalog/business.md) · [Law and taxes](catalog/law.md) · [People](catalog/people.md) · [Public service](catalog/public.md) | [Content](catalog/content.md) · [Design, 3D and games](catalog/design.md) · [Engineering](catalog/engineering.md) · [Everyday life](catalog/life.md) | [Trades and field work](catalog/trades.md) · [Land and sea](catalog/primary.md) · [Transport](catalog/transport.md) · [Hospitality](catalog/hospitality.md) |

| Origin | Capabilities | |
|---|---:|---|
| This catalogue | 269 | Written here. Where several sources overlapped, one synthesis gathers the best judgement of each; the rest covers trades that nobody had published |
| Savia | 933 | Skills, commands, agents and guardrails of the workspace where this catalogue began. Their texts live here now. Cards in English; the instructions of 740 are in Spanish |
| 565 external repositories | 10,873 | Under their author's licence. Downloaded from the original repository only when used, at a pinned commit. Unchanged, except where a text was wrong and this catalogue [corrects it](docs/amendments.md) |

> **Where a mistake does harm** (health, emergencies, electricity, law, tax, money, security incidents, machines) they are support. They do not replace emergency services or a qualified person.

[How they were chosen and what was left out](docs/selection.md).

## Use it without a terminal

**[The site](https://gonzalezpazmonica.github.io/open-capability-catalog/)** has a directory of trades and the same search. You copy a method into Claude, ChatGPT or the assistant you use, or download it as a skill. There is nothing to install and what you type stays on your device. [What it offers, what it holds back and how it is made](docs/site.md).

## Use it from any harness

```bash
git clone https://github.com/gonzalezpazmonica/open-capability-catalog ~/open-capability-catalog
cd /path/to/your/project
python3 ~/open-capability-catalog/tools/capabilities.py connect claude   # codex, copilot, antigravity, freehand…
```

You need Git, Python 3.9 or later and Bash. Then ask for what you need, or type a Savia command such as `/sprint-status`. Your agent searches the catalogue and loads one Capability at a time: **[connect a harness](docs/connect.md)**. Clients that take skills from an MCP server, such as Claude Code or VS Code, also [show as their own](docs/connect.md#skills-your-client-shows-as-its-own) the ones chosen for the project.

### Third-party text: read this before connecting

The maintainer has approved 528 of the 565 external sources in [`sources/approved.json`](sources/approved.json), each for one commit. **By cloning the catalogue you accept that list**: your agent can load those skills without asking you to confirm the source. In a clean copy, 10,220 of the 12,075 Capabilities load that way. The rest wait: search and `profession` show them, `evolve` keeps them pending, and only a person at a terminal confirms them. Two things always wait, even from an approved source. One is a skill that tells the agent to download a program and run it as it is that day, because nobody here can have read what it holds. The other is what is not under an open licence: 58 tax texts are free for a person or a small firm and need a paid licence in a larger one, and the 123 MATLAB skills can only be used with MathWorks products, so whoever uses them reads the terms first. [How a licence is read](docs/selection.md#how-a-licence-is-read).

**A wrong text is corrected here, and its author's repository is left alone.** 82 external Capabilities carry an [amendment](docs/amendments.md): the place is marked, the reason and the official source open the text, and the original stays as it came. They began with Spanish deadlines and rates that a reader found out of date.

Every Monday the pinned commits are compared with what their authors have published since. What changed arrives [as a proposal](docs/selection.md#keep-the-sources-up-to-date), with what deserves a look first, and only a person approves it.

Every file is checked against its digest, so you get exactly the text of that commit. That says nothing about whether it is correct or safe: it went through an automatic filter and nobody has read all of it. To decide source by source, remove from your copy of the file the ones you do not want, and confirm others with `capabilities.py trust <owner>/<repository>`.

A Capability never grants permissions. Keep your harness asking before it publishes, spends, deletes or uses secrets.

### Without a harness

**You have a CLI** (Claude Code, Codex or another that reads `AGENTS.md`) and nothing else. Bring [Savia2](https://github.com/gonzalezpazmonica/Savia2), a basic harness that keeps memory between sessions and works with this catalogue:

```bash
git clone https://github.com/gonzalezpazmonica/open-capability-catalog ~/open-capability-catalog
python3 ~/open-capability-catalog/tools/capabilities.py harness     # leaves it in ~/savia2 and says how to start it
```

It comes from its own repository, at the commit [linked here](capabilities/agents/harness/savia2/), and changes neither your projects nor your global configuration. It needs Python 3.10 on Linux, macOS or WSL.

**You only have a model.** The catalogue carries a [mini harness](capabilities/agents/harness/mini-harness/) of one file, with no dependencies, for any cloud or local model.

```bash
python3 tools/capabilities.py mini --url http://localhost:11434/v1 --model YOUR_MODEL "review the uncommitted changes"
```

It has only been tested against a simulated model. Trying it with real ones is pending.

## By profession

Ask for the trade, or just say what you do, and get its methods in order:

```bash
python3 tools/capabilities.py profession nurse
python3 tools/capabilities.py profession "soy fontanero"
```

216 professions and 1,081 jobs, from a midwife to a welder, each with the Capabilities that serve its jobs, chosen by reading and ranked by fit, demand and freshness. The table says which ones can be loaded and which ones have a source to confirm. An agent that learns what the person does for a living calls `profession_capabilities` once and starts from the methods of that trade; one they left, somebody else's or one they want to hire is not taken for theirs. **[The trades](catalog/professions.md)** · [How the score is built](docs/professions.md)

## It adapts to what you want

Say what you want and the harness moves from the state it is in to the one that needs, without filling the context or touching your work:

```bash
python3 tools/capabilities.py evolve "fix the payments bug and leave it covered" \
  --job "software: debug an intermittent payment error" --job "testing: write regression tests for a bug" --done-when "the failing case passes"
python3 tools/capabilities.py evolve --add --pick 1a --pick 2b
```

The program finds and the model that is doing the work chooses. When it is certain, a method enters alone; for the rest it gives up to four candidates per job, a line each, about 170 tokens per job. Over 60 jobs of 20 trades written for the occasion and judged blind, that took the right methods from 9 to 23 and the wrong ones from 10 to none, for fewer tokens. In the other 37 the catalogue had nothing right in sight, and it was left empty. Those 37 were then looked for one by one across GitHub, and what nobody had published was [written here](docs/selection.md#what-was-examined). **[How it was measured](docs/evolve.md#what-was-measured)**

It also says what to stop following, what does not fit, what is missing and what needs your permission. `evolve --check` lists before finishing what each method must leave, when to stop and ask you, and what was left undone. `evolve --undo` goes back. `self` says what it is, where it is and what it cannot see. **[How it evolves](docs/evolve.md)** · [How it sees itself](docs/self.md)

## It learns what it does not have

When nothing fits, `search` and `evolve` say so and offer [`learn-a-missing-capability`](capabilities/agents/skills/learn-a-missing-capability/): the agent leans on neighbouring Capabilities, researches, writes its own simulation and predicts, tries it in a safe copy and compares, and asks you what only you know while it goes on. You watch and can turn it at any moment; what cannot be undone, spends, publishes or can injure waits for your yes.

It leaves a **draft** with the proof of each claim, and [`check-what-was-learned`](capabilities/agents/skills/check-what-was-learned/) says which are proven, in which version or system, and which are guesses. When any of that changes, it names the observations to repeat. No draft approves itself: it enters the catalogue only through a pull request that a person merges. It has been tried on one real program, in one run; whether it makes agents learn better has not been measured.

When what is missing would serve others too, your agent can propose it here. `propose` drafts a job nobody serves, a mistake with its official source, an improvement, or a change from your fork. It writes nothing and sends nothing: you read the exact text, send it from your own account, and a person merges it. [How it works](docs/contribute.md).

## Burning tokens is the last resort

A model that counts rows, adds amounts, resolves an equation or looks up a tariff is doing by inference what a program
does by construction. It costs more, it cannot be repeated and nobody can check it afterwards. So the catalogue carries tools for what agents usually read and reason through:

| Instead of… | Use |
|---|---|
| Sweeping a repository to see what is in it | [`repo-overview`](capabilities/software/comprehension/repo-overview/) |
| Reading a whole file to find a function | [`code-outline`](capabilities/software/comprehension/code-outline/) |
| Loading a table into the conversation | [`query-table`](capabilities/data/analysis/query-table/), [`profile-table`](capabilities/data/analysis/profile-table/) |
| Reading a list to see who is repeated | [`match-records`](capabilities/data/engineering/match-records/) |
| Deciding by eye whether two references are the same | [`compare-references`](capabilities/data/engineering/compare-references/) |
| Reading an ontology whole, to know what it says or what is wrong with it | [`read-ontology`](capabilities/knowledge/ontology/read-ontology/), [`check-ontology`](capabilities/knowledge/ontology/check-ontology/) |
| Explaining a model in words to whoever knows the subject | [`draw-ontology`](capabilities/knowledge/ontology/draw-ontology/) |
| Reading a log | [`group-log-lines`](capabilities/operations/observability/group-log-lines/) |
| Reading transcripts to see which speech engine errs less | [`score-transcripts`](capabilities/ai/evaluation/score-transcripts/) |
| Reading transcripts and frames of a recording to know what was said and shown when, or trusting the times and quotations of notes | [`build-a-recording-timeline`](capabilities/content/video/build-a-recording-timeline/) |
| Working out which occurrences of a repeating meeting fall in a week | [`read-an-ics-calendar`](capabilities/delivery/collaboration/read-an-ics-calendar/) |
| Reading the output of a test suite | [`summarise-test-results`](capabilities/testing/automation/summarise-test-results/) |
| Comparing two JSON files by eye | [`compare-json`](capabilities/data/analysis/compare-json/) |
| Working out by hand what changed in a series of INE | [`read-ine-data`](capabilities/data/analysis/read-ine-data/) |
| Reading annex II of the ENS to know which measures a system owes | [`select-ens-measures`](capabilities/security/governance/select-ens-measures/) |
| Counting a legal deadline on a calendar: August, the holidays of the region, the next working day | [`count-a-legal-deadline-in-spain`](capabilities/law/general/count-a-legal-deadline-in-spain/) |
| Working out the instalment and the APR of a loan by hand, or trusting the lender's | [`work-out-a-loan`](capabilities/business/finance/work-out-a-loan/) |
| Guessing what an investment with contributions really earned | [`value-cash-flows`](capabilities/business/finance/value-cash-flows/) |
| Estimating at the till whether paying in euros abroad costs more | [`price-a-currency-conversion`](capabilities/life/money/price-a-currency-conversion/) |
| Checking links or looking for secrets page by page | [`check-markdown-links`](capabilities/software/documentation/check-markdown-links/), [`scan-secrets`](capabilities/security/application/scan-secrets/) |
| Judging by eye how much review a change deserves | [`classify-change-risk`](capabilities/software/review/classify-change-risk/) |
| Trusting that the quotes of a report are literal | [`check-quotes`](capabilities/knowledge/documents/check-quotes/) |
| Learning from lost traffic what a new version of the site broke | [`compare-page-signals`](capabilities/business/marketing/compare-page-signals/) |
| Working out how many bars to buy | [`plan-bar-cuts`](capabilities/trades/crafts/plan-bar-cuts/) |
| Adding up by hand what a 3D print uses and costs | [`cost-a-3d-print`](capabilities/trades/crafts/cost-a-3d-print/) |
| Adding up a nutrition label by hand | [`calculate-nutrition-label`](capabilities/primary/food/calculate-nutrition-label/) |
| Filling in a rota or a delivery round by eye | [`optimise-with-a-solver`](capabilities/science/mathematics/optimise-with-a-solver/), with OR-Tools |
| Working out attack rates in an outbreak | [`compute-attack-rates`](capabilities/health/research/compute-attack-rates/) |
| Guessing what a kilometre costs | [`cost-a-vehicle-per-km`](capabilities/transport/road/cost-a-vehicle-per-km/) |
| Adding up water, food and fuel for a group | [`estimate-field-supplies`](capabilities/business/supply-chain/estimate-field-supplies/) |
| Choosing lamps by eye | [`calculate-room-lighting`](capabilities/trades/building/calculate-room-lighting/) |
| Guessing whether the brakes will overheat | [`estimate-brake-heating`](capabilities/engineering/mechanical/estimate-brake-heating/) |
| Costing a dish by hand | [`cost-a-recipe`](capabilities/hospitality/kitchen/cost-a-recipe/) |
| Guessing whether there is time to change trains | [`assess-transit-connection`](capabilities/transport/transit/assess-transit-connection/), [`validate-transit-feed`](capabilities/transport/transit/validate-transit-feed/) |
| Counting free rooms booking by booking | [`reconcile-room-inventory`](capabilities/hospitality/lodging/reconcile-room-inventory/) |
| Reading an e-book looking for barriers | [`check-epub-accessibility`](capabilities/testing/accessibility/check-epub-accessibility/) |
| Following a public contract through its releases | [`reconstruct-procurement-history`](capabilities/public/administration/reconstruct-procurement-history/) |
| Asking whether a column can be removed | [`check-data-contract-change`](capabilities/data/engineering/check-data-contract-change/) |
| Comparing translations key by key | [`check-localization-coverage`](capabilities/software/frontend/check-localization-coverage/) |
| Guessing the dates of “last quarter” | [`resolve-time-window`](capabilities/data/analysis/resolve-time-window/) |
| Counting days on a calendar | [`count-working-days`](capabilities/delivery/planning/count-working-days/) |
| Guessing what pretraining a model would take | [`size-a-pretraining-run`](capabilities/ai/training/size-a-pretraining-run/) |

```bash
python3 tools/capabilities.py search --kind tool --brief "total by month from a csv"
```

Each one is a single file with no dependencies that only reads. It carries a sample and the exact output it must give, and every build runs it twice to check it. The catalogue does not run them for you: your harness does, with your permissions. [What makes a tool](docs/format.md#tools-).

Where the tool is not in the catalogue but exists on the machine, the method names it. A Capability declares its
deterministic route — the command, what it saves and how to tell it worked — and what is left for judgement:

```
$ python3 tools/capabilities.py load --brief debug-root-cause
[debug-root-cause]
Deterministic route first, before the method:
    `git bisect start <bad> <good> && git bisect run <test command>` — finds the commit that broke it, by halving.
    Instead of reading the history and reasoning about which change is to blame. Worked if it ends naming one commit
    Left for judgement: the hypothesis of why that change breaks it, and what else it breaks
```

Search marks those results `[route]`, and the ranking prefers them when two Capabilities serve the same job. Here too
the catalogue only describes: the command is read as text, and the harness decides whether to run it, under its own
permissions. A Capability whose whole purpose is judgement says so instead, with the reason. **[How it works](docs/determinism.md)**

## It keeps what you know

[Savia Vaults](programs/savia-vaults/) comes with the catalogue: folders of Markdown under Git that any agent searches, by words and by meaning, reads, writes and cites over MCP, on your own machine. Each one has a level of confidentiality, and what is restricted does not reach a cloud model.

It is a program of its own, for Node 22.13 or later. The catalogue does not need it, nor does it need the catalogue. How an agent works with it is in [`serve-knowledge-domes`](capabilities/knowledge/bases/serve-knowledge-domes/), and what to write in it, in [`build-knowledge-dome`](capabilities/knowledge/bases/build-knowledge-dome/).

## It brings in another agent, without tools

Your agent can ask another one for a draft or a second opinion: Claude Code, Codex, Copilot, OpenCode or a model on your machine. [`delegate-to-another-harness`](capabilities/agents/orchestration/delegate-to-another-harness/) gives it a text and nothing else. You see who will do it, what it will see and who pays before it goes, and what comes back is a proposal to check.

A client is not used until it has been tried. A false model on your own machine asks for every tool the client offers, to run a command, read a file and write another, and none of it may happen. Those four pass with the options used here and fail without them. Every Monday it is [tried again](.github/workflows/clients.yml) with their latest versions.

## It federates

The catalogue publishes what it wrote itself at `/.well-known/agent-skills/index.json` (schema 0.2.0), so any client
that reads the Agent Skills discovery convention can install from here, and it reads another publisher's index with
the same contract — the digest in place of a commit. Where a publisher signs its skills, the signature is checked
against its root before anything is adopted: the chain, the envelope and every file taken. And
`tools/catalog.py plugin <domain>` writes an Agent Plugin 1.1.0, with an `mcp.json` that points back at the whole
catalogue. **[How it federates](docs/federation.md)** · [Who else is doing this](docs/landscape.md)

## Ask it with two voices

The agent names the task in the English of a specialist and passes your own words beside it, untranslated:

```bash
python3 tools/capabilities.py search --brief "boiler fault finding" --said "la caldera no calienta" --field trades
```

An agent that forgets and searches in another language is told so before the results, with the command to search again. `--field` says where a specialist would look: one or two of the 25 domains. Each voice finds things the other misses. Over [60 intentions](tests/data/intentions.json) written by somebody outside the catalogue, with the accepted answers set beforehand:

| What is searched | First | Among three |
|---|---:|---:|
| Your words, in Spanish | 44 | 48 |
| Your words, in English | 46 | 53 |
| The task as a specialist would name it, in English | 51 | 57 |
| **That task and your words in Spanish** | 58 | 59 |
| **That task and your words in English** | 55 | 59 |

The weight of each voice was chosen on this same sample, so the last rows are optimistic. A greeting, a pause or a “do nothing” starts nothing. The instruction travels with the catalogue: in the skill a host installs, in the MCP tools and in `AGENTS.md`.

## How an agent decides what to load

The agent does not read 12,075 descriptions. It goes down by levels and stops when it knows enough:

| Level | Command | Approximate cost |
|---|---|---:|
| Change state | `evolve "…" --job "…"` | ~170 tokens per job |
| Search by task | `search --brief "debug intermittent error" --said "…"` | ~320 tokens |
| Domains | `map` | ~300 tokens |
| Entry points of a domain | `map software` | 150–1,000 tokens |
| Everything in a subdomain | `map software/review` | depends on size |
| Relations of one Capability | `map review-code` | ~224 tokens |
| The method | `load --brief review-code` | ~600 tokens |
| A long method, by parts | `load --brief unreal-ue-gameplay-framework`, then `--part 3,5` | ~640 to start, instead of ~7,800 |

The map follows the layered `.scm` files of Savia. It is generated from the declarations and from [`map/routes.scm`](map/routes.scm), and CI fails if it is out of date.

### How search works

Modelled on the retrieval of Savia Vaults, without a server or anything to install:

- **Words**: BM25 over names, purposes and needs, in English and Spanish.
- **Meaning**: a 4 MB encoder, distilled from an open multilingual model, compares the query with what each Capability is for and with what people say when they need it: [the needs of each entry point](map/routes.scm) and [how they ask for each job of 216 trades](docs/professions.md#how-people-ask-for-it), in Spanish and English. It runs in plain Python, on your machine, in about half a second.
- **Graph**: [typed relations](map/ontology.json) checked on every build. They explain and navigate (`map review-code --depth 2`). Only one changes the ranking: a synthesis stands for the ones it gathers. The others were tried and made it worse, as had already been measured in Savia Vaults.

Expected answer among the first three, by words alone and by words and meaning, over [the queries in the repository](tests/data/queries.json). A result counts when its identifier starts with one given for the query, which may be a prefix such as `savia-`. In the two rows of requests by other authors, any Capability in the domain or subdomain given for the query also counts:

| Queries | Words | Words and meaning |
|---|---:|---:|
| Requests by other authors, kept apart until the end (68) | 78 % | 81 % |
| Requests by other authors, first sample (85) | 72 % | 72 % |
| Intents from Savia, mostly in Spanish (114) | 60 % | 60 % |
| Symptoms, as whoever has the problem tells them (155) | 71 % | 90 % |
| Everyday words, English and Spanish (56) | 50 % | 77 % |
| Task named as a specialist would (38) | 92 % | 97 % |
| Trades: what is wrong at home, in the car or in the field (52) | 100 % | 100 % |
| Errands of 72 jobs drawn by lot, in everyday Spanish (72) | 92 % | 82 % |

The first row is the fairest. The everyday ones and those of the trades and their jobs were used for tuning or written by the hand that wrote what is searched, so their figures are optimistic. Search may also suggest something weak when nothing is needed, and says that it is weak. [Method and limits](search/README.md).

## The thesis

***Exogenous Training.** How to acquire, retain and transfer capabilities without changing model parameters.* Revised draft, 26 December 2026.

**[Read it in English](docs/thesis/Exogenous_Training_EN_revision_2026-12-26.md)** · **[PDF, 34 pages](docs/thesis/Exogenous_Training_EN_revision_2026-12-26.pdf)** · [En español](docs/thesis/Exogenous_Training_ES_revision_2026-12-26.md) · [All editions](docs/thesis/README.md)

It argues that part of the judgement acquired at work can be kept outside the model, travel to another system and serve in new cases. It is a hypothesis awaiting trial; the thesis also proposes the protocol to refute it.

The revision adds a warning that applies to this catalogue. In published comparisons, a skill that works for one model can lower the success of another until it is adapted. So compare four things with your own cases: without the Capability, with it as it comes, adapted, and with a method of your own made at the same cost.

## What a Capability contains

| | Component | Question it answers |
|---|---|---|
| F | Family | When does it apply? |
| O | Semantics | What do the data mean? |
| P | Procedure | How is the result obtained? |
| J | Judgement | How is a defensible result recognised? |
| R | Requirements | What must the destination provide? |
| L | Limits | Where does the action end? |
| E | Evidence | What has already been checked? |

The formal model is in part III of the thesis; how it is written here, in [docs/format.md](docs/format.md). To propose one, read [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence and disclaimer

[MIT](LICENSE) for the code and the Capabilities written here. The thesis is [CC BY 4.0](docs/thesis/LICENSE). What came from Savia is MIT too, and the third-party components among it keep their own licences. External Capabilities keep their author's, shown in each one; some require attribution, sharing alike or publishing changes.

The [disclaimer](DISCLAIMER.md) ([en español](DISCLAIMER.es.md)) covers all of it, without adding conditions to any licence.
