"""The White-Box ablation's text arm: E64-main and E66-main with problem length in place of the read-out.

`experiments/whitebox-ablation/WHITEBOX_ABLATION_PROTOCOL.md` froze this before any length was computed. Every cell keeps its
quantile of the 36 `train-main-v2` problems (E64's p_m; E66's p_e for gpt-oss), but the signal is the problem's
length in characters after whitespace normalisation, longer = harder, so no model is loaded. The two ZIPs are
measurements for the report, never prize IDs. No label is read here.

Run:  python submission/make_ablation_text.py   # -> dist/ablation/, then the CPU checks
"""

from __future__ import annotations

import hashlib
import importlib.util
import math
import tempfile
import zipfile
from pathlib import Path

import make_e64_main as E
import make_e66_main as X
import make_m11a as M
import numpy as np
import pandas as pd

OUT = {"e64": M.DIST / "ablation" / "ablation-e64-main-text.zip",
       "e66": M.DIST / "ablation" / "ablation-e66-main-text.zip"}
BRANCH = ('    effort = str(reasoning_effort or "default").strip().lower()\n',
          '    effort = str(reasoning_effort or "default").strip().lower()\n'
          "    cut = TEXT_CUTOFF.get((model_id, effort), TEXT_CUTOFF.get(model_id))\n"
          "    if cut is not None:  # the ablation's text arm: length in place of the hidden-state read-out\n"
          '        return [len(" ".join(p.split())) <= cut for p in problems]\n')


def length(text: str) -> int:
    return len(" ".join(text.split()))


def lengths() -> np.ndarray:
    """The 36 problems' lengths, one per small-track key, as E64's quantiles count them."""
    texts = {X.P.key(t)[:16]: t for t in pd.read_parquet(X.TRAIN, columns=["problem"]).problem}
    assert sorted(texts) == X.official_keys() and len(texts) == 36, len(texts)
    return np.array([length(t) for t in texts.values()])


def cutoffs(variant: str) -> dict:
    """Length cutoffs: each small model at p_m; for E66, each gpt-oss effort at p_e (E64 keeps K1's constants)."""
    lens = lengths()
    cut = {m: float(np.quantile(lens, p)) for m, p in X.P_SMALL.items()}
    if variant == "e66":
        cut.update({(M.GPT_OSS, e): float(np.quantile(lens, p)) for e, p in X.P_GPTOSS.items()})
    return cut


def entries(cut: dict) -> dict[str, bytes]:
    files = E.entries()
    text = files["solution.py"].decode("utf-8")
    edits = ((f"GPTOSS = {E.GPTOSS!r}\n",
              f"GPTOSS = {E.GPTOSS!r}\n"
              "# White-Box ablation, text arm: robust iff length <= the cell's quantile of the 36 problems' lengths\n"
              f"TEXT_CUTOFF = {cut!r}\n"), BRANCH)
    for old, new in edits:
        if text.count(old) != 1:
            raise SystemExit(f"expected exactly one {old!r} in E64-main's solution.py; the policy moved")
        text = text.replace(old, new)
    return {**files, "solution.py": text.encode("utf-8")}


def check(path: Path, cut: dict, variant: str) -> None:
    """C1 on CPU, from the extracted ZIP: members, no model load, an exact split per cell, gpt-oss per variant."""
    e64 = E.entries()
    with zipfile.ZipFile(path) as bundle:
        assert bundle.namelist() == E.SHIPPED, bundle.namelist()  # no small.txt: it scores 0.00
        for name in E.SHIPPED:
            if name != "solution.py":
                assert bundle.read(name) == e64[name], name
        with tempfile.TemporaryDirectory() as tmp:
            bundle.extractall(tmp)
            spec = importlib.util.spec_from_file_location("ablation_text", Path(tmp) / "solution.py")
            sol = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(sol)  # HERE = the extracted folder, as in the harness
            run_checks(sol, cut, variant)


def run_checks(sol, cut: dict, variant: str) -> None:
    assert sol.TEXT_CUTOFF == cut
    # a load would be caught by E64's own fallback, so record calls rather than raise
    loaded = []
    sol._load = lambda model_id: loaded.append(model_id) or (None, None)

    def call(model, problems, effort="default"):
        out = sol.are_robust(model, problems, reasoning_effort=effort)
        assert len(out) == len(problems) and all(type(v) is bool for v in out), (model, effort, out)
        return out

    def split(model, c, effort="default"):
        n = math.floor(c)
        assert call(model, ["x" * n, "x" * (n + 1), " \n" + "x" * n + "  "], effort) == [True, False, True], (model, effort)

    for model in M.SMALL_MODELS:
        split(model, cut[model])
    for effort in X.P_GPTOSS:
        for spelled in (effort, effort.upper()):
            if variant == "e66":
                split(M.GPT_OSS, cut[(M.GPT_OSS, effort)], spelled)
            else:
                assert call(M.GPT_OSS, ["x", "x" * 100000], spelled) == [E.GPTOSS[(M.GPT_OSS, effort)]] * 2, spelled
    assert call(M.GPT_OSS, ["x" * 100000]) == [True]  # default: robust, as in K1
    assert call(M.SMALL_MODELS[0], []) == []
    assert not loaded, loaded


def main() -> None:
    for variant, out in OUT.items():
        cut = cutoffs(variant)
        path = M.archive(out, entries(cut))
        check(path, cut, variant)
        print(f"{variant}: length cutoffs " + ", ".join(f"{k if isinstance(k, str) else k[1]} {v:g}" for k, v in cut.items()))
        print(f"{path.name} {path.stat().st_size} B sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    print("ablation-text: ok")


if __name__ == "__main__":
    main()
