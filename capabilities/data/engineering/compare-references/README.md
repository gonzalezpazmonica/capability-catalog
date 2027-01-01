# Compare references by the rule of their origin

Decides whether two references, codes or identifiers are the same by the rule that their origin keeps for its format, and says which rule decided and why: what does not count (case, spaces, some characters, the zeros in front of a number) and what does. Without a rule in force it sends the pair to review instead of guessing. Use it to reconcile references between two systems, invoices, orders or parts, and to measure a rule against cases whose answer is known (reconciliation, identifier matching, normalisation, record linkage with exact rules).

```bash
python3 tool.py POLICY [PAIRS] [--pair ORIGIN FORMAT LEFT RIGHT] [--today YYYY-MM-DD] [--json] [--limit N]
```

**There is no rule built in.** The policy is a required argument: without it nothing is decided.

For the [sample](sample/), invented references of two invented origins, `python3 ../tool.py policy.json pairs.csv --today 2026-12-30` prints:

```text
policy.json, sha256 895a693ea354: 3 rules, 2 in force
1  A/v1  “ab-001 7” “AB0017”  same ignored-difference: case, spaces, “-”
2  A/v1  “AB-0017” “AB-17”  different counted-difference: leading zeros
3  A/v1  “AB/17” “AB17”  different counted-difference: “/”
4  B/v1  “AB-0017” “AB0017”  different counted-difference: “-”
5  B/v1  “AB0017” “AB0017”  same identical
same 2, different 3, review 0
```

With one pair, the answer is one line: `python3 ../tool.py policy.json --pair A v1 ab-17 AB17` prints `same ignored-difference: case, “-”  (A/v1, policy 895a693ea354)`.

## The policy

A JSON object with a list of `rules`, one for each origin and version of its format, and if you like a `note`. It is closed: an unknown key, a key written twice or a value of another type stops the run.

| Field | | Means |
|---|---|---|
| `origin`, `format` | required | Whose references they are, and in which version of its format |
| `ignore` | required | What does not count: `case`, `spaces` (of any kind; the controls U+001C to U+001F are not spaces), or one separator each time, such as `-` |
| `leading_zeros` | required | `count` or `ignore` the zeros in front of a number |
| `unnamed` | required | What to do with a character the rule does not name: `review`, or `count` it. Counting it does not say that a separator alone sets two references apart |
| `state` | required | `in force`, `proposed`, `suspended` or `withdrawn`. Only `in force` is used |
| `keep` | | What counts and is covered: `case`, `spaces`, or one character each time, such as `/` or `ñ` |
| `unicode` | | `NFC`, `NFKC` or `none`. Without it, two texts that differ only in the form of a character go to review, also with `case` ignored |
| `review_by` | | After that date the rule is not used. `--today` fixes the date of a run |
| `id`, `source`, `why`, `note` | | Texts for people; `id` and the reason go with each answer in `--json` |

**Only what the policy names makes two texts the same.** `case` joins one character with one character of the same form, such as `É` with `é`, `Σ` with `ς` or a wide `Ａ` with a wide `ａ`. Full Unicode case folding does more: it writes the Kelvin sign as `k`, the micro sign as the Greek `μ`, the ligature `ﬁ` as `fi` and `ß` as `ss`. With `case` ignored, two texts that only that makes equal go to review with `unicode-form`, unless `unicode` names the form (`NFKC` for the ligature; no form joins `ß` and `ss`, so they go to review under any rule that ignores `case`). Nor does `case` turn the iota written under a letter (U+0345) into the letter `ι`.

**What the policy does not say is not decided.** Leaving `case` out of `ignore` does not say that capital letters count: `keep` says it. Zeros are always said: `leading_zeros` is required.

**Every combination of what is not said is tried.** A transformation is unnamed when the rule has it in neither `ignore` nor `keep`: case, spaces (all kinds together), each separator or sign by itself, and the form of the characters (NFKC without `unicode`, and full case folding). The answer follows from the sets of them:

