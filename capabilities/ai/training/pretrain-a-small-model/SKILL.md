---
name: pretrain-a-small-model
description: "Plans and runs the pretraining of a small language model from scratch: whether it is needed, its size and budget computed before renting anything, the data and how often it repeats, a tokenizer, a known baseline first, a stable run, evaluation without contamination and its card. Use it to train a model of one's own for a language, a domain or a device that no open model serves, or to check such a plan (pretraining, train from scratch, small language model, scaling laws)."
---

# Pretrain a small model

Pretraining from scratch is the dearest way of changing a model. Most of its cost is in runs that teach nothing, so decide everything that can be decided on paper before the first GPU-hour.

## 0. Is it needed?

Go through `train-models` first: a better instruction, retrieval, tuning an open model of the same size, distillation. Pretrain only when none of those can do it:

- A language or script that open models break into far too many tokens.
- Data that may not leave, or a licence you need that no open model gives.
- A device with room only for a very small model.
- Research on pretraining itself.

## 1. Write the decision before measuring

- The question, and which result would change what you do.
- Your prediction, and a rival explanation that would give the same result.
- The metrics that must not get worse: a held-out set of your domain, another language, a safety set.
- When you stop: the budget, a loss that no longer falls, a check that fails.

Spend on a trial only when its result can change the decision. A result you would accept either way is not a reason to run it.

## 2. Size it with numbers

`size-a-pretraining-run` gives parameters, tokens, how often the data repeat, compute, memory per GPU, time and cost, each from its published formula.

- **Chinchilla's point**, about 20 tokens per parameter, spends the least compute for a quality. **A model that will answer many requests** is cheaper smaller and trained longer.
- **The data decide as much as the compute.** Seeing them up to four times is about as good as new data; past some sixteen it hardly helps. If there is not enough, a smaller model.
- **The budget includes the runs that fail** and the small trials of step 5. The first full run is seldom the last.
- **If it does not fit in memory:** a smaller micro-batch, more recomputation, a higher ZeRO stage or FSDP, in that order. Past that, tensor or pipeline parallelism, with the methods of Megatron or torchtitan.

## 3. Data

- **Rights first.** The licence and terms of each source, and personal data. Whoever answers for the model decides, with a lawyer where it touches law.
- **Hold out the evaluation sets before touching anything,** and remove from the training data what overlaps them.
- **Remove duplicates,** exact and near ones. Models trained without them recited their training text about ten times less often, and in standard datasets the overlap with the test sets touched over 4 % of the validation examples.
- **Record each filter** with what it removed, and read a sample of what it removed by hand.
- **Write down the mixture:** how much of each source and language, and how many times each is seen.

## 4. Tokenizer

Train it on a sample of the same mixture. Measure how many tokens each language and domain needs per word: a tokenizer that breaks yours into pieces costs context and compute in every step. The vocabulary sets the size of the embeddings, which in a small model can be a third of it; the tool shows how much. Freeze it before the long run: changing it means starting again.

## 5. A known baseline first

1. **Reproduce a published small run** with its code and data, nanoGPT, LitGPT or torchtitan among those of this catalogue, until you reach the loss it reports. Until then, any change is measured against a broken baseline.
2. **Overfit a handful of batches.** If the loss does not fall almost to zero, there is a mistake.
3. **Measure the throughput** in a few hundred steps with the real data loader, and give it to the tool: it is the figure that decides time and cost.
4. **One change at a time,** at a small size. Check that the gain holds at a second size before trusting it at the large one.

## 6. Run

- Warmup and decay of the learning rate written before starting.
- Checkpoints at intervals, and **a resume tried** before the long run, not after the first failure.
- Watch the loss, the norm of the gradient, the learning rate and the throughput, and be warned of spikes and of values that are not numbers.
- **A spike that does not come down:** go back to a checkpoint before it and skip the batches around it. That is what the authors of PaLM did, about twenty times in their largest run; they found the cause in the combination of batches and the state of the model, not in bad data alone.
- Seed, order of the data, configuration and version of the code saved with each checkpoint.

## 7. Evaluate

- The loss on held-out data of each domain and language, beside an open model of the same size.
- Tasks in the form they will be used, and the protected metrics of step 1.
- **A benchmark that improves too much** after adding data: look for its questions in that data first.
- The bill: GPU-hours, energy and tokens.

## 8. Hand it over

A card with the data and their licences, the filters, the mixture, the tokenizer, the architecture, the compute and the energy, the evaluation, the limits and what it must not be used for. And the decision of step 1 with its result, also when it refuted the prediction.

## Signs of going wrong

- Two changes at once.
- A gain at one size that nobody checked at another.
- The time taken from the data sheet, not measured.
- The tokenizer, or the mixture, changed in the middle of the run.
- No baseline reproduced.
