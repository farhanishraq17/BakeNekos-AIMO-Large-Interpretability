"""What the Main-Track board probes say (PLAN.md §6, LF-24).

`submission/board.csv` holds every Main-Track upload's score as Codabench showed it: an outside
reading, entered by hand from the submissions page (times in UTC; the page shows local time). The
board scores a hidden validation set of `CASES` (model, problem) cases, so a score of A means
round(21 A) cases right.

From the constant probes of `submission/make_probes.py`:

    R   = cases right when every cell answers robust (P0) = robust cases on the board
    d_c = right(P_c) - right(P0) = spurious minus robust cases in cell c

Board accuracy is a sum over (model, effort) cells, so changing one cell's answers adds exactly that
cell's change to any other ZIP's score; that is how K1's prediction is made.

Run: python scripts/board_probes.py
"""

from __future__ import annotations

import itertools
import math
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "submission" / "board.csv"
LOGS = ROOT / "submission" / "logs"  # Codabench logs of our own uploads (no labels), saved as outside readings
CASES = 21
# probe file prefix -> the (model, effort) cell it answers spurious; P0 answers robust everywhere
CELLS = {"probe-p1": "Qwen3.5-4B", "probe-p2": "Skywork-OR1-Math-7B", "probe-p3": "Olmo-3-7B-Think",
         "probe-p4": "DeepSeek-R1-0528-Qwen3-8B", "probe-p5": "gpt-oss-120b low",
         "probe-p6": "gpt-oss-120b medium", "probe-p7": "gpt-oss-120b high"}
SMALL = list(CELLS.values())[:4]
# K1's robust count per small model is ceil(n/2) + tilt (`submission/make_k.py`, M11A_TILT), and
# these uploads reverse one model's ranking each (K4-K7)
TILT = {"Skywork-OR1-Math-7B": -1, "Olmo-3-7B-Think": -1}
REVERSED = {"Qwen3.5-4B": "k4-", "Skywork-OR1-Math-7B": "k5-", "Olmo-3-7B-Think": "k6-",
            "DeepSeek-R1-0528-Qwen3-8B": "k7-"}


def board() -> pd.DataFrame:
    """Every upload; `right` is null where Codabench gave no score (failed, or still running)."""
    frame = pd.read_csv(BOARD)
    frame["right"] = (frame.score * CASES).round().astype("Int64")
    # Codabench prints 2 decimals: a score that is no multiple of 1/21 would refute the case count
    off = ((frame.score - frame.right.astype(float) / CASES).abs() > 0.005 + 1e-9).fillna(False)
    assert not off.any(), f"not a multiple of 1/{CASES}: {frame[off].file.tolist()}"
    return frame


def k_series(frame: pd.DataFrame, k1_predicted: int) -> tuple[pd.DataFrame, int, bool]:
    """Each K upload as cases gained over K1; K1's own score if it has one, else its prediction."""
    scored = frame.dropna(subset=["right"])
    ks = scored[scored.file.str.startswith("k")]
    k1 = ks[ks.file.str.startswith("k1-")]
    base, measured = (int(k1.right.iloc[-1]), True) if len(k1) else (k1_predicted, False)
    rows = ks[~ks.file.str.startswith("k1-")].assign(gain_over_k1=lambda f: f.right.astype(int) - base)
    return rows[["file", "status", "right", "gain_over_k1"]], base, measured


def analyse(frame: pd.DataFrame) -> dict:
    frame = frame.dropna(subset=["right"])
    right = {f.split("-main")[0]: int(r) for f, r in zip(frame.file, frame.right)}
    first = lambda prefix: next(r for f, r in right.items() if f.startswith(prefix))  # noqa: E731
    robust = first("probe-p0")
    d = {cell: first(prefix) - robust for prefix, cell in CELLS.items()}
    # every case sits in one of the 7 cells exactly when the d's add up to spurious - robust
    assert sum(d.values()) == CASES - 2 * robust, "some board case lies outside the 7 probed cells"
    m11a = first("solution-m11a")
    best_constants = robust + sum(max(0, v) for v in d.values())
    gptoss_flip = sum(max(0, d[c]) for c in d if c.startswith("gpt-oss"))  # M11a answers robust there
    small_best_constants = sum(max(0, d[c]) for c in SMALL)
    return dict(robust=robust, d=d, m11a=m11a, best_constants=best_constants,
                e27k_over_all_robust=m11a - robust, e27k_over_best_constants=m11a - robust - small_best_constants,
                k1_predicted=m11a + gptoss_flip)


