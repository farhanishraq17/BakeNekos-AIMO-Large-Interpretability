"""Verify glm-trunc against the original: every tensor of layers < N + non-layer tensors present,
nothing extra, same dtype/shape/bytes. Usage: python verify_trunc.py SRC OUT"""
import json, re, sys
import torch
from safetensors import safe_open

SRC, OUT = sys.argv[1], sys.argv[2]
cfg = json.load(open(f"{OUT}/config.json"))
ocfg = json.load(open(f"{SRC}/config.json"))
N = cfg["num_hidden_layers"]
LAYER = re.compile(r"model\.layers\.(\d+)\.")
wm = json.load(open(f"{SRC}/model.safetensors.index.json"))["weight_map"]
nm = json.load(open(f"{OUT}/model.safetensors.index.json"))["weight_map"]
want = {k for k in wm if not (m := LAYER.match(k)) or int(m.group(1)) < N}
print("N", N, "nextn", cfg["num_nextn_predict_layers"], "first_k_dense", cfg["first_k_dense_replace"])
print("orig tensors", len(wm), "expected kept", len(want), "index entries", len(nm))
print("missing", sorted(want - set(nm))[:5], len(want - set(nm)))
print("extra", sorted(set(nm) - want)[:5], len(set(nm) - want))
diff = {k for k in set(cfg) | set(ocfg) if cfg.get(k) != ocfg.get(k)}
print("config keys changed:", sorted(diff))
print("quantization_config identical:", cfg["quantization_config"] == ocfg["quantization_config"])
# actual shard contents (not just the index)
actual = {}
for f in sorted(set(nm.values())):
    with safe_open(f"{OUT}/{f}", framework="pt") as h:
        for k in h.keys():
            actual[k] = f
print("tensors in shards", len(actual), "index==shards", actual == nm)
per_layer = {}
for k in actual:
    m = LAYER.match(k)
    per_layer[m.group(1) if m else "-"] = per_layer.get(m.group(1) if m else "-", 0) + 1
print("per layer counts", dict(sorted(per_layer.items(), key=lambda x: (x[0] != "-", int(x[0]) if x[0] != "-" else -1))))
bad = 0
nbytes = 0
by_out = {}
for k, f in nm.items():
    by_out.setdefault(f, []).append(k)
for f, ks in sorted(by_out.items()):
    with safe_open(f"{OUT}/{f}", framework="pt") as ho:
        for k in ks:
            with safe_open(f"{SRC}/{wm[k]}", framework="pt") as hs:
                a, b = ho.get_tensor(k), hs.get_tensor(k)
            nbytes += a.numel() * a.element_size()
            if a.dtype != b.dtype or a.shape != b.shape or not torch.equal(a.view(torch.uint8), b.view(torch.uint8)):
                bad += 1
                print("MISMATCH", k)
    print(f, "checked", len(ks), flush=True)
dt = {}
for f, ks in by_out.items():
    with safe_open(f"{OUT}/{f}", framework="pt") as ho:
        for k in ks:
            d = str(ho.get_slice(k).get_dtype())
            dt[d] = dt.get(d, 0) + 1
print("dtypes", dt)
print("byte-identical mismatches", bad, "bytes compared", nbytes)
