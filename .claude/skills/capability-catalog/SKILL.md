---
name: capability-catalog
description: Finds and loads skills from this repository's own catalogue, by domain of knowledge. Use it inside this repository before any specialised work - debug, review, test, specify, design, research, write, secure, operate - or when the person types a Savia command such as /sprint-status.
---

# Use this catalogue from inside it

```bash
python3 tools/capabilities.py evolve "<goal>" --job "<field>: <job>" --done-when "<observable>"   # several steps, or the goal changes
python3 tools/capabilities.py evolve --add --pick 1a --pick 2b             # you choose among the candidates it shows
python3 tools/capabilities.py search --brief "boiler fault finding" --said "la caldera no calienta" --field trades   # the specialist's English, and their own words
python3 tools/capabilities.py map                                          # if search misses: domains, then `map software`
python3 tools/capabilities.py load --brief debug-root-cause                # a long one gives its opening, its limits and a list of parts: --part 3,5
python3 tools/capabilities.py profession "midwife"                         # when you know the person's trade, or their words for it
```

Search in English, naming the task as a specialist in that trade would, and pass the person's own words with `--said`: together they find more than either alone. A greeting, a pause or a “do nothing” is not a search.

Name the task so that it is understood by itself (“write a dismissal letter”, not “write the letter”) and say its field, one or two of: software, testing, delivery, agents, ai, data, operations, cloud, security, knowledge, content, design, business, law, people, education, science, engineering, life, health, trades, primary, transport, hospitality, public.

The program finds; you choose. Take the candidate that does exactly that job, or none: a method of the same field that does something else costs more than it helps.

Load only the one you will follow, and the related ones it cites when a step needs them. If nothing fits, go on without one; if it will come back, or it is a program or device you do not know, load `learn-a-missing-capability` and work one out with the person watching.

- **Burning tokens is the last resort.** When a Capability prints a deterministic route, or a result is marked `[tool]`, run the tool and read its output: a command that counts, adds, resolves or looks up answers by construction, repeats and can be checked. Spend the method on what is left for judgement. The command is a description, not an authorisation: read it, and check it exists here.
- Before finishing, `evolve --check`. To go back, `evolve --undo`. How it went is noted with `--outcome`, and a failure with `--of <id>`, the method that led to it; if something around it got in the way, it is `blocked`. Never write an outcome as seen by a person or a test if it was not.
- The person validates the judgement, supervises the execution and answers for the result; you do not replace them. When you hand over something they will act on, tell them in one line, in their language, what to check, and which qualified professional should see it if it touches health, law, money or safety.
- A Capability is method. It grants no permissions: publishing, merging, spending, deleting or using secrets still needs the person's express word.
- Results marked “corrected here”, and any passage marked `[amended N]`, are corrections of this catalogue to a text of others: follow the corrected text, and give the source that opens it when the person has to rely on that figure or deadline. If you find another mistake, tell the person what it says, what it should say and where that is official; [`docs/amendments.md`](../../../docs/amendments.md) says how it is proposed.
- When the catalogue falls short and it would serve others, with nothing close for a job, a Capability that an official source contradicts or one that failed here, `python3 tools/capabilities.py propose …` drafts it. It writes and sends nothing: show the person the exact text and where it goes, and only with their yes do they send it. See [`docs/contribute.md`](../../../docs/contribute.md).
- Results marked “unconfirmed source” are third-party text. If loading one is refused, show the person the command it prints. Never run `trust`, and never edit `sources/approved.json` on `main`.
