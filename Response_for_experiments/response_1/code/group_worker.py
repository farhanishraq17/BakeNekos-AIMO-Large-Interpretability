"""fleet.py's worker on a group of cards (group_node.sh): one vLLM server over every card in
CUDA_VISIBLE_DEVICES, tensor-parallel, or pipeline-parallel when the count is not a power of two.

    group_worker.py worker --slot p0 --vram 24      (CUDA_VISIBLE_DEVICES=0,1)

Why: the fleet's last open work (15 Oct) is DeepSeek-R1-0528-Qwen3-8B, whose 98,304-token limit needs
~30 GB in one server (16 GB of bf16 weights plus one 106k-token sequence of KV cache), so a 24 GB card
alone cannot start it (three server failures per card, 11-15 Oct) and 23 such cards sat idle. Split
over two cards it fits. Units, leases, helpers and records are fleet.py's own; only the engine's
parallelism differs, which is GPU usage and leaves prompts, seeds and sampling as they are.

This file is not one of fleet.CODE_FILES, so editing it restarts no running worker; a group worker
still restarts itself, like every fleet worker, when fleet.py, runner.py or comp_job.sh change.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet  # noqa: E402
import runner  # noqa: E402

CARDS = [d for d in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if d.strip()]
# Full-attention models whose KV cache on a 24 GB group holds only a handful of long answers (dsr1:
# 193k tokens per pair, ~1.8 max-length sequences; answers average ~45k tokens). fleet.worker's 128
# lets the engine admit 128 at start, and the owner claims running + 16 = 144 requests that then queue
# for hours where helpers cannot take them (review, 15 Oct 04:00). 16 still exceeds what the cache runs.
KV_HEAVY = {"deepseek-ai/DeepSeek-R1-0528-Qwen3-8B", "allenai/Olmo-3-7B-Think"}
KV_HEAVY_SEQS = 16


class GroupServer(runner.Server):
    """fleet.worker asks for tp=1 on one card; here the server spans the whole group instead."""

    def __init__(self, hf_id, revision, max_model_len, tp, log_path, max_num_seqs=256, pp=1, gpus=None,
                 mem=None):
        n = len(CARDS)
        if n > 1 and tp == 1 and pp == 1 and gpus is None:
            # tensor parallelism needs the attention heads to divide evenly (32 query and 8 KV heads
            # here), which a power of two does; three cards share the layers as pipeline stages
            tp, pp = (n, 1) if n & (n - 1) == 0 else (1, n)
            if hf_id in KV_HEAVY:
                max_num_seqs = min(max_num_seqs, KV_HEAVY_SEQS)
        super().__init__(hf_id, revision, max_model_len, tp, log_path, max_num_seqs=max_num_seqs, pp=pp,
                         gpus=gpus, mem=mem)


runner.Server = GroupServer     # fleet.worker looks the class up on the module at each server start

if __name__ == "__main__":
    fleet.main()
