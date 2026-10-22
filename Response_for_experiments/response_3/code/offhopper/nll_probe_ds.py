"""Per-prompt NLL and greedy tokens from a running vLLM OpenAI server, for the GLM off-Hopper test.

Two modes:

  build  (CPU, anywhere; reads REPO, writes only --out)
         The probe set, as token ids, built exactly as runner.py builds panel-glm prompts
         (runner.prompt_ids: the checked tokenizer and the chat template, add_generation_prompt):
           short  the first 24 by request_id of data/requests/panel_variants.jsonl rows with
                  model_key panel-glm, priority 1 and giants.chunk_of(problem_id) in {5, 6}
                  (rec5/rec6, the requests the test is for), skipping a row whose prompt an
                  earlier row has (an item's 4 samples share one); --literal keeps them;
           long   N_LONG of panel-glm's finished bf16 answers to the originals, picked as
                  kv_check.pick picks (error-free, finish_reason stop, kv_check.MIN_TOKENS..
                  MAX_TOKENS completion tokens, sha1(request_id) order), scored as prompt +
                  answer exactly as kv_check.ref scores them. The first 3 are kv_check's own
                  reference records (grn030, 13 Oct). Needed because GLM-5.1's sparse attention
                  keeps index_topk = 2048 tokens: a context of <= 2048 tokens (every short
                  prompt, and its 64 greedy tokens) attends to everything and never exercises
                  the indexer's selection; these 3,000-12,000-token contexts do.

  run    (needs only the stdlib; run on the server's node)
         short: one /v1/completions request per prompt with echo=true, logprobs=1,
                max_tokens=1, temperature 0 -> per-token prompt log-probs; then one greedy
                request (temperature 0, max_tokens 64, seed 0) -> its token ids.
         long:  one request with prompt_logprobs=0, max_tokens=1, temperature 0 (kv_check.nll's
                exact body), NLL over the answer tokens only.
         Requests go one at a time, so no batch composition differs between servers.
         Output: one JSONL row per item (write-new + rename), plus <out>.meta.json.

NLL is kv_check.nll's definition: the mean over scored positions pos of -logprob(ids[pos] | ids[:pos]),
read from the response's prompt_logprobs[pos][str(ids[pos])]. For `short` the scored positions are
1..len-1 (position 0 has no context); for `long` they are the answer's.

  python nll_probe.py build --out prompts.jsonl
  python nll_probe.py run --url http://127.0.0.1:18001 --prompts prompts.jsonl --out run.jsonl --label X
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import sys
import time
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True      # nothing may be written under REPO, __pycache__ included
REPO = Path(__file__).resolve().parents[4]
CODE = REPO / "Response_for_experiments" / "response_1" / "code"
HF_ID = "deepseek-ai/DeepSeek-R1-0528"
MODEL_KEY = "panel-deepseek"
N_SHORT, CHUNKS, GREEDY_TOKENS = 24, (5, 6), 64
N_LONG = 8


def write_once(path: Path, text: str) -> None:
    """NFS v3: write a new file, then rename it into place."""
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------------------------

def build(out: Path, n_long: int, distinct: bool) -> None:
    # guard: runner/giants resolve FLEET from this; nothing here writes, but no path may lead into REPO
    os.environ.setdefault("AIMO_FLEET_DIR", str(out.resolve().parent / "fleet_unused"))
    sys.path.insert(0, str(CODE))
    import giants  # noqa: E402  (chunk_of)
    import kv_check  # noqa: E402  (MIN_TOKENS, MAX_TOKENS; pick's rule)
    import runner  # noqa: E402  (prompt_ids, tokenizer, read_jsonl)

    req_path = REPO / "data" / "requests" / "panel_variants.jsonl"
    rows = [r for r in runner.read_jsonl(req_path)
            if r["model_key"] == MODEL_KEY and int(r["priority"]) == 1
            and giants.chunk_of(r["problem_id"]) in CHUNKS]
    rows.sort(key=lambda r: r["request_id"])
    items, seen = [], set()
    for r in rows:
        if len(items) == N_SHORT:
            break
        ids = runner.prompt_ids(MODEL_KEY, r["messages"])
        # The 4 samples of an item (seeds 0-3) share one prompt, so the literal first 24 rows are 6
        # prompts 4 times (built 18 Oct 03:25). distinct: the first 24 rows whose prompt is new.
        if distinct and sha(ids) in seen:
            continue
        seen.add(sha(ids))
        items.append(dict(set="short", request_id=r["request_id"], problem_id=r["problem_id"],
                          chunk=giants.chunk_of(r["problem_id"]), ids=ids, start=1,
                          prompt_tokens=len(ids), ids_sha256=sha(ids)))
    assert len(items) == N_SHORT, f"only {len(items)} panel-glm rec5/6 requests"

    # long: kv_check.pick's rule, on the committed-to-disk parts (read only), n_long instead of 3
    parts = REPO / "data" / "fleet" / "parts" / "panel_originals" / MODEL_KEY
    recs = {}
    for part in sorted(parts.glob("*.jsonl")):
        with open(part, encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r["error"] is None and r["finish_reason"] == "stop" and \
                        kv_check.MIN_TOKENS <= r["completion_tokens"] <= kv_check.MAX_TOKENS:
                    recs[r["request_id"]] = r
    chosen = sorted(recs.values(), key=lambda r: hashlib.sha1(r["request_id"].encode()).hexdigest())[:n_long]
    want = {r["request_id"] for r in chosen}
    msgs = {r["request_id"]: r["messages"]
            for r in runner.read_jsonl(REPO / "data" / "requests" / "panel_originals.jsonl")
            if r["request_id"] in want}
    for r in chosen:
        prompt = runner.prompt_ids(MODEL_KEY, msgs[r["request_id"]])
        answer = runner.tokenizer(MODEL_KEY).encode(r["text"], add_special_tokens=False)
        ids = prompt + answer
        items.append(dict(set="long", request_id=r["request_id"], problem_id=r["problem_id"], chunk=None,
                          ids=ids, start=len(prompt), prompt_tokens=len(prompt), answer_tokens=len(answer),
                          ids_sha256=sha(ids)))

    write_once(out, "".join(json.dumps(it) + "\n" for it in items))
    meta = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), model_key=MODEL_KEY, hf_id=HF_ID,
                requests_file=str(req_path), requests_sha256=file_sha(req_path),
                long_source=[str(p) for p in sorted(parts.glob("*.jsonl"))],
                n_short=N_SHORT, short_distinct=distinct, chunks=list(CHUNKS), n_long=len(chosen),
                min_tokens=kv_check.MIN_TOKENS, max_tokens=kv_check.MAX_TOKENS,
                short_prompt_tokens=[it["prompt_tokens"] for it in items if it["set"] == "short"],
                long_tokens=[[it["prompt_tokens"], it["answer_tokens"]] for it in items if it["set"] == "long"],
                prompts_sha256=file_sha(out))
    write_once(out.with_name(out.name + ".meta.json"), json.dumps(meta, indent=1) + "\n")
    print(json.dumps({k: meta[k] for k in ("n_short", "n_long", "short_prompt_tokens", "long_tokens",
                                           "prompts_sha256")}))


# ---------------------------------------------------------------------------------------------
# run
# ---------------------------------------------------------------------------------------------

def post(url: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(url + "/v1/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def nll_of(plp: list, ids: list[int], start: int) -> float:
    """kv_check.nll: mean -logprob of ids[start:] given everything before it."""
    total = 0.0
    for pos in range(start, len(ids)):
        total -= plp[pos][str(ids[pos])]["logprob"]
    return total / (len(ids) - start)


def score_short(url: str, model: str, it: dict, timeout: float) -> dict:
    ids = it["ids"]
    t0 = time.time()
    data = post(url, {"model": model, "prompt": ids, "max_tokens": 1, "temperature": 0.0,
                      "echo": True, "logprobs": 1}, timeout)
    ch = data["choices"][0]
    nll = nll_of(ch["prompt_logprobs"], ids, it["start"])
    # the echo's own token_logprobs (prompt tokens, then the 1 generated): a cross-check of the parse
    tlp = (ch.get("logprobs") or {}).get("token_logprobs") or []
    nll_echo = (-sum(tlp[it["start"]:len(ids)]) / (len(ids) - it["start"])) \
        if len(tlp) >= len(ids) and all(x is not None for x in tlp[it["start"]:len(ids)]) else None
    t1 = time.time()
    g = post(url, {"model": model, "prompt": ids, "max_tokens": GREEDY_TOKENS, "temperature": 0.0, "seed": 0,
                   "n": 1, "skip_special_tokens": False, "return_token_ids": True, "logprobs": 1}, timeout)
    gc = g["choices"][0]
    return dict(nll=nll, nll_echo=nll_echo, scored_tokens=len(ids) - it["start"],
                greedy_ids=gc.get("token_ids"), greedy_logprobs=(gc.get("logprobs") or {}).get("token_logprobs"),
                greedy_finish=gc.get("finish_reason"), greedy_text=gc.get("text"),
                seconds_nll=round(t1 - t0, 3), seconds_greedy=round(time.time() - t1, 3))


def score_long(url: str, model: str, it: dict, timeout: float) -> dict:
    ids = it["ids"]
    t0 = time.time()
    data = post(url, {"model": model, "prompt": ids, "max_tokens": 1, "temperature": 0.0,
                      "prompt_logprobs": 0}, timeout)     # kv_check.nll's body
    nll = nll_of(data["choices"][0]["prompt_logprobs"], ids, it["start"])
    return dict(nll=nll, scored_tokens=len(ids) - it["start"], seconds_nll=round(time.time() - t0, 3))


def run(args) -> None:
    items = [json.loads(line) for line in open(args.prompts, encoding="utf-8") if line.strip()]
    if args.sets != "all":
        items = [it for it in items if it["set"] in args.sets.split(",")]
    url = args.url.rstrip("/")
    with urllib.request.urlopen(url + "/v1/models", timeout=30) as resp:
        models = json.loads(resp.read())
    out_rows, t_start = [], time.time()
    for it in items:
        for rep in range(args.repeat):
            row = dict(set=it["set"], request_id=it["request_id"], repeat=rep, prompt_tokens=it["prompt_tokens"],
                       total_tokens=len(it["ids"]), ids_sha256=it["ids_sha256"], error=None)
            try:
                row |= (score_short if it["set"] == "short" else score_long)(url, args.model, it, args.timeout)
            except Exception as exc:  # noqa: BLE001  (a failed item is recorded, never skipped silently)
                row["error"] = repr(exc)[:2000]
            out_rows.append(row)
            print(f"{it['set']:5s} {it['request_id'][:70]:70s} rep{rep} "
                  + (f"nll {row['nll']:.5f}" if row.get("nll") is not None else f"ERROR {row['error'][:200]}"),
                  flush=True)
    out = Path(args.out)
    write_once(out, "".join(json.dumps(r) + "\n" for r in out_rows))
    meta = dict(utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), label=args.label, url=url,
                host=socket.gethostname().split(".")[0], job=os.environ.get("SLURM_JOB_ID"),
                cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"), model=args.model,
                served=models, prompts=str(Path(args.prompts).resolve()), prompts_sha256=file_sha(Path(args.prompts)),
                repeat=args.repeat, items=len(out_rows), errors=sum(r["error"] is not None for r in out_rows),
                seconds=round(time.time() - t_start, 1), out_sha256=file_sha(out))
    write_once(out.with_name(out.name + ".meta.json"), json.dumps(meta, indent=1) + "\n")
    print(json.dumps({k: meta[k] for k in ("label", "items", "errors", "seconds", "out_sha256")}))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", required=True)
    b.add_argument("--n-long", type=int, default=N_LONG)
    b.add_argument("--literal", action="store_true",
                   help="the literal first 24 rows (6 distinct prompts x 4 samples) instead of 24 distinct prompts")
    r = sub.add_parser("run")
    r.add_argument("--url", required=True)
    r.add_argument("--prompts", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--label", default="")
    r.add_argument("--model", default=HF_ID, help="the server's --served-model-name")
    r.add_argument("--sets", default="all", help="all, short, long or short,long")
    r.add_argument("--repeat", type=int, default=1, help="score each item this many times (run-to-run noise)")
    r.add_argument("--timeout", type=float, default=900)
    args = ap.parse_args()
    if args.mode == "build":
        build(Path(args.out), args.n_long, not args.literal)
    else:
        run(args)


if __name__ == "__main__":
    main()
