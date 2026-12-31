---
name: write-capabilities
description: "Creates or improves a skill, Capability or agent instruction, and checks that it really changes behaviour. Use it to turn a practice into something reusable, or when a skill does not trigger or triggers too often (write a skill, SKILL.md, AGENTS.md, prompt)."
---

# Write Capabilities and skills

## Does it deserve to exist?

First look for a similar one: extending is usually better than adding. Write it if the practice repeats, the agent fails without it and the solution fits in criterion and steps. Once is not a pattern.

## Start from the failure

1. Run the task **without** the skill, in a clean session, several times. Keep what it does wrong and its excuses.
2. If it already does it well, do not write it.
3. Write the minimum that corrects those failures.
4. Repeat with it, with cases you did not use when writing.

## From the example to the rule

A correction admits several readings. “The second source is missing” may ask to count references, find an independent origin or get another signature. Find the case that tells them apart before fixing the rule. Keep the discarded explanation and its reason. If nobody can settle it, write that it is a doubt.

## The pieces

- **Description:** what it achieves and when to use it, in the words the person would say, in the third person, because it goes into the system prompt. It is the only thing seen when choosing. Do not summarise the steps there: the agent would settle for the summary.
- **When not**, and what to use instead.
- **Criterion before recipe.** Explain the why; it lets the unforeseen be solved.
- **Steps** only where order matters.
- **When to stop** and what stays in the person's hands.
- **One good example.** Better than five weak ones.
- **Details in separate files**, with a line saying when to open them.
- **A script** for what must always come out the same.

Defined words are always used the same way. Every concept needed is explained inside or declared as a requirement.

## Pruning

For each line: which failure does it prevent? Remove those the model already follows. Prohibitions in capitals lose strength when they abound. More text costs on every use and does not always pay off.

## Test

| Case | What it checks |
|---|---|
| Request in other words | That it triggers |
| Neighbouring task | That it does not over-trigger |
| New hard case | That the criterion generalises |
| Applying the rule literally would be a mistake | That the reason was understood |
| The same information in prose | That the structure adds something |

Before publishing, check that each agent loads it: harnesses cut long descriptions, skip folders and read only part of a file, and each one does it differently. A score of the text helps too, read as advice: a rubric rewards headings that a short skill may not need.

Publish the result, also if it does not improve.
