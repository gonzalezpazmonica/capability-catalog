# Try a third-party tool without letting it touch yours

Evaluates and installs a third-party harness, plugin, MCP server or CLI in a separate environment, with an inventory of what it writes and proof that it touched nothing else. Use it before installing agents, extensions or installers that change configuration (isolation, sandbox, supply chain).

- [Instructions](SKILL.md)
- [Test cases](cases.md)
- [Provenance](provenance.md)

**You get:** Inventory of changes, isolated environment and a decision to adopt or discard.

**Do not use it for:** Bringing in only a text skill: use adopt-external-skill.
