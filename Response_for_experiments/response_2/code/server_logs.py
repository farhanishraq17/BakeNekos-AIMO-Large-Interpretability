"""Response 2 §2 and §6.3: how the evaluated cells were served, from the fleet's logs (read-only).

    .venv/bin/python Response_for_experiments/response_2/code/server_logs.py

**Sources.** The fleet workers' vLLM logs (data/fleet/logs/<host>-<job>-g<N>.server.log; the
giants' and benchmark logs are left out). Each `vllm serve` launch writes a "=== <utc> <binary>
serve <model> --revision <rev> ..." header. The lines after it belong to that launch:
- the engine config (dtype=...);
- "Using <X> attention backend";
- for gpt-oss, "Using '<X>' Mxfp4 MoE backend".

The workers' "start server <model> tp=N [pp=M]" lines give the parallelism.

**Output.** Per model:
- launches, revisions and vLLM binaries (the binary shown from its env folder on);
- dtype;
- tp/pp;
- attention and MXFP4 backends by GPU type (common.GPU_OF_HOST).
"""
from __future__ import annotations

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import GPU_OF_HOST, LOGS, host_of, md_table  # noqa: E402

EVALUATED = {"Qwen/Qwen3.5-4B": "qwen35-4b", "Skywork/Skywork-OR1-Math-7B": "skywork-7b",
             "allenai/Olmo-3-7B-Think": "olmo3-7b-think", "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": "dsr1-qwen3-8b",
             "openai/gpt-oss-120b": "gptoss-120b-*"}
WORKER_LOG = re.compile(r"^(grn|notch)\d+-\d+-g\d+\.server\.log$")


def main() -> None:
    launches, revisions, binaries, dtypes = Counter(), defaultdict(Counter), Counter(), defaultdict(Counter)
    attention, moe = defaultdict(Counter), defaultdict(Counter)
    for log in sorted(LOGS.glob("*.server.log")):
        if not WORKER_LOG.match(log.name):
            continue
        gpu = GPU_OF_HOST.get(host_of(log.name), host_of(log.name))
        model = None
        with open(log, encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("=== "):
                    h = re.match(r"^=== \S+ (\S+) serve (\S+) --revision (\S+)", line)
                    model = h.group(2) if h and h.group(2) in EVALUATED else None
                    if model:
                        launches[model] += 1
                        revisions[model][h.group(3)] += 1
                        parts = Path(h.group(1)).parts
                        binaries["/".join(parts[parts.index("aimo_envs"):] if "aimo_envs" in parts else parts[-3:])] += 1
                    continue
                if model is None:
                    continue
                if (d := re.search(r"Initializing a V1 LLM engine .* dtype=torch\.(\w+)", line)):
                    dtypes[model][d.group(1)] += 1
                elif (a := re.search(r"Using (\w+) attention backend", line)):
                    attention[(model, gpu)][a.group(1)] += 1
                elif (m := re.search(r"Using '(\w+)' Mxfp4 MoE backend", line)):
                    moe[(model, gpu)][m.group(1)] += 1
    par = defaultdict(Counter)
    for log in sorted(LOGS.glob("*.worker.log")):
        with open(log, encoding="utf-8", errors="replace") as f:
            for line in f:
                if (s := re.search(r"start server (\S+) tp=(\d+)(?: pp=(\d+))?", line)) and s.group(1) in EVALUATED:
                    par[s.group(1)][f"tp={s.group(2)} pp={s.group(3) or 1}"] += 1

    print("## Launches, revisions, binaries, dtype, parallelism (§2)\n")
    print(md_table(["model", "cells", "launches", "--revision: launches", "dtype: engines", "start lines: tp/pp"],
                   [[m, EVALUATED[m], launches[m], ", ".join(f"{r}: {n}" for r, n in revisions[m].items()),
                     ", ".join(f"{d}: {n}" for d, n in dtypes[m].items()),
                     ", ".join(f"{p}: {n}" for p, n in par[m].items())] for m in EVALUATED], right={2}))
    print("\nvLLM binaries over all these launches: " + ", ".join(f"{b} ×{n}" for b, n in binaries.items()))

    print("\n## Attention and MXFP4 MoE backends by GPU type (§6.3)\n")
    keys = sorted(set(attention) | set(moe))
    print(md_table(["model", "GPU", "attention backend: engines", "MXFP4 MoE backend: engines"],
                   [[m, g, ", ".join(f"{a}: {n}" for a, n in attention[(m, g)].items()),
                     ", ".join(f"{a}: {n}" for a, n in moe[(m, g)].items()) or "—"] for m, g in keys], right=set()))


if __name__ == "__main__":
    main()
