# How it evolves

The catalogue lives next to the model you already use. When your goal changes, it changes what the model has around it: which method it follows, which one it drops, what it must check at the end.

```text
what you want -> jobs (the model) -> self + search + budget (computed) -> new state -> work -> check -> experience
                                                                             \-> undo
```

## The cycle

| Step | Command | Who does it |
|---|---|---|
| Know where it is | `self` | Program |
| Turn the goal into one to four jobs and a finish line | `--job "field: job"`, `--done-when`; with a single job, `--said` with the person's own words | The model, which understands it better |
| Find the candidates, settle the certain ones and compare with what is active | `evolve` | Program |
| Choose among the candidates, or none | `evolve --add --pick 1a --pick 2c` | The model, which understands the task |
| Work | `load --brief` | The model, with its own tools and permissions |
| Check before finishing | `evolve --check` | The model shows the evidence |
| Go back | `evolve --undo` | Anyone. The last 20 states are kept |
| Note how it went, one by one if they differ | `evolve --outcome fail --of <id> --witness test` | Whoever saw it |

`evolve --plan` shows the change without making it.

## Why it is like this

**The program finds and the model chooses.** Until December 2026 the program did both. Looking for where the right method was lost, layer by layer, over 115 jobs: it was among the first three in 101, and it ended up active in 73. Two thirds of the losses were in the last decision, taken by the part that understands least: an encoder of 4 MB. The catalogue already said so in [`route-capabilities`](../capabilities/agents/skills/route-capabilities/SKILL.md): a program searches, and whoever reads the task chooses between two and four, or none.

**It decides alone only when it is certain.** Two signals that do not look at each other, the words and the meaning, have to put the same one first and well ahead of the next. On 30 December 2026, over the 759 labelled queries of [`tests/data/queries.json`](../tests/data/queries.json), it decided alone in 223 and was right in 200: 90 in 100, and the 95 % interval starts at 85. In the 243 that were neither used to tune search nor written with its routes in view, it was right in 63 of 66. It fails most with the intents of Savia, 23 of 40: in 9 of those misses it chose a method written here where the label asks for one of Savia's. The rest of the time the first one was right in 319 of 536, and a right one was in sight in 441. `python tests/measure_evolve.py` repeats the count group by group in about five minutes, and `--misses` lists what it decided alone and wrong. The build keeps a floor on the 55 jobs of [`tests/data/goals.json`](../tests/data/goals.json), where it decides alone in 12, all of them right: too few to say more. An earlier figure, over 493 requests, could not be repeated from the repository, as TheBoomerDev pointed out. The rule comes from [`calibrate-and-defer`](../capabilities/agents/evaluation/calibrate-and-defer/SKILL.md): agreement between independent origins is worth more than the confidence something declares about itself.

**The model names the field.** A method for a brake disc was behind one for Markdown links, because search did not look at the map. Working out the field with the same encoder added nothing: it repeats what the encoder already said. When the model names it, one or two of the 25 domains, the first one found is right in 76 of 100 of the jobs in the repository instead of 67.

**A method and its tool take one place.** The line of the method names the tool, and the place left goes to another candidate.

**A line per candidate is cheap.** It costs about 40 tokens; a method that does not serve, about a thousand, and it also misleads.

**A long method is read by parts.** 576 of the methods take more than 6,000 tokens, 7,847 in the middle one. The first load gives the opening, the sections that limit it (when not to use it, what never to do) and a line for each part: 638 tokens in the middle one, 1,442 or less in nine of ten. Whoever follows it asks for the parts it needs. No text is left out in silence: what limits and does not fit is marked to be read before acting. Whether agents choose the right parts has not been measured.

**Few things at a time.** Up to four jobs and 6,000 tokens of method. The budget is a limit: a method that does not fit waits, and the plan says with which `--budget` it would enter. `--add` keeps the one already agreed.

**Nothing worse takes the place of the right one.** If its source is unconfirmed or it has failed here before, the line says so, and nothing replaces it in silence.

**What is pending is not forgotten.** What did not fit, what waits for its source and what nobody serves stay in the state. `--check` lists them as not done, along with the conditions under which each method stops and asks a person. They leave when they are served, or with `--add --without "<the job>"`.

**What is withdrawn does not come back.** If a method is withdrawn, `--undo` does not restore it and `--check` asks to leave it.

**A method is more than its text.** The state keeps which edition was read: the digest of its text, that of the files it brings (programs, tables, templates) and that of its terms (limits, requirements, licence). If one of the three changes, `--check` says which one and asks to load it again. What does not reach whoever follows it, such as its search words, makes no new edition.

