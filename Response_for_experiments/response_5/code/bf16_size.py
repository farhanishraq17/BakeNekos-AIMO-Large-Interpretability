"""Size of gpt-oss-120b once transformers dequantizes its MXFP4 expert weights to bf16, from the pinned
checkpoint's safetensors headers only (no weights are read). CPU, the repository's .venv, offline, with
HF_HOME pointing at the model cache:

    HF_HOME=<model cache> HF_HUB_OFFLINE=1 python Response_for_experiments/response_5/code/bf16_size.py
"""

import json
import math
import struct
import sys
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "jobs"))
import forward  # noqa: E402  (the pinned revision)

hf_id, revision, _ = forward.MODELS["gptoss-120b"]
snap = Path(snapshot_download(hf_id, revision=revision, local_files_only=True))
numel, dtypes = {"packed_u8": 0, "scales": 0, "other": 0}, {}
for f in sorted(snap.glob("model-*.safetensors")):
    with open(f, "rb") as fh:
        header = json.loads(fh.read(struct.unpack("<Q", fh.read(8))[0]))
    for k, v in header.items():
        if k == "__metadata__":
            continue
        e = math.prod(v["shape"])
        dtypes[v["dtype"]] = dtypes.get(v["dtype"], 0) + e
        if k.endswith("_blocks"):
            numel["packed_u8"] += e        # each uint8 holds two FP4 values
        elif k.endswith("_scales"):
            numel["scales"] += e           # one E8M0 scale per 32 values; gone after dequantization
        else:
            numel["other"] += e
params = 2 * numel["packed_u8"] + numel["other"]
print(f"{hf_id} @ {revision}")
print("checkpoint dtypes (elements):", dtypes)
print("packed uint8 elements:", numel["packed_u8"], "-> FP4 values:", 2 * numel["packed_u8"], "| scale elements:", numel["scales"])
print("non-expert (bf16) elements:", numel["other"])
print("parameters after dequantization:", params)
print("bf16 bytes: %d = %.1f GiB = %.1f GB" % (2 * params, 2 * params / 2**30, 2 * params / 1e9))
