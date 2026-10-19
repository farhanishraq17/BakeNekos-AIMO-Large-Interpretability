"""A panel giant with an fp8 KV cache, checked against its bf16 cache before any panel request uses it.

On grn030's power-capped H200s a panel giant's throughput is the number of its long answers that fit
its KV cache at once. An fp8 cache holds more of them. The user decided on 13 Oct: test it at a step
boundary, switch only if it passes, and report it as a deviation (Instruction 3 asks for released
precision; the weights stay as released): first for GLM-5.1 (passed 13 Oct 09:49: 2.8M tokens, NLL
within bf16's own noise), then for DeepSeek-R1, the slowest giant after that.

The test, run by giants.py on every fp8 start before any request goes out:
  1. capacity: the server's own "GPU KV cache size" is at least MIN_GAIN x that of the same
     placement in bf16, as the reference measured it;
  2. numerics: the mean negative log-likelihood per token of N_RECORDS of its finished bf16 answers
     (prompt + answer, scored with prompt_logprobs, nothing sampled) agrees with the same score
     from the bf16 server within TOL_ABS + TOL_REL x the bf16 value. A cache that decodes garbage
     moves it by nats; quantization noise by a small fraction of it.
giants.py measures each model's reference once, on a fresh bf16 server with nothing else queued
(Node.kv_reference), and stores it with that server's cache size and placement. A reference made by
hand (`python kv_check.py ref --model <model_key> --url http://127.0.0.1:<port>`) has neither, so
giants.py measures its own instead. Where no bf16 cache of the same placement exists to compare sizes
with (GLM-5.1 on sm120 cards, giants' rtxray role, 18 Oct; DeepSeek-R1 on the rtx role, 19 Oct), only
the numerics test runs, against the h200 reference.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner  # noqa: E402
from runner import DATA, FLEET, MODELS, log, now_iso  # noqa: E402

DIR = FLEET / "giants" / "kvtest"
N_RECORDS = 3
MIN_TOKENS, MAX_TOKENS = 3000, 12000    # answers long enough to fill several cache blocks, short to score
MIN_GAIN = 1.25                         # well above noise in the cache size, below fp8's 1.45-2x
TOL_ABS, TOL_REL = 0.02, 0.05
KV_LINE = re.compile(rb"GPU KV cache size: ([\d,]+) tokens")


def ref_path(model: str) -> Path:
    """GLM's file keeps the name it was written under (13 Oct 09:43)."""
    return DIR / f"{model.removeprefix('panel-')}_bf16_ref.json"


