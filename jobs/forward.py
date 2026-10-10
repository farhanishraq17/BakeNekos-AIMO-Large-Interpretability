"""Forward-pass features and the evaluation-container budget audit (Instructions 5 and 6).

Both commands load a model the way a submission does (the small track's e27d policy:
`tokenizer_check`, `AutoModelForCausalLM`, bf16 on GPU), so whatever is measured here is what
`solution.py` can compute inside the 3600-second budget. They need only the competition runtime
(torch, transformers, numpy); no pandas or pyarrow, which the evaluation image may not have.

  features  per text: e27k's mean NLL of the bare problem, token-NLL statistics, next-token
            entropy and the last-prompt-token hidden state at every layer; for gpt-oss, router
            entropy, top-4 mass and the expert-load distribution per layer.
  audit     load time, forward-pass time per problem in three shapes, and (gpt-oss) k=4
            sampling at `low`, for the 3600 s budget (PLAN.md M10).

Run: python jobs/forward.py features --model-key gptoss-120b --out-dir data/features
     python jobs/forward.py audit --out data/audit.json
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor" / "small_track" / "datagen"))
from tokenizer_check import load_checked_tokenizer  # noqa: E402  (refuses DeepSeek's lossy AutoTokenizer)

SUFFIX = "\n\nPlease reason step by step, and put your final answer within \\boxed{}."  # = scripts/pipeline.py
MAX_TOKENS = 2048  # e27k's truncation of the bare problem
MODELS = {  # hf_id, revision, efforts the chat prompt is built for
    "qwen35-4b": ("Qwen/Qwen3.5-4B", "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", [None]),
    "skywork-7b": ("Skywork/Skywork-OR1-Math-7B", "fcef970f1d10682f13c182b280146a194ed57d1e", [None]),
    "olmo3-7b-think": ("allenai/Olmo-3-7B-Think", "d97e442d7cc678210054dbcc9b440894d62c89a4", [None]),
    "dsr1-qwen3-8b": ("deepseek-ai/DeepSeek-R1-0528-Qwen3-8B", "6e8885a6ff5c1dc5201574c8fd700323f23c25fa", [None]),
    "gptoss-120b": ("openai/gpt-oss-120b", "b5c939de8f754692c1647ca79fbf85e8c1e70f8a", ["low", "medium", "high"]),
}


def load(model_id: str, revision: str | None, offline: bool, device_map: str | None):
    """Tokenizer and model exactly as the shipped e27d policy loads them, plus provenance."""
    from transformers import AutoModelForCausalLM

    cuda = torch.cuda.is_available()
    start = time.perf_counter()
    tokenizer, info = load_checked_tokenizer(model_id, revision=revision, local_files_only=offline)
    model = AutoModelForCausalLM.from_pretrained(
        model_id, revision=revision, local_files_only=offline,
        dtype=torch.bfloat16 if cuda else torch.float32,
        device_map=(device_map or "auto") if cuda else None,
    ).eval()
    if cuda:
        torch.cuda.synchronize()
    quant = getattr(model.config, "quantization_config", None)
    info.update(load_seconds=time.perf_counter() - start, model_class=type(model).__name__,
                quantization=(quant if isinstance(quant, dict) else getattr(quant, "to_dict", lambda: str(quant))()) if quant else None,
                # MXFP4 weights stay packed as uint8 blocks; a dequantized load has none left.
                packed_params=int(sum(p.numel() for p in model.parameters() if p.dtype == torch.uint8)),
                dtypes=sorted({str(p.dtype) for p in model.parameters()}))
    return tokenizer, model, info


def unload(model) -> None:
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def first_device(model) -> torch.device:
    return next(model.parameters()).device


@torch.inference_mode()
def bare_features(tokenizer, model, text: str) -> dict:
    """e27k's familiarity score (the loss over the bare problem) and the token-NLL spread behind it."""
    ids = tokenizer(text, return_tensors="pt", truncation=True, max_length=MAX_TOKENS)["input_ids"].to(first_device(model))
    out = model(input_ids=ids, labels=ids, use_cache=False)
    logp = torch.log_softmax(out.logits[0, :-1].float(), dim=-1)
    nll = -logp.gather(1, ids[0, 1:, None])[:, 0]
    q = torch.quantile(nll, torch.tensor([0.1, 0.5, 0.9], device=nll.device)).tolist() if len(nll) else [math.nan] * 3
    return dict(n_tokens_bare=int(ids.shape[1]), nll_mean=float(out.loss), nll_q10=q[0], nll_q50=q[1], nll_q90=q[2],
                nll_max=float(nll.max()) if len(nll) else math.nan, nll_std=float(nll.std()) if len(nll) > 1 else math.nan)


