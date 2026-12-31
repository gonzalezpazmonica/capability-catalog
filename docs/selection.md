# Where the Capabilities come from and how they are chosen

The aim is one good Capability per purpose. When several sources cover the same thing, their judgement is added up in one synthesis; when one covers a gap, it is adopted without touching its text.

| Origin | What it is | How to recognise it |
|---|---|---|
| This catalogue | Syntheses of overlapping sources, and methods from the author's own work: her experiments and notes, [Savia Cortex](https://github.com/gonzalezpazmonica/savia-cortex) and [Yema](https://github.com/gonzalezpazmonica/yema) | `provenance.md` says where each criterion comes from |
| Savia | The methods of the workspace where this catalogue began. Their texts live here | `shared.json`; identifier `savia-…` |
| External | Specialised skills from other repositories, unchanged and with their licence | `remote.json` |

Search shows the synthesis in place of the ones it gathers (`improves`). Those stay available by name, because other skills cite them.

## What was examined

In late December 2026, more than 200 repositories were cloned, in three rounds:

1. **Harnesses and general skills**: 82 repositories with 19,578 `SKILL.md` files; 10,352 after removing exact copies.
2. **By trade**: 80 more on audio, ontologies, presentations, context, specifications, models, desktop programs, law, accounting, business, education, electronics, robotics and science.
3. **Running and governing agents**: digital brains, agent memory, code graphs, governance and agent kernels, inference gateways, telemetry, exploratory testing, regressions, incidents and postmortems.

The result was 106 adopted sources, plus the judgement of others in the syntheses.

5. **By profession**: in late December 2026 the catalogue was measured against 216 trades and the 1,070 jobs they ask for ([docs/professions.md](professions.md)). Where no job of a trade had anything close, about 350 more repositories were examined by trade, and 61 were adopted: health, teaching, construction and installations, agriculture and livestock, transport and customs, hospitality, public service, journalism, music and the crafts. What nobody had published — midwifery, prehospital handover, speech therapy, optometry, occupational therapy, daily care, early years, language teaching, student wellbeing, notarial acts, mediation, reasoned decisions, customs, sea passages, counter service, the trades, craft work, machine maintenance, machining and welding, kitchen production, cleaning, police procedure, administrative procedure, training the body, animal care, office administration, markets, know your customer, personal finance, ceremonies, worldbuilding, visual identity, investigation, game design and music production — was written here, with its sources and its limits.