**Always with a way back.** In [another study](https://arxiv.org/abs/2604.25850), only 11.8 % of the regressions the agent predicted were right. It is safer to undo than to trust the forecast.

**Experience lowers and never grants.** After three verified failures, without successes that offset them, a method no longer enters alone, and its line says it. Successes give no permission and no preference. The word of the agent about its own work does not count. The idea comes from Savia: learning proposes, a person decides.

**A failure is of whoever failed.** With several methods loaded, it has to be named with `--of`: the one that found the right page is not to blame for the build. What a permission, the network or a missing program did not let happen is `blocked`: nothing is noted until it can be tried. Each outcome counts once, also if the work goes on with `--add`.

**And of the edition that was read.** When a method changes, its old failures are a precedent and not a verdict. They stay in sight until the new edition works once, so that another number does not clean the record.

**What matters is that it is followed.** In [a study with several models](https://arxiv.org/abs/2605.30621), which one updated the harness mattered little: at most 3.1 points. What did matter was that the model loaded the method and kept following it. That is why `self` says what is active and was never loaded, and `--check` repeats at the end everything each method had to leave and what it must never do. For a method of others it names the headings where the text says how the result is checked: 39 of every 100 have one.

**The graph does not choose here either.** Taking into account the relations between jobs was tried with 55 jobs from 20 goals: 42 right at best, against 39 without it. Too little to justify it, with [so few cases](../tests/data/goals.json). Showing the alternatives when it is not sure does help.

## Your work is safe

- `evolve` and `self` write only in `~/.capability-catalog/evolution`. A single function lets them write, and it refuses any other path, links included.
- From the project they read the names of the first level, the names of the installed skills (also those of your user) and the state of Git. They do not open your files.
- A test compares a whole project before and after the complete cycle: contents, permissions and dates.
- The goals you write stay in that folder, readable only by your user. `evolve --forget project`, `experience`, `gaps` or `all` deletes them.

This covers what the catalogue does. What the model does while it works depends on your harness and its permissions.

## It knows itself

[`map/self.json`](../map/self.json) declares its organs, what each one uses and writes, and what it promises. The build compares it with the code: every module and command must belong to an organ, every dependency must be declared, and every promise needs a test. The result is [its portrait](self.md). The first time it ran, it found a dependency nobody had declared.

It also says what it does not know: your model, how full the context is, your permissions, or whether the model follows what it loads.

## How the catalogue itself grows

When a job finds nothing close, or only a weak match, `evolve` offers `learn-a-missing-capability`, with which the agent works one out: neighbours, research, simulation, trial and questions to whoever supervises. The result is a draft in the project of that person.

`evolve --gaps` lists the jobs nobody served on your machine. It is the raw material for new routes and Capabilities. It does not leave your machine, and nothing enters the catalogue without a pull request that a person merges.

## What was measured

The hypothesis, the measure, the threshold and the cost allowed were written and sealed before programming. An agent that did not see the catalogue wrote 60 jobs for 20 professions drawn by lot. Another one, playing the host, chose among the candidates. A third one judged every method without knowing where it came from; when it saw 60 of them again, it gave the same grade to 55. The jobs, their field and the grades are in [`tests/data/jobs.json`](../tests/data/jobs.json).

| 60 new jobs | Before | The model chooses | It also names the field |
|---|---:|---:|---:|
| Right method | 9 | 22 | 23 |
| Partial help | 10 | 7 | 7 |
| Wrong method | 10 | 0 | 0 |
| None | 31 | 31 | 30 |
| A right one was in sight | | 22 | 23 |
| Tokens per goal, plan and methods | 2,699 | 2,409 | 2,366 |

- “Before” leaves ten more jobs waiting for a person to confirm the source. Counting them, it has 12 right and 12 wrong.
- The tokens are with the budget of 6,000. Five of the methods chosen do not fit in it and wait: 18 of the 23 enter.
- The model takes every right one there is in sight. In 37 of the 60 there was none among the four, and that is now the limit: what the catalogue holds, not how it chooses. Those 37 have since been looked for and, where nobody had published them, written ([how](selection.md#what-was-examined)). Measuring again over the same jobs would only show that the shopping list was bought, so the table stays as it was.
- The table is of that day. With two thousand more Capabilities, on 28 December 2026, 21 of those 23 were still in sight. One of the other two now shows a method that seems to cover it, but nobody has judged it. Since the search knows [how people ask for each job](professions.md#how-people-ask-for-it) they are 21 or 22, as other methods come in.
- The third column was measured over the same 60 jobs, once the first result was known. It is weaker evidence than the second.
- The host and the judge are models of the same family. A person may grade differently.

## Not yet

- It has not been measured with real agents: whether they call `evolve` when they should and finish better work. That is the test that matters. A [pilot on the catalogue as a whole](trials/2026-12-28/) showed that the tasks chosen were too easy to tell.
- Two sessions in the same project share the state. An MCP server started elsewhere serves a project when `evolve` names it. The server does not remember it, so what is loaded next has to name it too, and `evolve` says how.
- An agent could write a failure or a success as seen by a test. The worst it achieves is changing the order of the candidates, and `--forget experience` undoes it.
- It does not adjust the rest of the harness: tools, model or memory. It says what is missing and leaves it to you.