@torch.inference_mode()
def prompt_features(tokenizer, model, text: str, effort: str | None) -> tuple[dict, np.ndarray, np.ndarray | None]:
    """One pass over the chat prompt a solver sees; states at the last prompt token, router stats if MoE."""
    kwargs = {"reasoning_effort": effort} if effort else {}
    messages = [{"role": "user", "content": text + SUFFIX}]
    ids = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True,
                                        **kwargs)["input_ids"].to(first_device(model))
    moe = hasattr(model.config, "num_local_experts")
    out = model(input_ids=ids, use_cache=False, output_hidden_states=True, logits_to_keep=1,
                **({"output_router_logits": True} if moe else {}))
    probs = torch.softmax(out.logits[0, -1].float(), dim=-1)
    row = dict(n_tokens_prompt=int(ids.shape[1]), next_token_entropy=float(-(probs * torch.log(probs + 1e-30)).sum()))
    hidden = torch.stack([h[0, -1].float().cpu() for h in out.hidden_states]).half().numpy()
    load_ = None
    if moe:
        k = model.config.num_experts_per_tok
        layers = [torch.softmax(r.reshape(-1, r.shape[-1]).float(), dim=-1) for r in out.router_logits]
        row["router_entropy"] = [float(-(p * torch.log(p + 1e-30)).sum(-1).mean()) for p in layers]
        row["router_topk_mass"] = [float(p.topk(k, dim=-1).values.sum(-1).mean()) for p in layers]
        load_ = torch.stack([p.mean(0).cpu() for p in layers]).half().numpy()
    return row, hidden, load_


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def environment() -> dict:
    import transformers

    gpus = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
    return dict(python=platform.python_version(), torch=torch.__version__, transformers=transformers.__version__,
                cuda=torch.version.cuda, gpus=gpus, host=platform.node())


def cmd_features(args: argparse.Namespace) -> None:
    hf_id, revision, efforts = MODELS[args.model_key]
    model_id = args.model_path or hf_id
    problems = read_jsonl(args.inputs / "problems.jsonl")
    texts = [dict(text_id=p["problem_id"], problem_id=p["problem_id"], kind="original", text=p["text"]) for p in problems]
    texts += [dict(text_id=t["variant_id"], problem_id=t["problem_id"], kind="typos", text=t["text"])
              for t in read_jsonl(args.inputs / "typos.jsonl")]
    texts = texts[: args.limit] if args.limit else texts

    tokenizer, model, info = load(model_id, None if args.model_path else revision, args.offline, args.device_map)
    out_dir = args.out_dir / args.model_key
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, hidden, loads, start = [], [], [], time.perf_counter()
    for i, t in enumerate(texts):
        bare = bare_features(tokenizer, model, t["text"])
        for effort in efforts:
            row, h, load_ = prompt_features(tokenizer, model, t["text"], effort)
            rows.append(dict(row_index=len(rows), text_id=t["text_id"], problem_id=t["problem_id"], kind=t["kind"],
                             effort=effort or "default", **bare, **row))
            hidden.append(h)
            if load_ is not None:
                loads.append(load_)
        if (i + 1) % 200 == 0:
            print(f"{i + 1}/{len(texts)} texts, {time.perf_counter() - start:.0f} s", flush=True)
    np.save(out_dir / "hidden_last.npy", np.stack(hidden))
    if loads:
        np.save(out_dir / "router_load.npy", np.stack(loads))
    (out_dir / "index.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    meta = dict(model_key=args.model_key, model_id=hf_id, revision=revision, local_path=args.model_path, **info,
                environment=environment(), texts=len(texts), rows=len(rows), seconds=time.perf_counter() - start,
                hidden_shape=list(np.stack(hidden[:1]).shape[1:]), suffix_sha1=hashlib.sha1(SUFFIX.encode()).hexdigest(),
                max_tokens_bare=MAX_TOKENS, inputs_sha256={n: hashlib.sha256((args.inputs / n).read_bytes()).hexdigest()
                                                           for n in ("problems.jsonl", "typos.jsonl")})
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("model_id", "rows", "seconds", "load_seconds", "packed_params", "dtypes")}))


