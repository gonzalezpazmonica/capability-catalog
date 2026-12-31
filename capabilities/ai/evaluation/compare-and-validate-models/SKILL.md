---
name: compare-and-validate-models
description: "Evaluates language or predictive models on one's own cases, controls contamination, cost, bias and robustness, and avoids choosing by a public leaderboard. Use it to choose a model, validate one before production or design a benchmark (model evaluation, LLM judge, drift)."
---

# Compare and validate models

A public leaderboard is good for ruling out. To choose, measure **your** task.

## 1. Define the use

Which decision it feeds, which error costs most, language, length, maximum time, budget, where the data may go. The last one rules out models before measuring.

## 2. Test set

- Between 50 and 200 real, recent, unpublished cases, with an answer or a criterion.
- Spread across usual, hard, trick and unanswerable.
- Keep a part unseen. Renew it: what is public ends up in training data.
- Test the set itself: does an empty or constant answer score? Do two people score alike?

## 3. Equal conditions

Same content, tools and budget. The right template for each model. Exact version, date, temperature, reasoning level and quantisation recorded. Several repetitions. A provider failure is counted separately.

## 4. Score

1. Code whenever possible: accuracy, tests, format.
2. People on a sample, without knowing which model it is.
3. A model as judge only after comparing it with people. Shuffle the order of answers: it prefers the first, the long one and its own family. It must not judge itself.

## 5. Look beyond the average

| Dimension | Question |
|---|---|
| Critical failure | Does it make the error you cannot afford? |
| Groups | Does it get worse in a language, group or format? |
| Robustness | Does it withstand typos, another order, malicious text? |
| Calibration | Does it know when it does not know? |
| Cost | Per **solved task**, not per token |
| Time | p50 and p95 under your load |

With 100 cases, a three-point difference is usually noise. Give intervals and compare case by case.

## 6. Predictive models

Split by time. Compare with a simple rule. Choose the measure by imbalance and cost of error. Check calibration and groups. Look for variables that will not exist at prediction time. Validate with data from elsewhere if it will be used there.

## 7. Decide and watch

Recommend by use: one may win at classifying and another at writing. Repeat the test when the version changes, even if the name stays. In production, a reviewed sample, change alarms and a way back.
