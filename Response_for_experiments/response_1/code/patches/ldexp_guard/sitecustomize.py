"""Startup hook for Instruction 5's gpt-oss-120b features run ONLY (deviation approved by the user,
12 Oct). torch 2.12.1+cu132's torch.ldexp has no device guard: on tensors of cuda:1 with the current
device cuda:0 it raises CUDA illegal memory access. transformers' MXFP4 -> bf16 dequantization
(integrations/mxfp4.py, `torch.ldexp(sub, exp, out=sub)`) runs on each parameter's own card without
switching the current device, so every multi-card gpt-oss load crashes. This wrapper runs ldexp with
its input's card as the current device; the arithmetic, weights and results are unchanged.
"""
import torch

_ldexp = torch.ldexp


def _guarded_ldexp(input, other, *, out=None):
    if input.is_cuda:
        with torch.cuda.device(input.device):
            return _ldexp(input, other) if out is None else _ldexp(input, other, out=out)
    return _ldexp(input, other) if out is None else _ldexp(input, other, out=out)


torch.ldexp = _guarded_ldexp