def timed(fn) -> float:
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    start = time.perf_counter()
    fn()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    return time.perf_counter() - start


def cmd_audit(args: argparse.Namespace) -> None:
    """Every shape a submission could ship, timed on the 30 calibration problems a test batch resembles."""
    problems = [p for p in read_jsonl(args.inputs / "problems.jsonl") if p["split"] == "calibration"][: args.problems]
    typo = {}
    for t in read_jsonl(args.inputs / "typos.jsonl"):
        typo.setdefault(t["problem_id"], []).append(t["text"])
    report = dict(environment=environment(), problems=len(problems), models={})
    keys = [k for k in args.models.split(",")] if args.models else list(MODELS)
    for key in keys:
        hf_id, revision, efforts = MODELS[key]
        model_id = args.model_path if (args.model_path and len(keys) == 1) else hf_id
        entry = report["models"].setdefault(key, {})
        try:
            tokenizer, model, info = load(model_id, None if model_id != hf_id else revision, args.offline, args.device_map)
            entry.update(info, peak_gb_after_load=torch.cuda.max_memory_allocated() / 1e9 if torch.cuda.is_available() else None)
            texts = [p["text"] for p in problems]
            entry["bare_1pass_s"] = timed(lambda: [bare_features(tokenizer, model, t) for t in texts])
            entry["prompt_1pass_s"] = timed(lambda: [prompt_features(tokenizer, model, t, efforts[0]) for t in texts])
            entry["bare_5pass_s"] = timed(lambda: [bare_features(tokenizer, model, x) for p in problems
                                                   for x in [p["text"], *typo.get(p["problem_id"], [])[:4]]])
            if key == "gptoss-120b" and not args.skip_sampling:
                def sample():
                    for t in texts:
                        ids = tokenizer.apply_chat_template([{"role": "user", "content": t + SUFFIX}], add_generation_prompt=True,
                                                            return_tensors="pt", return_dict=True, reasoning_effort="low")
                        out = model.generate(**{k: v.to(first_device(model)) for k, v in ids.items()}, do_sample=True,
                                             temperature=1.0, top_p=1.0, max_new_tokens=args.sample_tokens, num_return_sequences=4)
                        entry["sampled_tokens"] = entry.get("sampled_tokens", 0) + int((out.shape[1] - ids["input_ids"].shape[1]) * 4)
                entry["sample_k4_low_s"] = timed(sample)
            entry["unload_s"] = timed(lambda: unload(model))
            entry["peak_gb"] = torch.cuda.max_memory_allocated() / 1e9 if torch.cuda.is_available() else None
            if torch.cuda.is_available():
                torch.cuda.reset_peak_memory_stats()
        except Exception as exc:  # noqa: BLE001 - a model that cannot load offline is the finding
            entry["error"] = f"{type(exc).__name__}: {str(exc)[:500]}"
        print(key, json.dumps(entry, default=str)[:400], flush=True)
    per = lambda shape: sum(m.get("load_seconds", 0) + m.get(shape, 0) + m.get("unload_s", 0)  # noqa: E731
                            for m in report["models"].values())
    report["totals_s"] = {shape: per(shape) for shape in ("bare_1pass_s", "prompt_1pass_s", "bare_5pass_s")}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(json.dumps(report["totals_s"]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("features", "audit"):
        s = sub.add_parser(name)
        s.add_argument("--inputs", type=Path, default=ROOT / "data" / "inputs")
        s.add_argument("--offline", action="store_true", help="local_files_only=True, as at evaluation")
        s.add_argument("--device-map", help="passed to from_pretrained on GPU; default 'auto' (placement is yours)")
        s.add_argument("--model-path", help="load from this path instead of the hub id (tests, local mirrors)")
    s = sub.choices["features"]
    s.add_argument("--model-key", required=True, choices=list(MODELS))
    s.add_argument("--out-dir", type=Path, default=ROOT / "data" / "features")
    s.add_argument("--limit", type=int, help="first N texts only (smoke tests)")
    s = sub.choices["audit"]
    s.add_argument("--models", help="comma-separated model keys; default all five")
    s.add_argument("--problems", type=int, default=30)
    s.add_argument("--sample-tokens", type=int, default=4096)
    s.add_argument("--skip-sampling", action="store_true")
    s.add_argument("--out", type=Path, default=ROOT / "data" / "audit.json")
    args = parser.parse_args()
    {"features": cmd_features, "audit": cmd_audit}[args.command](args)


if __name__ == "__main__":
    main()