def consistent(a: dict, gains: dict[str, int], cell: str, most: int = 9) -> list[tuple[int, int, int]]:
    """(cases, K1's right, best right of any familiarity cutoff) for each way a small model's cell
    can lie, given the batch-era scores (see `layouts`). A per-problem cutoff on the same NLL calls
    the k most familiar robust for some k, so its best is the best top-k."""
    found = []
    for n in range(abs(a["d"][cell]), most, 2):
        count = max(0, math.ceil(n / 2) + TILT.get(cell, 0))
        for robust in map(set, itertools.combinations(range(n), (n - a["d"][cell]) // 2)):
            right = lambda called: sum((i in called) == (i in robust) for i in range(n))  # noqa: E731
            k1_right = right(set(range(count)))
            if right(set(range(n - count, n))) - k1_right != gains[REVERSED[cell]]:
                continue
            if cell.startswith("DeepSeek") and right(set(range(count - 1))) - k1_right != gains["k3-"]:
                continue
            found.append((n, k1_right, max(right(set(range(k))) for k in range(n + 1))))
    return found


def layouts(a: dict, gains: dict[str, int], k1: int, most: int = 9) -> pd.DataFrame:
    """Every (cases, K1 errors) per cell that all scores allow, if each batch is fully scored (LF-27).

    A small model's cases sit at ranks 0..n-1 of its own NLL (0 = most familiar); K1 calls the first
    ceil(n/2) + tilt robust. Constraints: each cell's d; K4-K7 (the ranking reversed) and K3
    (DeepSeek one fewer robust) as gains over K1; K8-K10 (every gpt-oss batch holds 3+); 21 cases
    in all, K1's score. A gpt-oss constant answers the majority, so it errs (n - |d|)/2 times."""
    def options(cell):
        return sorted({(n, n - right) for n, right, _ in consistent(a, gains, cell, most)})
    gptoss = [c for c in a["d"] if c.startswith("gpt-oss")]
    sizes = [[(n, (n - abs(a["d"][c])) // 2) for n in range(3, most + 1) if (n - a["d"][c]) % 2 == 0] for c in gptoss]
    rows = []
    for combo in itertools.product(*map(options, SMALL), *sizes):
        if sum(n for n, _ in combo) == CASES and sum(e for _, e in combo) == CASES - k1:
            rows.append({**{c: f"{n} ({e})" for c, (n, e) in zip(SMALL + gptoss, combo)},
                         "gpt-oss errors": sum(e for _, e in combo[len(SMALL):])})
    return pd.DataFrame(rows)


def case_cells(log: Path) -> dict[str, int]:
    """Cases per cell, from a per-case run's ingestion log (one line per case: model=..., effort=...)."""
    counts: dict[str, int] = {}
    for model, effort in re.findall(r"\] case \d+/\d+ id=\S+ model=(\S+) effort=(\S+):", log.read_text()):
        cell = f"gpt-oss-120b {effort}" if model.startswith("openai/") else model.split("/")[1]
        counts[cell] = counts.get(cell, 0) + 1
    return counts


def per_case_text(a: dict, ks: pd.DataFrame, k1: int, frame: pd.DataFrame) -> str:
    """Since 15 Oct the harness calls `are_robust` once per case, so a batch rank sees one problem.
    K1 then gives each small model one answer (a batch of one calls max(0, 1 + tilt) robust) and
    keeps gpt-oss's constants; the per-case log fixes each cell's size, the batch-era d its balance."""
    logs = sorted(LOGS.glob("*_prediction_ingestion_stdout.txt"))
    if not logs:
        return ""
    n = case_cells(logs[-1])
    assert sum(n.values()) == CASES and set(n) == set(a["d"]), n
    gains = {f.split("-")[0] + "-": int(g) for f, g in zip(ks.file, ks.gain_over_k1)}
    rows = []
    for cell, d in a["d"].items():
        robust = (n[cell] - d) // 2
        says_robust = TILT.get(cell, 0) >= 0 if cell in SMALL else d < 0
        cutoff = [best for m, _, best in consistent(a, gains, cell) if m == n[cell]] if cell in SMALL else []
        rows.append(dict(cell=cell, cases=n[cell], robust=robust,
                         k1_per_case=robust if says_robust else n[cell] - robust,
                         best_constant=max(robust, n[cell] - robust),
                         familiarity_cutoff_best=f"{min(cutoff)}–{max(cutoff)}" if cutoff else "constant",
                         low=min(cutoff) if cutoff else max(robust, n[cell] - robust),
                         high=max(cutoff) if cutoff else max(robust, n[cell] - robust)))
    table = pd.DataFrame(rows)
    measured = frame[frame.harness.eq("case")].dropna(subset=["right"])
    from pipeline import markdown  # noqa: E402
    return (f"\n\n**Per-case harness** (since 15 Oct; `{logs[-1].relative_to(ROOT).as_posix()}`, an outside reading "
            "from Codabench). Cases per cell from that log, robust cases from the batch-era d; K1 per case, the best "
            "constant per cell, and the best a per-problem cutoff on the same NLL can do given the batch-era scores "
            "(gpt-oss on its constants):\n\n" + markdown(table.drop(columns=["low", "high"]))
            + f"\n\nTotals of {CASES}: K1 per case {table.k1_per_case.sum()}, best constants {table.best_constant.sum()}, "
            f"familiarity cutoffs {table.low.sum()}–{table.high.sum()}. Per-case uploads: "
            + "; ".join(f"`{f}` {int(r)}" for f, r in zip(measured.file, measured.right)) + ".")


def section() -> str:
    if not BOARD.exists():
        return "## Main-Track board probes\n\nNo board readings yet."
    full = board()
    frame = full[full.harness.eq("batch")]  # the probes, d and K gains are batch-era readings
    a = analyse(frame)
    uploads = full[["submission_id", "file", "uploaded_utc", "status", "score", "right", "harness"]].rename(
        columns={"right": f"right_of_{CASES}"})
    ks, k1_base, k1_measured = k_series(frame, a["k1_predicted"])
    scored = full.dropna(subset=["right"])
    best = {h: g.sort_values("right", kind="stable").iloc[-1] for h, g in scored.groupby("harness")}
    cells = pd.DataFrame([dict(cell=c, d_spurious_minus_robust=v, best_constant="spurious" if v > 0 else "robust",
                               cases_in_cell="odd" if v % 2 else "even (maybe 0)") for c, v in a["d"].items()])
    summary = pd.DataFrame([
        dict(quantity="robust cases R (P0)", cases=a["robust"]),
        dict(quantity="spurious cases", cases=CASES - a["robust"]),
        dict(quantity="best constant per cell", cases=a["best_constants"]),
        dict(quantity="M11a (e27k on the small models, gpt-oss robust)", cases=a["m11a"]),
        dict(quantity="e27k's gain over all-robust, small models", cases=a["e27k_over_all_robust"]),
        dict(quantity="e27k's gain over the best constants, small models", cases=a["e27k_over_best_constants"]),
        dict(quantity="K1 predicted: M11a with gpt-oss cells at their best constants", cases=a["k1_predicted"]),
    ]).assign(score=lambda f: (f.cases / CASES).round(3))
    from pipeline import markdown  # noqa: E402  (scripts/ is on the path when write_results imports this)
    return ("## Main-Track board probes (`scripts/board_probes.py`)\n\n"
            f"Codabench scores from `submission/board.csv` (an outside reading, entered from the submissions "
            f"page), as cases right of the {CASES} hidden cases. `d` is a probe's cases right minus P0's: the "
            "spurious minus robust cases in that cell. The cells' d add up to spurious - robust, so every "
            "board case is in one of the 7 cells.\n\nUploads:\n\n" + markdown(uploads)
            + "\n\nPer cell:\n\n" + markdown(cells) + "\n\nSummary:\n\n" + markdown(summary)
            + f"\n\nK-series (`submission/make_k.py`): each changes one setting on top of K1, read as cases "
            f"gained over K1 = {k1_base} ({'measured' if k1_measured else 'predicted, since K1 has no score yet'}):\n\n"
            + (markdown(ks) if len(ks) else "No K score yet.")
            + "\n\nBest upload per harness (the board lists per-case runs only, LF-34): "
            + "; ".join(f"{h}: `{b.file}`, {int(b.right)}/{CASES} = {b.right / CASES:.3f}" for h, b in best.items()) + "."
            + layout_text(a, ks, k1_base) + per_case_text(a, ks, k1_base, full))


def layout_text(a: dict, ks: pd.DataFrame, k1: int) -> str:
    gains = {f.split("-")[0] + "-": int(g) for f, g in zip(ks.file, ks.gain_over_k1)}
    if not all(p in gains for p in [*REVERSED.values(), "k3-", "k8-", "k9-", "k10-"]):
        return ""
    found = layouts(a, gains, k1)
    return ("\n\nWhere K1's errors can be (`layouts()`): every layout of cases per cell, with K1's errors "
            "in brackets, that all of the scores above allow when each batch is fully scored (a batch "
            "with unscored problems loosens it), cells of at most 9 cases. "
            f"{len(found)} layouts; gpt-oss's cells hold {found['gpt-oss errors'].min()}–"
            f"{found['gpt-oss errors'].max()} of K1's {CASES - k1} errors:\n\n" + __import__("pipeline").markdown(found)
            if len(found) else "\n\nNo layout of at most 9 cases per cell fits every score.")


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    print(section())
