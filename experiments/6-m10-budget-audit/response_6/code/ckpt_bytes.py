"""The four small checkpoints' weight bytes, and the check behind Response 6, Observation 5.

Reads only the safetensors headers of each pinned snapshot (no weights). forward.py's audit keeps the
previous model referenced while the next one loads, so each `peak_gb_after_load` after the first
should equal the previous model's weights plus the model's own. This prints both sides for every
audit file in response_6/. Qwen3.5-4B's checkpoint also holds `model.visual` and `mtp.*` tensors; its
own figure is compared with `model.language_model` alone, the part whose size its recorded peak
matches.

    AIMO_HF_HOME=<cache> python ckpt_bytes.py         # or --hf-home <cache>; falls back to HF_HOME
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import struct
import sys
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESP = ROOT / "Response_for_experiments" / "response_6"
SIZE = {"BF16": 2, "F16": 2, "F32": 4, "U8": 1, "I8": 1, "F8_E4M3": 1}
ORDER = ["qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b"]  # the audit's load order


def pinned_models() -> dict:
    """forward.py's MODELS, read without importing it (no torch needed), so the revisions are the audit's."""
    tree = ast.parse((ROOT / "jobs" / "forward.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "MODELS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("MODELS not found in jobs/forward.py")


def tensor_bytes(hf_home: Path, repo: str, revision: str) -> tuple[int, int, dict[str, int]]:
    snap = hf_home / "hub" / f"models--{repo.replace('/', '--')}" / "snapshots" / revision
    if not snap.is_dir():
        raise SystemExit(f"no snapshot at {snap}")
    total, n, prefixes = 0, 0, {}
    for f in sorted(snap.glob("*.safetensors")):
        with open(f, "rb") as fh:
            header = json.loads(fh.read(struct.unpack("<Q", fh.read(8))[0]))
        for name, t in header.items():
            if name == "__metadata__":
                continue
            b = prod(t["shape"]) * SIZE[t["dtype"]]
            total, n = total + b, n + 1
            prefix = ".".join(name.split(".")[:2])
            prefixes[prefix] = prefixes.get(prefix, 0) + b
    return total, n, prefixes


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--hf-home", type=Path, default=os.environ.get("AIMO_HF_HOME") or os.environ.get("HF_HOME"))
    args = p.parse_args()
    if not args.hf_home:
        sys.exit("set --hf-home, AIMO_HF_HOME or HF_HOME to the cache the audit mounted")
    models = pinned_models()
    own = {}
    for key in ORDER:
        repo, revision, _ = models[key]
        total, n, prefixes = tensor_bytes(args.hf_home, repo, revision)
        own[key] = prefixes["model.language_model"] if key == "qwen35-4b" else total
        print(f"{key}: {n} tensors, {total} bytes = {total / 1e9:.3f} GB; counted as loaded {own[key] / 1e9:.3f} GB; "
              f"by prefix GB {json.dumps({k: round(v / 1e9, 3) for k, v in prefixes.items()})}")
    for f in sorted(RESP.glob("run*_small.json")):
        audit = json.loads(f.read_text(encoding="utf-8"))["models"]
        print(f"\n{f.name}: peak_gb_after_load vs. previous model's weights + own (GB)")
        for i, key in enumerate(ORDER):
            expected = (own[ORDER[i - 1]] if i else 0) + own[key]
            got = audit[key]["peak_gb_after_load"] * 1e9
            print(f"  {key}: {'%.2f + ' % (own[ORDER[i - 1]] / 1e9) if i else ''}{own[key] / 1e9:.2f} = "
                  f"{expected / 1e9:.2f} vs. recorded {got / 1e9:.2f} (difference {(got - expected) / 1e9:+.3f})")


if __name__ == "__main__":
    main()