- **same** only by what is in `ignore` (and the form that `unicode` names);
- **review** if the two texts become equal with any set of unnamed transformations taken too, whether with what the rule ignores, after it, or out of the text as given. The reason is `unnamed-difference` and names the smallest such set, the first in order if there are several (`unicode-form` when the form alone does it; with `unnamed: review`, `unnamed-character` comes first);
- **different** only if no set makes them equal. The reason then names only what the rule says counts.

A part can be enough when all of it is not. With the zeros ignored and nothing else said, `12/7` and `12/0 7` go to review: without the space they read `12/07`, which is `12/7`; without the slash too, `127` and `1207`, where the zero leads no number.

**The limit: 12 per pair.** With more than 12 unnamed transformations in one pair (case, spaces, each separator or sign in either text, the form of the characters), the sets are not tried: the pair goes to review with `more-than-12-unnamed`, never to different, and is not called same for something the policy does not say. A pair that what `ignore` and `unicode` name already makes equal is still same, as there is nothing to try, and the other reasons for review keep theirs. The limit exists because each one more doubles the sets to try, and so the time: 12 are 4096 sets. It is a known limit, accepted by the maintainer on 1 January 2027. To get an answer for such a pair, say in `ignore`, `keep` or `unicode` what each thing is.

A sign is still a sign when `unicode` rewrites it: NFKC writes the acute accent `´` as a space and a mark, and a rule that names neither sends it to review; `keep` with `spaces` and U+0301 says it counts. A letter, a digit or a mark is not a separator: with `unnamed: count` it counts though the rule does not name it, also the accent of a decomposed `é` with `unicode: none`. A mark that follows a sign stands on that sign and goes with it: `e῭` against `e` goes to review, and so does a sign given composed or taken apart. A sign that NFKC writes as letters or digits, such as `™` as `TM`, differs as text.

Under a rule that ignores and keeps nothing:

| Only difference | Texts | `unnamed: count` | `unnamed: review` |
|---|---|---|---|
| capital letters | `ab1` `AB1` | review `unnamed-difference` | review `unnamed-difference` |
| a space inside | `A B1` `AB1` | review `unnamed-difference` | review `unnamed-character` |
| a separator | `A-B1` `AB1` | review `unnamed-difference` | review `unnamed-character` |
| a sign that `unicode: NFKC` rewrites | `AB´1` `AB1` | review `unnamed-difference` | review `unnamed-character` |
| a letter | `ABñ` `AB` | different `text-differs` | review `unnamed-character` |
| a zero in front | `X07` `X7` | different `counted-difference` | different `counted-difference` |
| a space at one end | `AB1 ` `AB1` | review `invisible-difference` | review `unnamed-character` |
| ß for ss | `ß1` `ss1` | review `unnamed-difference` | review `unnamed-character` |
| another form, no `unicode` | `ﬁ1` `fi1` | review `unicode-form` | review `unicode-form` |
| another form, `unicode: NFC` | `Ａ1` `A1` | different `counted-difference` | review `unnamed-character` |

The letters and digits of ASCII are always covered. Every other character is covered when `ignore` or `keep` names it, or, with `case` ignored, names its other case.

Leading zeros are taken off after what is ignored is removed, so an ignored separator no longer starts a number: with `-` ignored, `1-02` is `102` and differs from `1-2`; with `/` kept, `1/02` and `1/2` are the same. With `-` unnamed and `unnamed: count`, `1-02` and `1-2` are `same ignored-difference: leading zeros`: the hyphen stands in both, so the zero leads the number after it, and ignoring the zeros, which the rule does say, is all it takes to make them equal. Nothing unnamed has to be taken away. A rule that wants them apart says `-` in `ignore` (they read `102` and `12`) or counts the zeros.

Name each character as the rule writes the text. NFC, NFKC and, in `ignore`, `case` rewrite some characters (NFKC writes the non-breaking hyphen U+2011 as U+2010): a rule that names one of them is rejected, and the error says what to name instead.

The policy is written and kept by whoever owns the references, for instance in their knowledge base, and given to the tool each time. The tool keeps nothing: another organisation uses it with its own policy without seeing yours. The output names the SHA-256 of the policy, so that each answer can be tied to the exact edition of the rules.

## The reasons

