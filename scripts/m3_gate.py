"""Gate G-M3: do our labels reproduce the official labels of `train-main-v2`?

Computes the gate exactly as `experiments/m3-label-gate/M3_PROTOCOL.md` pre-registers it ("Frozen decision" as
amended by "Amendment 1"), from the labels.parquet of `pipeline.py labels` and the pinned official
parquet. This is the comparison step, the only place the official `is_robust` and `max_drop` are
read (leakage guard). `section()` returns the report for `RESULTS.md`.

Run: python scripts/m3_gate.py [labels.parquet]   # prints the report, writes data/derived/m3_gate.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pipeline import DERIVED, EVALUATED, INPUTS, MIN_FAMILIES, MODELS, ROOT, TM2, key, markdown, read_jsonl  # noqa: E402

OFFICIAL = ROOT / "data" / "hf" / "train-main-v2" / TM2[2]
LABELS = (ROOT / "experiments" / "4-m2-variants-and-labels" / "response_4" / "labels.parquet", DERIVED / "labels.parquet")
OUT = DERIVED / "m3_gate.json"
HEADING = "## Gate G-M3 (our labels against `train-main-v2`)"

GRID = [(r, s) for r in (0.05, 0.10, 0.15, 0.20) for s in (0.20, 0.25, 0.30, 0.35, 0.40) if r < s]
ORGANIZERS = (0.10, 0.25)
# The seed is the protocol's freeze date, fixed before any label of ours existed.
KAPPA_MIN, RESAMPLES, SEED = 0.4, 2000, 20260927
ROBUST, SPURIOUS, UNLABELLED = 0, 1, 2
# Amendment 1: 14 exact matches plus 2 that differ in wording only are the 16 published-key problems.
PUBLISHED = {"published", "published-wording"}
GATED = "published key, base = 1"
POPULATIONS = {
    GATED: lambda f: f.published & f.base_acc.eq(1.0),
    "published key, base >= 0.5": lambda f: f.published & f.base_acc.ge(0.5),
    "published key, base > 0": lambda f: f.published & f.base_acc.gt(0),
    "consensus key, base = 1": lambda f: ~f.published & f.base_acc.eq(1.0),
}

# why: ties in the grid go to the pair nearest the organizers' (0.10, 0.25), then the smaller cuts:
# the least-fitted choice, decided without looking at any row.
_distance = [round(abs(r - ORGANIZERS[0]) + abs(s - ORGANIZERS[1]), 9) for r, s in GRID]
PREFERENCE = np.array(sorted(range(len(GRID)), key=lambda g: (_distance[g], GRID[g]))).argsort()


def merge(ours: pd.DataFrame, official: pd.DataFrame, problems: list[dict]) -> pd.DataFrame:
    """One row per official row: its (problem_id, model_key), template, key scope, and our numbers."""
    by_text = {key(p["text"]): p for p in problems if p["split"] == "calibration"}
    by_model = {(MODELS[k]["hf_id"], MODELS[k]["effort"]): k for k in EVALUATED}
    hits = [by_text.get(key(t)) for t in official.problem]
    cells = [by_model.get(c) for c in zip(official.model_id, official.reasoning_effort)]
    unmapped = sum(h is None or c is None for h, c in zip(hits, cells))
    assert not unmapped, f"{unmapped} of {len(official)} official rows map to no calibration problem or model_key"
    frame = pd.DataFrame(dict(
        problem_id=[h["problem_id"] for h in hits], model_key=cells, template_id=[h["template_id"] for h in hits],
        published=[h["answer_source"] in PUBLISHED for h in hits],
        official=official.is_robust.map({True: ROBUST, False: SPURIOUS}).astype(float).to_numpy(),
        official_drop=official.max_drop.astype(float).to_numpy()))
    numbers = ours[["problem_id", "model_key", "base_acc", "families_present", "max_drop"]].astype(
        dict(base_acc=float, families_present=float, max_drop=float))
    return frame.merge(numbers, on=["problem_id", "model_key"], how="left", validate="1:1")


def cut_labels(drop, cut) -> np.ndarray:
    # why: round first, since 1 - 0.9 is 0.0999... in floating point and a drop on a cut point is on it
    drop = np.round(np.asarray(drop, dtype=float), 9)
    return np.where(drop <= cut[0], ROBUST, np.where(drop >= cut[1], SPURIOUS, UNLABELLED))


def table(ours, official) -> np.ndarray:
    """3 x 2 counts: our label (robust, spurious, unlabelled) by the official one (robust, spurious)."""
    counts = np.zeros((3, 2))
    np.add.at(counts, (np.asarray(ours, dtype=int), np.asarray(official, dtype=int)), 1)
    return counts


def kappa(M: np.ndarray) -> np.ndarray:
    """Cohen's kappa of tables M[..., 3, 2].

    why: a row the official rule labels and ours leaves between the cuts counts as a disagreement
    (a third category the official side never uses), not as a dropped row: dropping it would let a
    wide band discard the hard rows and inflate kappa. A table where chance agreement is 1 (both
    sides one class) or with no rows has no kappa: nan, which fails every threshold.
    """
    n = M.sum((-1, -2))
    with np.errstate(invalid="ignore", divide="ignore"):
        observed = (M[..., 0, 0] + M[..., 1, 1]) / n
        chance = (M[..., :2, :].sum(-1) * M.sum(-2)).sum(-1) / n**2
        return np.where(1 - chance > 1e-12, (observed - chance) / (1 - chance), np.nan)


def fit(M: np.ndarray) -> np.ndarray:
    """Grid index with the highest kappa for each stack of tables M[..., grid, 3, 2].

    why: when every grid point's kappa is undefined, all tie, so the organizers' own pair is used.
    """
    k = np.nan_to_num(kappa(M), nan=-np.inf)
    tied = k >= k.max(-1, keepdims=True) - 1e-12
    return np.where(tied, PREFERENCE, len(GRID)).argmin(-1)


def loto(C: np.ndarray, W: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Leave-one-template-out kappa for each row of template weights W[b, t] (ones, or bootstrap counts).

    C[t, g] is template t's table at grid point g. Template t's cut points are fitted with every
    copy of t removed, so its own rows never choose them.
    """
    total = np.einsum("bt,tgxy->bgxy", W, C)
    fitted = fit(total[:, None] - W[:, :, None, None, None] * C[None])
    pooled = np.einsum("bt,btxy->bxy", W, C[np.arange(C.shape[0]), fitted])
    return kappa(pooled), fitted


