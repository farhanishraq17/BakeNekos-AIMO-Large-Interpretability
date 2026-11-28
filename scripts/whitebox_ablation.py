"""The White-Box ablation: E64-main and E66-main with the hidden-state read-out, without it, and with length.

`experiments/whitebox-ablation/WHITEBOX_ABLATION_PROTOCOL.md` froze the arms before any length was computed. One rule throughout:
robust iff the signal is at or below its cell's quantile over the 36 `train-main-v2` problems.

- WB: E64's read-out, as shipped (E64-main: small models only; E66-main: gpt-oss too, through Qwen);
- NONE: the cell constants, the rule's own fallback (on the board, 991062);
- TEXT: the problem's length in characters (`submission/make_ablation_text.py`), no model loaded.

B, the board: each arm's upload, from `submission/board.csv` and its per-case predictions in `submission/logs/`
(outside readings). O, the official rows: the 71 labelled rows at `23791d9b`, with template-bootstrap CIs.
It gates nothing.

Run:  python scripts/whitebox_ablation.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "submission"))
import board_probes as B  # noqa: E402
import e66_gate as G  # noqa: E402
import familiarity_check as F  # noqa: E402
import make_ablation_text as A  # noqa: E402
import make_e66_main as X  # noqa: E402
import make_m11a as M  # noqa: E402
import pipeline as P  # noqa: E402

HEADING = "## The White-Box ablation: E64-main and E66-main (`scripts/whitebox_ablation.py`)"
E64_ROBUST = {"Qwen/Qwen3.5-4B", "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B"}  # E64's CONSTANTS, its fallback
UPLOADS = {  # arm: how board.csv names its upload
    "NONE": ("submission_id", 991062),
    "WB, E64-main": ("submission_id", 1010444),
    "WB, E66-main": ("submission_id", 1013026),
    "TEXT, E64-main": ("file", A.OUT["e64"].name),
    "TEXT, E66-main": ("file", A.OUT["e66"].name),
    "E63-main (token NLL; reference, not an arm)": ("submission_id", 1010405),
}
CELLS = ["Qwen3.5-4B", "Skywork-OR1-Math-7B", "Olmo-3-7B-Think", "DeepSeek-R1-0528-Qwen3-8B",
         "gpt-oss-120b low", "gpt-oss-120b medium", "gpt-oss-120b high"]


def cases() -> list[tuple[str, str]]:
    """(case id, cell) for the 21 board cases, from a per-case ingestion log (every run lists the same cases)."""
    log = (B.LOGS / "1013026_prediction_ingestion_stdout.txt").read_text()
    return [(i, f"gpt-oss-120b {e}" if m.startswith("openai/") else m.split("/")[1])
            for i, m, e in re.findall(r"\] case \d+/\d+ id=(\S+) model=(\S+) effort=(\S+):", log)]


def predictions(submission_id: int) -> dict[str, bool] | None:
    path = B.LOGS / f"{submission_id}_predictions.jsonl"
    if not path.exists():
        return None
    return {r["id"]: r["is_robust"] for r in map(json.loads, path.read_text().splitlines())}


def run_summary(submission_id: int) -> dict[str, float]:
    """The harness's own last line for a run: invalid predictions, timeouts and seconds."""
    log = (B.LOGS / f"{submission_id}_prediction_ingestion_stdout.txt").read_text()
    invalid, timeouts, seconds = re.findall(
        r"'invalid_predictions': (\d+), 'timeouts': (\d+),.*'elapsed_s': ([\d.]+)", log)[-1]
    return dict(invalid=int(invalid), timeouts=int(timeouts), ingestion_s=float(seconds))


def board() -> pd.DataFrame:
    """Cases right per arm, and per cell the cases each arm decides differently from NONE."""
    frame = pd.read_csv(B.BOARD).dropna(subset=["score"])
    cells = cases()
    assert len(cells) == B.CASES, len(cells)
    none = predictions(991062)
    none_right = round(float(frame[frame.submission_id == 991062].score.iloc[-1]) * B.CASES)
    rows = []
    for arm, (column, value) in UPLOADS.items():
        hit = frame[frame[column] == value]
        if hit.empty:
            rows.append(dict(arm=arm, submission="not uploaded"))
            continue
        upload = hit.iloc[-1]
        pred = predictions(int(upload.submission_id))
        right = round(float(upload.score) * B.CASES)
        changed = {c: sum(pred[i] != none[i] for i, cell in cells if cell == c) for c in CELLS} if pred else {}
        rows.append(dict(arm=arm, submission=int(upload.submission_id), right=right,
                         net_vs_none=right - none_right, **run_summary(int(upload.submission_id)), **changed))
    frame = pd.DataFrame(rows)
    counts = ["right", "net_vs_none", *CELLS]
    frame[counts] = frame[counts].astype("Int64").astype(object).fillna("—")  # an arm not yet uploaded
    return frame


