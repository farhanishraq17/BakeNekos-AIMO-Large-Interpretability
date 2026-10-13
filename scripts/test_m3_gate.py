"""Self-check for scripts/m3_gate.py on synthetic labels: no network, no data files.

Run: python scripts/test_m3_gate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m3_gate as G  # noqa: E402

CELLS = G.EVALUATED


def official_label(drop: float) -> bool | None:
    return True if drop <= 0.10 else False if drop >= 0.25 else None


def build(rows: list[dict]) -> pd.DataFrame:
    """rows: problem, template, published, model, official_drop, ours_drop (+ base, families, answer_source)."""
    problems = {r["problem"]: dict(problem_id=f"tm2:{r['problem']}", split="calibration", text=f"Problem {r['problem']}.",
                                   template_id=r["template"],
                                   answer_source=r.get("answer_source", "published" if r["published"] else None))
                for r in rows}
    official = pd.DataFrame([dict(model_id=G.MODELS[r["model"]]["hf_id"], reasoning_effort=G.MODELS[r["model"]]["effort"],
                                  problem=problems[r["problem"]]["text"], is_robust=official_label(r["official_drop"]),
                                  max_drop=r["official_drop"]) for r in rows])
    ours = pd.DataFrame([dict(problem_id=f"tm2:{r['problem']}", model_key=r["model"], base_acc=r.get("base", 1.0),
                              families_present=r.get("families", 5), max_drop=r["ours_drop"]) for r in rows])
    return G.merge(ours, official, list(problems.values()))


def layout(ours, published: bool = True, start: int = 0, templates: int = 12) -> list[dict]:
    """Per template: a robust and a spurious problem on two cells, plus one officially unlabelled row."""
    rows, rng = [], np.random.default_rng(start)
    for t in range(templates):
        for j, drops in enumerate(((0.0, 0.05), (0.40, 0.75))):
            p = start + 2 * t + j
            for c, drop in enumerate(drops):
                rows.append(dict(problem=p, template=f"T{t}", published=published, model=CELLS[(p + c) % 7], official_drop=drop))
        rows.append(dict(problem=start + 2 * t, template=f"T{t}", published=published, model=CELLS[(start + 2 * t + 3) % 7],
                         official_drop=0.15))
    for r in rows:
        r["ours_drop"] = ours(r["official_drop"], rng)
    return rows


def hand_case() -> None:
    # Four templates, official R R S S; our drops 0.00, 0.12, 0.22, 0.50. Worked by hand:
    # r >= 0.15, s = 0.20 labels R R S S (kappa 1); r >= 0.15, s > 0.20 or r <= 0.10, s = 0.20 leave
    # one row between the cuts (kappa 0.6); r <= 0.10, s > 0.20 leave two (kappa 1/3).
    rows = [dict(problem=i, template=f"T{i}", published=True, model=CELLS[0], official_drop=o, ours_drop=d)
            for i, (o, d) in enumerate(((0.0, 0.0), (0.05, 0.12), (0.30, 0.22), (0.50, 0.50)))]
    summary, scored = G.evaluate(build(rows))
    expect = {(r, s): 1.0 if (r, s) == (0.15, 0.20) else 0.6 if (r >= 0.15) != (s == 0.20) else 1 / 3 for r, s in G.GRID}
    assert len(G.GRID) == 19
    for point in summary["grid"]:
        assert abs(point["kappa"] - expect[point["robust_cut"], point["spurious_cut"]]) < 1e-12, point
    assert summary["chosen"] == (0.15, 0.20) and abs(summary["kappa_organizers"] - 1 / 3) < 1e-12
    # LOTO by hand: holding out T1 leaves R(0.00) S(0.22) S(0.50), where every s = 0.20 pair is perfect
    # and the tie goes to (0.10, 0.20), so 0.12 falls between the cuts; holding out T2 ties every
    # r >= 0.15 pair, (0.15, 0.25) wins, and 0.22 falls between. Pooled: R U U S against R R S S.
    assert summary["loto_cuts"] == {"T0": (0.15, 0.20), "T1": (0.10, 0.20), "T2": (0.15, 0.25), "T3": (0.15, 0.20)}
    assert abs(summary["loto_kappa"] - 1 / 3) < 1e-12
    assert scored.loto.tolist() == [G.ROBUST, G.UNLABELLED, G.UNLABELLED, G.SPURIOUS]
    assert abs(G.spearman(np.array([1.0, 2, 2, 3]), np.array([1.0, 3, 3, 4])) - 1) < 1e-12
    assert abs(G.spearman(np.array([1.0, 2, 3, 4]), np.array([4.0, 3, 2, 1])) + 1) < 1e-12


def perfect_and_random() -> dict:
    perfect = G.compute(build(layout(lambda drop, rng: drop)))
    g = perfect["populations"][G.GATED]
    assert perfect["passed"], perfect["conditions"]
    assert g["loto_kappa"] == 1 and g["loto_ci"] == [1, 1] and g["kappa_chosen"] == 1
    assert g["chosen"] == G.ORGANIZERS, "a grid where every pair ties goes to the organizers' pair"
    assert g["rows"] == 12 * 4 and g["spearman_rows"] == 12 * 5 and g["spearman"] > 0.999
    assert all(c["kappa_loto"] == 1 for c in perfect["per_cell"])

    rand = G.compute(build(layout(lambda drop, rng: float(rng.uniform(0, 0.6)))))
    r = rand["populations"][G.GATED]
    assert not rand["passed"] and not rand["conditions"]["1: LOTO kappa >= 0.4"], r
    assert r["loto_ci"][0] <= 0 < r["loto_ci"][1]
    G.render(dict(labels="synthetic", labels_sha256="0" * 64, **rand))
    return perfect


def no_leak() -> None:
    rows = build(layout(lambda drop, rng: float(np.clip(drop + rng.normal(0, 0.15), -0.1, 1)), templates=10))
    rows = rows[rows.official.notna()]
    summary, scored = G.evaluate(rows)
    # Independent reference: for each template, fit on the other templates' rows alone.
    reference = pd.Series(index=rows.index, dtype=float)
    for t in sorted(rows.template_id.unique()):
        train, held = rows[rows.template_id != t], rows[rows.template_id == t]
        g = int(G.fit(np.array([G.table(G.cut_labels(train.max_drop, c), train.official) for c in G.GRID])))
        assert summary["loto_cuts"][t] == G.GRID[g], t
        reference[held.index] = G.cut_labels(held.max_drop, G.GRID[g])
    assert (reference == scored.loto).all()
    assert abs(summary["loto_kappa"] - float(G.kappa(G.table(reference, rows.official)))) < 1e-12
    assert len(set(summary["loto_cuts"].values())) > 1, "the reference must exercise more than one pair"
    # Moving a held-out template's own drops never moves the pair fitted for it.
    for t in summary["loto_cuts"]:
        moved = rows.assign(max_drop=rows.max_drop.where(rows.template_id != t, 1 - rows.max_drop))
        assert G.evaluate(moved)[0]["loto_cuts"][t] == summary["loto_cuts"][t], t


def consensus_and_eligibility(perfect: dict) -> None:
    rows = layout(lambda drop, rng: drop)
    # Consensus-key rows on the same templates, with our drops the opposite of the official ones.
    rows += [dict(r, published=False, ours_drop=0.75 - r["official_drop"]) for r in layout(lambda d, rng: d, start=1000)]
    # Published rows our side may not label: base below 1, and fewer than 3 families.
    rows += [dict(problem=5000, template="T0", published=True, model=CELLS[0], official_drop=0.0, ours_drop=0.9, base=0.875),
             dict(problem=5001, template="T1", published=True, model=CELLS[1], official_drop=0.5, ours_drop=0.0, families=2)]
    result = G.compute(build(rows))
    assert G.clean(result["populations"][G.GATED]) == G.clean(perfect["populations"][G.GATED])
    assert result["passed"]
    assert result["populations"]["consensus key, base = 1"]["loto_kappa"] < 0, "consensus rows must be there, ungated"
    assert result["populations"]["published key, base >= 0.5"]["rows"] == 12 * 4 + 1
    side = result["one_sided"][f"published @ {G.ORGANIZERS}"]
    assert side["... base < 1"] == 1 and side["... fewer than 3 families"] == 1 and side["... between the cuts"] == 0
    assert side["official labelled, ours not"] == 2 and side["ours labelled, official not"] == 0
    side = result["one_sided"][f"consensus @ {G.ORGANIZERS}"]
    assert side["official labelled, ours not"] == 0 and side["ours labelled, official not"] == 12
    elig = pd.DataFrame(result["eligibility"]).set_index(["scope", "model_key"])
    assert elig.loc[("published", CELLS[0]), "eligible"] == elig.loc[("published", CELLS[0]), "ours"] - 1


def published_wording(perfect: dict) -> None:
    # The 2 problems that differ from their AIME source in wording only keep its answer: gated (Amendment 1).
    rows = [dict(r, answer_source="published-wording") if r["template"] == "T0" else r for r in layout(lambda d, rng: d)]
    result = G.compute(build(rows))
    assert G.clean(result["populations"][G.GATED]) == G.clean(perfect["populations"][G.GATED]), "published-wording is gated"


def plumbing() -> None:
    try:
        G.merge(pd.DataFrame(), pd.DataFrame(dict(model_id=["x"], reasoning_effort=["default"], problem=["?"],
                                                 is_robust=[True], max_drop=[0.0])), [])
    except AssertionError:
        pass
    else:
        raise AssertionError("an official row that maps to nothing must stop the gate")
    text = G.section(str(Path(__file__).resolve().parent / "no-such-labels.parquet"))
    assert text.endswith("Not run: labels.parquet absent."), text
    assert G.clean({"a": (np.float64("nan"), np.int64(2), np.bool_(True))}) == {"a": [None, 2, True]}


if __name__ == "__main__":
    hand_case()
    perfect = perfect_and_random()
    no_leak()
    consensus_and_eligibility(perfect)
    published_wording(perfect)
    plumbing()
    print("m3_gate: ok")
