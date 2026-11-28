"""Build a truncated DeepSeek-R1-0528 checkpoint (first N decoder layers, no MTP) for kernel tests.

Keeps tensor names, dtypes and bytes exactly; only drops tensors of layers >= N (incl. the MTP layer 61).
Writes each shard to a temp name, then renames (write-once). Usage: python make_trunc.py SRC OUT
"""
import hashlib, json, os, re, shutil, sys, time
from safetensors import safe_open
from safetensors.torch import save_file

SRC, OUT = sys.argv[1], sys.argv[2]
SHARD_BYTES = 5 * 2**30
cfg = json.load(open(f"{SRC}/config.json"))
N = cfg["first_k_dense_replace"] + 3
LAYER = re.compile(r"model\.layers\.(\d+)\.")

idx = json.load(open(f"{SRC}/model.safetensors.index.json"))
wm = idx["weight_map"]
keep = {k: v for k, v in wm.items() if not (m := LAYER.match(k)) or int(m.group(1)) < N}
print(f"N={N} keep {len(keep)}/{len(wm)} tensors from {len(set(keep.values()))} shards", flush=True)

os.makedirs(OUT, exist_ok=True)
# order: by source shard, then name, so each source file is opened once
by_src = {}
for k, f in keep.items():
    by_src.setdefault(f, []).append(k)

# plan output shards from header sizes
plan, cur, cur_b, sizes = [], [], 0, {}
for f in sorted(by_src):
    with safe_open(f"{SRC}/{f}", framework="pt") as h:
        for k in sorted(by_src[f]):
            sl = h.get_slice(k)
            shape = sl.get_shape()
            dt = sl.get_dtype()
            n = 1
            for s in shape:
                n *= s
            b = n * {"F8_E4M3": 1, "BF16": 2, "F32": 4, "F16": 2, "F8_E5M2": 1, "I32": 4, "I64": 8}[dt]
            sizes[k] = b
            if cur and cur_b + b > SHARD_BYTES:
                plan.append(cur); cur, cur_b = [], 0
            cur.append((f, k)); cur_b += b
plan.append(cur)
total = sum(sizes.values())
print(f"planned {len(plan)} shards, {total} bytes ({total/2**30:.2f} GiB)", flush=True)

new_map = {}
for i, items in enumerate(plan, 1):
    name = f"model-{i:05d}-of-{len(plan):05d}.safetensors"
    if os.path.exists(f"{OUT}/{name}"):
        for _, k in items:
            new_map[k] = name
        print(f"skip existing {name}", flush=True)
        continue
    t0 = time.time()
    tensors = {}
    srcs = {}
    for f, k in items:
        srcs.setdefault(f, []).append(k)
    for f, ks in srcs.items():
        with safe_open(f"{SRC}/{f}", framework="pt") as h:
            for k in ks:
                tensors[k] = h.get_tensor(k)
    tmp = f"{OUT}/.{name}.tmp"
    save_file(tensors, tmp, metadata={"format": "pt"})
    os.rename(tmp, f"{OUT}/{name}")
    for k in tensors:
        new_map[k] = name
    print(f"{name}: {len(tensors)} tensors {sum(sizes[k] for k in tensors)/2**30:.2f} GiB {time.time()-t0:.0f}s", flush=True)
    del tensors

assert set(new_map) == set(keep)
out_idx = {"metadata": {"total_size": total}, "weight_map": dict(sorted(new_map.items()))}
cfg["num_hidden_layers"] = N
cfg["num_nextn_predict_layers"] = 0
for fn, obj in (("model.safetensors.index.json", out_idx), ("config.json", cfg)):
    tmp = f"{OUT}/.{fn}.tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=2)
        fh.write("\n")
    os.rename(tmp, f"{OUT}/{fn}")
for fn in ("tokenizer.json", "tokenizer_config.json", "generation_config.json", "chat_template.jinja", "LICENSE", "README.md", "configuration_deepseek.py", "modeling_deepseek.py"):
    if os.path.exists(f"{SRC}/{fn}") and not os.path.exists(f"{OUT}/{fn}"):
        shutil.copyfile(f"{SRC}/{fn}", f"{OUT}/.{fn}.tmp")
        os.rename(f"{OUT}/.{fn}.tmp", f"{OUT}/{fn}")
print("done", flush=True)