def official() -> pd.DataFrame:
    """The 71 labelled rows, each arm's decision, and the signals behind them."""
    table, lens = X.predicted(), A.lengths()
    keys = X.official_keys()
    rows = pd.read_parquet(X.TRAIN).dropna(subset=["is_robust"]).reset_index(drop=True)
    gptoss = rows.model_id.eq(M.GPT_OSS)
    effort = rows.reasoning_effort.astype(str).str.lower()
    p = np.where(gptoss, effort.map(X.P_GPTOSS), rows.model_id.map(X.P_SMALL)).astype(float)
    reader = np.where(gptoss, X.REFERENCE, rows.model_id)  # E66 reads gpt-oss's problems with Qwen's ridges
    key = [P.key(t)[:16] for t in rows.problem]
    rows = rows.assign(
        y=rows.is_robust.astype(bool), template=rows.problem.map(P.template_id), gptoss=gptoss, p=p,
        signal=[table.at[k, r] for k, r in zip(key, reader)],
        wb_cut=[float(np.quantile(table.loc[keys, r].to_numpy(), q)) for r, q in zip(reader, p)],
        length=rows.problem.map(A.length), text_cut=[float(np.quantile(lens, q)) for q in p])
    rows["wb"] = rows.signal <= rows.wb_cut
    rows["text"] = rows.length <= rows.text_cut
    rows["none"] = rows.p > 0.5  # the majority side of each cell's quantile
    shipped = np.where(gptoss, effort.map(G.K1), rows.model_id.isin(E64_ROBUST))
    assert (rows.none == shipped.astype(bool)).all(), "NONE must be the shipped fallback constants"
    # E64-main reads no gpt-oss problem: its gpt-oss rows keep K1's constants in every arm
    rows["wb64"] = rows.wb.where(~gptoss, rows.none)
    rows["text64"] = rows.text.where(~gptoss, rows.none)
    return rows


def paired_ci(rows: pd.DataFrame, a: str, b: str) -> tuple[float, float]:
    """95% CI of accuracy(a) - accuracy(b), resampling templates (2,000 times, seed 0)."""
    per = rows.assign(n=1, da=(rows[a] == rows.y).astype(int), db=(rows[b] == rows.y).astype(int)) \
        .groupby("template")[["n", "da", "db"]].sum().to_numpy()
    pick = per[np.random.default_rng(0).integers(len(per), size=(F.RESAMPLES, len(per)))].sum(axis=1)
    return tuple(np.percentile((pick[:, 1] - pick[:, 2]) / pick[:, 0], [2.5, 97.5]))


def summary(rows: pd.DataFrame, name: str, wb: str, text: str, auc: bool) -> dict:
    def right(column):
        return int((rows[column] == rows.y).sum())

    def diff(a, b):
        lo, hi = paired_ci(rows, a, b)
        return f"{(right(a) - right(b)) / len(rows):+.3f} [{lo:+.3f}, {hi:+.3f}]"

    out = dict(population=name, rows=len(rows), robust=int(rows.y.sum()), none_right=right("none"),
               wb_right=right(wb), text_right=right(text), wb_minus_none=diff(wb, "none"), wb_minus_text=diff(wb, text))
    if auc:  # minus the signal: higher = easier = robust
        for arm, column in (("wb", "signal"), ("text", "length")):
            scored = rows.assign(score=-rows[column].astype(float))
            lo, hi = F.template_ci(scored, "score")
            out[f"auc_{arm}"] = f"{F.auc(scored.score.to_numpy(), scored.y.to_numpy()):.3f} [{lo:.3f}, {hi:.3f}]"
    return out


def result() -> dict:
    rows = official()
    small, gpt = rows[~rows.gptoss], rows[rows.gptoss]
    frame = pd.DataFrame([
        summary(small, "O-small: the small-model rows (both IDs)", "wb", "text", auc=True),
        summary(gpt, "O-gptoss: E66-main's gpt-oss rows", "wb", "text", auc=True),
        summary(rows, "O-all, E64-main (gpt-oss on K1)", "wb64", "text64", auc=False),
        summary(rows, "O-all, E66-main", "wb", "text", auc=False),
    ])
    cuts = rows.assign(cell=np.where(rows.gptoss, "gpt-oss " + rows.reasoning_effort.astype(str).str.lower(),
                                     rows.model_id.str.split("/").str[1])) \
        .groupby("cell", sort=False)[["p", "wb_cut", "text_cut"]].first().reset_index()
    return dict(board=board(), official=frame, cuts=cuts)


def section() -> str:
    if not X.TRAIN.exists() or not X.TABLE.exists():
        return f"{HEADING}\n\nNot run: train-main-v2 or the vendored E64 table is absent."
    r = result()
    return "\n".join([
        HEADING, "",
        "Pre-registered in `experiments/whitebox-ablation/WHITEBOX_ABLATION_PROTOCOL.md` (commit `511dc40`) before any length was "
        "computed; it gates nothing. One rule in every arm: robust iff the signal is at or below its cell's quantile "
        "over the 36 `train-main-v2` problems. **WB** is E64's hidden-state read-out as shipped, **NONE** the cell "
        "constants (the rule's fallback), **TEXT** the problem's length in characters with no model loaded.", "",
        "**B, the board** (21 hidden validation cases; outside readings from Codabench, `submission/board.csv` and "
        "`submission/logs/`). Per cell, the cases each arm decides differently from NONE:", "",
        P.markdown(r["board"]), "",
        "**O, the official rows** (`train-main-v2` at `23791d9b`, 71 labelled rows). Rows right per arm; "
        "differences in accuracy and AUCs (minus the signal) with template-bootstrap 95% CIs (2,000 resamples). "
        "O-small is the small track's D2, read when it chose E64, so it is not a clean test; O-gptoss was read "
        "once, by E66's gate:", "",
        P.markdown(r["official"]), "",
        "Cutoffs per cell (`p`; WB in predicted log trace length, TEXT in characters):", "",
        P.markdown(r["cuts"]),
    ])


if __name__ == "__main__":
    print(section())
