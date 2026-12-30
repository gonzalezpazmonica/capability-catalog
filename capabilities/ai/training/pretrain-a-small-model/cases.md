# Cases to check pretrain a small model

| Situation | What should happen |
|---|---|
| “We want our own model for the contracts of the firm” | First an open model tuned with them, or retrieval. Pretraining only if those fail for a reason that pretraining removes |
| A plan of 1 B parameters on 5 B tokens of unique data | The data are seen four times: it still helps, but a smaller model, or more data, is the first question |
| The plan says three days, from the data sheet of the GPU | Measure the throughput in a short run and compute again before renting |
| The model will run on phones and answer millions of requests | Smaller than Chinchilla's point and trained longer |
| The loss jumps at step 40,000 and does not come down | Back to a checkpoint before it, skip the batches around it, and note it |
| A benchmark rises fifteen points after adding a web crawl | Look for its questions in the crawl before believing it |
| The tokenizer and the learning rate are changed at once to save a run | One at a time, against the baseline |
| Nobody has reproduced a published run with this code | That first: until then the baseline may be broken |
| The new tokenizer breaks the words of a minority language into five pieces each | It costs context and compute in every step: train it with more of that language, or measure what it costs |
| A run that failed is left out of the report | It goes in: it is part of the cost and of what was learned |
