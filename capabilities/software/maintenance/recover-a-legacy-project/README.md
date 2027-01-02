# Recover a legacy project

Recovers software that still does a job someone depends on after its source, its build or the people who knew it are gone. It establishes the right to open it, keeps the originals untouched, gets the data out first, reads how the program works from its binaries and database with REA, pins its behaviour with tests against a running copy, and decides part by part what to keep, wrap, rebuild or replace. Use it for an old VB6, Delphi, .NET, Java or Access program whose code was lost or no longer builds, a vendor that closed, or a system nobody understands any more (legacy system, lost source code, software archaeology, decompile, characterisation tests).

- [Method](SKILL.md)
- [Cases to check it](cases.md)
- [Provenance](provenance.md)

**You get:** the right to do it on record, the originals frozen with their digests, the data exported and checked, a ledger of what was found with its evidence and what is still unknown, tests that pin what the system does today, and a decision for each part.

**Do not use it for:** rebuilding someone else's program from its decompiled code, or getting past a licence check, a dongle or any other access control.

REA does the inspection (`rea-reverse-engineer-anything`); `bridge-anything` and `migrate-and-retire` take over when the way forward is a bridge or a replacement.
