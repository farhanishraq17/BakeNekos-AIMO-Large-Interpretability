"""gpt-oss-120b's size as stored (MXFP4 blocks + scales) and after dequantization to bf16 (Response 6).

The pinned image has no `kernels` package, so transformers dequantizes the MXFP4 experts to bf16;
this computes what that costs, from the safetensors headers of the pinned snapshot alone (8-byte
length + JSON; no weights are read). An MXFP4 `*_blocks` uint8 tensor packs two FP4 values per byte,
its `*_scales` tensor (one exponent per 32 values) disappears on dequantization, and every other
tensor keeps its element count.

    AIMO_HF_HOME=<cache> python gptoss_size.py        # or --hf-home <cache>; falls back to HF_HOME
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import struct
import sys
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SIZE = {"BF16": 2, "F16": 2, "F32": 4, "U8": 1, "I8": 1, "F8_E4M3": 1}


def pinned_models() -> dict:
    """forward.py's MODELS, read without importing it (no torch needed), so the revision is the audit's."""
    tree = ast.parse((ROOT / "jobs" / "forward.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "MODELS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("MODELS not found in jobs/forward.py")


def snapshot(hf_home: Path, repo: str, revision: str) -> Path:
    path = hf_home / "hub" / f"models--{repo.replace('/', '--')}" / "snapshots" / revision
    if not path.is_dir():
        raise SystemExit(f"no snapshot at {path}")
    return path


def headers(snap: Path):
    for f in sorted(snap.glob("*.safetensors")):
        with open(f, "rb") as fh:
            header = json.loads(fh.read(struct.unpack("<Q", fh.read(8))[0]))
        yield from ((k, v) for k, v in header.items() if k != "__metadata__")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--hf-home", type=Path, default=os.environ.get("AIMO_HF_HOME") or os.environ.get("HF_HOME"))
    args = p.parse_args()
    if not args.hf_home:
        sys.exit("set --hf-home, AIMO_HF_HOME or HF_HOME to the cache the audit mounted")
    repo, revision, _ = pinned_models()["gptoss-120b"]
    stored = deq = mxfp4 = other = 0
    by_dtype: dict[str, int] = {}
    for name, t in headers(snapshot(args.hf_home, repo, revision)):
        numel = prod(t["shape"])
        nbytes = numel * SIZE[t["dtype"]]
        stored += nbytes
        by_dtype[t["dtype"]] = by_dtype.get(t["dtype"], 0) + nbytes
        if name.endswith("_blocks"):
            deq += 2 * numel
            mxfp4 += 2 * numel
        elif not name.endswith("_scales"):
            deq += numel
            other += numel
    gib = 2 ** 30
    # The card's total capacity, as the audit's own OOM message reports it.
    error = json.loads((ROOT / "Response_for_experiments" / "response_6" / "run1_gptoss_nosampling.json")
                       .read_text(encoding="utf-8"))["models"]["gptoss-120b"]["error"]
    card_gib = float(re.search(r"total capacity of ([0-9.]+) GiB", error).group(1))
    print(json.dumps({
        "model": f"{repo}@{revision}",
        "stored_bytes": stored, "stored_GiB": round(stored / gib, 2),
        "stored_by_dtype_GiB": {k: round(v / gib, 2) for k, v in by_dtype.items()},
        "params_after_dequant": deq, "mxfp4_params": mxfp4, "other_params": other,
        "bf16_bytes": 2 * deq, "bf16_GiB": round(2 * deq / gib, 1), "bf16_GB": round(2 * deq / 1e9, 1),
        "card_GiB": card_gib, "bf16_over_card": round(2 * deq / gib / card_gib, 2),
    }, indent=1))


if __name__ == "__main__":
    main()
