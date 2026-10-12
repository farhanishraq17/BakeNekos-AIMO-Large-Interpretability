"""Benchmark a panel giant on a node before giving it real work: does the placement start, how big
is its KV cache, and how many tokens/s does it decode at full concurrency. Nothing is recorded:
prompts come from the model's own panel_originals requests, outputs are thrown away.

    bench_giant.py panel-qwen --pp 8 --minutes 12
    bench_giant.py panel-deepseek --tp 8 --extra "--decode-context-parallel-size 8" --minutes 12
"""

from __future__ import annotations

import argparse
import asyncio
import re
import shlex
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner  # noqa: E402
from runner import DATA, FLEET, MODELS, log  # noqa: E402


def gen_tokens(url: str) -> float | None:
    try:
        with urllib.request.urlopen(url + "/metrics", timeout=10) as r:
            m = re.search(r"^vllm:generation_tokens_total(?:\{[^}]*\})? ([0-9.e+]+)$", r.read().decode(), re.M)
            return float(m.group(1)) if m else None
    except Exception:
        return None


async def fire(server, reqs, max_tokens: int, stop_at: float) -> None:
    import aiohttp
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=None)) as session:
        async def one(r):
            body = dict(runner.sampling_body(r["model_key"], int(r["seed"]), max_tokens), model=server.hf_id,
                        prompt=runner.prompt_ids(r["model_key"], r["messages"]))
            try:
                async with session.post(server.url + "/v1/completions", json=body) as resp:
                    await resp.read()
            except Exception:
                pass
        tasks = [asyncio.create_task(one(r)) for r in reqs]
        while time.time() < stop_at and not all(t.done() for t in tasks):
            await asyncio.sleep(5)
        for t in tasks:
            t.cancel()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("model_key")
    ap.add_argument("--tp", type=int, default=1)
    ap.add_argument("--pp", type=int, default=1)
    ap.add_argument("--mem", type=float, default=0.95)
    ap.add_argument("--seqs", type=int, default=512)
    ap.add_argument("--extra", default="")
    ap.add_argument("--n", type=int, default=384)
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--minutes", type=float, default=12)
    ap.add_argument("--keep-cg-estimate", action="store_true", help="leave vLLM's CUDA-graph memory estimate on")
    a = ap.parse_args()
    m = MODELS[a.model_key]
    p = runner.PLACEMENT[m["hf_id"]]
    runner.PLACEMENT[m["hf_id"]] = dict(p, extra=[x for x in p.get("extra", []) if "profiler" not in x]
                                        + ["--watermark", "0.1", "--max-num-batched-tokens", "4096"] + shlex.split(a.extra),
                                        env={**p.get("env", {}), **({} if a.keep_cg_estimate else {"VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS": "0"})})
    reqs = [r for r in runner.read_jsonl(DATA / "requests" / "panel_originals.jsonl") if r["model_key"] == a.model_key][:a.n]
    host = __import__("os").uname().nodename.split(".")[0]
    srv = runner.Server(m["hf_id"], m["revision"], runner.server_len(m["hf_id"], runner.max_tokens_for(a.model_key)),
                        a.tp, FLEET / "logs" / f"bench-{host}-{a.model_key}-tp{a.tp}pp{a.pp}.server.log",
                        max_num_seqs=a.seqs, pp=a.pp, mem=a.mem)
    t0 = time.time()
    try:
        srv.wait_ready()
        log(f"BENCH {a.model_key} tp={a.tp} pp={a.pp} ready in {time.time() - t0:.0f}s")
        start, g0 = time.time(), gen_tokens(srv.url)
        import threading
        stop_at = start + a.minutes * 60
        th = threading.Thread(target=lambda: asyncio.run(fire(srv, reqs, a.max_tokens, stop_at)), daemon=True)
        th.start()
        last_t, last_g = start, g0 or 0.0
        while time.time() < stop_at:
            time.sleep(60)
            g = gen_tokens(srv.url) or last_g
            log(f"BENCH {a.model_key}: {(g - last_g) / (time.time() - last_t):.0f} tok/s over the last minute, "
                f"{(g - (g0 or 0)) / (time.time() - start):.0f} tok/s overall")
            last_t, last_g = time.time(), g
        th.join(timeout=60)
    except runner.ServerDied as exc:
        log(f"BENCH {a.model_key} tp={a.tp} pp={a.pp} FAILED to start: {exc}")
    finally:
        srv.stop()


if __name__ == "__main__":
    main()
