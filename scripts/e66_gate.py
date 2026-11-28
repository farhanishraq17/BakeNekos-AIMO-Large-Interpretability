"""E66-main's gate: does Qwen's E64 difficulty, broadcast to gpt-oss, beat K1's constants on the official rows?

`experiments/e66-main/E66_MAIN_PROTOCOL.md` was frozen before this script existed. P1 comes first: the vendored E64 table
must reproduce the cutoffs the E64 ZIP ships, or no label is read. Then, on the 37 labelled gpt-oss rows of
`train-main-v2` (revision `23791d9b`):

- G1 (gate): AUC of -(Qwen's predicted difficulty) >= 0.60, efforts pooled;
- G2 (gate): E66's decisions right on at least 26 rows (K1's per-effort constants: 25);
- R1-R3 (reported): G1's template-bootstrap CI; each effort; the rows on problems E64's D2 never read.

The labels are read here and nowhere in the build (`submission/make_e66_main.py`).

Run:  python scripts/e66_gate.py
"""

from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "submission"))
import familiarity_check as F  # noqa: E402  (its Mann-Whitney AUC and template-bootstrap CI)
import make_e64_main as E  # noqa: E402
import make_e66_main as X  # noqa: E402
import make_m11a as M  # noqa: E402
import pipeline as P  # noqa: E402

HEADING = "## E66-main's gate: E64's difficulty for gpt-oss (`scripts/e66_gate.py`)"
K1 = {"low": False, "medium": True, "high": True}
SHORT = {"Qwen/Qwen3.5-4B": "qwen", "Skywork/Skywork-OR1-Math-7B": "skywork",
         "allenai/Olmo-3-7B-Think": "olmo", "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": "deepseek"}  # E64's array names
TOLERANCE = 1e-5


def parity(table: pd.DataFrame) -> pd.DataFrame:
    """P1: each small model's p_m quantile over the 36, from the table, against the cutoff E64's ZIP ships."""
    with zipfile.ZipFile(E.SOURCE) as bundle:
        arrays = np.load(io.BytesIO(bundle.read("e64_difficulty.npz")))
        shipped = {m: float(arrays[f"{short}__cutoff"]) for m, short in SHORT.items()}
    rows = [dict(model_id=m, p_m=p, from_table=X.quantile(table, m, p), shipped=shipped[m]) for m, p in X.P_SMALL.items()]
    frame = pd.DataFrame(rows)
    frame["abs_diff"] = (frame.from_table - frame.shipped).abs()
    return frame


def official_rows(table: pd.DataFrame, cut: dict[str, float]) -> pd.DataFrame:
    """The 37 labelled gpt-oss rows, with Qwen's predicted difficulty and each rule's decision."""
    train = pd.read_parquet(X.TRAIN).dropna(subset=["is_robust"])
    small_problems = set(train[train.model_id != M.GPT_OSS].problem)  # D2 read these problems' labels
    rows = train[train.model_id == M.GPT_OSS].copy()
    rows["y"] = rows.is_robust.astype(bool)
    rows["template"] = rows.problem.map(P.template_id)
    rows["difficulty"] = table.loc[[P.key(t)[:16] for t in rows.problem], X.REFERENCE].to_numpy()
    rows["score"] = -rows.difficulty
    rows["e66"] = rows.difficulty <= rows.reasoning_effort.map(cut)
    rows["k1"] = rows.reasoning_effort.map(K1)
    rows["seen_by_d2"] = rows.problem.isin(small_problems)
    return rows.reset_index(drop=True)


