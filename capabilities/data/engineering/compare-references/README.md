# Compare references by the rule of their origin

Decides whether two references, codes or identifiers are the same by the rule that their origin keeps for its format, and says which rule decided and why: what does not count (case, spaces, some characters, the zeros in front of a number) and what does. Without a rule in force it sends the pair to review instead of guessing. Use it to reconcile references between two systems, invoices, orders or parts, and to measure a rule against cases whose answer is known (reconciliation, identifier matching, normalisation, record linkage with exact rules).

```bash
python3 tool.py POLICY [PAIRS] [--pair ORIGIN FORMAT LEFT RIGHT] [--today YYYY-MM-DD] [--json] [--limit N]
```

For the [sample](sample/), invented references of two invented origins, `python3 ../tool.py policy.json pairs.csv --today 2026-12-30` prints:

```text
policy.json, sha256 80381c322ac2: 3 rules, 2 in force
1  A/v1  “ab-001 7” “AB0017”  same: case, spaces and “-” do not count in A/v1
2  A/v1  “AB-0017” “AB-17”  different: they differ only in leading zeros, which count in A/v1
3  B/v1  “AB-0017” “AB0017”  different: they differ only in “-”, which counts in B/v1
4  A/v2  “AB-0017” “AB0017”  review: the rule for A/v2 is proposed, not in force
5  B/v1  “AB0017 ” “AB0017”  review: they differ only in what cannot be seen: a space at one end
same 1, different 2, review 2
against what was expected, 5 of 5 right: 0 wrong joins, 0 wrong splits, 0 reviews missed, 0 reviews not needed
```

When the source of a rule is withdrawn, the rule is marked so in the policy and is not used again, while the other origins go on. With [`after.json`](sample/after.json), where A/v1 is withdrawn:

```text
after.json, sha256 329226d881e0: 3 rules, 1 in force
A/v1  “ab-001 7” “AB0017”  review: the rule for A/v1 is withdrawn, not in force
B/v1  “AB-0017” “AB0017”  different: they differ only in “-”, which counts in B/v1
same 0, different 1, review 1
```

## The policy

A JSON with a list of `rules`, one for each origin and version of its format:

| Field | Means |
|---|---|
| `origin`, `format` | Whose references they are, and in which version of its format |
| `ignore` | What does not count: `case`, `spaces` (of any kind), `leading zeros`, or one character each time, such as `-`. Whatever is not named counts |
| `state` | Only `in force` is used. Any other, such as `proposed`, `suspended` or `withdrawn`, sends the pair to review |
| `review_by` | After that date the rule is not used until somebody reviews it. `--today` fixes the date of a run |
| `id`, `source`, the rest | Not read: `id` goes with each answer, to tie it to its rule |

The criterion of each origin is kept where its owner decides, for instance in a knowledge base, and given to the tool each time. The tool keeps nothing: another organisation uses it with its own policy without seeing yours. The output names the SHA-256 of the policy, so that each answer can be tied to the exact edition of the rules.

## Against what was expected

With a column `expected` (`same`, `different` or `review`), it counts the four ways of being wrong: **joining** two that are not the same, the worst; splitting two that are; answering where it had to send to review; and sending to review what the rule covered. **Sending everything to review is also wrong**, and it counts. It exits with 1 if any answer differs from what was expected. Keep apart the cases you used to write the rule and the ones that judge it.

- **Gives:** for each pair, `same`, `different` or `review`, the rule and the reason; counts; with `--json`, all of it for a program.
- **Not for:** finding records of the same person without a shared identifier, with typos: use [`match-records`](../match-records/). Nor for deciding the rule: that is the owner's.
- **Keep in mind:** both references of a pair are of one origin and format; a pair from two origins needs its own rule. A character that looks like another, such as “‑” (U+2011) beside “-”, sends the pair to review unless the rule names it, and so do characters that cannot be seen. It compares texts in Unicode NFC: it does not know whether two references name the same thing in the world.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
