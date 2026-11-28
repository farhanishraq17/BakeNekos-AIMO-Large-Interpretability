"""E66-main: E64-main, with gpt-oss's cases read by Qwen's E64 difficulty (LF-36).

`experiments/e66-main/E66_MAIN_PROTOCOL.md` fixed this rule before any number was read. Robustness is a property of
the problem (LF-12), so gpt-oss's problems get the small models' hidden-state read-out. Qwen loads, E64's
Qwen ridges read the problem's difficulty, and the problem is robust iff that is at or below the cutoff for
gpt-oss's effort. Each cutoff is the `P_GPTOSS` quantile of Qwen's predicted difficulty over the 36
`train-main-v2` problems, E64's own calibration population. `P_GPTOSS` is the board's robust share in that
gpt-oss cell, as E64 took each small model's share from its probes. K1's per-effort constants stay as the
fallback. Every member but `solution.py` ships as in E64-main.

No label is read here; `scripts/e66_gate.py` reads them, and nothing it computes changes this build.

Run:  python submission/make_e66_main.py   # -> dist/solution-e66-main.zip, then the CPU checks
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
import tempfile
import zipfile
from pathlib import Path

import make_e64_main as E
import make_m11a as M
import numpy as np
import pandas as pd

sys.path.insert(0, str(M.ROOT / "scripts"))
import pipeline as P  # noqa: E402

TABLE = M.SMALL_TRACK / "runs" / "e64" / "predicted_difficulty.csv"
TRAIN = M.ROOT / "data" / "hf" / "train-main-v2" / "data" / "train-00000-of-00001.parquet"
OUT = M.DIST / "solution-e66-main.zip"
REFERENCE = "Qwen/Qwen3.5-4B"  # the model whose trace length the ridges fit, and the cheapest load of the four
P_GPTOSS = {"low": 2 / 5, "medium": 2 / 3, "high": 2 / 3}  # robust cases / cases per gpt-oss cell (LF-33)
P_SMALL = {"Qwen/Qwen3.5-4B": 0.6, "Skywork/Skywork-OR1-Math-7B": 1 / 3, "allenai/Olmo-3-7B-Think": 1 / 3,
           "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": 2 / 3}  # E64's own p_m: the gate's parity check (P1)


def official_keys() -> list[str]:
    """The 36 `train-main-v2` problems, keyed as the small track keys them."""
    return sorted({P.key(text)[:16] for text in pd.read_parquet(TRAIN, columns=["problem"]).problem})


def predicted() -> pd.DataFrame:
    """E64's predicted difficulty: one row per problem key, one column per small model."""
    return pd.read_csv(TABLE, index_col=0)


def quantile(table: pd.DataFrame, model: str, p: float) -> float:
    return float(np.quantile(table.loc[official_keys(), model].to_numpy(), p))  # as train/eval_e64.py cuts


def cutoffs(table: pd.DataFrame | None = None) -> dict[str, float]:
    table = predicted() if table is None else table
    return {effort: quantile(table, REFERENCE, p) for effort, p in P_GPTOSS.items()}


