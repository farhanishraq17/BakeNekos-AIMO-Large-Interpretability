"""Tune vLLM's Triton fused-MoE kernel for the panel models' expert shapes on grn030's H200s.

vLLM 0.30 ships no H200 config for the shapes the panel uses one card per pipeline stage
(E=512,N=1024 for Qwen3.5-397B; E=256,N=2048 for DeepSeek-R1-0528 and GLM-5.1) or for Kimi-K2 at
tensor parallel 8 (E=384,N=256), so it falls back to a default that pads every expert's one or two
decode tokens to 64-row tiles once a batch passes 64 tokens. On cards capped at 200 W, wasted
tensor work is lost clock speed. A tile shape changes no result the instructions fix (prompts,
seeds, sampling, precision); it only changes how the same FP8 GEMMs are blocked.

    CUDA_VISIBLE_DEVICES=2 python tune_moe.py compare --E 512 --N 1024 --K 4096 --topk 10
    CUDA_VISIBLE_DEVICES=2 python tune_moe.py tune --E 512 --N 1024 --K 4096 --topk 10 --out DIR

Writes DIR/E=..,N=..,device_name=NVIDIA_H200,dtype=fp8_w8a8,block_shape=[128,128].json, the file
VLLM_TUNED_CONFIG_FOLDER points the servers at.
"""

from __future__ import annotations

import argparse
import itertools
import json
import time
from pathlib import Path

import torch
import triton

from vllm.model_executor.layers.fused_moe import fused_experts, override_config
from vllm.model_executor.layers.fused_moe.config import fp8_w8a8_moe_quant_config
from vllm.model_executor.layers.fused_moe.fused_moe import get_config_file_name, get_default_config

BLOCK = [128, 128]
REF, SHORT, ROUNDS = 16, 6, 5
MS = [1, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 1024, 1536, 2048, 3072, 4096, 8192]


def make(E: int, N: int, K: int, M: int, topk: int):
    fp8 = torch.float8_e4m3fn
    w1 = (torch.randn(E, 2 * N, K, device="cuda") / 16).to(fp8)
    w2 = (torch.randn(E, K, N, device="cuda") / 16).to(fp8)
    s1 = torch.rand(E, 2 * N // BLOCK[0], K // BLOCK[1], device="cuda") * 0.01
    s2 = torch.rand(E, K // BLOCK[0], N // BLOCK[1], device="cuda") * 0.01
    qc = fp8_w8a8_moe_quant_config(w1_scale=s1, w2_scale=s2, block_shape=BLOCK)
    return w1, w2, qc


def inputs(E: int, K: int, M: int, topk: int):
    x = torch.randn(M, K, device="cuda", dtype=torch.bfloat16)
    ids = torch.rand(M, E, device="cuda").topk(topk, dim=1).indices.to(torch.int32)   # balanced routing
    w = torch.softmax(torch.randn(M, topk, device="cuda"), dim=1)
    return x, w, ids


def timed(fn, iters: int = 10) -> float:
    for _ in range(3):
        fn()
    torch.cuda.synchronize()
    best = float("inf")
    for _ in range(3):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        a.record()
        for _ in range(iters):
            fn()
        b.record()
        torch.cuda.synchronize()
        best = min(best, a.elapsed_time(b) / iters)
    return best * 1000  # us


def run(w1, w2, qc, x, w, ids, cfg) -> float:
    with override_config(cfg):
        return timed(lambda: fused_experts(x, w1, w2, w, ids, quant_config=qc))


def space(M: int):
    bms = [16, 32, 64] if M <= 512 else [32, 64, 128]
    for bm, bn, bk, g, nw, ns in itertools.product(bms, [32, 64, 128], [64, 128], [1, 16, 32], [4, 8], [2, 3, 4, 5]):
        if nw == 8 and bm == 16 and bn <= 64:
            continue
        yield {"BLOCK_SIZE_M": bm, "BLOCK_SIZE_N": bn, "BLOCK_SIZE_K": bk, "GROUP_SIZE_M": g,
               "num_warps": nw, "num_stages": ns}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["compare", "tune"])
    ap.add_argument("--E", type=int, required=True)
    ap.add_argument("--N", type=int, required=True)
    ap.add_argument("--K", type=int, required=True)
    ap.add_argument("--topk", type=int, required=True)
    ap.add_argument("--ms", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ms = [int(m) for m in a.ms.split(",")] if a.ms else MS
    w1, w2, qc = make(a.E, a.N, a.K, max(ms), a.topk)
    name = get_config_file_name(a.E, a.N, "fp8_w8a8", BLOCK)
    best_cfgs, t0 = {}, time.time()
    for M in ms:
        x, w, ids = inputs(a.E, a.K, M, a.topk)
        default = get_default_config(M, a.E, a.N, a.K, a.topk, "fp8_w8a8", BLOCK)
        d_us = run(w1, w2, qc, x, w, ids, default)
        if a.mode == "compare":
            small = dict(default, BLOCK_SIZE_M=16, GROUP_SIZE_M=1)
            print(f"M={M:5d} default {d_us:9.1f} us  {default}\n        bm16    {run(w1, w2, qc, x, w, ids, small):9.1f} us", flush=True)
            continue
        # GPU 2 runs at 93 C with hardware slowdown, so its clocks drift down during a sweep and a
        # config timed late looks slower than the default timed first. Each candidate is therefore
        # scored against a default re-timed every REF configs, and the shortlist is settled by
        # round-robin timing (median of ROUNDS), keeping the default unless something beats it by 2%.
        ref, scored = d_us, []
        for i, cfg in enumerate(space(M)):
            if i and i % REF == 0:
                ref = run(w1, w2, qc, x, w, ids, default)
            try:
                scored.append((run(w1, w2, qc, x, w, ids, cfg) / ref, cfg))
            except (triton.runtime.errors.OutOfResources, RuntimeError):
                continue
        short = [default] + [c for _, c in sorted(scored, key=lambda s: s[0])[:SHORT]]
        times = [[] for _ in short]
        for r in range(ROUNDS):
            for j in range(len(short)):
                k = (j + r) % len(short)
                times[k].append(run(w1, w2, qc, x, w, ids, short[k]))
        med = [sorted(t)[len(t) // 2] for t in times]
        k = min(range(len(short)), key=med.__getitem__)
        if med[k] > 0.98 * med[0]:
            k = 0
        best_cfgs[M] = short[k]
        print(f"M={M:5d} default {med[0]:9.1f} us  best {med[k]:9.1f} us  x{med[0] / med[k]:.2f}  {short[k]}  "
              f"[{time.time() - t0:.0f} s]", flush=True)
    if a.mode == "tune" and a.out:
        path = Path(a.out) / name
        old = json.loads(path.read_text()) if path.exists() else {}   # re-tuning some M keeps the rest
        out = {**old, "triton_version": triton.__version__, **{str(m): c for m, c in best_cfgs.items()}}
        out = {"triton_version": out.pop("triton_version"),
               **dict(sorted(out.items(), key=lambda kv: int(kv[0])))}
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(out, indent=4) + "\n")
        tmp.replace(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
