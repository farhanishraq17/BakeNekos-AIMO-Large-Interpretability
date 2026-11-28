"""Instruction 5's checks beyond collect.py, and the run facts Response 5 quotes (CPU, the repository's .venv).

Per model: row alignment with the inputs, NaN/Inf in every numeric field and array, token-length and
NLL/entropy ranges, router sanity, the gzip round trip of the committed index, the input hashes,
smoke-vs-full agreement, seconds per pass, file times, and from the job log each attempt's start,
GPUs, warnings, last weight-loading progress, result or error. Reads only ids from the inputs.

    python Response_for_experiments/response_5/code/check5.py
"""

import collections
import datetime
import gzip
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
FEAT, SMOKE = ROOT / "data/features", ROOT / "data/features-smoke"
RESP, INP, FLEET = ROOT / "Response_for_experiments/response_5", ROOT / "data/inputs", ROOT / "data/fleet"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def jl(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def mtime(p: Path) -> str:  # local time of the machine that wrote the file (MDT here)
    return datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")


def log_summary(key: str) -> None:
    """Each attempt in data/fleet/logs/features__<key>.log, without the progress bars."""
    log = FLEET / "logs" / f"features__{key}.log"
    if not log.exists():
        return
    last = None
    for line in re.split(r"[\r\n]", log.read_text(errors="replace")):
        if line.startswith("Loading weights"):
            last = line
            continue
        if not line.strip():
            continue
        if last:  # the progress bar's final state before the next real line
            print(f"    last progress: {last[:60].strip()}")
            last = None
        if (line.startswith(("===", "[comp]", "[transformers]", '{"model_id"', "p2p", "torch.AcceleratorError"))
                or re.match(r"\d+, NVIDIA", line) or "Permission denied" in line):
            print(f"    {line[:200]}")
    if last:
        print(f"    last progress: {last[:60].strip()}")
    for d in ("done", "failed_history"):
        for p in sorted((FLEET / d).glob(f"features__{key}*")):
            if p.suffix != ".md":
                print(f"    {d}/{p.name}: {p.read_text().splitlines()[0][:160]}")


prob_ids = [json.loads(line)["problem_id"] for line in (INP / "problems.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
typo_ids = [(r["variant_id"], r["problem_id"]) for r in jl(INP / "typos.jsonl")]
print("inputs: problems", len(prob_ids), "unique", len(set(prob_ids)), "| typos", len(typo_ids), "unique", len({v for v, _ in typo_ids}))
inp_sha = {n: sha(INP / n) for n in ("problems.jsonl", "typos.jsonl")}
print("inputs sha256 now:", inp_sha)
expected_texts = [(p, p, "original") for p in prob_ids] + [(v, p, "typos") for v, p in typo_ids]

for d in sorted(FEAT.iterdir()):
    m = json.loads((d / "meta.json").read_text())
    idx = jl(d / "index.jsonl")
    efforts = sorted({r["effort"] for r in idx})
    E = len(efforts)
    print(f"\n== {d.name}: rows {len(idx)}, efforts {efforts}, host {m['environment']['host']}, "
          f"gpus {len(m['environment']['gpus'])}x {m['environment']['gpus'][0]}, model_class {m['model_class']}")
    print(f"  seconds {m['seconds']:.1f}, per text {m['seconds'] / m['texts']:.4f}, passes per text {1 + E}, "
          f"per pass {m['seconds'] / m['texts'] / (1 + E):.4f}; meta.json written {mtime(d / 'meta.json')}")
    print("  meta inputs_sha256 == inputs now:", m["inputs_sha256"] == inp_sha)
    print("  row_index contiguous:", [r["row_index"] for r in idx] == list(range(len(idx))))
    order_ok = len(idx) == E * len(expected_texts) and all(
        (idx[i * E + j]["text_id"], idx[i * E + j]["problem_id"], idx[i * E + j]["kind"]) == expected_texts[i]
        for i in range(len(expected_texts)) for j in range(E))
    print("  rows follow inputs order (problems then typos, efforts inner):", order_ok,
          "| effort order within a text:", [idx[j]["effort"] for j in range(E)])
    print("  kind x effort:", dict(collections.Counter((r["kind"], r["effort"]) for r in idx)))
    num_keys = sorted({k for r in idx for k, v in r.items() if isinstance(v, (int, float)) and not isinstance(v, bool)})
    nan = {k: sum(1 for r in idx if r.get(k) is None or (isinstance(r[k], float) and not math.isfinite(r[k]))) for k in num_keys}
    print("  non-finite/None per numeric field:", {k: v for k, v in nan.items() if v} or "none", "| fields:", num_keys)
    nb, npr = np.array([r["n_tokens_bare"] for r in idx]), np.array([r["n_tokens_prompt"] for r in idx])
    print("  n_tokens_bare min/median/max:", nb.min(), int(np.median(nb)), nb.max(),
          "| rows at the", m["max_tokens_bare"], "cap:", int((nb >= m["max_tokens_bare"]).sum()))
    print("  n_tokens_prompt min/median/max:", npr.min(), int(np.median(npr)), npr.max())
    nm, ne = np.array([r["nll_mean"] for r in idx]), np.array([r["next_token_entropy"] for r in idx])
    print("  nll_mean min/median/max: %.3f %.3f %.3f | next_token_entropy min/median/max: %.4f %.4f %.4f"
          % (nm.min(), np.median(nm), nm.max(), ne.min(), np.median(ne), ne.max()))
    if E > 1:  # bare features are computed once per text and repeated per effort
        same = all(idx[i * E]["nll_mean"] == idx[i * E + j]["nll_mean"] for i in range(len(idx) // E) for j in range(E))
        print("  bare nll identical across efforts of a text:", same)
    if "router_entropy" in idx[0]:
        lengths = {len(r["router_entropy"]) for r in idx} | {len(r["router_topk_mass"]) for r in idx}
        bad = sum(1 for r in idx for x in r["router_entropy"] + r["router_topk_mass"] if not math.isfinite(x))
        tk, ren = np.array([r["router_topk_mass"] for r in idx]), np.array([r["router_entropy"] for r in idx])
        print("  router list lengths:", lengths, "| non-finite router values:", bad,
              "| topk_mass range %.4f-%.4f | router_entropy range %.4f-%.4f" % (tk.min(), tk.max(), ren.min(), ren.max()))
    for name in ("hidden_last.npy", "router_load.npy"):
        p = d / name
        if not p.exists():
            continue
        a = np.load(p, mmap_mode="r")
        nonfin, maxabs = 0, 0.0
        for s in range(0, a.shape[0], 256):  # in blocks: the arrays are up to 2.1 GB
            blk = np.asarray(a[s:s + 256])
            fin = np.isfinite(blk)
            nonfin += int((~fin).sum())
            maxabs = max(maxabs, float(np.abs(blk[fin]).max()) if fin.any() else 0.0)
        line = f"  {name}: shape {a.shape} dtype {a.dtype} | non-finite {nonfin} | max |finite| {maxabs:.1f}"
        if name == "router_load.npy":
            sums = np.asarray(a, dtype=np.float32).sum(-1)
            line += f" | per-layer expert sums {sums.min():.4f}-{sums.max():.4f}"
        else:
            line += f" | matches meta (rows, *hidden_shape): {tuple(a.shape) == tuple([m['rows']] + m['hidden_shape'])}"
        print(line)
    gz = RESP / d.name / "index.jsonl.gz"
    if gz.exists():
        print("  gz decompresses to index.jsonl:", hashlib.sha256(gzip.open(gz).read()).hexdigest() == sha(d / "index.jsonl"),
              "| meta.json copy identical:", sha(RESP / d.name / "meta.json") == sha(d / "meta.json"))
    sm = SMOKE / d.name
    if (sm / "meta.json").exists():
        smeta, sidx = json.loads((sm / "meta.json").read_text()), jl(sm / "index.jsonl")
        diffs = {k: max(abs(a[k] - b[k]) for a, b in zip(sidx, idx)) for k in ("nll_mean", "next_token_entropy")}
        same_ids = [r["text_id"] for r in sidx] == [r["text_id"] for r in idx[:len(sidx)]]
        print(f"  smoke: rows {smeta['rows']}, load_seconds {smeta['load_seconds']:.1f}, host {smeta['environment']['host']}, "
              f"written {mtime(sm / 'meta.json')}, same ids as full-run head {same_ids}, max |diff| vs full run {diffs}")
    print("  job log:")
    log_summary(d.name)