def evaluate(rows: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    """Grid, fitted pair, LOTO kappa and its template-bootstrap CI, on rows both sides label."""
    if rows.empty:
        return dict(rows=0), rows.assign(chosen=[], organizers=[], loto=[])
    groups = rows.groupby("template_id")
    templates = sorted(groups.groups)
    C = np.array([[table(cut_labels(part.max_drop, cut), part.official) for cut in GRID] for _, part in groups])
    grid, chosen = kappa(C.sum(0)), int(fit(C.sum(0)))
    point, fitted = loto(C, np.ones((1, len(templates))))
    W = np.random.default_rng(SEED).multinomial(len(templates), [1 / len(templates)] * len(templates), RESAMPLES)
    # why: a resample whose kappa is undefined (one class on both sides) counts as no agreement, 0
    boot = np.nan_to_num(loto(C, W)[0], nan=0.0)
    cuts = np.array(GRID)[fitted[0][groups.ngroup().to_numpy()]]
    scored = rows.assign(chosen=cut_labels(rows.max_drop, GRID[chosen]), organizers=cut_labels(rows.max_drop, ORGANIZERS),
                         loto=cut_labels(rows.max_drop, (cuts[:, 0], cuts[:, 1])))
    summary = dict(
        rows=len(rows), templates=len(templates), official_robust=int((rows.official == ROBUST).sum()),
        grid=[dict(robust_cut=r, spurious_cut=s, kappa=float(grid[g]), between_cuts=int(C[:, g, UNLABELLED].sum()))
              for g, (r, s) in enumerate(GRID)],
        chosen=GRID[chosen], kappa_chosen=float(grid[chosen]), kappa_organizers=float(grid[GRID.index(ORGANIZERS)]),
        loto_kappa=float(point[0]), loto_ci=np.percentile(boot, [2.5, 97.5]).tolist(),
        loto_cuts={t: GRID[g] for t, g in zip(templates, fitted[0])})
    return summary, scored


def ranks(a: np.ndarray) -> np.ndarray:
    """Average ranks (ties share the mean of their positions)."""
    s = np.sort(a)
    return (np.searchsorted(s, a, "left") + np.searchsorted(s, a, "right") + 1) / 2


def spearman(x: np.ndarray, y: np.ndarray) -> float:
    rx, ry = ranks(x), ranks(y)
    if len(x) < 2 or rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def spearman_ci(rows: pd.DataFrame) -> dict:
    """Spearman of our max_drop against the official one, with a template-cluster bootstrap 95% CI."""
    if rows.empty:
        return dict(spearman_rows=0)
    groups = list(rows.groupby("template_id").indices.values())
    x, y = rows.max_drop.to_numpy(), rows.official_drop.to_numpy()
    rng = np.random.default_rng(SEED)
    boot = []
    for pick in rng.integers(0, len(groups), (RESAMPLES, len(groups))):
        i = np.concatenate([groups[k] for k in pick])
        boot.append(spearman(x[i], y[i]))
    # why: a resample with constant ranks has no correlation; it counts as 0, not as missing
    boot = np.nan_to_num(boot, nan=0.0)
    return dict(spearman_rows=len(rows), spearman_templates=len(groups), spearman=spearman(x, y),
                spearman_ci=np.percentile(boot, [2.5, 97.5]).tolist())


def one_sided(frame: pd.DataFrame, cut: tuple) -> dict:
    """Rows one side labels and the other does not, with our reason."""
    eligible = frame.base_acc.eq(1.0)
    enough = eligible & frame.families_present.ge(MIN_FAMILIES) & frame.max_drop.notna()
    ours = enough & (cut_labels(frame.max_drop, cut) != UNLABELLED)
    theirs = frame.official.notna()
    return {"official labelled, ours not": int((theirs & ~ours).sum()),
            "... no row of ours": int((theirs & frame.base_acc.isna()).sum()),
            "... base < 1": int((theirs & frame.base_acc.lt(1.0)).sum()),
            "... fewer than 3 families": int((theirs & eligible & ~enough).sum()),
            "... between the cuts": int((theirs & enough & ~ours).sum()),
            "ours labelled, official not": int((ours & ~theirs).sum())}


def compute(frame: pd.DataFrame) -> dict:
    labelled = frame.families_present.ge(MIN_FAMILIES) & frame.max_drop.notna()
    populations, scored = {}, {}
    for name, select in POPULATIONS.items():
        # why: Spearman (condition 3) keeps the officially unlabelled rows, but our side's eligibility
        # (base = 1, >= 3 families) is the same as for the kappa; the frozen procedure has no max_drop
        # for an ineligible pair, and Amendment 1 keeps the gated rule at base = 1.
        rows = frame[select(frame) & labelled]
        summary, scored[name] = evaluate(rows[rows.official.notna()])
        populations[name] = dict(summary, **spearman_ci(rows))
    g, gated = populations[GATED], scored[GATED]
    nan = float("nan")
    conditions = {
        "1: LOTO kappa >= 0.4": bool(g.get("loto_kappa", nan) >= KAPPA_MIN),
        "2: LOTO kappa CI lower bound > 0": bool(g.get("loto_ci", [nan])[0] > 0),
        "3: Spearman > 0 with CI above 0": bool(g.get("spearman", nan) > 0 and g.get("spearman_ci", [nan])[0] > 0),
    }
    # why: with no gated row there is no fitted pair; the one-sided counts then use the organizers'
    chosen = g.get("chosen", ORGANIZERS)
    confusion = [dict(labelling=c, ours=name, official_robust=int(M[i, 0]), official_spurious=int(M[i, 1]))
                 for c in ("chosen", "organizers", "loto") for M in [table(gated[c], gated.official)]
                 for i, name in enumerate(("robust", "spurious", "unlabelled"))]
    # Raw agreement too: a cell with one class on both sides has no kappa however well it agrees.
    cells = [dict(model_key=m, rows=len(p), **{f"kappa_{c}": float(kappa(table(p[c], p.official)))
                                               for c in ("chosen", "organizers", "loto")},
                  agreement_loto=float((p.loto == p.official).mean()) if len(p) else nan)
             for m in EVALUATED for p in [gated[gated.model_key == m]]]
    sides = {f"{scope} @ {cut}": one_sided(frame[frame.published == pub], cut)
             for scope, pub in (("published", True), ("consensus", False)) for cut in (chosen, ORGANIZERS)}
    eligibility = (frame.assign(scope=np.where(frame.published, "published", "consensus"), ours=frame.base_acc.notna(),
                                eligible=frame.base_acc.eq(1.0), labelled=frame.base_acc.eq(1.0) & labelled)
                   .groupby(["scope", "model_key"]).agg(rows=("ours", "size"), ours=("ours", "sum"),
                                                        eligible=("eligible", "sum"), labelled=("labelled", "sum")))
    eligibility = eligibility.assign(eligibility=eligibility.eligible / eligibility.ours.where(eligibility.ours > 0)).reset_index()
    return dict(passed=all(conditions.values()), conditions=conditions, populations=populations,
                confusion=confusion, per_cell=cells, one_sided=sides, eligibility=eligibility.to_dict("records"))


def render(result: dict) -> str:
    g = result["populations"][GATED]
    nan = float("nan")
    failed = [c for c, ok in result["conditions"].items() if not ok]
    ci = lambda v: f"[{v[0]:.3f}, {v[1]:.3f}]" if v else ""  # noqa: E731
    values = [f"{g.get('loto_kappa', nan):.3f}", ci(g.get("loto_ci")),
              f"{g.get('spearman', nan):.3f} {ci(g.get('spearman_ci'))} over {g.get('spearman_rows', 0)} rows"]
    gate = pd.DataFrame(dict(condition=list(result["conditions"]), value=values,
                             holds=["yes" if ok else "no" for ok in result["conditions"].values()]))
    pops = pd.DataFrame([dict(population=name, gated="yes" if name == GATED else "no", rows=p["rows"],
                              templates=p.get("templates", 0), fitted_pair=str(p.get("chosen", "")),
                              kappa_fitted=p.get("kappa_chosen", nan), kappa_0p10_0p25=p.get("kappa_organizers", nan),
                              loto_kappa=p.get("loto_kappa", nan), loto_ci=ci(p.get("loto_ci")),
                              spearman_rows=p["spearman_rows"], spearman=p.get("spearman", nan),
                              spearman_ci=ci(p.get("spearman_ci")))
                         for name, p in result["populations"].items()])
    parts = [HEADING, f"`scripts/m3_gate.py` on `{result['labels']}` (sha256 `{result['labels_sha256'][:16]}`), against "
             f"`train-main-v2` at `{TM2[1][:8]}`, as pre-registered in `experiments/m3-label-gate/M3_PROTOCOL.md` (frozen decision "
             "and Amendment 1). Our label: robust if `max_drop` <= robust_cut, spurious if >= spurious_cut; a row we "
             "leave between the cuts counts as a disagreement in kappa. Bootstraps resample templates, "
             f"{RESAMPLES:,} times, seed {SEED}.",
             f"**G-M3: {'PASS' if result['passed'] else 'FAIL'}**" + (f" (failed: {'; '.join(failed)})" if failed else ""),
             markdown(gate), "### Populations",
             "Kappa columns: rows labelled by both sides. Spearman columns: the same rows plus the officially "
             "unlabelled ones. Only the first row is gated.", markdown(pops)]
    if g["rows"]:
        grid = pd.DataFrame(g["grid"]).assign(chosen=lambda f: ["yes" if (r, s) == g["chosen"] else ""
                                                                for r, s in zip(f.robust_cut, f.spurious_cut)])
        folds = Counter(g["loto_cuts"].values()).most_common()
        parts += ["### Cut-point grid (gated population)", markdown(grid),
                  "Pairs fitted for the held-out templates: " + ", ".join(f"{c} x {n}" for c, n in folds) + ".",
                  "### Confusion (gated population)", markdown(pd.DataFrame(result["confusion"])),
                  "### Per cell (gated population)", markdown(pd.DataFrame(result["per_cell"]))]
    sides = pd.DataFrame(result["one_sided"]).rename_axis("rows").reset_index()
    parts += ["### Eligibility (official rows by key scope and cell)", markdown(pd.DataFrame(result["eligibility"])),
              "### Labelled on one side only (scope @ cut pair)", markdown(sides)]
    return "\n\n".join(parts)


def run(path: str | None = None) -> tuple[str, dict | None]:
    found = next((p for p in ([Path(path)] if path else LABELS) if p.exists()), None)
    if found is None:
        return f"{HEADING}\n\nNot run: labels.parquet absent.", None
    official = pd.read_parquet(OFFICIAL)
    assert len(official) == 82 and official.is_robust.notna().sum() == 71, f"{OFFICIAL} is not train-main-v2 at {TM2[1][:8]}"
    frame = merge(pd.read_parquet(found), official, read_jsonl(INPUTS / "problems.jsonl"))
    resolved = found.resolve()
    result = dict(labels=resolved.relative_to(ROOT).as_posix() if resolved.is_relative_to(ROOT) else str(found),
                  labels_sha256=hashlib.sha256(found.read_bytes()).hexdigest(), **compute(frame))
    return render(result), result


def section(path: str | None = None) -> str:
    return run(path)[0]


def clean(v):
    """JSON-safe: numpy scalars to Python, nan to null, tuples to lists."""
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return None if v != v else float(v)
    return v


def main() -> None:
    text, result = run(sys.argv[1] if len(sys.argv) > 1 else None)
    print(text)
    if result is not None:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(clean(result), indent=1), encoding="utf-8")
        print(f"\nwrote {OUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
