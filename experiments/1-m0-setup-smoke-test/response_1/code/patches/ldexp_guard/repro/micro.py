"""Minimal repro of the gpt-oss multi-card load crash: run transformers' own MXFP4 -> bf16 conversion
on real checkpoint tensors (one MoE layer's blocks and scales) placed on cuda:1."""
import glob, json, sys, torch
from safetensors import safe_open
from transformers.integrations.mxfp4 import convert_moe_packed_tensors

snap = glob.glob("/scratch/general/vast/u1592009/aimo_hf/hub/models--openai--gpt-oss-120b/snapshots/*/")[0]
idx = json.load(open(snap + "model.safetensors.index.json"))["weight_map"]
layer = int(sys.argv[2]) if len(sys.argv) > 2 else 4
kb, ks = f"model.layers.{layer}.mlp.experts.gate_up_proj_blocks", f"model.layers.{layer}.mlp.experts.gate_up_proj_scales"
def get(k):
    with safe_open(snap + idx[k], framework="pt", device="cpu") as f:
        return f.get_tensor(k)
blocks, scales = get(kb), get(ks)
print("blocks", tuple(blocks.shape), blocks.dtype, "scales", tuple(scales.shape), scales.dtype, flush=True)
mode = sys.argv[1]
if mode == "cur0":      # tensors on cuda:1, current device stays cuda:0 (what the loader does)
    torch.cuda.set_device(0)
elif mode == "cur1":    # tensors on cuda:1 and current device cuda:1
    torch.cuda.set_device(1)
b, s = blocks.to("cuda:1"), scales.to("cuda:1")
out = convert_moe_packed_tensors(b, s)
torch.cuda.synchronize(1)
print(mode, "ok", tuple(out.shape), out.dtype, out.device, float(out.float().abs().mean()), flush=True)
