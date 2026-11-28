"""The generalisation rule's label check (fixed 14 Oct, LF-31), on Response 4's labels.

A setting ships only if, on the `recent` split (problems the models are unlikely to have seen, like
the private test set), its ranking's AUC in the shipped direction has a template-bootstrap 95% CI
lower bound above 0.5, pooled over the cells it ranks. This script scores every ranking the
K-series ships or proposes, on our labels (`label_official_cuts`, >= 3 families). Calibration is
reported beside it (published problems, the other half of LF-22's question) and gates nothing.

The settings and the procedure were written before any of these AUCs was computed. Our labels
fail G-M3 (LF-29), whose pre-registered consequence is to stop using them, so this check is
evidence for the team's decision on that, not a licence to ship.

Every score is oriented the way the setting ships it, higher = called robust. Familiarity scores
are a model's NLL percentile among the 672 originals (`familiarity_check.features`), so they pool
across models; K17 averages two scorers' percentiles, as `make_k.py` averages their ranks.

Run: python scripts/generalisation_check.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import familiarity_check as F  # noqa: E402
import pipeline as P  # noqa: E402

LABELS = ROOT / "experiments" / "4-m2-variants-and-labels" / "response_4" / "labels.parquet"
HEADING = "## Generalisation check on our labels (`scripts/generalisation_check.py`)"
RESAMPLES, SEED = 2000, 20261014  # the rule's freeze date
SMALL = ["qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b"]
GPTOSS = ["gptoss-120b-low", "gptoss-120b-medium", "gptoss-120b-high"]


def own(rows: pd.DataFrame, table: pd.DataFrame) -> pd.Series:
    """The cell's own model's value for each row (gpt-oss's bare-text NLL is the same at every effort)."""
    column = rows.model_key.where(~rows.model_key.isin(GPTOSS), "gptoss")
    return pd.Series([table.at[p, c] for p, c in zip(rows.problem_id, column)], index=rows.index)


def familiar(*scorers: str):
    """Score = minus the mean NLL percentile of `scorers` ("own" = the cell's own model)."""
    def score(rows, pct, drift):
        cols = [own(rows, pct) if s == "own" else rows.problem_id.map(pct[s]) for s in scorers]
        return -sum(cols) / len(cols)
    return score


def own_drift(rows, pct, drift):
    return -own(rows, drift)


def consensus(rows, pct, drift):
    return -rows.problem_id.map(pct.mean(axis=1))


# (setting, the cells it ranks, score). What ships today is K1 (own NLL on the small models);
# K15-K18 are built and not uploaded; the last three are candidate scores that wait for labels (§6).
SETTINGS = [
    ("K1: small models, own NLL (e27k)", SMALL, familiar("own")),
    ("K18: Olmo and DeepSeek, by Qwen's NLL", ["olmo3-7b-think", "dsr1-qwen3-8b"], familiar("qwen35-4b")),
    ("K15: gpt-oss, by Qwen's NLL", GPTOSS, familiar("qwen35-4b")),
    ("K16: gpt-oss, by Skywork's NLL", GPTOSS, familiar("skywork-7b")),
    ("K17: gpt-oss, by Qwen's and Skywork's NLL", GPTOSS, familiar("qwen35-4b", "skywork-7b")),
    ("K19: gpt-oss, own NLL (needs MXFP4 at test time)", GPTOSS, familiar("own")),
    ("consensus NLL percentile, every cell", SMALL + GPTOSS, consensus),
    ("typos drift, small models, own", SMALL, own_drift),
]


def load() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Our labelled pairs, and problems x scorer tables of NLL percentile and typos drift."""
    labels = pd.read_parquet(LABELS)
    labels = labels[labels.label_official_cuts.notna()].copy()
    labels["y"] = labels.label_official_cuts.astype(bool)
    feat = F.features()
    scorer = {P.MODELS[k]["hf_id"]: ("gptoss" if k in GPTOSS else k) for k in SMALL + GPTOSS}
    feat["scorer"] = feat.model_id.map(scorer)
    return (labels, feat.pivot(index="problem_id", columns="scorer", values="pct"),
            feat.pivot(index="problem_id", columns="scorer", values="drift"))


def bootstrap(rows: pd.DataFrame) -> tuple[float, float]:
    """95% percentile CI of the AUC, resampling templates (small track, Finding 34)."""
    rng = np.random.default_rng(SEED)
    groups = list(rows.groupby("template_id").indices.values())
    score, y = rows.score.to_numpy(), rows.y.to_numpy()
    stats = []
    for pick in rng.integers(len(groups), size=(RESAMPLES, len(groups))):
        i = np.concatenate([groups[k] for k in pick])
        stats.append(F.auc(score[i], y[i]))
    return tuple(np.nanpercentile(stats, [2.5, 97.5]))


def evaluate(labels: pd.DataFrame, pct: pd.DataFrame, drift: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    pooled, cells = [], []
    for name, keys, score in SETTINGS:
        for split in ("recent", "calibration"):
            rows = labels[labels.model_key.isin(keys) & labels.split.eq(split)].copy()
            rows["score"] = score(rows, pct, drift)
            assert rows.score.notna().all(), f"{name}: a labelled problem has no features"
            lo, hi = bootstrap(rows)
            pooled.append(dict(setting=name, split=split, pairs=len(rows), templates=rows.template_id.nunique(),
                               robust_share=rows.y.mean(), auc=F.auc(rows.score.to_numpy(), rows.y.to_numpy()),
                               ci_low=lo, ci_high=hi,
                               rule="pass" if split == "recent" and lo > 0.5 else "fail" if split == "recent" else "—"))
            if split == "recent":
                cells += [dict(setting=name, model_key=m, pairs=len(g), robust_share=g.y.mean(),
                               auc=F.auc(g.score.to_numpy(), g.y.to_numpy()))
                          for m, g in rows.groupby("model_key")]
    return pd.DataFrame(pooled), pd.DataFrame(cells)


def section() -> str:
    if not LABELS.exists() or not (F.FEATURES / "qwen35-4b" / "index.jsonl.gz").exists():
        return f"{HEADING}\n\nNot run: Response 4's labels or Response 5's features are absent."
    pooled, cells = evaluate(*load())
    return (f"{HEADING}\n\nThe generalisation rule's label check: on `recent`, a setting passes if its AUC in the shipped "
            "direction (higher score = called robust) has a template-bootstrap 95% CI lower bound above 0.5, "
            f"pooled over the cells it ranks ({RESAMPLES:,} resamples, seed {SEED}). Labels: Response 4's "
            "`label_official_cuts`, which fail G-M3 (LF-29). Calibration is reported and gates nothing.\n\n"
            + P.markdown(pooled) + "\n\nPer cell, on `recent`:\n\n" + P.markdown(cells))


def selfcheck() -> None:
    """Orientation: a score that matches the label scores AUC 1, and gpt-oss cells read the shared column."""
    rows = pd.DataFrame(dict(problem_id=["a", "b", "a"], model_key=["qwen35-4b", "qwen35-4b", "gptoss-120b-low"],
                             y=[True, False, True]))
    pct = pd.DataFrame({"qwen35-4b": [0.1, 0.9], "gptoss": [0.2, 0.8]}, index=["a", "b"])
    score = familiar("own")(rows, pct, pct)
    assert list(score) == [-0.1, -0.9, -0.2], list(score)
    assert F.auc(score.to_numpy(), rows.y.to_numpy()) == 1.0


if __name__ == "__main__":
    selfcheck()
    print(section())
