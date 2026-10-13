"""next_token_entropy at full precision per model; for gpt-oss-120b, whether the three effort rows of a text
differ, and the largest |hidden state| per layer index (CPU, the repository's .venv).

    python Response_for_experiments/response_5/code/entropy_effort.py
"""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
FEAT = ROOT / "data/features"

for d in sorted(FEAT.iterdir()):
    idx = [json.loads(line) for line in (d / "index.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    ne = np.array([r["next_token_entropy"] for r in idx])
    print(f"{d.name}: next_token_entropy min {ne.min():.3e}, median {np.median(ne):.3e}, max {ne.max():.3e}, "
          f"rows > 1e-3: {(ne > 1e-3).sum()}, distinct values {len(set(ne.tolist()))}")
    efforts = list(dict.fromkeys(r["effort"] for r in idx))
    if len(efforts) == 1:
        continue
    E, h = len(efforts), np.load(d / "hidden_last.npy", mmap_mode="r")
    n = len(idx) // E
    same_len = sum(len({idx[i * E + j]["n_tokens_prompt"] for j in range(E)}) == 1 for i in range(n))
    diff_h = np.array([[float(np.abs(blk[a] - blk[b]).max()) for a, b in ((0, 1), (0, 2), (1, 2))]
                       for blk in (np.asarray(h[i * E:(i + 1) * E], dtype=np.float32) for i in range(n))])
    rent = np.array([r["router_entropy"] for r in idx]).reshape(n, E, -1)
    print(f"  effort order per text: {efforts}; texts whose {E} prompts have equal length: {same_len} of {n}")
    print(f"  texts with identical hidden_last across all efforts: {(diff_h.max(1) == 0).sum()} of {n}; median max|diff| "
          f"{efforts[0]}-{efforts[1]} {np.median(diff_h[:, 0]):.3f}, {efforts[0]}-{efforts[2]} {np.median(diff_h[:, 1]):.3f}, "
          f"{efforts[1]}-{efforts[2]} {np.median(diff_h[:, 2]):.3f}")
    print(f"  texts with identical router_entropy lists across efforts: "
          f"{sum(all(np.array_equal(rent[i, 0], rent[i, j]) for j in range(1, E)) for i in range(n))} of {n}")
    mx = np.zeros(h.shape[1])
    for s in range(0, h.shape[0], 512):
        mx = np.maximum(mx, np.abs(np.asarray(h[s:s + 512], dtype=np.float32)).max(axis=(0, 2)))
    print("  max |hidden| per layer index (0 = embeddings):", [int(x) for x in mx])
