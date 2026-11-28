"""E64-main: the small track's per-problem difficulty rule, with K1's gpt-oss constants (LF-35).

E64 (small-track Finding 88) reads difficulty from one forward pass: the scored model's prompt
states, mean-pooled per layer under the baseline's system prompt, through per-layer ridges fitted
to Qwen's log trace length on 497 olympiad problems; easier than the model's cutoff = robust. It
covers all four small models, Qwen included, and is per-problem, so it suits the per-case harness
(LF-33). Every member of its ZIP ships unchanged except `solution.py`, which gains one branch:
gpt-oss-120b answers K1's per-effort constants (LF-24) and is never loaded. `small.txt` is dropped.

The source is a byte-identical copy of the small track's `dist/solution-e64-difficulty-small.zip`
(commit `bb89bdd`; README.md, "Vendored files").

Run:  python submission/make_e64_main.py   # -> dist/solution-e64-main.zip, then the CPU checks
"""

from __future__ import annotations

import hashlib
import importlib.util
import tempfile
import zipfile
from pathlib import Path

import make_m11a as M
import numpy as np

SOURCE = M.SMALL_TRACK / "dist" / "solution-e64-difficulty-small.zip"
OUT = M.DIST / "solution-e64-main.zip"
SHIPPED = ["e64_difficulty.npz", "solution.py", "system_prompt.txt", "tokenizer_check.py"]
GPTOSS = {(M.GPT_OSS, "low"): False, (M.GPT_OSS, "medium"): True, (M.GPT_OSS, "high"): True}
EDITS = (
    # gpt-oss at an effort the harness never sends (default) stays robust, as in M11a and K1
    ('CONSTANTS = {"Qwen/Qwen3.5-4B": True, "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": True}',
     'CONSTANTS = {"Qwen/Qwen3.5-4B": True, "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": True, '
     f'"{M.GPT_OSS}": True}}\nGPTOSS = {GPTOSS!r}'),
    ("    problems = list(problems)\n    fallback = [CONSTANTS.get(model_id, False)] * len(problems)\n",
     "    problems = list(problems)\n"
     '    effort = str(reasoning_effort or "default").strip().lower()\n'
     "    if (model_id, effort) in GPTOSS:  # Main Track: one constant per gpt-oss effort (K1, LF-24)\n"
     "        return [GPTOSS[(model_id, effort)]] * len(problems)\n"
     "    fallback = [CONSTANTS.get(model_id, False)] * len(problems)\n"),
)


def entries() -> dict[str, bytes]:
    with zipfile.ZipFile(SOURCE) as bundle:
        files = {name: bundle.read(name) for name in SHIPPED}  # small.txt is left behind
    text = files["solution.py"].decode("utf-8")
    for old, new in EDITS:
        if text.count(old) != 1:
            raise SystemExit(f"expected exactly one {old!r} in E64's solution.py; the policy moved")
        text = text.replace(old, new)
    return {**files, "solution.py": text.encode("utf-8")}


def check(path: Path) -> None:
    """On CPU, from the extracted ZIP: members, gpt-oss's constants, each cutoff, the fallbacks."""
    with zipfile.ZipFile(path) as bundle, zipfile.ZipFile(SOURCE) as source:
        assert bundle.namelist() == SHIPPED, bundle.namelist()  # no small.txt: it scores 0.00
        for name in SHIPPED[:1] + SHIPPED[2:]:  # everything but solution.py is E64's, byte for byte
            assert bundle.read(name) == source.read(name), name
        with tempfile.TemporaryDirectory() as tmp:
            bundle.extractall(tmp)
            spec = importlib.util.spec_from_file_location("e64_main", Path(tmp) / "solution.py")
            sol = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sol)  # HERE = the extracted folder, as in the harness
            arrays = dict(np.load(Path(tmp) / "e64_difficulty.npz"))
            run_checks(sol, arrays)


def run_checks(sol, arrays: dict) -> None:
    def call(model, problems, effort="default"):
        out = sol.are_robust(model, problems, reasoning_effort=effort)  # the harness's keyword
        assert len(out) == len(problems) and all(type(v) is bool for v in out), (model, effort, out)
        return out

    sol._load = lambda *_: 1 / 0  # gpt-oss must never load a model
    for effort, want in (("low", False), ("medium", True), ("high", True), ("Low", False), ("default", True)):
        assert call(M.GPT_OSS, ["p"] * 3, effort) == [want] * 3, effort
    for model in M.SMALL_MODELS:  # any failure: the model's constant
        assert call(model, ["a", "b"]) == [sol.CONSTANTS.get(model, False)] * 2, model
    # stubs: the problem text is its difficulty, so each model's cutoff is read exactly (<= is robust)
    sol._load = lambda model_id: (None, None)
    sol.mean_states = lambda tokenizer, model, problem, prompt: problem
    real_difficulty, sol.difficulty = sol.difficulty, lambda arrays, short, states: float(states)
    for model, short in sol.SHORT.items():
        cutoff = float(arrays[f"{short}__cutoff"])
        assert call(model, [str(cutoff - 0.01), str(cutoff), str(cutoff + 0.01)]) == [True, True, False], model
        # the real read-out on mean states is finite: one value per layer and hidden unit
        states = arrays[f"{short}__mean"].astype(np.float32)
        assert np.isfinite(real_difficulty(arrays, short, states)), model
    assert call(M.SMALL_MODELS[0], []) == []


def main() -> None:
    path = M.archive(OUT, entries())
    check(path)
    print(f"{path.name} {path.stat().st_size} B sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    print("e64-main: ok")


if __name__ == "__main__":
    main()