def pick(model: str) -> list[dict]:
    """N_RECORDS of the model's finished answers to the originals (bf16 cache), chosen by a hash of
    the request id."""
    records = {}
    for part in sorted((FLEET / "parts" / "panel_originals" / model).glob("*.jsonl")):
        with open(part, encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r["error"] is None and r["finish_reason"] == "stop" and \
                        MIN_TOKENS <= r["completion_tokens"] <= MAX_TOKENS:
                    records[r["request_id"]] = r
    chosen = sorted(records.values(), key=lambda r: hashlib.sha1(r["request_id"].encode()).hexdigest())[:N_RECORDS]
    want = {r["request_id"] for r in chosen}
    msgs = {r["request_id"]: r["messages"] for r in runner.read_jsonl(DATA / "requests" / "panel_originals.jsonl")
            if r["request_id"] in want}
    return [dict(request_id=r["request_id"], messages=msgs[r["request_id"]], text=r["text"]) for r in chosen]


def nll(url: str, model: str, ids: list[int], start: int) -> float:
    """Mean negative log-likelihood per token of ids[start:] given everything before it."""
    body = {"model": MODELS[model]["hf_id"], "prompt": ids, "max_tokens": 1, "temperature": 0.0,
            "prompt_logprobs": 0}
    req = urllib.request.Request(url + "/v1/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as resp:     # a prefill of minutes, on an idle server
        plp = json.loads(resp.read())["choices"][0]["prompt_logprobs"]
    total = 0.0
    for pos in range(start, len(ids)):
        total -= plp[pos][str(ids[pos])]["logprob"]
    return total / (len(ids) - start)


def kv_tokens(log_path: Path, offset: int) -> int | None:
    """The KV cache size the server logged after `offset` (its start), None if it logged none."""
    with open(log_path, "rb") as fh:
        fh.seek(offset)
        hits = KV_LINE.findall(fh.read())
    return int(hits[-1].replace(b",", b"")) if hits else None


def ref(url: str, model: str, kv: int | None = None, placement: int | None = None) -> None:
    """Score the model's reference answers on a bf16 server whose cache holds `kv` tokens under
    giants.py's placement `placement`, and store it all in ref_path(model)."""
    out, path = [], ref_path(model)
    for item in pick(model):
        prompt = runner.prompt_ids(model, item["messages"])
        answer = runner.tokenizer(model).encode(item["text"], add_special_tokens=False)
        ids = prompt + answer
        scores = []
        for _ in range(2):              # twice: how much the score moves on the same cache
            t0 = time.time()
            scores.append(nll(url, model, ids, len(prompt)))
            log(f"ref {item['request_id']}: {len(answer)} tokens, nll {scores[-1]:.5f} in {time.time() - t0:.0f}s")
        out.append(dict(request_id=item["request_id"], prompt_tokens=len(prompt), answer_tokens=len(answer),
                        nll=scores[0], nll_repeat=scores[1], ids=ids))
    DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")   # whole or not at all: a half-written reference reads as none
    tmp.write_text(json.dumps(dict(utc=now_iso(), model=model, kv_cache_dtype="auto", kv_tokens=kv,
                                   placement=placement, records=out)))
    tmp.replace(path)
    log(f"wrote {path}")


def check(url: str, model: str, log_path: Path, log_offset: int,
          min_gain: float | None = MIN_GAIN) -> tuple[bool, dict]:
    """Whether the model's fp8 server just started may serve the panel; the details go to DIR.
    min_gain None skips the capacity test (no bf16 placement of this hardware to compare with)."""
    kv, path = kv_tokens(log_path, log_offset), ref_path(model)
    ref_data = json.loads(path.read_text()) if path.exists() else None
    base = (ref_data or {}).get("kv_tokens")
    details = dict(utc=now_iso(), model=model, kv_tokens=kv, bf16_kv_tokens=base, min_gain=min_gain,
                   tol_abs=TOL_ABS, tol_rel=TOL_REL, records=[])
    ok = min_gain is None or (kv is not None and base is not None and kv >= min_gain * base)
    if not ok:
        details["why"] = f"KV cache {kv} tokens against {min_gain} x {base} in bf16"
    if ref_data is None:
        ok = False
        details["why"] = f"no bf16 reference ({path.name})"
    else:
        refs = ref_data["records"]
        if len(refs) < N_RECORDS:
            ok = False
            details["why"] = f"the bf16 reference holds {len(refs)} answers, not {N_RECORDS}"
        for r in refs:
            t0 = time.time()
            try:
                v = nll(url, model, r["ids"], r["prompt_tokens"])
            except Exception as exc:  # noqa: BLE001  (any failure to score fails the check)
                ok = False
                details["records"].append(dict(request_id=r["request_id"], error=repr(exc)[:500]))
                continue
            good = abs(v - r["nll"]) <= TOL_ABS + TOL_REL * r["nll"]
            ok &= good
            details["records"].append(dict(request_id=r["request_id"], nll_bf16=r["nll"], nll_fp8=v, ok=good,
                                           seconds=round(time.time() - t0, 1)))
        if not ok and "why" not in details:
            details["why"] = "log-likelihood differs from the bf16 reference"
    details["ok"] = ok
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / f"check-{model.removeprefix('panel-')}-{time.strftime('%m%d%H%M%S')}.json").write_text(
        json.dumps(details, indent=1))
    return ok, details


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["ref"])
    ap.add_argument("--model", required=True)
    ap.add_argument("--url", required=True)
    args = ap.parse_args()
    ref(args.url, args.model)


if __name__ == "__main__":
    main()
