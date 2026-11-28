"""Does familiarity separate the official labels? The small track's `e27k` signal, on this track's rows.

Response 5 committed, for every evaluated model, the mean token NLL of each bare problem text and of
its 4 `typos` rewrites (`index.jsonl.gz`). Until Instruction 4's labels arrive, the only labels are
train-main-v2's 71, over 33 problems, so this is a first look that gates nothing: G-M6 and G-M7 are
scored on our own labels (PLAN §4.5).

Every score is oriented the way `e27k` reads it, higher = "call it robust" (familiar = robust), so
an AUC below 0.5 means the reverse direction holds on these rows:

- own NLL: minus the model's own mean NLL of the bare problem;
- consensus: minus the mean, over the five models, of each model's NLL percentile among the 672
  originals; one score per problem, broadcast to every row (LF-12);
- typos drift: minus the model's mean NLL rise from the original to its 4 typos rewrites (M7's
  cheap analogue: a brittle model is more surprised by surface noise).

CIs resample problem templates, not rows (small track, Finding 34), 2,000 times with a fixed seed.

Run: python scripts/familiarity_check.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pipeline as P  # noqa: E402

FEATURES = ROOT / "experiments" / "5-forward-features" / "response_5"
TRAIN = ROOT / "data" / "hf" / "train-main-v2" / "data" / "train-00000-of-00001.parquet"
# Response 5 extracted gpt-oss once (folder `gptoss-120b`); its bare-text NLL is the same at every effort.
FEATURE_DIR = {m["hf_id"]: ("gptoss-120b" if k.startswith("gptoss") else k)
               for k, m in P.MODELS.items() if m["role"] == "evaluated"}
RESAMPLES = 2000


def features() -> pd.DataFrame:
    """One row per (model_id, problem_id): own NLL, typos drift and NLL percentile among the originals."""
    rows = []
    for model_id, folder in sorted(set(FEATURE_DIR.items())):
        index = pd.read_json(FEATURES / folder / "index.jsonl.gz", lines=True)
        index = index.drop_duplicates("text_id")  # gpt-oss: three effort rows per text, same bare NLL
        orig = index[index.kind == "original"].set_index("problem_id").nll_mean
        typos = index[index.kind == "typos"].groupby("problem_id").nll_mean.mean()
        rows.append(pd.DataFrame({"model_id": model_id, "nll": orig, "drift": typos - orig,
                                  "pct": orig.rank(pct=True)}).rename_axis("problem_id").reset_index())
    return pd.concat(rows, ignore_index=True)


def official(feat: pd.DataFrame) -> pd.DataFrame:
    """The 71 labelled official rows, with problem_id, template and the three scores."""
    train = pd.read_parquet(TRAIN).dropna(subset=["is_robust"])
    train["problem_id"] = ["tm2:" + P.key(t)[:12] for t in train.problem]
    train["template"] = train.problem.map(P.template_id)
    rows = train.merge(feat, on=["model_id", "problem_id"], how="left", validate="many_to_one")
    assert rows.nll.notna().all(), "every official row has its model's features"
    consensus = feat.groupby("problem_id").pct.mean()
    return rows.assign(y=rows.is_robust.astype(bool), own=-rows.nll, typos_drift=-rows.drift,
                       consensus=-rows.problem_id.map(consensus))


def auc(score: np.ndarray, y: np.ndarray) -> float:
    """Mann-Whitney AUC of `score` for y = True (ties count half); nan when one class is absent."""
    n1, n0 = int(y.sum()), int((~y).sum())
    if not n1 or not n0:
        return float("nan")
    ranks = pd.Series(score).rank().to_numpy()
    return (ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def template_ci(rows: pd.DataFrame, column: str) -> tuple[float, float]:
    """95% percentile CI of the AUC, resampling templates with replacement."""
    rng = np.random.default_rng(0)
    groups = [g for _, g in rows.groupby("template")]
    stats = []
    for _ in range(RESAMPLES):
        pick = pd.concat([groups[i] for i in rng.integers(len(groups), size=len(groups))])
        stats.append(auc(pick[column].to_numpy(), pick.y.to_numpy()))
    return tuple(np.nanpercentile(stats, [2.5, 97.5]))


def median_split(rows: pd.DataFrame) -> float:
    """e27k's rule on these rows: within each (model, effort) group, the familiar ceil(n/2) are robust."""
    hits = 0
    for _, group in rows.groupby(["model_id", "reasoning_effort"]):
        robust = set(group.sort_values("nll", kind="stable").index[: math.ceil(len(group) / 2)])
        hits += sum((i in robust) == y for i, y in zip(group.index, group.y))
    return hits / len(rows)


def section() -> str:
    if not (FEATURES / "qwen35-4b" / "index.jsonl.gz").exists() or not TRAIN.exists():
        return "## Familiarity against the official labels\n\nNot run: Response 5 or train-main-v2 is absent."
    rows = official(features())
    scores = []
    for column, name in (("own", "own NLL"), ("consensus", "consensus NLL percentile"), ("typos_drift", "typos drift")):
        lo, hi = template_ci(rows, column)
        scores.append(dict(score=name, rows=len(rows), problems=rows.problem_id.nunique(),
                           templates=rows.template.nunique(), auc=auc(rows[column].to_numpy(), rows.y.to_numpy()),
                           ci_low=lo, ci_high=hi))
    per_model = [dict(model_id=m, rows=len(g), robust_share=g.y.mean(), auc_own=auc(g.own.to_numpy(), g.y.to_numpy()),
                      auc_typos_drift=auc(g.typos_drift.to_numpy(), g.y.to_numpy()))
                 for m, g in rows.groupby("model_id")]
    split = pd.DataFrame([dict(rule="e27k median split (familiar half robust), per (model, effort)",
                               accuracy=median_split(rows)),
                          dict(rule="always robust", accuracy=rows.y.mean())])
    return ("## Familiarity against the official labels (`scripts/familiarity_check.py`)\n\n"
            "Response 5's bare-text NLL against the 71 labelled `train-main-v2` rows. Higher score = "
            "called robust (familiar = robust, `e27k`'s direction); AUC below 0.5 means the reverse. "
            f"CIs resample templates ({RESAMPLES} times). 33 labelled problems: exploratory, gates "
            "nothing.\n\n" + P.markdown(pd.DataFrame(scores)) + "\n\nPer model:\n\n"
            + P.markdown(pd.DataFrame(per_model)) + "\n\nAs a classifier on these rows:\n\n" + P.markdown(split))


if __name__ == "__main__":
    print(section())