def edits(cut: dict[str, float]) -> tuple[tuple[str, str], ...]:
    branch = (
        "    if (model_id, effort) in GPTOSS:  # Main Track: one constant per gpt-oss effort (K1, LF-24)\n"
        "        return [GPTOSS[(model_id, effort)]] * len(problems)\n"
        "    fallback = [CONSTANTS.get(model_id, False)] * len(problems)\n"
        "    short = SHORT.get(model_id)\n")
    return (
        (f"GPTOSS = {E.GPTOSS!r}\n",
         f"GPTOSS = {E.GPTOSS!r}\n"
         "# E66 (LF-36): gpt-oss reads Qwen's difficulty against one cutoff per effort; GPTOSS is its fallback\n"
         f"GPTOSS_CUTOFF = {cut!r}\nREFERENCE = {REFERENCE!r}\n"),
        (branch,
         "    gptoss = (model_id, effort) in GPTOSS\n"
         "    # Main Track (E66, LF-12): a problem's label is shared across models, so gpt-oss's problems are read\n"
         "    # with Qwen's difficulty, against a cutoff per effort; K1's per-effort constant is the fallback\n"
         "    fallback = [GPTOSS[(model_id, effort)] if gptoss else CONSTANTS.get(model_id, False)] * len(problems)\n"
         "    reader = REFERENCE if gptoss else model_id\n"
         "    short = SHORT.get(reader)\n"),
        ("        tokenizer, model = _load(model_id)\n", "        tokenizer, model = _load(reader)\n"),
        ('        cutoff = float(arrays[f"{short}__cutoff"])\n',
         '        cutoff = GPTOSS_CUTOFF[effort] if gptoss else float(arrays[f"{short}__cutoff"])\n'),
    )


def entries(cut: dict[str, float]) -> dict[str, bytes]:
    files = E.entries()
    text = files["solution.py"].decode("utf-8")
    for old, new in edits(cut):
        if text.count(old) != 1:
            raise SystemExit(f"expected exactly one {old!r} in E64-main's solution.py; the policy moved")
        text = text.replace(old, new)
    return {**files, "solution.py": text.encode("utf-8")}


def check(path: Path, cut: dict[str, float]) -> None:
    """On CPU, from the extracted ZIP: E64-main's checks, then the gpt-oss broadcast itself."""
    e64 = E.entries()
    with zipfile.ZipFile(path) as bundle:
        assert bundle.namelist() == E.SHIPPED, bundle.namelist()  # no small.txt: it scores 0.00
        for name in E.SHIPPED:
            if name != "solution.py":
                assert bundle.read(name) == e64[name], name
        with tempfile.TemporaryDirectory() as tmp:
            bundle.extractall(tmp)
            spec = importlib.util.spec_from_file_location("e66_main", Path(tmp) / "solution.py")
            sol = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sol)
            arrays = dict(np.load(Path(tmp) / "e64_difficulty.npz"))
            assert sol.GPTOSS_CUTOFF == cut and sol.REFERENCE == REFERENCE
            # E64-main's checks hold unchanged: a failed load gives K1's constants per effort, and the
            # small models keep their own cutoffs and fallbacks
            E.run_checks(sol, arrays)
            broadcast_checks(sol, cut)


def broadcast_checks(sol, cut: dict[str, float]) -> None:
    """gpt-oss loads Qwen, reads with Qwen's arrays, and splits exactly at each effort's cutoff."""
    loaded, read = [], []
    sol._load = lambda model_id: loaded.append(model_id) or (None, None)
    sol.mean_states = lambda tokenizer, model, problem, prompt: problem
    sol.difficulty = lambda arrays, short, states: read.append(short) or float(states)
    for effort, c in cut.items():
        for spelled in (effort, effort.upper()):
            out = sol.are_robust(M.GPT_OSS, [str(c - 0.01), str(c), str(c + 0.01)], reasoning_effort=spelled)
            assert out == [True, True, False] and all(type(v) is bool for v in out), (spelled, out)
    assert set(loaded) == {REFERENCE} and set(read) == {"qwen"}, (loaded, read)
    loaded.clear()
    assert sol.are_robust(M.GPT_OSS, ["1.0"], reasoning_effort="default") == [True] and not loaded  # never loads
    assert sol.are_robust(M.GPT_OSS, [], reasoning_effort="low") == []


def main() -> None:
    cut = cutoffs()
    path = M.archive(OUT, entries(cut))
    check(path, cut)
    print("gpt-oss cutoffs (Qwen's predicted difficulty): " + ", ".join(f"{e} {c:.4f}" for e, c in cut.items()))
    print(f"{path.name} {path.stat().st_size} B sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    print("e66-main: ok")


if __name__ == "__main__":
    main()