def result() -> dict:
    table = X.predicted()
    keys = X.official_keys()
    p1 = parity(table)
    p1_pass = len(keys) == 36 and set(keys) <= set(table.index) and bool((p1.abs_diff <= TOLERANCE).all())
    out = dict(p1=p1, p1_pass=p1_pass, keys=len(keys))
    if not p1_pass:
        return out  # the protocol: no label is read until P1 passes
    cut = X.cutoffs(table)
    rows = official_rows(table, cut)
    y = rows.y.to_numpy()
    g1 = F.auc(rows.score.to_numpy(), y)
    lo, hi = F.template_ci(rows, "score")
    unseen = rows[~rows.seen_by_d2]
    per_effort = pd.DataFrame([dict(
        effort=e, rows=len(g), robust=int(g.y.sum()), cutoff=cut[e], p_e=X.P_GPTOSS[e],
        share_of_36_called_robust=float(np.mean(table.loc[keys, X.REFERENCE].to_numpy() <= cut[e])),
        e66_correct=int((g.e66 == g.y).sum()), k1_correct=int((g.k1 == g.y).sum()), always_robust_correct=int(g.y.sum()),
    ) for e, g in rows.groupby("reasoning_effort", sort=False)]).set_index("effort").loc[list(X.P_GPTOSS)].reset_index()
    out.update(
        cut=cut, rows=rows, n=len(rows), g1=g1, ci=(lo, hi), g1_pass=g1 >= 0.60,
        e66_correct=int((rows.e66 == rows.y).sum()), k1_correct=int((rows.k1 == rows.y).sum()),
        always_robust=int(rows.y.sum()), per_effort=per_effort,
        unseen=dict(rows=len(unseen), robust=int(unseen.y.sum()),
                    auc=F.auc(unseen.score.to_numpy(), unseen.y.to_numpy()),
                    e66_correct=int((unseen.e66 == unseen.y).sum()), k1_correct=int((unseen.k1 == unseen.y).sum())),
    )
    out["g2_pass"] = out["e66_correct"] >= 26
    return out


def section() -> str:
    if not X.TRAIN.exists() or not X.TABLE.exists():
        return f"{HEADING}\n\nNot run: train-main-v2 or the vendored E64 table is absent."
    r = result()
    text = [HEADING, "",
            "Pre-registered in `experiments/e66-main/E66_MAIN_PROTOCOL.md` (commit `dbfbc1f`) before this script existed. "
            "E66-main reads gpt-oss's problems with Qwen's E64 difficulty, against one cutoff per effort: the "
            "board's robust share in that cell, as a quantile of the 36 `train-main-v2` problems' predicted "
            "difficulty. Labels: the 37 labelled gpt-oss rows of `train-main-v2` at `23791d9b`.", "",
            f"**P1 (must pass first):** the vendored table reproduces E64's shipped cutoffs (tolerance {TOLERANCE}), "
            f"with {r['keys']} official problems keyed: **{'pass' if r['p1_pass'] else 'fail'}**.", "",
            P.markdown(r["p1"])]
    if not r["p1_pass"]:
        return "\n".join(text + ["", "P1 failed, so G1 and G2 were not read."])
    lo, hi = r["ci"]
    u = r["unseen"]
    text += ["",
             f"**G1 (gate: AUC >= 0.60):** AUC {r['g1']:.3f} on {r['n']} rows; R1, template-bootstrap 95% CI "
             f"[{lo:.3f}, {hi:.3f}]: **{'pass' if r['g1_pass'] else 'fail'}**.", "",
             f"**G2 (gate: at least 26 of {r['n']} right):** E66 {r['e66_correct']}, K1's constants {r['k1_correct']}, "
             f"always robust {r['always_robust']}: **{'pass' if r['g2_pass'] else 'fail'}**.", "",
             "R2, per effort:", "", P.markdown(r["per_effort"]), "",
             f"R3, the {u['rows']} rows whose problem has no labelled small-model row (E64's D2 never read them; "
             f"{u['robust']} robust): AUC {u['auc']:.3f}; E66 right on {u['e66_correct']}, K1's constants on "
             f"{u['k1_correct']}.", "",
             f"**Verdict: {'G1 and G2 pass; E66-main may be built, checked and uploaded once' if r['g1_pass'] and r['g2_pass'] else 'the gate fails; E66-main does not ship and 1010444 stays the Main ID'}.**"]
    return "\n".join(text)


if __name__ == "__main__":
    print(section())