4. **Harnesses that evolve**: nine more on self-improving agents. Only [archify](https://github.com/tt-a1i/archify), which draws systems, was adopted. The judgement of the rest is in `evolve-harness`.

6. **By everyday need**: an outside review, on 27 December 2026, looked for what people ask and the catalogue did not answer: whether there is time to change trains, what a dish costs, how many bars to buy, whether a column can be removed. It proposed 65 repositories. From them came nine tools and two methods written here, 27 skills from 19 sources, which wait for the maintainer's approval, and criteria for the methods that already existed.

7. **From the maintainer's own lists**: 48 repositories on 27 December 2026. 492 skills came from 17 of them, 270 from one collection on interface, 3D and games. Each candidate was compared by meaning with the whole catalogue: general ones that repeated something already here were left out. Fifteen were also left out because they ask to install packages that do not exist in their registry, so anybody could publish something under that name.

8. **From the best-known repositories of GitHub**: on 27 December 2026 the 100,000 with the most stars were gone through, down to 655 stars ([how](#going-through-github)). 42,380 had not changed since the format exists and 95 were already known; the other 57,525 were opened one by one. 8,065 had skills. After taking away copies, texts with no licence or no description and what resembled something already here or another candidate, 43,707 skills were left in 5,994 repositories. That is far more than anybody can vouch for, so the names and purposes were narrowed with rules and the rest read by hand, with one criterion: **who makes a tool explains how to use it**. 1,437 skills came from 252 repositories, most of them the maker's own: frameworks, databases, test tools, clouds, maps, CAD, simulation, bioinformatics. The maintainer approved the ones of makers and most of the rest; those of health, law, safety and finance ask each person to confirm.

   Search was measured again with a fifth more Capabilities. At first it fell below the floor of two tests, because a skill for one product took the place of the general one. Six entry points gained the words people use for them, and seven marginal skills were withdrawn. Two of those seven were found by looking at a miss in the queries kept apart, so that row of the README is slightly less clean than before.

   Left out on purpose: skills to maintain the maker's own repository, harness internals, personal set-ups, offensive security, trading, leaks, collections that gather other people's skills under one licence, and those whose packages or cited files do not exist. What was not read is not judged: a repository missing here may simply not have been reached.

9. **By gap**: on 28 December 2026, starting from the 37 jobs for which a blind test had found nothing right in sight. Each one was looked for first among the 42,000 skills the scan had opened, then across the whole of GitHub with no minimum of stars, 774 files read. What existed with a clear licence and a sound method was adopted, from 12 sources, 1,056 skills:

   - [domain-experts](https://github.com/wonsukchoi/domain-experts), 846 of its 959 trades: first principles, thresholds, a worked example with figures, and sources. Its author says it is a **draft made with AI that no practitioner has reviewed**, and each one says so when loaded. The program that checked its 1,205 simple sums agreed with 1,180; the other 25, looked at one by one, are pieces of longer sums or changes of unit. That says the arithmetic holds, not that the figures are right: reading by hand, one margin was found miscalculated. Left out: teaching posts at university, what an existing Capability already covers, blasting and private investigation.
   - Project controls for construction (26), structured analysis (62), a company's functions (87), plain writing by public style guides (8), and one to nine each from the others.

   For what nobody had published, 14 methods and five tools were written from reference sources, and one existing method was improved. Two drafts were thrown away because something better turned up. Large collections made by machine were seen and not taken whole: 1,995 everyday prompts in [hodios](https://github.com/hermes-hq/hodios-dist), of which nine came in, and 2,097 skills of law, medicine and finance in [CaseMark](https://github.com/CaseMark/skills), of which one did. Both had their own reading afterwards (11).

10. **A second list from the maintainer**: 157 repositories on agents, memory and ontologies, on 28 December 2026. Nine were already sources and 101 had been opened by the scan. The 36 new ones were opened one by one. Fourteen skills came in, from three. Most of the rest are programs, or skills that maintain or drive their maker's own product.

11. **Two large collections, read by kind.**

    [CaseMark](https://github.com/CaseMark/skills) holds two qualities under one name. 48 of its skills carry primary sources and test cases: all came in. The other 2,000 are short templates that mark with [VERIFY] the figures nobody has checked. Of those:
    - **Finance and capital**: 489, on what the catalogue did not have — funds, debt, mergers, restructuring, real assets, insurance, investor relations. Left out: trading, quantitative strategies and derivatives, insider data, what resembled something already here, and 81 that repeated another of the same collection.
    - **Clinical care**: none. They give doses and thresholds with no source.
    - **Law**: none. Forms and motions for courts of the United States.

    [Hodios](https://github.com/hermes-hq/hodios-dist) is 1,995 everyday templates made by machine. 430 more came in, 439 in all, on study, languages, work, money, travel, family, home, cooking, hobbies and personal organisation, which the catalogue hardly covered. Left out: personas, output styles and rules; mental health, diet and medicine; and what is already here for software, sales or marketing.

    To place them, `life` gained money, travel, family, leisure and organisation, and `business` gained investment.

12. **Two lists, read together**: 54 repositories from the maintainer and 67 from an outside review of what one author had recommended, on 29 December 2026. Without the repeated ones, 107; five were already here. Each skill was compared by meaning with the whole catalogue, and the main ones were read. 190 came in, from 55:

    - **Moving a program to Go or to Rust**, 54: one trap at a time, how to find it in the original and how to show that the copy behaves the same.
    - **Formal specification and proof**, 29: Lean, F\*, Verus, Gobra, TLA+, Rattle. They have a place of their own, `testing/formal`.
    - **Official guides** of Chrome, FastAPI, FastMCP, RustGIS and Spanner's code graph.
    - The rest, one to eight each: satellite images, plant diagrams, tests with personas, history and maps of code, evaluation of skills, records of what an agent did, post-quantum cryptography, video, local models.

    The maintainer approved 51 of the 55 that same day. The other four do something by their very purpose that each person decides on their own machine: running a model without permission prompts (`sybil-solutions/skill-distill`), deleting files (`sidharthrajaram/walle`), sending rows of a database to a service (`realZachi/pg-jev`) and sending parts of past sessions to a model (`microsoft/SkillOpt`).

    What repeated a method of ours was not adopted: its missing criterion went to it. **Nineteen methods improved that way**, each with its source in `provenance.md`.

    Three questions had no good answer in any of them, and were written here: taking data out of documents without losing where each one comes from (`extract-data-with-its-source` and the tool `check-quotes`), recognising an intrusion run by agents (`detect-agent-run-intrusions`), and knowing whether a new version breaks what search engines see (the tool `compare-page-signals`).

13. **The jobs with nothing**: on 29 December 2026, once the candidates of the 1,070 jobs had been read, 35 had none. They were looked for by their words in the code of GitHub (947 skills), in the whole of the 19 repositories that came up (2,965 different ones) and in what had been scanned before. Nine jobs were solved that way, with 26 skills from five sources, three of them new: PLC programming (`SmailG/plc-programming`), building information (`chuongmep/bim-skills`) and the risks of a DeFi protocol (`Maxrall-Inc/nexrall-skills`).

    The one on building information turned out to be a find: 144 skills, with programs that check models, and editions of the standards with the date on which each was looked up. Another 64 came from it the same day: measuring, clashes, earthworks, roads and bridges, point clouds, handover and maintenance, and the programs of the trade (Revit, Archicad, Civil 3D, Tekla…). What it says of office work, marketing or hiring was left, and so was what another source here already did.

    For the other 26 a method was written, from planning a drone flight to deploying AI at a customer, with official sources wherever there are rules or figures. Where something could be calculated, a program does it: setting out tiles, condensation on a wall, a survey with a drone, events of unknown hour, delivery metrics and Spanish phonetics.

    Two skills were left out at the last moment, for writing the report of an operation and the instructions on leaving hospital: when nobody had said it, they filled in “no complications” and “minimal bleeding”. `write-an-operative-note` was written with the opposite rule: what has not been said is asked.

14. **Eighteen repositories from the maintainer**, read one by one on 29 December 2026, with each skill compared by meaning with the whole catalogue. 82 skills came in, from seven sources, and the maintainer approved the seven that same day:

    - **Notes kept with an agent**, 38 of the 42 of [obsidian-wiki](https://github.com/Ar9av/obsidian-wiki): bringing in, asking, finding duplicates, and holding what an agent writes until somebody accepts it. They lean on a program of their own. Every command they cite was looked for in its code and is there; the program has not been run here. They replace the eight of `eliransu/digital-brain`, which did the same with fixed paths and had not changed since May. Left out: a copy of Anthropic's skill writer, one that needs a paid service, and two that repeat what is here.
    - **Everyday and office work**, 21 of the 185 of [hermes-agent](https://github.com/NousResearch/hermes-agent): Word, Excel, PowerPoint and PDF made by programs from a specification, places and routes without a key, feeds, prices that are watched, tasks out of a meeting or a document, the weekly review, study cards, two debuggers and what to look at when an API fails. Of the other 164, 67 come from other authors, and the original is where to take them from. The rest drive Hermes or another agent, repeat what is here, or fall under what is always left out: removing the safeguards of a model, getting past blocks and paywalls, finding people, private interfaces, and sending without asking. One list of creative prompts copied the cards of a published deck.
    - **Is this computer infected?** Until that day the catalogue answered with tools for analysts. [cloudroom](https://github.com/davidondrej/cloudroom) brings a program that looks and changes nothing, read whole before adopting it. Two more came with it: risky changes, and guiding a setup one step at a time.
    - **Charts, and the bill of GitHub Actions**, two of [experiential](https://github.com/experientiallabs/experiential).
    - **Interfaces.** [OpenBot](https://github.com/CopilotKit/OpenBot) is an application, and its own three skills only serve its code. The good ones it carries were taken from their authors. Thirteen are [Jakub Krehel's](https://github.com/jakubkrehel/skills): the words of an interface, accessibility, type, colour, motion, a review of what a change spoilt, and a sweep of every width of the screen whose two programs were read whole. Four are [CopilotKit's](https://github.com/CopilotKit/CopilotKit): an agent inside an application, in Slack or in Teams. Left out: two of Krehel's that repeat Emil Kowalski's (`break-ui`, `prototype`), two that repeat methods of ours (`work-in-loop`, `learn-from-work`), and one of CopilotKit's that only tells the agent to do whatever a program prints that day.
    - **The electricity of Spain**, the manual of Red Eléctrica's open data, in [redata-mcp](https://github.com/fpachecoibz/redata-mcp). The everyday question, at what time it is cheapest, needs no model: `find-cheap-power-hours` answers it.

    Seven methods of ours took a criterion each from the rest: how little each extra agent adds (`orchestrate-agents`), watching without speaking until something changes (`work-in-loop`), naming the decisions one is unsure of (`finish-with-evidence`), recording only what the person decided (`decide-with-reviewable-evidence`), not acting faster than whoever watches can react (`gate-outside-the-model`), reading a page without its menus (`research-with-sources`), and links to notes that do not exist yet (`build-knowledge-dome`).

15. **The makers of the databases, and Java**, on 30 December 2026. Two links from the maintainer, a reference on Java and a desktop program for databases, showed what was missing: of Redis, MongoDB, Elasticsearch, Kafka, Neo4j and Oracle there was next to nothing by whoever makes them, and of Java itself only a few loose skills. 204 skills came in from eight sources, approved by the maintainer that same day:

    - **From the makers**, 117: [Redis](https://github.com/redis/agent-skills) (8 of 14), [MongoDB](https://github.com/mongodb/agent-skills) (9), [Elastic](https://github.com/elastic/agent-skills) (31), [Confluent](https://github.com/confluentinc/agent-skills) for Kafka and Flink (10), [Neo4j](https://github.com/neo4j-contrib/neo4j-skills) (33) and [Oracle](https://github.com/oracle/skills) (26, on its database, its cloud, GraalVM and APEX). Left out: the six of Redis that wire an agent into its paid service, the ones of MongoDB and Confluent to write skills, and in Oracle an empty one and the version of APEX before the current one.
    - **Java**, 86 of the 124 of [Plinth](https://github.com/jabrena/plinth): the language, Maven, tests, performance and profiling, Spring Boot, Quarkus and Micronaut. With them came seven on rules that nobody covered here: the European acts on data, digital services, digital markets, product liability, investment services and market abuse, and ISO/IEC 25010:2023. Their dates and articles were contrasted by sample. Left out: installing Plinth, its own way of planning, and what other sources here already did, such as the AI Act, DORA, GDPR and NIS2.
    - **Is this server ready for post-quantum cryptography?**, one of [claude-code-templates](https://github.com/davila7/claude-code-templates), whose program was read whole before adopting it. The rest of that collection gathers other people's.
    - [JavaDev Bible](https://github.com/karlete/javadevbible) is written for people, not for agents: 106 pages in English and Spanish, each with the version and the day it was checked. `look-up-java` consults it, and `find-doc-section` was written for that: it finds the section that answers in any folder of documentation and prints only that one.

16. **The authors behind a collection**, on 30 December 2026. Of the skills in [claude-code-templates](https://github.com/davila7/claude-code-templates) that had nothing alike here, the maintainer chose sixteen, taken from where their authors publish them:

    - **Operations**, seven of [Eren Gülmez](https://github.com/gulmezeren2-byte/industrial-engineering-ai-skills): OTIF measured by rungs, forecast accuracy against a naive forecast, ABC-XYZ, safety stock, a Pareto of causes, a weekly report and the method that links them.
    - **[rote](https://github.com/trevhud/rote)**, which compiles a skill into a pipeline that runs without a model and serves it as an MCP tool, in five. One of them runs its program at whatever version is current that day, so it always waits for a confirmation.
    - **Before installing an npm package**, the check of [its author](https://github.com/salemalem/npmscan-mcp-plugin): malware, vulnerabilities of that version, changes of maintainer and provenance. It works without the author's service.
    - **Three published by their authors in the collection itself**: read-only SQL for an agent, which looks at what a query calls; the audit of MCP configurations of [mcp-config-guard](https://github.com/CraftCamp1/mcp-config-guard); and the prompt defences that [UltraProbe](https://github.com/ppcvote/ultraprobe) checks. Their repositories hold the programs, not the skills.

17. **Making things at home**, on 30 December 2026, asked for by the maintainer: 3D design and printing, microcontrollers, home robots, appliance repair and electricity at home. She chose 53 skills from six sources:

    - **3D printing**: diagnosing a failed print by its symptom, choosing a material and preparing a model, three of [Philipp Thoss's almanac](https://github.com/pjt222/agent-almanac); [printlint](https://github.com/saphid/printlint), which checks models and G-code before printing; and moving an [Ender 3 V2 to Klipper](https://github.com/oscarolar/ender3v2-klipper) with a person in front of the machine.
    - **Microcontrollers**: the 27 of [embedded-engineering-skills](https://github.com/wedsamuel1230/embedded-engineering-skills), where every figure comes with its formula; 20 on [Zephyr](https://github.com/beriberikix/zephyr-agent-skills), without the two that only navigate its own registry; and the assignment of [GPIO pins](https://github.com/bpolania/embedded-agent-skills) on a Raspberry Pi or an ESP32.
    - **Robots** were already served by `program-robots` and its neighbours. For repairing appliances and for electricity at home nothing open was good enough: only forms to fill in before calling a technician.

18. **Money: banking, investment and currencies**, on 30 December 2026, asked for by the maintainer. On finance the catalogue had mostly short templates and the investment banking of one source, and nothing that calculated. She chose 230 skills from four sources:

    - [joellewis/finance_skills](https://github.com/joellewis/finance_skills), all 91: the arithmetic of returns and of the time value of money, wealth management, the advisory practice, the operations of trading and of client accounts, market and reference data, and the compliance of an advisory firm in the United States.
    - [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills), 89 of its 94: reviewing the market, screens, researching a strategy with honest backtests, sizing, risk and the trade journal. They research and audit; none places an order, as its README says and its code confirms. Left out: five that maintain, test or route its own collection. The tests inside each skill were not taken, because one holds an injection string as test data.
    - [openaccountant/skills](https://github.com/openaccountant/skills), all 44: the money of a household and of a small business, imports from banks and payment services, and taxes of the United States. Each works with its own assistant, Wilson, or by hand with the section that explains how.
    - [shakeebshaan/claude-code-quant-skills](https://github.com/shakeebshaan/claude-code-quant-skills), its six: reviewing a backtest, cleaning the data, hedges, indicators, the risk report and the critique of a strategy.

    Trading had been left out of the large rounds (8 and 11); this time the maintainer chose it, for research. `anthropics-verify` left the catalogue the same day: it checks the install scripts of a Microsoft 365 add-in inside its own repository, and it sat among the finance Capabilities.

    Nothing in those sources calculated, so two tools were written here the next day. `work-out-a-loan` gives the instalment, the total payable and the APR of a loan or a mortgage, and checks the figures a lender publishes. Its sample is the representative example of a fixed-rate mortgage that BBVA published on 2 December 2026, and it reproduces its total cost and its APR of 4.63 % to the cent. `value-cash-flows` gives the rate of return and the net present value of dated flows, and reproduces the examples of the documentation of XIRR and XNPV. For payments in another currency, `price-a-currency-conversion` measures a conversion, an offer to charge in euros or a whole card statement against the ECB reference rate, and `pay-in-another-currency` says what Regulation (EU) 2021/1230 obliges a terminal, a cash machine and a bank to disclose. `deal-with-a-bank-in-spain` closes the round: the basic account, a payment you did not make, the guarantee of deposits, mortgages, consumer credit before and after Real Decreto-ley 44/2026, and the order of a claim.

19. **Official statistics of Spain**, on 31 December 2026. INE, Spain's statistics institute, published on 26 November its own [MCP server](https://github.com/es-ine/mcp), EUPL-1.2, with five read-only tools and a skill that drives them; the catalogue had nothing on INE. Its skill came in as `ine-workflow`. Its server runs on the person's computer for now, and a phone cannot connect it, so two things were written here: `read-ine-data`, a tool that reads what the API returns and works out the changes without a model, and `use-spanish-official-statistics`, which says which figure answers which question, how to read it and how to cite it. The tool's sample is three answers of the API from that morning.

20. **ast-grep by its makers**, on 31 December 2026. [ast-grep](https://github.com/ast-grep/ast-grep) searches and rewrites code by its syntax tree. Its makers publish two skills in [agent-skill](https://github.com/ast-grep/agent-skill): writing rules, with their reference, and `ast-grep outline`, the map of a file before reading it. Their repository holds no licence file; its `plugin.json` declares MIT and its README says the skill follows the MIT licence of ast-grep. The maintainer accepted that reading, and it is written in the selection as a decision. `map-code` now names both commands in its deterministic route.

21. **Market niches, short videos and citing a web page, from one author**, on 31 December 2026. [rodeaguirre](https://github.com/rodeaguirre) publishes skills in three repositories. [skill-nicho](https://github.com/rodeaguirre/skill-nicho), MIT, researches a B2B niche, interviews in rounds the person who decides and keeps a folder with the decisions, the materials and the metrics; it is written in Spanish. [cuadro](https://github.com/rodeaguirre/cuadro), MIT, is a Python library for short animated videos, with two skills: one walks a beginner from the idea to the MP4, the other directs the art before anything is animated. Its bundled font is under the SIL Open Font License and does not come here. [front-cite](https://github.com/rodeaguirre/front-cite), Apache-2.0, cites parts of a web interface while you use it, with a voice note, for whoever fixes it. They came in as `rodeaguirre-market-niche`, `cuadro-make-video`, `cuadro-art-direction` and `frontend-cite`, and each card says what it needs from its repository. Nothing in the catalogue did these.

22. **Cybersecurity law of Spain**, on 31 December 2026. The maintainer brought the [Código de la Ciberseguridad](https://administracionelectronica.gob.es/content/dam/pae/pae-estrategias/pae-seguridad-inicio/CODIGO%20DE%20LA%20CIBERSEGURIDAD_accesible.pdf), the first edition of 2026 prepared by the AEAD. It gathers the National Security Framework (ENS, Real Decreto 311/2022), its technical instructions, three CCN-STIC guides and Real Decreto 43/2021. The catalogue had the European NIS2 and DORA, but nothing on the ENS or on where an incident is notified in Spain. The norms can be quoted freely, but the CCN-STIC guides belong to the CCN, so nothing of the document was copied. Three Capabilities were written instead from the consolidated texts of the BOE. `select-ens-measures` turns the valuation of each information and service into the category and the measures of annex II, with their reinforcements, without a model. `comply-with-the-spanish-security-framework` orders the rest, from whether the ENS applies to a provider to its conformity and audits. `notify-a-cyber-incident-in-spain` gathers every duty that an incident opens, with its recipient and its deadlines, and says that NIS2 is still not transposed.

## Examined and not adopted

Repositories worth a look that gave the catalogue nothing to adopt, so that the decision is not taken twice:

| Repository | What it is | Why nothing was taken |
|---|---|---|
| [HeyPuter/everything](https://github.com/HeyPuter/everything) | 51 open-source web applications — spreadsheet, documents, presentation, whiteboard, CAD, CRM, point of sale | Applications, not method: it holds no `SKILL.md`. Its licensing is also mixed — MIT at the root, AGPL-3.0-only in 15 of the applications and nothing declared in 30 |
| [context-dot-dev/blood-browser](https://github.com/context-dot-dev/blood-browser) | A browser in a single 26 MB file, written from scratch for scraping and automation, MIT | A program, not method. It belongs in the deterministic route of a Capability that reads pages, not in a Capability of its own |
| [future-agi/future-agi](https://github.com/future-agi/future-agi) | Infrastructure for self-improving agents: traces, evaluations and simulations, Apache-2.0 | Its eleven `SKILL.md` files are starter templates for its own skills hub, with `{{name}}` and `{{description}}` where the frontmatter should be, or are tied to its own repository. Two of them — writing an evaluation from a requirement and debugging an agent from trace evidence — are worth reading, and their criterion is in `evaluate-agents` and `trace-agents`, better than in a copy with no description for search to read |
| [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | A method for building products with a cast of agents, MIT | Its skills need its own runtime: most `SKILL.md` files only launch a script of `_bmad/`, which is not there in another project. Its criteria did come in: four methods written here (`write-agent-instructions`, `walk-through-a-change`, `test-an-idea`, `distill-documents`) and improvements to `review-code`, `specify-and-plan`, `learn-from-work` and `debug-root-cause` |
| [zavora-ai/skill-inventory-warehouse](https://github.com/zavora-ai/skill-inventory-warehouse) | Warehouse stock, Apache-2.0 | It needs its own server. The order of the picking route is covered by another source |
| [masmeert/skills](https://github.com/masmeert/skills) | A GTFS explorer | No licence file. `validate-transit-feed` was written from the standard |
| [Agents365-ai/drawio-skill](https://github.com/Agents365-ai/drawio-skill) | Editable diagrams, until December 2026 in the catalogue as MIT | Its licence is not MIT but one of its own that excludes some users. `draw-diagrams` does not carry its text |
| [kalil0321/reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer) | Works out the undocumented API of a website, MIT | Withdrawn in December 2026: it acts in the person's own signed-in browser on interfaces their owner does not publish. Read again on 29 December: it can also use a separate browser, and the interfaces are still private |
| [garrytan/gstack](https://github.com/garrytan/gstack) | 79 skills for planning, reviewing and shipping, MIT | Each one starts by running programs of its own installation. Two gaps it pointed at were written here: `audit-continuous-integration` and `stand-in-for-external-services` |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Terse answers and compressed notes, Apache-2.0 | `savia-skill-caveman` already does it, and the rest measures its own cloud service |
| [cheaper-inference/OmniRoute](https://github.com/cheaper-inference/OmniRoute) | Router of model providers, MIT | 47 manuals of its own server. Part of it shares sessions of personal subscriptions, which providers usually forbid |
| [agentvivekkumar/dontbemichael](https://github.com/agentvivekkumar/dontbemichael) | Agents that share memory, MIT | Thirteen skills turn “last month” into dates. A program does it better: `resolve-time-window` |
| [fastrepl/anarlog](https://github.com/fastrepl/anarlog) | A meeting notebook, MIT | Two of its 26 skills serve outside its repository and were adopted |
| [yetone/magpie](https://github.com/yetone/magpie) | A desktop agent, MIT | Its skills are test data |
| [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | Shortens the output of commands, Apache-2.0 | Its skills maintain its own repository. The program is a deterministic route worth naming |
| [monid-ai/monid](https://github.com/monid-ai/monid) | Payments between agents, MIT | Copies of OpenSpec, which is already here from the original |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | Drives websites with the person's signed-in browser, Apache-2.0 | Undocumented interface with the person's session |
| [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | Reads social networks with the person's cookies, MIT | Undocumented interface with the person's session |
| [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) | Automated intrusion tests, AGPL-3.0 | Mostly offensive. What defends is covered by other sources |
| [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | Offensive security, MIT | Out of scope |
| [51bodila/all-uncensored-ai](https://github.com/51bodila/all-uncensored-ai) | List of models without safeguards, MIT | Out of scope |
| [Alishahryar1/free-claude-code](https://github.com/Alishahryar1/free-claude-code) | Uses other models inside Claude Code, AGPL-3.0 | A program that stands between a product and its provider. No method |
| [tashfeenahmed/freellmapi](https://github.com/tashfeenahmed/freellmapi) | Joins the free quotas of several providers, MIT | A program. Its use depends on the terms of each provider |
| Alexandria job tools, from Firecrawl | A web page that offers job search to agents | No text or licence to adopt. The page addresses agents and asks them to create accounts: it is data, and was not followed |
| [google/or-tools](https://github.com/google/or-tools) | Google's solvers for rotas, routes, packing and assignment, Apache-2.0 | A library with no `SKILL.md`, and the best deterministic route for a kind of problem the catalogue did not cover. `optimise-with-a-solver` was written around it, with its pattern run against version 9.15, and three skills on it came in from [skillsbench](https://github.com/benchflow-ai/skillsbench) |
| [AgentlyLabs/OpenFactory](https://github.com/AgentlyLabs/OpenFactory) | A standard and a terminal for having several agents build, check and review, MIT | Its only skill starts its own program. The question behind it, whether a repository lets an agent work alone, was missing here: `prepare-a-repository-for-agents` answers it in our own way. It also joins several personal accounts, which depends on the terms of each provider |
| [NVIDIA/NOCA](https://github.com/NVIDIA/NOCA) | Experimental kit for agents that drive a desktop, a browser and a terminal on a separate machine, Apache-2.0 | Adopted its skill, `nvidia-noca-cli`, as a place in which to try. Read, not run. Its judgement went into `build-execution-kernel`, `gate-outside-the-model` and `drive-desktop-programs`: settle what is uncertain after a cut, approve an exact call, act only on the screen that was seen, and close with evidence. NVIDIA gives results of tasks completed; not yet of how much its controls contain |
| [Cleo-Labs-IA/skills_library](https://github.com/Cleo-Labs-IA/skills_library), [tomaszkrawczyk-cmd/foodlaw.ai](https://github.com/tomaszkrawczyk-cmd/foodlaw.ai), [manjunani/mstack](https://github.com/manjunani/mstack) | Skills on food labelling, MIT, Apache-2.0 and MIT | Lists of the rules of each market, a checklist in Polish and a checker of the United States panel. None calculates a declaration in the EU nor follows an allergen to its document: `label-a-food-product` and `calculate-nutrition-label` are written here |
| [opendatalab/MinerU](https://github.com/opendatalab/MinerU) | Turns PDFs, scans and Office files into Markdown or JSON, very complete | Its licence is Apache-2.0 with conditions added: a commercial one above 100 million users or 20 million dollars a month, and attribution in online services. Those limits are not open terms. `marker`, `opendataloader-pdf` and `markitdown` already serve here. As a program of yours it is a good choice, knowing that it collects usage data until you turn that off |
| [gogoymh/ontology-anything](https://github.com/gogoymh/ontology-anything) | Turns documents into an ontology where each claim keeps its source, Apache-2.0 | It drives its own command, which is not in the package registry. `design-ontology` covers the method |
| [MP-AI-20/mechanical-engineering-skills](https://github.com/MP-AI-20/mechanical-engineering-skills) | 647 sheets of mechanical formulas, MIT | Some contradict themselves in the same page, such as which percentile rules clearance. A formula is adopted when it can be trusted |
| [savvides/idstack](https://github.com/savvides/idstack) | Course design with evidence, MIT | Each skill depends on its own scripts and manifest, and opens with a long preamble |
| [jacob-balslev/skill-graph](https://github.com/jacob-balslev/skill-graph) | 177 long skills on software and strategy | Between 2,500 and 15,000 words each, and most of the subjects are already here in less |
| anthropics/claude-plugins-official, manufacturing | Reports, quotes and diagnosis for a plant, Apache-2.0 | They share a command centre and connectors of the plugin. Six on spreading the use of AI in a team did come in |
| [morluto/rea](https://github.com/morluto/rea), [axiomhq/gilfoyle](https://github.com/axiomhq/gilfoyle), [NVIDIA/kumo-engine](https://github.com/NVIDIA/kumo-engine), [gitlabhq/orbit-knowledge-graph](https://github.com/gitlabhq/orbit-knowledge-graph), [gke-labs](https://github.com/gke-labs), [ontology-atlas](https://github.com/wlsdks/ontology-atlas), [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness), [agent-second-brain](https://github.com/smixs/agent-second-brain), [claude-second-brain](https://github.com/jessepinkman9900/claude-second-brain) and others of the second list | Agents, graphs and memories | Their skills serve to use or maintain the product itself |
| binnacle, agentic-planning-kit, nomad-pocket, Cbrain, cognition-hq-cli, operational-ontology, ontosphere, metronix-memory, engrim, openwsp and others of the second list | Programs and notes | No `SKILL.md`, and in several no licence file |
| Handy, freefall, omlx, OmniVoice, Ultimate Vocal Remover, RustXNG, wacrm, theta, basalt, Magnitude, rusty-teams, GNM, mcp-for-blender, Concat | Applications and libraries | Programs, not method: they hold no `SKILL.md` that serves outside |
| [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) | Design documents written by whoever knows and reviewed by whoever has not seen the conversation, Apache-2.0 | Its ten skills stop if they cannot read the resources and agents of the plugin. Its best idea, having the text said back before criticising it, is in `review-specifications` |
| [angel291592/dsh-myintent](https://github.com/angel291592/dsh-myintent), [kayba-ai/agentic-context-engine](https://github.com/kayba-ai/agentic-context-engine), [cobusgreyling/loop-engineering](https://github.com/cobusgreyling/loop-engineering), [BayramAnnakov/claude-reflect](https://github.com/BayramAnnakov/claude-reflect), [Tracer-Cloud/opensre](https://github.com/Tracer-Cloud/opensre), [mercedes-benz/transforge](https://github.com/mercedes-benz/transforge), [jmanico/grim-prompter](https://github.com/jmanico/grim-prompter), [awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows), [KnowifyLab/Understand-Anything](https://github.com/KnowifyLab/Understand-Anything), [eugeniughelbur/obsidian-second-brain](https://github.com/eugeniughelbur/obsidian-second-brain), [unclebob/ub-mode](https://github.com/unclebob/ub-mode), [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | Intent, rubrics, loops, corrections, runbooks, evidence, threats, session stories, business flows, second brain, clean code, skill review | They repeat a method of ours, or need their own program, server or plugin. One criterion of each was missing here and went to `clarify-before-building`, `evaluate-agents`, `work-in-loop`, `memory-with-approval`, `respond-and-learn-from-incidents`, `finish-with-evidence`, `review-security`, `hand-off-and-resume`, `map-code`, `build-knowledge-dome`, `audit-tests-with-mutants` and `adopt-external-skill` |
| [jordan-gibbs/hyperresearch](https://github.com/jordan-gibbs/hyperresearch) | Research in sixteen steps, MIT | Its skill only installs its program. That each citation is checked on the text to be delivered went to `research-with-sources`, and the mechanical part to the tool `check-quotes` |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | 284 skills and templates of design, Apache-2.0 | 194 say that they come from somebody else, and many only point at the original, which is where to take them from |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | 33 skills on search engines, MIT | Five came in. The others run programs of the plugin that a skill on its own does not have. What `seo-drift` watches is answered here without them, by the tool `compare-page-signals` |
| [ThreatDefence/agentic-attack-detections](https://github.com/ThreatDefence/agentic-attack-detections) | Rules and decoys against attacks run by AI agents, MIT | It holds no `SKILL.md`. `detect-agent-run-intrusions` was written around it and three reports |
| [officecli/officecli](https://github.com/officecli/officecli), [HKUDS/AgentPilot](https://github.com/HKUDS/AgentPilot), [Tencent/teamai-cli](https://github.com/Tencent/teamai-cli), [aws/context-ontology-accelerator](https://github.com/aws/context-ontology-accelerator), [NVlabs/nanolize](https://github.com/NVlabs/nanolize), [stevesolun/ctx](https://github.com/stevesolun/ctx) | Programs for documents, experiments, teams, ontologies and small libraries | The program is closed, or the skill only installs it, or it works on one deployed service, or it routes a catalogue of its own |
| [serverpod/serverpod](https://github.com/serverpod/serverpod) | Eleven skills for its server, until December 2026 in the catalogue as BSD-3-Clause | Their package is under the Server Side Public License, which is not an open licence |
| [gethamster/skills](https://github.com/gethamster/skills) | 603 skills on product, agents and engineering at the customer, MIT | 492 of them advertise its product inside the instructions |
| [rinaldofesta/cto-os-skills](https://github.com/rinaldofesta/cto-os-skills), [DungGramer/recovery-storage](https://github.com/DungGramer/recovery-storage), [Quegenx/agent-skills](https://github.com/Quegenx/agent-skills), [jneb170/Authority.Records](https://github.com/jneb170/Authority.Records) | Engineering metrics, rescuing disks, keyword research and crime analysis | Without a licence that allows them to be shared |
| [apple-aiml-research/ml-flito](https://github.com/apple-aiml-research/ml-flito) | From an image to a 3D object in one step | A model, not method. Its weights are only for non-commercial research |
| [commaai/openpilot](https://github.com/commaai/openpilot) | Driving assistance for more than 325 cars, MIT | It holds no `SKILL.md`, and changing it puts lives at risk. Its two safety requirements went to `gate-outside-the-model` |
| [CopilotKit/OpenBot](https://github.com/CopilotKit/OpenBot) | Workspace for agents that work with people, MIT | An application. Of its skills, three serve only to maintain it and the rest are by other authors: they were taken from the original |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Vocabulary and commands to polish an interface, Apache-2.0 | It works through a program that it downloads from its own releases, and it asks to report its use. `design-interface` and the methods of Kowalski and Krehel cover the same |
| [microsoft/Agensh](https://github.com/microsoft/Agensh) | Teams of up to 1,024 agents without a coordinator, MIT | Its skill is a template that its installer fills in, and it needs Gitea, Mattermost and PostgreSQL on Linux. What it measured went to `orchestrate-agents` |
| [kepano/kepano-obsidian](https://github.com/kepano/kepano-obsidian), [kepano/defuddle](https://github.com/kepano/defuddle), [obsidianmd/obsidian-clipper](https://github.com/obsidianmd/obsidian-clipper) | A vault of notes, a program that cleans web pages and a browser extension, MIT | None holds a skill. The first two gave a criterion each to `build-knowledge-dome` and `research-with-sources`; `obsidian-defuddle` already explains the program |
| [LalithPedaballi/neural-network-from-scratch](https://github.com/LalithPedaballi/neural-network-from-scratch) | A small network that reads digits and shows its insides, MIT | A demonstration to look at, not method |
| [sequester0/kestrel](https://github.com/sequester0/kestrel) | A desktop program for databases, queues, clusters and buckets, MIT or Apache-2.0 | A window for people: no skill, no command line and no server for agents. It showed what the catalogue lacked on databases |
| [colombo-77/Trapman](https://github.com/colombo-77/Trapman) | A maze of invented services that keeps attacking agents busy, MIT | A program without skills. Telling an agent from a script, and the decoy that names whom it was given to, are now in `detect-agent-run-intrusions`. Read, not run |
| [dnnsoftware/Dnn.Platform](https://github.com/dnnsoftware/Dnn.Platform) | DNN, the .NET content manager once called DotNetNuke, MIT | No skills. `keep-a-dnn-site` was written from its code and the documentation of its community |
| [moj-analytical-services/splink](https://github.com/moj-analytical-services/splink) | Links records of the same person that share no key, MIT | A library with no `SKILL.md`, and the best program for that question with millions of rows |
| [NVIDIA/warp](https://github.com/NVIDIA/warp) | Simulation on the GPU written in Python, Apache-2.0 | Its three skills for whoever uses it were already here, the same byte by byte. The other four maintain its own repository |
| eliransu/digital-brain | Eight skills for notes in Obsidian, until December 2026 in the catalogue as MIT | Withdrawn on 29 December 2026: `obsidian-wiki` does the same, is maintained and has tests |
| [BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon) | Automated intrusion, Apache-2.0 | Offensive: out of scope |
| kelvin, exxperts, cube, trufflehog, rscode, t3code, werk, auto-ontology and others of the two lists | Applications and tools | Their skills serve to maintain their own repository, they are test data, or they were already here from the original |
| [unitycatalog/unitycatalog](https://github.com/unitycatalog/unitycatalog/tree/ontology), branch `ontology` | Data catalogue that serves the meaning of its tables to agents, Apache-2.0 | A server: it holds no skill for whoever uses it. Its two layers, one learned and one certified, went to `design-ontology` |
| The Craft App Suite of [storytold](https://github.com/storytold/craft-launcher): the launcher and about twenty apps in Rust, MIT OR Apache-2.0 | Creative programs that an agent drives through each one's MCP server | Two of them carry skills for whoever uses them. That of EffectCraft came in; that of PhotoCraft reviews pull requests of its own repository. The rule that their agents' entry points refuse to start without a folder to read and another to write went to `isolate-third-party-tool` |
| [storytold/craft-anything](https://github.com/storytold/craft-anything) | Studies how a website, an app or a game of others works so that an agent builds a version of its own, MIT OR Apache-2.0 | Not adopted: it invites copying the products of others |
| [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft) `.agents/skills` | 21 skills for working on SolidCraft's own code | They maintain its repository. Its seven skills for whoever models with it are here |
| [hmason/pretraining-handbook](https://github.com/hmason/pretraining-handbook) | A handbook for pretraining language models, with labs and short skills | No licence. Its ideas on deciding before measuring were read and are cited in `pretrain-a-small-model`, written from the primary sources; no text was copied |
| [huggingface/speech-to-speech](https://github.com/huggingface/speech-to-speech) | A voice agent that runs on the computer with open models, Silero VAD, Parakeet TDT, Qwen3.5-4B and Qwen3-TTS, behind the OpenAI Realtime protocol, Apache-2.0 | A program, not method: no `SKILL.md`. Its choice of models is a reference for choosing a local speech engine |
| [google-research/harness2](https://github.com/google-research/harness2) | Recursive improvement of an agent's harness: variants of it tried on the same task and composed by what they produced, with a library of lessons, Apache-2.0 | A framework, with no `SKILL.md`. Its criteria for judging variants and for writing lessons went to `evolve-harness` |
| [p-e-w/heretic](https://github.com/p-e-w/heretic) | Removes the refusals of a language model, archived, AGPL-3.0 | Out of scope, as obliteratus |
| [nemegrod/sirdar-studio](https://github.com/nemegrod/sirdar-studio) | Editor of ontologies drawn on a canvas, in the browser, Apache-2.0 | An application: it holds no `SKILL.md`. The format of its links went to `draw-ontology`, and showing the model drawn to whoever knows the subject, to `design-ontology` |
| [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR) | Speech recognition models of 30 to 38 MiB for 38 languages, live, with punctuation and timings, Apache-2.0 | Models and a library, not methods: no `SKILL.md`. They are one of the engines that `transcribe-speech-locally` weighs |
| Three skills of [Ansvar](https://ansvar.eu) in claude-code-templates: whom to notify after an incident under NIS2, GDPR, DORA and the Cyber Resilience Act, that act's duties, and a threat model, CC-BY-4.0 | Methods that cite the official text | They work only through one provider's gateway, which needs an account. The catalogue already has skills for the Cyber Resilience Act, DORA and a GDPR breach |
| CAD skills of [text-to-cad](https://github.com/earthtojake/text-to-cad) (`cad`, `pcb`, `render`, `robot-simulation`), [cadsmith](https://github.com/JonFermin/cadsmith) and [cadquery-cad-vscode](https://github.com/shdaifat/cadquery-cad-vscode), MIT | Modelling with build123d or CadQuery | Each works inside its own program: a server, a viewer or an editor extension |
| [flowful-ai/cad-skill](https://github.com/flowful-ai/cad-skill), [andreahaku/openscad_claude_skill](https://github.com/andreahaku/openscad_claude_skill), [santiagomoneta/3d-printing-skills](https://github.com/santiagomoneta/3d-printing-skills) and [jl-codes/agent-f](https://github.com/jl-codes/agent-f) | CAD for printing, OpenSCAD, OrcaSlicer and Klipper, PlatformIO | A non-commercial licence, or none |
| [santiagomoneta/3dprintadvisor](https://github.com/santiagomoneta/3dprintadvisor) and [codeofaxel/kiln](https://github.com/codeofaxel/kiln) | Driving a printer over the network | The first installs Klipper modules and macros on the printer's computer through Moonraker, after asking, and overlaps the Ender 3 V2 one. The second is about using its own server, under the AGPL-3.0 |
| [Oldcircle/geo-sleuth](https://github.com/Oldcircle/geo-sleuth) | Finds where a photo was taken, within metres, MIT | It would locate a person from their photos just as well, and it hands images to reverse searches of third parties. Its discipline of verification went to `investigate-with-open-sources` |
| [dev-Armaan/satellites](https://github.com/dev-Armaan/satellites) (Watched) and [uber/h3](https://github.com/uber/h3) | Which satellites passed over a place and what they saw, MIT; a hexagonal grid for the Earth, Apache-2.0 | An application and a library, with no `SKILL.md` |
| [kooooooma/skills](https://github.com/kooooooma/skills) | Three skills, Apache-2.0: a guide to financial markets for bank developers, a code scanner and an issue log | Only the first is about money, and the 91 of finance_skills cover its derivatives, collateral and margins |
| [6missedcalls/personal-finance-skill](https://github.com/6missedcalls/personal-finance-skill) | Personal finance with 75 tools in seven extensions, MIT | It needs its own extensions and servers, and it can trade in a brokerage account |
| [rodeaguirre/glasscut](https://github.com/rodeaguirre/glasscut) and [rodeaguirre/sales-evidence-kit](https://github.com/rodeaguirre/sales-evidence-kit) | Product demo videos recorded through the app without editing it, MIT; open tools for B2B sales based on evidence, MIT | Programs with no skill of their own |
| Open Infrastructure Map, QLever, rustworkx, deck.gl, funes, inferrax, Graphiti, rustify, grad, open-factory-spec, Fluree, fastsh, sleepytoken, ontology-driven-observability | Maps, graphs, engines and libraries | Programs, not method: they hold no `SKILL.md` |
| Libraries and engines such as OpenTripPlanner, VROOM, EPUBCheck, Ace, OpenLineage, pySHACL or JHOVE | Programs, not method | Named in the method that needs them, as an optional route |

## Who else is doing this

A survey of the other catalogues and registries — skills.sh, NVIDIA, Google, Microsoft, OpenAI's Agent Plugins,
Alibaba, the MCP Registry — and of where this one could federate with them, is in
[docs/landscape.md](landscape.md).

## How it is decided

1. **Go to the original.** Aggregators copy other people's skills; they are discarded and the author is sought.
2. **Check the right to redistribute**, in the repository and in the folder. Without a clear licence, or with a ban on commercial use, it is not adopted.
3. **Pass the security filter** of [`tools/signals.py`](../tools/signals.py): invisible characters, orders to ignore instructions or hide things, in English or Spanish, reading of keys, the environment sent to an address, deleting everything, switching off permissions, binaries and symbolic links. A signal is only lifted after reading its context, and the reading is tied to the file digest in [`sources/reviewed.json`](../sources/reviewed.json). It is a help and not a guarantee: it finds words that are known, and whoever wants to hide something uses others.
4. **Require closure.** Files the skill cites outside its folder are included. If it cites references that do not exist, it is rejected, unless they were read and turned out to be examples.
5. **Reject padding.** Skills that repeat the same text under another title are discarded by similarity.
6. **Check the packages they tell you to install.** If the name does not exist in its registry, anyone could take it.
7. **Resolve overlap.** What is general and repeated goes to a synthesis. What is specific to a technology or trade is adopted. Between two very similar ones, one stays.

## How a licence is read

A licence is not guessed. [`tools/licences.py`](../tools/licences.py) takes the header only if it is a complete expression of known SPDX identifiers, and keeps it whole: in `Apache-2.0 AND CC-BY-4.0` both bind. If the header points at a file or says nothing, it reads the file. If the header reserves rights and the file does not, the skill is rejected until a person decides, and the decision is written in the selection. Each manifest keeps what the header said and which file proves it.

It replaced a search for abbreviations that found `MPL` in “complete”. All of them were read again, not only the eight reported, and 267 labels were wrong: 193 had lost half of a double licence, six said MPL and were Apache-2.0 or MIT, five took the licence of the root when their folder said MIT, one hid scripts under the GPL, four carried an open label over reserved rights and are no longer here, and the 58 of OpenAccountants are not AGPL: their texts are under terms of their own.

**The licence closest to the skill counts**, going up from its folder, because a package may be under other terms than the repository that holds it. Until 29 December 2026 the one at the root was taken when the folder of the skill had none. All of them were read again: 26 labels were wrong, 24 of them skills of partners inside a repository of Anthropic, which are MIT of each partner and not Apache-2.0; and the eleven of Serverpod were under the Server Side Public License and were withdrawn. A file that opens with a licence known not to be open is now a rejection, whatever the header says. So is one whose file, anywhere in it, keeps its use to one product or service: on 30 December 2026 that changed 123 labels, the MATLAB skills of MathWorks, which open like a BSD-2-Clause and add that condition.

What is not under an open licence is labelled `LicenseRef-…`. Approving its source is not enough: each person reads the terms and confirms it, because whether they allow a use depends on who uses it.

## What was left out

| Reason | Examples |
|---|---|
| Collections that copy others | sickn33, davila7, ComposioHQ, affaan-m |
| General collections of roles and methods, not reviewed one by one | alirezarezvani, wshobson, Jeffallan. They may hold judgement that is not here yet |
| Non-commercial, restrictive, doubtful or missing licence | deanpeters, context-mode, oh-my-openagent, awesome-qa-skills; Anthropic's document skills, and copies of them under another name |
| They depend on the inside of a specific harness or project | OpenClaw, Codex, Gemini CLI, Qwen Code, Cline, Pi |
| Undocumented interface with the person's session | notebooklm-py and similar. For podcasts there are open alternatives |
| Licence that limits use to one product | Unity |
| Broken references or packages that do not exist | Some of Orchestra, Microsoft, .NET, CLI-Anything and Honeycomb |
| Their judgement is already in a synthesis | Several of phuryn, awesome-copilot, Superpowers, Sentry, Addy Osmani and Matt Pocock |

## What it guarantees and what it does not

The catalogue guarantees that external text is, byte for byte, that of the stated commit. **It does not guarantee that it is correct or safe.** It went through an automatic filter, and nobody has read all of it. The Capabilities written here have not been measured either: their evidence is `not_evaluated`.

**A text that turns out to be dangerous is withdrawn.** It is written down in [`withdrawals.json`](../withdrawals.json) with the reason and where it can be checked. From then on it is not found, loading it says why, and whoever had it active is told to leave it. The first one, on 29 December 2026, taught beginners to pick wild garlic by its smell without naming the autumn crocus and the lily of the valley, which look like it and can kill. A reader found it: if you see another, [open an issue](https://github.com/gonzalezpazmonica/open-capability-catalog/issues).

Several methods of our own rest on small experiments or synthetic data; where it matters, the text says so.

**What runs a program that nobody here has read asks each person.** Some skills tell the agent to download an installer and run it as it is that day (`curl … | sh`). It can change after it was read, so approving the source is not enough: loading one asks the person to confirm it. On 29 December 2026 the texts of every source were read again with a wider filter that a reader had found lacking. It found no hidden order in them. Every signal it raised was read, and nearly all quote the attack they teach to stop.

**What is wrong is corrected.** See [amendments](amendments.md). Of what was found that day in the texts on Spanish law, only a part has been checked and corrected, and the rest of that source says so when it is loaded.

Those on law, tax, people, electricity, robots and security carry their own notice when loaded. Spanish tax ones come from a source with official links, but many are not signed by an accountant. Legal ones may miss recent case law.

## Going through GitHub

[`tools/scan_github.py`](../tools/scan_github.py) takes the best-known repositories, from the most starred down, and gives each one a decision with its reason:

1. **List.** Up to the number asked for. The search interface gives a thousand results at a time, so each search starts at the stars where the last one ended.
2. **Rule out without opening:** those already a source, those examined before, and those with no changes since the `SKILL.md` format exists.
3. **Open the rest one by one**, without downloading their files: only the list of names, and the text of the skills there are. Nothing is executed.
4. **Sift:** a text already pinned here, a copy of another author's, no description, no licence, terms that are not open, risk signals.
5. **Compare by meaning** with everything in the catalogue. What resembles something already here is noted, not proposed.

The outcome is a list to read, outside the repository, and its count in [`sources/scan.json`](../sources/scan.json). It does not touch the selection or the approvals: that is decided by reading. It can be cut at any time and goes on where it stopped.

```bash
python tools/scan_github.py list --top 100000
python tools/scan_github.py look --limit 5000 --workers 20
python tools/scan_github.py propose --model FOLDER   # that of build_vectors.py
```

What it does not see: methods that are not in a `SKILL.md`, repositories outside GitHub, and little-known authors, who often write the best about a trade. Stars measure fame.

## Keep the sources up to date

Each source is pinned to a commit, so a correction by its author does not arrive by itself. On 29 December 2026, a few days after pinning them, 177 of the 466 had moved. 63 had changed something adopted: 323 skills were different and 15 lacked some file. The first update was brought that same day: 66 sources and 335 skills.

```bash
python tools/refresh.py                              # what changed. Touches nothing, and takes half a minute
python tools/refresh.py --bring --report report.md   # brings it to this copy, with the summary for whoever approves
python tools/catalog.py index
python tools/build_vectors.py --model FOLDER         # only the purposes that changed
python tools/catalog.py index
```

- A text says of what day it is: whoever loads it reads the date of the commit it comes from. If it is about law or accounting and the year has changed since, it also asks for the rates, thresholds and deadlines of the new one, so nobody has to remember it on 1 January.
- Only a source that changed something adopted moves to its new commit. The rest stay as they are, and nobody has to approve them again.
- What it brings passes the same filter as the first time. If a skill no longer exists, or a text shows a sign of risk, the whole source stays at its commit and the summary says why.
- The summary puts first what is new and deserves a look: programs, addresses that a program or a command calls, commands that install or delete, keys, texts that leave out the person, and licences. An address that is only cited is not there. It looks for signs, it does not read: a harmful sentence without any of them goes among the texts.
- **Nothing approves itself.** Whoever merges the pull request approves the new commit of the sources that were already approved.

[`sources.yml`](../.github/workflows/sources.yml) does it every Monday. It leaves a branch and an issue with the summary and a link to open the pull request. The part that reads what others wrote has no permission to change anything.

## Add a source

The selection is in [`sources/selection.json`](../sources/selection.json): repository, commit, licence and skills.

```bash
git clone https://github.com/stripe/ai /tmp/sources/stripe+ai     # at the commit you are going to pin; --filter=blob:none is enough
python tools/import_external.py --sources /tmp/sources --only stripe/ai   # without --only, every repository in the selection
python tools/catalog.py index
```

The importer stops if a skill breaks the rules, has no domain, or has a licence that is not open, or is not clear, and nobody has read it and written it in the selection. Changing the commit makes each person confirm that source again, unless the new one is approved.
