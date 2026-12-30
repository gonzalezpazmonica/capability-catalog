# Size the pretraining of a language model

Works out, before any GPU is rented, what pretraining a language model from scratch asks for: parameters, tokens, how many times the data repeat, compute, memory per GPU, time, cost and energy. Each figure comes from a published formula, named below, and nothing runs. Use it to decide whether a model fits the budget and the machines, to choose its size, or to check a plan someone gives you (pretraining budget, scaling laws, compute-optimal, GPU memory, ZeRO, FSDP).

```bash
python3 tool.py --layers N --width D [--heads H] [--kv-heads K] [--ffn F] [--swiglu] [--vocab V] [--context S] [--learned-positions] [--untied]
                [--params N] [--tokens T | --per-param R] [--unique U]
                [--gpus G] [--peak TFLOPS] [--mfu M | --throughput TOKENS_PER_S] [--memory GB] [--micro-batch B] [--zero 0-3] [--recompute none|selective|full]
                [--price P] [--power W] [--json]
```

The architecture of GPT-2 small on eight A100 of 40 GB, `python3 tool.py --layers 12 --width 768 --context 1024 --learned-positions --unique 2e9 --gpus 8 --peak 312 --memory 40 --micro-batch 16 --price 1.5`, prints:

```text
model: 124 M parameters, 85 M in 12 layers and 39.4 M of embeddings; MLP of 3072, 12 heads
tokens: 2.49 B, Chinchilla's compute-optimal point, 20.0 per parameter (beyond its table, its nearest end)
data: 2 B unique tokens, seen 1.2 times: about as good as new data (Muennighoff et al. 2023)
compute: 2.13e+18 FLOPs, 13 % of them in attention
memory per GPU: 10.4 GB of 40, 2.0 of weights, gradients and optimizer (ZeRO 0, 8 GPUs) and 8.4 of activations (micro-batch 16, recomputation selective)
time on 8 GPUs: 0.5 h at 50 %, 0.6 h at 40 %, 0.8 h at 30 % of MFU. Measure it in a short run and give --throughput
cost at 40 %: 5 GPU-hours, 7 at 1.5 per GPU-hour
```

It exits with 1 when the plan does not fit in the memory given.

## Where each figure comes from

| Figure | Formula | Source |
|---|---|---|
| Parameters | per layer, attention 2·d² + 2·d·d_kv and an MLP of 2·d·f (3·d·f with SwiGLU), plus two norms; embeddings V·d, and another V·d if the output is not tied. Biases are left out | The architecture itself. GPT-2 small comes out at 124 M, as nanoGPT counts it |
| Tokens | Chinchilla's compute-optimal ratio for the size, from 20 to 21.6 tokens per parameter, interpolated between the rows of its Table 3 | [Hoffmann et al. 2022](https://arxiv.org/abs/2203.15556) |
| Repetition | up to 4 epochs is about as good as new data; returns fall up to some 16; beyond, hardly anything | [Muennighoff et al. 2023](https://arxiv.org/abs/2305.16264) |
| Compute | 6 FLOPs per parameter that multiplies and per token, the output layer included, plus 12·layers·sequence·width for attention, counted in full | [Kaplan et al. 2020](https://arxiv.org/abs/2001.08361), [Korthikanti et al. 2022](https://arxiv.org/abs/2205.05198), as nanoGPT computes its MFU |
| Weights, gradients and optimizer | 16 bytes per parameter with mixed precision and Adam; ZeRO 1, 2 and 3 split 12, 14 and 16 of them among the GPUs | [Rajbhandari et al. 2020](https://arxiv.org/abs/1910.02054) |
| Activations | per layer s·b·h·(34 + 5·a·s/h) bytes; 34 when the attention core is recomputed; 2 when everything is; and 4·s·b·V for the logits, in 32 bits | [Korthikanti et al. 2022](https://arxiv.org/abs/2205.05198) |
| Time | compute ÷ (GPUs × peak × MFU), or tokens ÷ the throughput measured | MFU as Korthikanti et al. define it |

With `--params` instead of the architecture, compute is 6·N·D, and for 400 M and 1 B parameters it gives the 1.92e19 and 1.21e20 FLOPs of Chinchilla's Table 3.

## Keep in mind

- **Measure the throughput.** The utilisation decides the time and the cost, and no table gives yours: run a few hundred steps with the real data loader and give `--throughput`. The published records are of large runs tuned by their authors, some 55 % on A100. As a check, nanoGPT reproduces GPT-2 small with 295 B tokens in about four to five days on eight A100: the tool reads that as 23 to 29 %.
- **The compute-optimal point is not the cheapest to use.** It spends the least compute for a quality. A model that will answer many requests is cheaper smaller and trained on more tokens: [Sardana et al. 2023](https://arxiv.org/abs/2401.00448) saw quality still rising at 10,000 tokens per parameter. Give `--per-param` for those plans.
- **The activations are those of a standard block** with a 4× MLP and full heads, in 16 bits. With SwiGLU, grouped-query attention or another width of MLP the tool says so, and the real figure differs. The framework, its buffers and the fragmentation of memory take more: leave room.
- **Not for:** tensor or pipeline parallelism, mixtures of experts, or what serving the model costs. For those, the methods of Megatron, torchtitan or NeMo in this catalogue.
- `--peak` is the dense 16-bit figure of the data sheet of the GPU, without sparsity: A100, 312 TFLOP/s.
- It only computes and uses no network. `python3 tool.py --help` lists its options.
