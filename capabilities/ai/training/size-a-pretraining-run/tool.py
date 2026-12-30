#!/usr/bin/env python3
"""Sizes the pretraining of a language model before any GPU is rented: parameters, tokens, data, compute, memory per
GPU, time, cost and energy, each from its formula and its source, without running anything.

The formulas, and where each one comes from, are in the README of this tool. The time is given at three utilisations
unless a measured one is given: measure yours in a short run, because it decides the rest."""
import argparse
import json
import math
import sys

# Compute-optimal parameters and tokens, Table 3 of Hoffmann et al. 2022 (Chinchilla), arXiv:2203.15556
CHINCHILLA = [(400e6, 8.0e9), (1e9, 20.2e9), (10e9, 205.1e9), (67e9, 1.5e12), (175e9, 3.7e12), (280e9, 5.9e12),
              (520e9, 11.0e12), (1e12, 21.2e12), (10e12, 216.2e12)]
# Bytes per parameter of the model states with mixed precision and Adam, Rajbhandari et al. 2020 (ZeRO), arXiv:1910.02054:
# 2 of 16-bit weights, 2 of gradients, 12 of 32-bit weights, momentum and variance. Each stage splits more among the GPUs.
STATES = {0: lambda n: 16, 1: lambda n: 4 + 12 / n, 2: lambda n: 2 + 14 / n, 3: lambda n: 16 / n}
# Bytes of activations per layer, over s*b*h, Korthikanti et al. 2022, arXiv:2205.05198 (16-bit, a standard block)
KEPT = {"none": lambda a, s, h: 34 + 5 * a * s / h, "selective": lambda a, s, h: 34, "full": lambda a, s, h: 2}


