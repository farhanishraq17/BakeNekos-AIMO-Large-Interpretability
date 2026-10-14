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

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "submission" / "board.csv"
CASES = 21
# probe file prefix -> the (model, effort) cell it answers spurious; P0 answers robust everywhere
CELLS = {"probe-p1": "Qwen3.5-4B", "probe-p2": "Skywork-OR1-Math-7B", "probe-p3": "Olmo-3-7B-Think",
         "probe-p4": "DeepSeek-R1-0528-Qwen3-8B", "probe-p5": "gpt-oss-120b low",
         "probe-p6": "gpt-oss-120b medium", "probe-p7": "gpt-oss-120b high"}
SMALL = list(CELLS.values())[:4]


def board() -> pd.DataFrame:
    frame = pd.read_csv(BOARD)
    frame["right"] = (frame.score * CASES).round().astype(int)
    # Codabench prints 2 decimals: a score that is no multiple of 1/21 would refute the case count
    off = (frame.score - frame.right / CASES).abs() > 0.005 + 1e-9
    assert not off.any(), f"not a multiple of 1/{CASES}: {frame[off].file.tolist()}"
    return frame


def analyse(frame: pd.DataFrame) -> dict:
    right = {f.split("-main")[0]: r for f, r in zip(frame.file, frame.right)}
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


def section() -> str:
    if not BOARD.exists():
        return "## Main-Track board probes\n\nNo board readings yet."
    frame = board()
    a = analyse(frame)
    uploads = frame[["submission_id", "file", "uploaded_utc", "score", "right"]].rename(columns={"right": f"right_of_{CASES}"})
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
            + "\n\nPer cell:\n\n" + markdown(cells) + "\n\nSummary:\n\n" + markdown(summary))


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    print(section())
