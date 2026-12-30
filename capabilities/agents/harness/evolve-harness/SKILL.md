---
name: evolve-harness
description: "Moves an agent's harness from its current state to the one a new goal needs, with the least context, without touching the person's work and with a way back. Use it when the goal changes, when the context fills with methods no longer needed, or to improve a harness from what failed (evolve, adapt, self-improving, reconfigure)."
---

# Evolve the harness

A harness is what surrounds the model: methods it follows, tools, memory, limits. Each goal asks for a different one. Evolving is moving from the current to the needed one by changing as little as possible.

## Within a task

1. **Know where you are.** What is active, what the project imposes, which tools exist here, and what you cannot see. Its rules come before yours.
2. **Turn the intention into jobs.** One to four, each named as a specialist would. Add the finish line: something that can be observed. If the person's words allow two very different results, ask before going on.
3. **Compute the difference.** What stays, what enters, what leaves. Leaving matters as much as entering: say aloud which method stops applying.
4. **Fit it in the budget.** Load one method, the one of the first step. The rest wait as a name and a line. If two do not fit, one goes to a subagent with its own context.
5. **Keep the way back.** Save the previous state before moving.
6. **Work, and check at the end.** Instructions loaded long ago weigh less and less. Before finishing, read again what each method had to leave and show the evidence.

With the catalogue at hand, steps 1, 3, 4 and 5 are computed:

```bash
python3 tools/capabilities.py self
python3 tools/capabilities.py evolve "<intention>" --job "<job>" --job "<job>" --done-when "<observable>"
python3 tools/capabilities.py evolve --check
python3 tools/capabilities.py evolve --undo
```

If the choice of a job is a close call, it shows the alternatives. You understand the intention better than the search does: correct it.

## Between tasks

1. **Start from a failure that was seen**, next to the most similar case that went well. Look for the first decision that could have avoided it.
2. **Find out what failed.** The method was missing, it was not loaded, it was loaded and not followed, or it was followed and was wrong. Only the first and the last are fixed by changing methods.
3. **Try removing before adding.** If a rule is surplus, take it away and compare.
4. **One small change, with its prediction**: which cases should improve and which may break.
5. **Compare with the previous version** on cases not used to design the change. If the result is unclear, the previous one stays.
6. **A person promotes it.** Figures may lower or stop something. They never grant.

### Several candidates on the same task

When trying is cheap, run the unchanged harness more than once and two or three variants once each, in copies, and compare:

- **Judge what each run produced** against what was asked, not only how it went. A rule that was ignored, or a method never loaded, changed nothing.
- **A failure in every run of the unchanged harness is real**; one in a single run is noise, and a change aimed at it fits that sample.
- **One run per variant is weak evidence.** A change earns its place when a precise moment of a run shows it working.
- **The downside weighs as much as the upside.** A variant whose run delivered nothing is unsafe until shown otherwise.
- **Variants written by the same model share its biases:** their agreement is support, not independent proof.
- **Keeping the unchanged harness is a valid result.**

Write what each change did: helped, hurt, no effect, or **confounded** when several things changed at once or a single run is all there is. A lesson that rests only on confounded rows is a guess. Write the lesson as the shape of the situation where it applies and the operation on a named part of the harness: neither "be thorough" nor this task's facts. That a variant was chosen does not prove that any one of its changes helped.

## What never evolves by itself

Permissions, security controls, the tests that judge the change and the person's data. If the goal needs more authority, stop and ask for it.

## Signs of going wrong

- Every task adds a method and none leaves.
- The plan of the harness takes more than the work.
- It improves on the cases used to tune it and nowhere else.
- The agent says it went well and there is no proof.
