"""GLM-5.1 with an fp8 KV cache, checked against its bf16 cache before any panel request uses it.

GLM is the slowest panel model on grn030 because its KV cache holds only ~18 of its long answers at
once (1,130,880 tokens over 7 power-capped H200s). An fp8 cache holds more of them, so more decode
at once. The user decided on 13 Oct: test it at a GLM step boundary, switch only if it passes, and
report it as a deviation (Instruction 3 asks for released precision; the weights stay as released).

The test, run by giants.py on every fp8 start before any request goes out:
  1. capacity: the server's own "GPU KV cache size" is at least MIN_GAIN x that of the same
     placement in bf16, as the reference measured it;
  2. numerics: the mean negative log-likelihood per token of N_RECORDS finished bf16 GLM answers
     (prompt + answer, scored with prompt_logprobs, nothing sampled) agrees with the same score
     from the bf16 server within TOL_ABS + TOL_REL x the bf16 value. A cache that decodes garbage
     moves it by nats; quantization noise by a small fraction of it.
giants.py measures the reference once, on a fresh bf16 server with nothing else queued (Node.kv_reference),
and stores it with that server's cache size and placement. By hand, against a bf16 GLM server:

    python kv_check.py ref --url http://127.0.0.1:<port>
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

MODEL = "panel-glm"
DIR = FLEET / "giants" / "kvtest"
REF = DIR / "glm_bf16_ref.json"
N_RECORDS = 3
MIN_TOKENS, MAX_TOKENS = 3000, 12000    # answers long enough to fill several cache blocks, short to score
BF16_KV_TOKENS = 1_130_880              # bf16, vLLM's own layer split, mem 0.92 (12 Oct 19:47), for reference
MIN_GAIN = 1.25                         # well above noise in the cache size, well below fp8's 1.45-1.6x
TOL_ABS, TOL_REL = 0.02, 0.05
KV_LINE = re.compile(rb"GPU KV cache size: ([\d,]+) tokens")


def pick() -> list[dict]:
    """N_RECORDS finished orig-glm answers (bf16 cache), chosen by a hash of the request id."""
    records = {}
    for part in sorted((FLEET / "parts" / "panel_originals" / MODEL).glob("*.jsonl")):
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


def nll(url: str, ids: list[int], start: int) -> float:
    """Mean negative log-likelihood per token of ids[start:] given everything before it."""
    body = {"model": MODELS[MODEL]["hf_id"], "prompt": ids, "max_tokens": 1, "temperature": 0.0,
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


def ref(url: str, kv: int | None = None, placement: int | None = None) -> None:
    """Score the reference answers on a bf16 server whose cache holds `kv` tokens under giants.py's
    placement `placement`, and store it all in REF."""
    out = []
    for item in pick():
        prompt = runner.prompt_ids(MODEL, item["messages"])
        answer = runner.tokenizer(MODEL).encode(item["text"], add_special_tokens=False)
        ids = prompt + answer
        scores = []
        for _ in range(2):              # twice: how much the score moves on the same cache
            t0 = time.time()
            scores.append(nll(url, ids, len(prompt)))
            log(f"ref {item['request_id']}: {len(answer)} tokens, nll {scores[-1]:.5f} in {time.time() - t0:.0f}s")
        out.append(dict(request_id=item["request_id"], prompt_tokens=len(prompt), answer_tokens=len(answer),
                        nll=scores[0], nll_repeat=scores[1], ids=ids))
    DIR.mkdir(parents=True, exist_ok=True)
    tmp = REF.with_name(f".{REF.name}.tmp")     # whole or not at all: a half-written REF reads as none
    tmp.write_text(json.dumps(dict(utc=now_iso(), kv_cache_dtype="auto", kv_tokens=kv,
                                   placement=placement, records=out)))
    tmp.replace(REF)
    log(f"wrote {REF}")


def check(url: str, log_path: Path, log_offset: int) -> tuple[bool, dict]:
    """Whether the fp8 server just started may serve the panel; the details go to DIR."""
    kv = kv_tokens(log_path, log_offset)
    ref_data = json.loads(REF.read_text()) if REF.exists() else None
    base = (ref_data or {}).get("kv_tokens")
    details = dict(utc=now_iso(), kv_tokens=kv, bf16_kv_tokens=base, min_gain=MIN_GAIN,
                   tol_abs=TOL_ABS, tol_rel=TOL_REL, records=[])
    ok = kv is not None and base is not None and kv >= MIN_GAIN * base
    if not ok:
        details["why"] = f"KV cache {kv} tokens against {MIN_GAIN} x {base} in bf16"
    if ref_data is None:
        ok = False
        details["why"] = f"no bf16 reference ({REF.name})"
    else:
        refs = ref_data["records"]
        if len(refs) < N_RECORDS:
            ok = False
            details["why"] = f"the bf16 reference holds {len(refs)} answers, not {N_RECORDS}"
        for r in refs:
            t0 = time.time()
            try:
                v = nll(url, r["ids"], r["prompt_tokens"])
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
    (DIR / f"check-{time.strftime('%m%d%H%M%S')}.json").write_text(json.dumps(details, indent=1))
    return ok, details


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["ref"])
    ap.add_argument("--url", required=True)
    args = ap.parse_args()
    ref(args.url)


if __name__ == "__main__":
    main()
