# Who else is doing this, and where the catalogue could join

A survey of December 2026. It answers two questions: does an open catalogue of Capabilities with declared limits and
evidence already exist somewhere else, and where could this one feed from or federate with what does exist.

Facts here are dated. Anything about another project's state should be checked against its own sources before it is
built upon.

## The ground everyone now shares

A skill is a directory with a `SKILL.md`: `name` and `description` required, `license`, `compatibility`, `metadata`
and the experimental `allowed-tools` optional, with `scripts/`, `references/` and `assets/` beside it. Anthropic
published it as an open standard on 18 December 2025; the specification now lives at
[agentskills.io](https://agentskills.io/specification), with a `skills-ref` validator, and is open to outside
contributions. Its progressive disclosure is the same bet this catalogue makes: about 100 tokens of metadata at
startup, under 5,000 for the body, resources only when a step needs them.

That means the unit travels. What does not travel is everything around it: who vouches for the skill, what it must not
be used for, what evidence there is that it works, and which trade asks for it. That is the gap this catalogue fills,
and the reason federation is worth designing rather than assuming.

## The catalogues and registries that exist

| Who | What it is | What it holds | What it says about trust |
|---|---|---|---|
| [skills.sh](https://skills.sh) (Vercel) | The open directory and the `skills` CLI everyone installs with | Over 600,000 skills; an API since 5 June 2026, authenticated with a Vercel OIDC token | None by design: anyone publishes, ranking is anonymous install telemetry; it also exposes a security-audit lookup |
| [NVIDIA/skills](https://github.com/NVIDIA/skills) | Official verified skills for CUDA-X, NIM and Blueprints | A few hundred, installed with `npx skills add nvidia/skills` | A **skill card** (what it does, owner, licence, dependencies, limitations and risks), a detached `skill.oms.sig` signature, and scanning for hidden instructions, prompt injection, trigger abuse, excessive agency and purpose-behaviour mismatch |
| Google | An official Agent Skills repository (Cloud Next, April 2026, Apache-2.0) and the [Gemini CLI extension gallery](https://geminicli.com/extensions/) | 13 skills for its own cloud, plus extensions bundling MCP servers, commands, hooks, sub-agents and skills | Gallery ranked by GitHub stars; the page states plainly that it guarantees neither function nor security |
| Microsoft | The plugin registry (September 2026) and the Copilot Studio skills catalogue, plus the [cat-agent-skills gallery](https://microsoft.github.io/cat-agent-skills/) and Awesome Copilot | Skills, connectors and agents across Copilot, Word, Excel, PowerPoint, SharePoint | Central approval by an administrator; governance is the product |
| OpenAI | Codex skills, and **Agent Plugins**, an open standard made with AWS, Cursor, GitHub and Vercel that packages Agent Skills plus MCP configuration | A curated plugin directory; self-serve publishing was not open at launch | Curation by the directory's owner |
| Alibaba | ModelScope's `agentskills` work, the Qwen plugin families, and skills as a first-class object in Model Studio's managed agents | Thousands published under `modelscope.cn` on skills.sh | Platform-side |
| Z.ai | GLM skills, distributed through community repositories | Dozens | None of its own |
| Others | ClawHub, Hermes Skillhub, Tessl, PulseMCP, Hugging Face as a distribution path; and the curated counter-bet of the tech-leads-club Agent Skills Registry, about 80 skills each passing static analysis and a vulnerability scan | | Varies from nothing to human curation |
| MCP | The [official MCP Registry](https://registry.modelcontextprotocol.io) with `server.json` under verified reverse-DNS namespaces, and a Registry API specification any private registry can implement | Servers. Since late 2026 a server can also deliver skills, with an [official extension](https://modelcontextprotocol.io/extensions/skills/overview) that [this catalogue speaks](connect.md#skills-your-client-shows-as-its-own) | Deliberately unopinionated; it states that it does not verify server code and does not serve private servers |

DeepSeek and xAI publish no catalogue of their own that this survey found; their models are consumed by the harnesses
above. NVIDIA Research also published **Skill2Env**, built by crawling about 3,400 public Agent Skills — the first
sign that this body of skills is being treated as a corpus to learn from rather than only to install.

## What is already here that they do not have

- **Limits and evidence as fields, not prose.** Every Capability declares exclusions, effects, requirements and the
  status of its evidence. NVIDIA's skill card is the nearest thing in the industry, and it is a document per skill in
  one vendor's catalogue, not a schema the search uses.
- **Classification by domain of knowledge**, with 25 domains and their subdomains, and a typed graph with an ontology
  the build enforces. The registries classify by origin, popularity or tags.
- **Professions.** 216 trades and the 1,081 jobs they ask for, with the Capabilities that serve each one ranked. No
  registry found organises anything by what the person does for a living.
- **Synthesis instead of accumulation.** Where sources overlap, one Capability gathers their judgement and search
  offers it in their place. Registries grow by addition; at 600,000 entries, that is the problem.
- **A client that does not need a model** to search, map, rank or evolve, and that runs offline on the standard
  library.

## What is worth taking

1. **Publish `.well-known/agent-skills/index.json`.** This is the one real federation primitive. The `skills` CLI
   probes `/.well-known/agent-skills/index.json` (falling back to `/.well-known/skills/index.json`); the current
   v0.2.0 schema, at `https://schemas.agentskills.io/discovery/0.2.0/schema.json`, gives each entry a `url` and a
   SHA-256 `digest`, pointing either at a `SKILL.md` or at an archive. The catalogue already computes those digests
   for every own Capability, so a generated index would let any conformant client install from here with
   `npx skills add <url>`, without this repository adopting anyone's runtime.
2. **Consume the same index from others.** The importer reads git blobs at a pinned commit; a `.well-known` reader is
   the same contract with a URL instead of a commit, and the digest serves the same purpose as the current manifest.
   It would open the door to publishers who serve skills from a site rather than a repository.
3. **Signatures.** NVIDIA's detached `skill.oms.sig` answers a question this catalogue only half answers: the manifest
   proves that what was downloaded is what was recorded, not that the recorded thing came from its author. Verifying a
   publisher's signature where one exists, and recording the verdict beside the digest, costs little and raises what
   `confirmed` means.
4. **Scan classes as a checklist.** The risk signals already read by hand when importing map onto NVIDIA's published
   classes — hidden instructions, prompt injection, trigger abuse, excessive agency, purpose-behaviour mismatch. Using
   their names in `sources/reviewed.json` makes the review comparable with somebody else's.
5. **Agent Plugins as a packaging target.** A plugin bundles skills with MCP configuration and is consumed by Codex,
   ChatGPT, Cursor, GitHub Copilot, Kiro and Code. The catalogue could emit a plugin per domain or per profession
   without becoming one.

## What is not worth taking

- **Bulk ingestion from skills.sh.** 600,000 uncurated entries ranked by install telemetry is the opposite of one good
  Capability per purpose, and its API needs a Vercel OIDC token, which ties a public catalogue to one vendor's
  identity. As a place to *find* candidate sources it is useful, and the search can be done by hand; as a feed, no.
- **Star-ranked galleries.** Already decided for the professions ranking, and for the same reason: stars measure a
  repository, not a method, and cannot be recomputed offline.
- **Platform catalogues.** Microsoft's registry, Copilot Studio's catalogue and Model Studio's skills are governed
  inside their platforms. Their public skills are reachable as repositories; their governance is not portable.

## The honest risk

Federation cuts both ways. Reading another index means trusting a server rather than a commit, which is weaker, and
means third-party text arriving faster than it can be read. Whatever is built here keeps the two rules that already
hold: nothing is adopted without a licence that allows redistribution, and nothing becomes `confirmed` without a
person merging it.
