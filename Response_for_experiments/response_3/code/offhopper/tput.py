"""Throughput of a running GLM-5.1 server at N concurrent sequences (N = 8, 32, 128 by default).

For each N: N streaming /v1/completions requests sent at once, cycling the 24 short prompts of
nll_probe.py's prompts.jsonl, each with panel-glm's own sampling (runner.sampling_body: temperature
1.0, top_p 0.95, seed = request index) and max_tokens 512. Nothing else is in the server.
Reported per N:
  output_tok_s      all completion tokens / wall time from the first send to the last finish
  per_seq_tok_s     per request (completion_tokens - 1) / (last token - first token): decode speed
                    a sequence sees (mean, median, min), prefill and queueing excluded
  ttft_s            time to first token (mean, max)
  engine            /metrics deltas and peaks over the window (generation tokens, running, KV usage)
Rows go to --out (one per N) and --out with .requests.jsonl (one per request), written once.

  python tput.py --url http://127.0.0.1:18001 --prompts prompts.jsonl --out tput.jsonl --label X [--n 8 32 128]
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import socket
import statistics
import sys
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
CODE = Path(__file__).resolve().parents[4] / "Response_for_experiments" / "response_1" / "code"
os.environ.setdefault("AIMO_FLEET_DIR", str(Path(__file__).resolve().parent / "fleet_unused"))
sys.path.insert(0, str(CODE))
import runner  # noqa: E402  (sampling_body: the panel's sampling, from scripts/pipeline.py MODELS)

MODEL_KEY, HF_ID = "panel-glm", "zai-org/GLM-5.1-FP8"


def write_once(path: Path, text: str) -> None:
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def metrics(url: str) -> dict:
    out = {}
    try:
        with urllib.request.urlopen(url + "/metrics", timeout=10) as resp:
            for line in resp.read().decode("utf-8", "replace").splitlines():
                name = line.split("{", 1)[0].split(" ", 1)[0]
                if name in ("vllm:generation_tokens_total", "vllm:prompt_tokens_total", "vllm:num_requests_running",
                            "vllm:num_requests_waiting", "vllm:kv_cache_usage_perc", "vllm:num_preemptions_total"):
                    out[name] = out.get(name, 0.0) + float(line.rsplit(" ", 1)[1])
    except Exception:  # noqa: BLE001
        pass
    return out


def stream_one(url: str, model: str, ids: list[int], seed: int, max_tokens: int, timeout: float) -> dict:
    body = {"model": model, "prompt": ids, **runner.sampling_body(MODEL_KEY, seed, max_tokens),
            "stream": True, "stream_options": {"include_usage": True}}
    u = urllib.parse.urlparse(url)
    conn = http.client.HTTPConnection(u.hostname, u.port, timeout=timeout)
    t0 = time.time()
    rec = dict(seed=seed, prompt_tokens=len(ids), t_send=t0, t_first=None, t_last=None, chunks=0,
               completion_tokens=None, finish_reason=None, error=None)
    try:
        conn.request("POST", "/v1/completions", json.dumps(body), {"Content-Type": "application/json"})
        resp = conn.getresponse()
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status}: {resp.read()[:500]!r}")
        for raw in resp:
            line = raw.strip()
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                break
            msg = json.loads(data)
            if msg.get("usage"):
                rec["completion_tokens"] = msg["usage"].get("completion_tokens")
            for ch in msg.get("choices") or []:
                if ch.get("text") or ch.get("token_ids"):
                    now = time.time()
                    rec["t_first"] = rec["t_first"] or now
                    rec["t_last"] = now
                    rec["chunks"] += 1
                if ch.get("finish_reason"):
                    rec["finish_reason"] = ch["finish_reason"]
    except Exception as exc:  # noqa: BLE001
        rec["error"] = repr(exc)[:1000]
    finally:
        conn.close()
    rec["t_done"] = time.time()
    return rec


def wave(url: str, model: str, prompts: list[list[int]], n: int, max_tokens: int, timeout: float) -> tuple[dict, list]:
    stop, peaks = threading.Event(), dict(running=0.0, waiting=0.0, kv=0.0)

    def poll():
        while not stop.is_set():
            m = metrics(url)
            peaks["running"] = max(peaks["running"], m.get("vllm:num_requests_running", 0.0))
            peaks["waiting"] = max(peaks["waiting"], m.get("vllm:num_requests_waiting", 0.0))
            peaks["kv"] = max(peaks["kv"], m.get("vllm:kv_cache_usage_perc", 0.0))
            stop.wait(2)
    m0 = metrics(url)
    poller = threading.Thread(target=poll, daemon=True)
    poller.start()
    t0 = time.time()
    with ThreadPoolExecutor(n) as pool:
        recs = list(pool.map(lambda i: stream_one(url, model, prompts[i % len(prompts)], i, max_tokens, timeout), range(n)))
    t1 = time.time()
    stop.set()
    poller.join()
    m1 = metrics(url)
    ok = [r for r in recs if r["error"] is None and r["completion_tokens"]]
    per_seq = [(r["completion_tokens"] - 1) / (r["t_last"] - r["t_first"]) for r in ok
               if r["t_first"] and r["t_last"] and r["t_last"] > r["t_first"] and r["completion_tokens"] > 1]
    ttft = [r["t_first"] - r["t_send"] for r in ok if r["t_first"]]
    toks = sum(r["completion_tokens"] for r in ok)
    row = dict(n=n, max_tokens=max_tokens, requests=n, ok=len(ok), errors=n - len(ok), wall_s=round(t1 - t0, 3),
               completion_tokens=toks, output_tok_s=toks / (t1 - t0),
               per_seq_tok_s_mean=statistics.mean(per_seq) if per_seq else None,
               per_seq_tok_s_median=statistics.median(per_seq) if per_seq else None,
               per_seq_tok_s_min=min(per_seq) if per_seq else None,
               ttft_s_mean=statistics.mean(ttft) if ttft else None, ttft_s_max=max(ttft) if ttft else None,
               finish_reasons={k: sum(r["finish_reason"] == k for r in recs) for k in {r["finish_reason"] for r in recs}},
               engine=dict(generation_tokens=m1.get("vllm:generation_tokens_total", 0) - m0.get("vllm:generation_tokens_total", 0),
                           prompt_tokens=m1.get("vllm:prompt_tokens_total", 0) - m0.get("vllm:prompt_tokens_total", 0),
                           preemptions=m1.get("vllm:num_preemptions_total", 0) - m0.get("vllm:num_preemptions_total", 0),
                           peak_running=peaks["running"], peak_waiting=peaks["waiting"], peak_kv_usage=peaks["kv"]),
               first_error=next((r["error"] for r in recs if r["error"]), None))
    for r in recs:
        r["n"] = n
    return row, recs


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--model", default=HF_ID)
    ap.add_argument("--n", type=int, nargs="+", default=[8, 32, 128])
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--timeout", type=float, default=3600)
    args = ap.parse_args()
    url = args.url.rstrip("/")
    prompts = [json.loads(l)["ids"] for l in open(args.prompts, encoding="utf-8")
               if l.strip() and json.loads(l)["set"] == "short"]
    assert len(prompts) == 24, len(prompts)
    # one short request first: CUDA graphs, JIT kernels and the prefix cache are warm before timing
    warm = stream_one(url, args.model, prompts[0], 10**6, 16, args.timeout)
    rows, reqs = [], []
    for n in args.n:
        row, recs = wave(url, args.model, prompts, n, args.max_tokens, args.timeout)
        row |= dict(label=args.label, host=socket.gethostname().split(".")[0], job=os.environ.get("SLURM_JOB_ID"),
                    utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), warmup_error=warm["error"])
        rows.append(row)
        reqs += recs
        print(json.dumps({k: row[k] for k in ("n", "ok", "wall_s", "output_tok_s", "per_seq_tok_s_mean",
                                               "per_seq_tok_s_median", "ttft_s_mean", "first_error")}), flush=True)
    out = Path(args.out)
    write_once(out.with_name(out.name + ".requests.jsonl"), "".join(json.dumps(r) + "\n" for r in reqs))
    write_once(out, "".join(json.dumps(r) + "\n" for r in rows))


if __name__ == "__main__":
    main()