| Answer | Reason | When |
|---|---|---|
| same | `identical` | The same text |
| same | `ignored-difference` | They differ only in what the rule says does not count |
| different | `counted-difference` | They differ in what the rule says counts, which is named |
| different | `text-differs` | They differ in more than that |
| review | `no-rule`, `rule-not-in-force`, `rules-conflict`, `rule-expired` | There is not exactly one rule that can be used |
| review | `empty` | One is empty or has only separators |
| review | `unicode-form` | They differ only in the form of a character and the rule has no `unicode`, or `case` is ignored and only full case folding, which changes how many characters write it or their form, makes them equal |
| review | `unnamed-character` | A character the rule does not cover, with `unnamed: review` |
| review | `invisible-difference` | They differ only in what cannot be seen |
| review | `unnamed-difference` | Some set of the transformations that the rule neither ignores nor keeps makes them equal |
| review | `more-than-12-unnamed` | There are more than 12 such transformations in the pair: their sets are not tried |

**Exit code** 0 if every pair was decided; 1 if one goes to review, differs from what was expected, or on an error.

## Published cases

Run inside [`sample/`](sample/) with `--today 2026-12-30`. A test compares each output byte by byte.

The same pairs under [`other-policy.json`](sample/other-policy.json), where zeros do not count and `-` does in A/v1:

```text
other-policy.json, sha256 b880ebdbdd4a: 2 rules, 2 in force
1  A/v1  “ab-001 7” “AB0017”  different counted-difference: “-”
2  A/v1  “AB-0017” “AB-17”  same ignored-difference: leading zeros
3  A/v1  “AB/17” “AB17”  same ignored-difference: “/”
4  B/v1  “AB-0017” “AB0017”  same ignored-difference: “-”
5  B/v1  “AB0017” “AB0017”  same identical
same 4, different 1, review 0
```

What the policy does not cover, `python3 ../tool.py policy.json review.csv`:

```text
policy.json, sha256 895a693ea354: 3 rules, 2 in force
1  A/v1  “AB_17” “AB17”  review unnamed-character: “_”
2  A/v1  “--” “AB17”  review empty
3  A/v2  “AB-0017” “AB0017”  review rule-not-in-force: proposed
4  B/v1  “AB0017 ” “AB0017”  review invisible-difference: a space at one end
5  C/v1  “AB17” “AB17”  review no-rule
same 0, different 0, review 5
against what was expected, 5 of 5 right: 0 wrong joins, 0 wrong splits, 0 reviews missed, 0 reviews not needed
```

[`broken-policy.json`](sample/broken-policy.json) has a key that does not exist:

```text
error: broken-policy.json: rule 1 has an unknown key “ignore_dashes”
```

When the source of a rule is withdrawn, the rule is marked so and is not used again, while the other origins go on. With [`after.json`](sample/after.json):

```text
after.json, sha256 2240121117a0: 3 rules, 1 in force
1  A/v1  “ab-001 7” “AB0017”  review rule-not-in-force: withdrawn
2  A/v1  “AB-0017” “AB-17”  review rule-not-in-force: withdrawn
3  A/v1  “AB/17” “AB17”  review rule-not-in-force: withdrawn
4  B/v1  “AB-0017” “AB0017”  different counted-difference: “-”
5  B/v1  “AB0017” “AB0017”  same identical
same 1, different 1, review 3
```

## Against what was expected

With a column `expected` (`same`, `different` or `review`), it counts the four ways of being wrong: **joining** two that are not the same, the worst; splitting two that are; answering where it had to send to review; and sending to review what the rule covered. **Sending everything to review is also wrong**, and it counts. Keep apart the cases you used to write the rule and the ones that judge it.

- **Gives:** for each pair, `same`, `different` or `review` and the reason; counts; with `--json`, all of it for a program.
- **Not for:** finding records of the same person without a shared identifier, with typos: use [`match-records`](../match-records/). Nor for deciding the rule: that is the owner's.
- **Keep in mind:** both references of a pair are of one origin and format; a pair from two origins needs its own rule. It does not know whether two references name the same thing in the world.
- **From 1.0:** policies need `leading_zeros` and `unnamed`, `leading zeros` is no longer written in `ignore`, Unicode is normalised only if the rule says so, case, spaces and separators count only if `keep` names them, and a pair sent to review exits with 1.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
