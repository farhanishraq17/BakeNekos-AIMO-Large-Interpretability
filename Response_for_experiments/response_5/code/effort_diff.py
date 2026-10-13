"""gpt-oss-120b: the range of router_load.npy, and where the low/medium/high chat prompts differ (the same
tokenizer, suffix and template call as jobs/forward.py, on a test question). CPU, the repository's .venv,
offline, with HF_HOME pointing at the model cache:

    HF_HOME=<model cache> HF_HUB_OFFLINE=1 python Response_for_experiments/response_5/code/effort_diff.py
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "jobs"))
import forward  # noqa: E402

a = np.asarray(np.load(ROOT / "data/features/gptoss-120b/router_load.npy", mmap_mode="r"))
print("router_load min %.6f max %.4f" % (float(a.min()), float(a.max())))
hf_id, revision, efforts = forward.MODELS["gptoss-120b"]
tokenizer, _ = forward.load_checked_tokenizer(hf_id, revision=revision, local_files_only=True)
p = {e: tokenizer.apply_chat_template([{"role": "user", "content": "What is 1+1?" + forward.SUFFIX}], add_generation_prompt=True,
                                      return_tensors="pt", return_dict=True, reasoning_effort=e)["input_ids"][0].tolist()
     for e in efforts}
print("prompt lengths:", {e: len(v) for e, v in p.items()})
d = [i for i in range(min(map(len, p.values()))) if len({p[e][i] for e in p}) > 1]
print("differing positions", d, {e: tokenizer.decode([p[e][i] for i in d]) for e in p})
print("context:", repr(tokenizer.decode(p[efforts[0]][max(0, d[0] - 4):d[0] + 2])))
