"""The last tokens of the chat prompt jobs/forward.py builds, per model, on a test question: the same checked
tokenizer, suffix, pinned revision and apply_chat_template call (first effort for gpt-oss). CPU, the
repository's .venv, offline, with HF_HOME pointing at the model cache:

    HF_HOME=<model cache> HF_HUB_OFFLINE=1 python Response_for_experiments/response_5/code/prompt_tail.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "jobs"))
import forward  # noqa: E402  (MODELS, SUFFIX and the checked tokenizer, exactly as the run used them)

for key, (hf_id, revision, efforts) in forward.MODELS.items():
    tokenizer, _ = forward.load_checked_tokenizer(hf_id, revision=revision, local_files_only=True)
    kwargs = {"reasoning_effort": efforts[0]} if efforts[0] else {}
    ids = tokenizer.apply_chat_template([{"role": "user", "content": "What is 1+1?" + forward.SUFFIX}],
                                        add_generation_prompt=True, return_tensors="pt", return_dict=True,
                                        **kwargs)["input_ids"][0].tolist()
    print(f"{key}: last 4 tokens {[tokenizer.decode([i]) for i in ids[-4:]]!r}")
