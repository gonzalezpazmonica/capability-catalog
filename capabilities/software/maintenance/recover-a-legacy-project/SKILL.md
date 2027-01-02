---
name: recover-a-legacy-project
description: "Recovers software that still does a job someone depends on after its source, its build or the people who knew it are gone. It establishes the right to open it, keeps the originals untouched, gets the data out first, reads how the program works from its binaries and database with REA, pins its behaviour with tests against a running copy, and decides part by part what to keep, wrap, rebuild or replace. Use it for an old VB6, Delphi, .NET, Java or Access program whose code was lost or no longer builds, a vendor that closed, or a system nobody understands any more (legacy system, lost source code, software archaeology, decompile, characterisation tests)."
---

# Recover a legacy project

A legacy system still does a job someone depends on, while its source, its build or the people who understood it have gone. Recovering it means getting back enough to keep it running, change it or replace it. Every claim rests on something found in the system itself: a binary, a table, a recorded output. What is guessed goes on a list of unknowns, never into the new code.

## 0. Whose it is

- **The organisation's own software.** What an employee writes in the course of their work belongs to the employer, source and binary alike, unless agreed otherwise (art. 97.4 of the Spanish intellectual property act, TRLPI). What a contractor wrote depends on the contract: look for the assignment of rights and for a source escrow clause before anything else.
- **A program licensed from someone else.** Its lawful user may observe, study and test how it works while running it (art. 5.3 of Directive 2009/24/EC; art. 100.3 TRLPI). Decompiling is allowed only where it is indispensable to make an independently created program work with it, when that information is not readily available, and only for the parts that need it. What is learned serves that purpose and never a program substantially similar in its expression (art. 6; art. 100.5 and 100.6 TRLPI), and a contract clause against these rights is void (art. 8 of the Directive). Rebuilding someone else's program from its decompiled code is out. For anything commercial, a lawyer confirms the basis once.
- **Ask first whoever may still have the source:** the original developers, the vendor or whoever bought it, an escrow agent, old backups, former staff who kept a copy with permission.
- **Stop at access controls.** A licence check, a dongle, DRM or an encrypted credential is not opened. Ask the rights holder or the administrator.
- **Components inside it** (libraries, OCX controls, report engines) keep their own licences, and a replacement may need new ones.
- `RECOVERY.md` records who holds the rights, who authorised the work, for what, and what was checked.

## 1. Gather and freeze

- **Everything that is left:** installers and binaries with their versions, the running server or an image of it, databases and their backups, configuration, partial repositories, old tickets and mails, manuals, screenshots, and the people who use it every day.
- **Work on copies.** Image the old machine and run the copy isolated, with no network or a network of its own. Record a digest of every original with `sha256sum` and keep them read-only: a change to an original can destroy the only evidence there is.
- **Versions, exactly:** of the program, its runtime (VB6 runtime, .NET Framework, JRE), the database engine and the operating system.

## 2. The data first

The data usually matters more than the program and outlives it. Before decompiling anything:

- **Export every table with its schema** to open formats, CSV or Parquet with the schema beside it, or a dump of a supported engine, and check row counts against the source.
- **Decode what is not obvious:** code tables, dates stored as numbers, text in an old DOS or Windows code page, amounts in cents, flags packed in bits.
- **Read the rules the database already holds.** Stored procedures, triggers, views and defaults can be read directly, with no decompilation.

## 3. What it is made of

REA opens binaries, assemblies, packages and database snapshots and returns evidence with the limits of what it examined; `rea-reverse-engineer-anything` explains its tools.

- **.NET and Java** decompile to readable code close to the original, unless they were obfuscated. For the organisation's own program, that is the way back to a source it can maintain.
- **VB6, Delphi, C and C++** compiled to native code give back functions, strings and calls, not their source. VB6 compiled to P-code is another question again. Recover the rules, not the code.
- **Access, FoxPro, dBase and the like** keep much of their logic in the forms, queries and modules inside their own files.
- **A ledger of findings:** each one with its evidence (REA's evidence identifier, or the file and offset), how sure it is, and what it leaves unknown.

## 4. Pin its behaviour before changing anything

- **Characterisation tests.** Feed the running copy recorded inputs, real cases anonymised and the edge cases, and keep what it produces: screens, reports, files, rows written. They are the specification nobody wrote.
- **The old copy is the oracle.** A repaired or new version passes when it gives the same outputs, or a difference someone accepted in writing.
- **Watch what it writes:** the database before and after one action, one action at a time.

## 5. A way forward, part by part

- **Keep it running** when it works and barely changes: isolated from the network, since it gets no security updates, with its image and its backups restored once to prove them.
- **Wrap it** when other programs need its data: a bridge beside it, `bridge-anything`.
- **Rebuild it gradually:** new parts take over one function at a time behind the same interface, with the old system as the reference, until nothing is left on the old side.
- **Replace it** with a product, moving the data exported in step 2: `migrate-and-retire`.
- Rewriting it all at once, without the tests of step 4, loses the rules nobody remembers.

## 6. Hand it over

- `RECOVERY.md` with the rights and the authorisation, the inventory and its digests, the data exported and its checks, the ledger of findings and unknowns, the characterisation tests, and the decision for each part with its reason.
- In one line and in their language, what to check: the people who use the system review the recovered rules against real cases, and a lawyer confirms the basis when the program is not the organisation's own.

## Signs of going wrong

- Decompiling before the data is out.
- Working on the production server, or on the only copy.
- Reading a table's meaning from its name.
- Taking decompiled code that does not build as the specification.
- Copying someone else's decompiled code into the new system.
- Getting past a licence check or a dongle, even just to look.
- Rewriting from scratch without characterisation tests.
- Leaving the old system open to the network.