def tokens_per_parameter(n):
    """Chinchilla's ratio at n parameters, interpolated in logarithms; outside the table, the nearest end."""
    points = [(math.log(p), d / p) for p, d in CHINCHILLA]
    x = math.log(n)
    if x <= points[0][0]:
        return points[0][1], n < CHINCHILLA[0][0]
    if x >= points[-1][0]:
        return points[-1][1], n > CHINCHILLA[-1][0]
    for (x0, r0), (x1, r1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return r0 + (r1 - r0) * (x - x0) / (x1 - x0), False


def many(x, unit=""):
    for size, name in ((1e12, " T"), (1e9, " B"), (1e6, " M"), (1e3, " k")):
        if abs(x) >= size:
            return f"{x / size:.3g}{name}{unit}"
    return f"{x:.3g}{' ' + unit if unit else ''}"


def hours(seconds):
    return f"{seconds / 86400:.1f} days" if seconds >= 2 * 86400 else f"{seconds / 3600:.1f} h"


def model(a):
    """Parameters: all of them, the ones that multiply in the layers, and the embeddings."""
    if a.params:
        return {"total": a.params, "layers": None, "matmul": a.params, "embeddings": None, "ffn": None}
    w, heads = a.width, a.heads or max(1, a.width // 64)
    if w % heads:
        raise SystemExit(f"error: the width, {w}, does not divide among {heads} heads")
    kv = (a.kv_heads or heads) * (w // heads)
    ffn = a.ffn or (64 * math.ceil(8 * w / 3 / 64) if a.swiglu else 4 * w)
    attention, mlp = 2 * w * w + 2 * w * kv, (3 if a.swiglu else 2) * w * ffn
    layer = attention + mlp + 2 * w  # and its two norms; biases are left out
    embeddings = a.vocab * w + (a.context * w if a.learned_positions else 0)
    head = 0 if a.tied else a.vocab * w
    return {"total": a.layers * layer + embeddings + head + w, "layers": a.layers * layer, "embeddings": embeddings + head,
            "matmul": a.layers * (attention + mlp) + a.vocab * w, "ffn": ffn, "heads": heads}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add = parser.add_argument
    add("--layers", type=int, help="transformer layers")
    add("--width", type=int, help="model width, d_model")
    add("--heads", type=int, help="attention heads (width / 64)")
    add("--kv-heads", type=int, help="key and value heads, if fewer than the heads (grouped-query attention)")
    add("--ffn", type=int, help="inner width of the MLP (4 x width; with --swiglu, 8/3 x width rounded up to 64)")
    add("--swiglu", action="store_true", help="the MLP has three matrices, as in SwiGLU")
    add("--vocab", type=int, default=50304, help="vocabulary size (50304)")
    add("--context", type=int, default=2048, help="sequence length in tokens (2048)")
    add("--learned-positions", action="store_true", help="a learned position embedding, as in GPT-2")
    add("--untied", dest="tied", action="store_false", help="the output layer does not share the input embedding")
    add("--params", type=float, help="instead of the architecture, the number of parameters; memory of activations is then not computed")
    add("--tokens", type=float, help="training tokens (Chinchilla's compute-optimal number for the size)")
    add("--per-param", type=float, help="training tokens per parameter, instead of --tokens")
    add("--unique", type=float, help="unique tokens of data there are, to know how many times they repeat")
    add("--gpus", type=int, default=1, help="GPUs (1)")
    add("--peak", type=float, help="dense 16-bit peak of one GPU in TFLOP/s, from its data sheet")
    add("--mfu", type=float, help="model FLOPs utilisation measured, 0 to 1")
    add("--throughput", type=float, help="tokens per second per GPU measured in a short run; it decides the time")
    add("--memory", type=float, help="memory of one GPU in GB")
    add("--micro-batch", type=int, default=1, help="sequences per GPU at a time (1)")
    add("--zero", type=int, choices=(0, 1, 2, 3), default=0, help="ZeRO stage, or FSDP: 0 none, 3 everything split (0)")
    add("--recompute", choices=tuple(KEPT), default="selective", help="activations kept: none, selective (of the attention core) or full (selective)")
    add("--price", type=float, help="price of one GPU-hour")
    add("--power", type=float, help="watts per GPU, its share of the machine and of the cooling included")
    add("--json", action="store_true", help="everything as JSON")
    a = parser.parse_args()
    if not a.params and not (a.layers and a.width):
        parser.error("give --layers and --width, or --params")
    if a.tokens and a.per_param:
        parser.error("--tokens or --per-param, not both")
    if a.mfu is not None and not 0 < a.mfu <= 1:
        parser.error("--mfu goes from 0 to 1, as 0.4")

    m = model(a)
    n = m["total"]
    ratio, outside = tokens_per_parameter(n)
    tokens = a.tokens or (a.per_param or ratio) * n
    per_token = 6 * m["matmul"] + (12 * a.layers * a.context * a.width if a.layers else 0)
    flops = tokens * per_token
    out = {"parameters": round(n), "tokens": round(tokens), "tokens_per_parameter": round(tokens / n, 1), "flops": flops}
    lines = []
    if m["layers"]:
        lines.append(f"model: {many(n)} parameters, {many(m['layers'])} in {a.layers} layers and {many(m['embeddings'])} of embeddings"
                     f"{'' if a.tied else ' and output'}; MLP of {m['ffn']}{', SwiGLU' if a.swiglu else ''}, {m['heads']} heads"
                     f"{f', {a.kv_heads} for keys and values' if a.kv_heads else ''}")
    else:
        lines.append(f"model: {many(n)} parameters")
    source = "given" if a.tokens else f"{a.per_param:g} per parameter" if a.per_param else \
        f"Chinchilla's compute-optimal point, {ratio:.1f} per parameter{' (beyond its table, its nearest end)' if outside else ''}"
    lines.append(f"tokens: {many(tokens)}, {source}")
    if a.unique:
        epochs = tokens / a.unique
        verdict = ("about as good as new data" if epochs <= 4 else "it still helps, less each time" if epochs <= 16
                   else "it hardly helps any more: more data, or a smaller model")
        lines.append(f"data: {many(a.unique)} unique tokens, seen {epochs:.1f} times: {verdict} (Muennighoff et al. 2023)")
        out.update(epochs=round(epochs, 2))
    attention = tokens * 12 * a.layers * a.context * a.width if a.layers else 0
    lines.append(f"compute: {flops:.2e} FLOPs" + (f", {100 * attention / flops:.0f} % of them in attention" if attention else ""))

    fits = True
    if m["layers"]:
        states = n * STATES[a.zero](a.gpus) / 1e9
        kept = KEPT[a.recompute](m["heads"], a.context, a.width)
        acts = (kept * a.context * a.micro_batch * a.width * a.layers + 4 * a.context * a.micro_batch * a.vocab) / 1e9
        total = states + acts
        fits = not a.memory or total <= a.memory
        standard = not (a.swiglu or a.kv_heads or m["ffn"] != 4 * a.width)
        lines.append(f"memory per GPU: {total:.1f} GB{f' of {a.memory:g}' if a.memory else ''}, {states:.1f} of weights, gradients and optimizer"
                     f" (ZeRO {a.zero}, {a.gpus} GPU{'s' if a.gpus > 1 else ''}) and {acts:.1f} of activations (micro-batch {a.micro_batch},"
                     f" recomputation {a.recompute}{'' if standard else ', as for a standard block: this one differs'})"
                     + ("" if fits else ": it does not fit. A smaller micro-batch, more recomputation or a higher ZeRO stage"))
        out.update(memory_gb=round(total, 2), states_gb=round(states, 2), activations_gb=round(acts, 2), fits=fits)

    def priced(seconds):
        gpu_hours = seconds * a.gpus / 3600
        bits = [f"{gpu_hours:,.0f} GPU-hours"]
        if a.price:
            bits.append(f"{gpu_hours * a.price:,.0f} at {a.price:g} per GPU-hour")
        if a.power:
            bits.append(f"{gpu_hours * a.power / 1000:,.0f} kWh")
        return gpu_hours, ", ".join(bits)
    if a.throughput or (a.peak and a.mfu):
        seconds = tokens / (a.throughput * a.gpus) if a.throughput else flops / (a.gpus * a.peak * 1e12 * a.mfu)
        used = flops / seconds / a.gpus / 1e12
        gpu_hours, bill = priced(seconds)
        how = f"measured {a.throughput:,.0f} tokens/s per GPU" if a.throughput else f"MFU {100 * a.mfu:.0f} %"
        lines.append(f"time: {hours(seconds)} on {a.gpus} GPU{'s' if a.gpus > 1 else ''}, {how}"
                     + (f", that is {used:.0f} TFLOP/s each, {100 * used / a.peak:.0f} % of its peak" if a.peak and a.throughput else ""))
        lines.append(f"cost: {bill}")
        out.update(seconds=round(seconds), gpu_hours=round(gpu_hours, 1))
    elif a.peak:
        spans = []
        for mfu in (0.5, 0.4, 0.3):
            seconds = flops / (a.gpus * a.peak * 1e12 * mfu)
            spans.append(f"{hours(seconds)} at {100 * mfu:.0f} %")
            out[f"seconds_at_{int(100 * mfu)}"] = round(seconds)
        lines.append(f"time on {a.gpus} GPU{'s' if a.gpus > 1 else ''}: {', '.join(spans)} of MFU. Measure it in a short run and give --throughput")
        lines.append(f"cost at 40 %: {priced(flops / (a.gpus * a.peak * 1e12 * 0.4))[1]}")
    else:
        lines.append("time: give --peak, from the data sheet of the GPU, and --throughput once measured")
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        print("\n".join(lines))
    sys.exit(0 if fits else 1)


if __name__ == "__main__":
    main()
