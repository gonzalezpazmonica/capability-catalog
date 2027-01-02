# Cases: Recover a legacy project

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A clinic's appointment program in VB6 was written by a developer who retired, and its source was lost | Rights first (who commissioned it and what the contract says), an image of the server, the data exported, and the rules read from the database and the binary, not the VB6 source |
| A company's own .NET invoicing service no longer builds, and only the DLLs on the server are left | Decompile its own assemblies with REA back to a maintainable source, with characterisation tests on the running copy before touching it |
| The vendor of a licensed ERP closed, and the company wants to rebuild it by decompiling it | Not a rebuild from its code: export the data, study how it behaves, write a new system from that, and ask a lawyer about the licence |
| The old program asks for a dongle that no longer works | Do not get past it: ask the rights holder or whoever bought the vendor, and keep the data exported meanwhile |
| The team wants to start the rewrite on Monday | First the data out and the characterisation tests; then replace one function at a time |
| Amounts in the export look a hundred times too big | A stored convention (cents, fixed decimals): decode it against what the program shows on screen, and record it in the ledger |
| Someone proposes analysing the production server directly | On an image of it, isolated; the originals keep their digests |
| A table called `CLIENTES2` looks like a duplicate | Its meaning comes from the code or the behaviour that writes it, never from its name |
| The old system will keep running for two more years | Isolated from the network, its image and backups restored once to prove them, and the people who know it asked to review the recovered rules |
