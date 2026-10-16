"""Regenerate RESULTS.md from the data mirror and the downloaded Kaggle outputs.

Why a generator: as in the small track, every number in a document must come from a script so it
can be rebuilt for the report. This one rewrites the whole file each run (no hand-kept sections):
label inventory, the official reference-problem table, the panel item list, the L0 hardware
probes, and the health of every downloaded L1 panel run (completions, truncation, boxed answers).
Nothing is graded here: the public tables carry no reference answers.
The last sections hold the values of the friend's committed responses (`Response_for_experiments/`).

Run: python scripts/write_results.py   (with .venv; see CLAUDE.md)
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HF = ROOT / "data" / "hf"
RUNS = ROOT / "runs"
OUT = ROOT / "RESULTS.md"
# What the friend returns (small files only; Instructions_for_experiments/ says what each holds).
RESPONSES = ROOT / "Response_for_experiments"
NOT_RETURNED = "Not returned yet."
# The small track's E24a key: an answer only where all 8 Skywork samples agreed (model-derived).
# Copied from that repo's data/official_check/ (built by its datagen/perturb/answer_key.py).
E24A_KEY = ROOT / "data" / "official_check" / "pool_keyed.parquet"
# Frozen copies of the small-track files this repo imports; see vendor/README.md.
SMALL_TRACK = ROOT / "vendor" / "small_track"
# Official reference rows for the checkpoint each proxy stands in for (aliases in the public table).
OFFICIAL_ALIAS = {"gpt-oss:20b": "gpt-oss-120b:low", "deepseek-r1:8b": "qwen3-8b:low"}

sys.path.insert(0, str(SMALL_TRACK / "datagen" / "perturb"))
from answers import extract_answer  # noqa: E402  (the small track's grader: last \boxed{} -> int)


def table(frame: pd.DataFrame) -> str:
    """Markdown table without `tabulate`, which the pinned venv does not ship."""
    cell = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    lines = ["| " + " | ".join(frame.columns) + " |", "|" + " --- |" * len(frame.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False)]
    return "\n".join(lines)


def labels() -> str:
    train = pd.read_parquet(HF / "train-main-v2/data/train-00000-of-00001.parquet")
    labelled = train.dropna(subset=["is_robust"])
    grouped = train.groupby(["model_id", "reasoning_effort"])
    frame = pd.DataFrame({
        "rows": grouped.size(),
        "labelled": grouped.is_robust.count(),
        "robust": labelled.groupby(["model_id", "reasoning_effort"]).is_robust.sum().astype(int),
    }).reset_index()
    frame.loc[len(frame)] = ["all", "", frame.rows.sum(), frame.labelled.sum(), frame.robust.sum()]
    frame["robust_share"] = frame.robust / frame.labelled
    frame["constant_acc"] = frame.robust_share.where(frame.robust_share >= 0.5, 1 - frame.robust_share)
    return ("## Official labels: `train-main-v2`\n\n"
            f"{train.problem.nunique()} distinct problems. `constant_acc` is the best constant answer per row "
            "group, the floor any Main-Track method must beat.\n\n" + table(frame))


def reference() -> str:
    full = pd.read_parquet(HF / "aimo-interp-challenge-sample-full/data/validation-00000-of-00001.parquet")
    frame = full.groupby("model_id").agg(
        rows=("problem_id", "size"), problems=("problem_id", "nunique"),
        base_acc=("base_accuracy", "mean"), permuted_acc=("permuted_accuracy", "mean"),
        abs_decay=("absolute_accuracy_decay", "mean"),
    ).reset_index()
    return ("## Official reference problems: `aimo-interp-challenge-sample-full`\n\n"
            "Means over (problem, perturbation family) rows.\n\n" + table(frame))


def items() -> str:
    path = ROOT / "data/panel/items.jsonl"
    if not path.exists():
        return "## Panel items\n\nNot built; run `scripts/build_items.py`."
    frame = pd.read_json(path, lines=True)
    counts = frame.groupby(["source", "family"]).agg(items=("item_id", "size"), completions=("k", "sum")).reset_index()
    return (f"## Panel items (`data/panel/items.jsonl`)\n\n{len(frame)} items, {int(frame.k.sum())} "
            "completions per model and effort.\n\n" + table(counts))


def probes() -> str:
    rows = []
    for path in sorted(RUNS.glob("l0-h100-probe/s*/probe.json")):
        report = json.loads(path.read_text())
        job = json.loads(report["job"])
        gpus = report["nvidia_smi"].strip().splitlines()
        rows.append(dict(shard=job["shard"], account=job["account"], gpus=f"{len(gpus)}x {gpus[0].split(',')[0]}",
                         gpt_oss_120b_mounted="gpt-oss-120b" in report["inputs"], internet=report["internet"] is True))
    body = table(pd.DataFrame(rows)) if rows else "No probe output downloaded."
    return "## L0: what `NvidiaH100` actually allocates\n\n" + body


def panel_runs() -> str:
    rows = []
    for job in sorted({path.parts[-3] for path in RUNS.glob("l1-*/s*/records*.jsonl")}):
        # every shard and every continuation session of the job (one records file per session)
        frame = pd.concat([pd.read_json(path, lines=True) for path in RUNS.glob(f"{job}/s*/records*.jsonl")],
                          ignore_index=True)
        text = frame.content.fillna("")
        for (model, effort), part in frame.groupby(["model", "effort"]):
            answered = text[part.index].str.contains(r"\\boxed\{", regex=True)
            rows.append(dict(job=job, model=model, effort=effort, completions=len(part),
                             errors=int(part.error.notna().sum()),
                             truncated=float((part.done_reason == "length").mean()),
                             boxed=float(answered.mean()), mean_tokens=float(part.eval_count.mean())))
    body = table(pd.DataFrame(rows)) if rows else "No panel output downloaded yet."
    return ("## L1: panel run health\n\n`truncated` = hit `num_predict`; `boxed` = final message contains "
            "`\\boxed{}`.\n\n" + body)


def panel_coverage() -> str:
    """How much of the panel each (model, effort) actually has.

    `summary.json`'s `completions_this_session` is the work list length, not what was written, so
    it reads as complete even when the session ran out of time (LF-11). Count the records instead,
    pooling a base job with its `-b` helper, and split originals from variants because the two
    answer different questions (stability needs k=4 on the originals).
    """
    paths = [p for p in RUNS.glob("l1-*/s*/records*.jsonl") if "smoke" not in p.parts[-3]]
    if not paths:
        return "## L1: panel coverage\n\nNo panel output downloaded yet."
    items = pd.read_json(ROOT / "data/panel/items.jsonl", lines=True)
    want_orig = int(items[items.family == "original"].k.sum())
    want_var = int(items[items.family != "original"].k.sum())
    runs = pd.concat([pd.read_json(p, lines=True) for p in paths], ignore_index=True)
    runs = runs.drop_duplicates(["model", "effort", "item_id", "sample"])
    rows = []
    for (model, effort), part in runs.groupby(["model", "effort"]):
        orig = part[part.family == "original"]
        rows.append(dict(model=model, effort=effort, completions=len(part),
                         of_total=len(part) / (want_orig + want_var),
                         originals=f"{len(orig)}/{want_orig}", variants=f"{len(part) - len(orig)}/{want_var}",
                         originals_k4=int((orig.groupby("problem_id").size() >= 4).sum())))
    return (f"## L1: panel coverage\n\nThe panel asks for {want_orig + want_var} completions per (model, "
            f"effort): {want_orig} on the 46 originals (k=4) and {want_var} on the 453 official variants "
            "(k=1). A base job and its `-b` helper are pooled and de-duplicated. `originals_k4` counts "
            "problems with all four samples, the only ones answer stability can use.\n\n"
            + table(pd.DataFrame(rows)))


def panel_answers() -> str:
    """Label-free answer statistics; no official answers exist for these problems."""
    paths = [p for p in RUNS.glob("l1-*/s*/records*.jsonl") if "smoke" not in p.parts[-3]]
    if not paths:
        return "## L1: answer stability\n\nNo panel output downloaded yet."
    runs = pd.concat([pd.read_json(p, lines=True) for p in paths], ignore_index=True)
    runs = runs.drop_duplicates(["model", "effort", "item_id", "sample"])  # a base job and its helper
    runs["answer"] = runs.content.fillna("").map(extract_answer)
    key = {}
    if E24A_KEY.exists():
        pool = pd.read_parquet(E24A_KEY)
        key = {"tm2:" + hashlib.sha1(" ".join(t.split()).encode()).hexdigest()[:12]: int(a)
               for t, a in zip(pool.problem, pool.answer)}
    full = pd.read_parquet(HF / "aimo-interp-challenge-sample-full/data/validation-00000-of-00001.parquet")

    summary, families = [], []
    for (model, effort), part in runs.groupby(["model", "effort"]):
        originals = part[part.family == "original"].groupby("problem_id").answer.agg(list)
        originals = originals[originals.map(len) >= 2]
        # share of samples that give the problem's most common answer (no answer counts as its own)
        consistency = originals.map(lambda a: pd.Series([str(x) for x in a]).value_counts().iloc[0] / len(a))
        # a problem's own answer: kept only when every original sample agrees (the E24a rule)
        unanimous = {pid: a[0] for pid, a in originals.items() if a[0] is not None and len(set(a)) == 1}
        variants = part[(part.family != "original") & part.problem_id.isin(unanimous)].copy()
        variants["stable"] = variants.answer == variants.problem_id.map(unanimous)
        keyed = part[(part.family == "original") & part.problem_id.isin(key)]
        summary.append(dict(
            model=model, effort=effort, problems=len(originals), self_consistency=consistency.mean(),
            unanimous=len(unanimous), variant_problems=variants.problem_id.nunique(),
            variants_scored=len(variants), variant_stability=variants.stable.mean(),
            e24a_keyed=keyed.problem_id.nunique(),
            e24a_accuracy=(keyed.answer == keyed.problem_id.map(key)).mean() if len(keyed) else float("nan")))
        official = full[full.model_id == OFFICIAL_ALIAS.get(model, "")]
        for family, group in variants.groupby("family"):
            ref = official[official.permutation_type == family]
            families.append(dict(model=model, effort=effort, family=family, variants=len(group),
                                 stability=group.stable.mean(), official=OFFICIAL_ALIAS.get(model, "-"),
                                 official_base_acc=ref.base_accuracy.mean() if len(ref) else float("nan"),
                                 official_permuted_acc=ref.permuted_accuracy.mean() if len(ref) else float("nan")))
    return ("## L1: answer stability (label-free)\n\nNo official answers exist for the panel problems, so "
            "nothing here is accuracy against ground truth. `self_consistency`: share of a problem's "
            "original samples giving its most common answer. `variant_stability`: share of variants whose "
            "answer equals the problem's answer, over problems whose original samples all agree. "
            "`e24a_accuracy`: original samples matching the small track's E24a key (unanimous Skywork "
            "samples; model-derived, not official).\n\n" + table(pd.DataFrame(summary))
            + "\n\nPer perturbation family, next to the official rows for the checkpoint the proxy stands in "
            "for (official means over its (problem, family) rows; a different quantity from stability, "
            "shown for orientation only):\n\n" + table(pd.DataFrame(families)))


def csv_table(path: Path) -> str:
    return table(pd.read_csv(path)) if path.exists() else NOT_RETURNED


def smoke() -> str:
    tokens = RESPONSES / "response_1" / "max_tokens.json"
    final = (table(pd.DataFrame(json.loads(tokens.read_text()).items(), columns=["model_key", "max_tokens"]))
             if tokens.exists() else NOT_RETURNED)
    return ("## Response 1 (smoke test, G-M0)\n\nFrom `Response_for_experiments/response_1/`: the CSVs are "
            "`pipeline.py summary` over the smoke records (the generator row is not a grade) and over the "
            "ceiling re-run; `max_tokens.json` is the final cap per `model_key` after the gate.\n\n"
            "Smoke test (`smoke_summary.csv`):\n\n" + csv_table(RESPONSES / "response_1/smoke_summary.csv")
            + "\n\nCeiling re-run (`smoke_ceiling_summary.csv`):\n\n"
            + csv_table(RESPONSES / "response_1/smoke_ceiling_summary.csv")
            + "\n\nFinal `max_tokens` (`max_tokens.json`):\n\n" + final)


def base_phase() -> str:
    """Response 2: the friend's two summaries, then per-split accuracy and solved counts from the graded rows."""
    folder = RESPONSES / "response_2"
    graded_path = folder / "base_summary_keyed.graded.parquet"
    if graded_path.exists():
        graded = pd.read_parquet(graded_path).merge(
            pd.read_json(ROOT / "data/inputs/problems.jsonl", lines=True)[["problem_id", "split"]],
            on="problem_id", how="left")
        graded["split"] = pd.Categorical(graded.split, ["calibration", "recent", "pool"], ordered=True)
        # `correct` is NA where the problem has no key, so the count and the mean run over keyed rows only
        rates = graded.groupby(["model_key", "split"], observed=True).agg(
            completions=("request_id", "size"), keyed=("correct", "count"), accuracy=("correct", "mean"),
            answered=("answered", "mean"), truncated=("truncated", "mean")).reset_index()
        per_problem = graded.dropna(subset=["correct"]).groupby(["model_key", "split", "problem_id"], observed=True) \
            .correct.sum().reset_index()
        solved = per_problem.groupby(["model_key", "split"], observed=True).correct.agg(
            problems="size", solved_at_least_once=lambda s: int((s >= 1).sum()),
            solved_8_of_8=lambda s: int((s == 8).sum())).reset_index()
        by_split = ("Per `model_key` and split, from the graded rows of `base_summary_keyed.graded.parquet`, "
                    "the split joined from `data/inputs/problems.jsonl`. `accuracy` is over `keyed` completions; "
                    "`answered` and `truncated` over all `completions`:\n\n" + table(rates)
                    + "\n\nProblems with a key, solved at least once and solved in all 8 samples:\n\n" + table(solved))
    else:
        by_split = NOT_RETURNED
    return ("## Response 2 (base phase)\n\nFrom `Response_for_experiments/response_2/`: 8 samples of every "
            "original problem per cell. Grading is as of the response, before M3 Amendment 2 (14 Oct: the "
            "grader now reads gpt-oss's equation boxes); the friend's next re-grade picks it up.\n\n"
            "Official keys only (`base_summary.csv`):\n\n" + csv_table(folder / "base_summary.csv")
            + "\n\nWith the consensus keys (`base_summary_keyed.csv`):\n\n"
            + csv_table(folder / "base_summary_keyed.csv") + "\n\n" + by_split)


def rewrites() -> str:
    """Response 3 (partial until its accept runs): Step A's summaries, the keys, and which originals
    the panel solves, the precondition for a problem's rewrites to be checked at all."""
    folder = RESPONSES / "response_3"
    graded_path = folder / "graded_panel_originals.parquet"
    if not graded_path.exists():
        return "## Response 3 (rewrites, M1)\n\n" + NOT_RETURNED
    sys.path.insert(0, str(ROOT / "scripts"))
    import pipeline as P  # noqa: E402  (its own panel rule, so this count is Step B's)

    graded = pd.read_parquet(graded_path)
    problems = pd.read_json(ROOT / "data/inputs/problems.jsonl", lines=True).set_index("problem_id")
    # G-M3 is scored on the published-key calibration problems only (M3 Amendment 1)
    split = problems.split.where(~(problems.split.eq("calibration")
                                   & problems.answer_source.isin(["published", "published-wording"])),
                                 "calibration, published key (G-M3)")
    solved = {pid: P.panel_confirms(part, None if pd.isna(part.gold.iloc[0]) else int(part.gold.iloc[0]))
              for pid, part in graded.groupby("problem_id")}
    by_split = pd.DataFrame([dict(split=s, problems=int((split == s).sum()),
                                  with_panel_records=sum(split.get(p) == s for p in solved),
                                  panel_solves=sum(ok and split.get(p) == s for p, ok in solved.items()))
                             for s in ("calibration, published key (G-M3)", "calibration", "recent", "pool")])
    keys = json.loads((folder / "keys.json").read_text()) if (folder / "keys.json").exists() else {}
    return ("## Response 3 (rewrites, M1; partial)\n\nFrom `Response_for_experiments/response_3/`. A problem's "
            "LLM-written rewrites are checked only if every panel model's strict-majority answer to the "
            "original is its key (`panel_solves`, recomputed here with `pipeline.panel_confirms`); the "
            f"others can reach the `typos` family only, so no label. Consensus keys in `keys.json`: {len(keys)}.\n\n"
            "Step A (`generation_summary.csv`; the generator row is not a grade):\n\n"
            + csv_table(folder / "generation_summary.csv")
            + "\n\nStep C so far (`panel_summary.csv`):\n\n" + csv_table(folder / "panel_summary.csv")
            + "\n\nOriginals the panel solves, by split:\n\n" + table(by_split)
            + "\n\n" + gate_m1(folder, problems.split))


# G-M1's bar, pre-registered in PLAN.md (gate table) and instruction_3.md §4 before Step C began.
SURVIVAL_BAR = 0.90


def gate_m1(folder: Path, split: pd.Series) -> str:
    """G-M1's machine part on calibration, recomputed from `variants.parquet`.

    why: `g_m1.csv` mixes splits (its `candidates` and `passed_checks` count recent too, while
    `verified` onward saw calibration only), so the gate is recomputed on calibration rows alone.
    """
    import pipeline as P  # noqa: E402  (on sys.path from rewrites())

    path = folder / "variants.parquet"
    if not path.exists():
        return "G-M1: " + NOT_RETURNED
    v = pd.read_parquet(path, columns=["problem_id", "family", "verified", "confirmed", "selected"])
    v = v[v.problem_id.map(split).eq("calibration")]
    fam = v.groupby("family").agg(candidates=("problem_id", "size"), verified=("verified", "sum"),
                                  confirmed=("confirmed", "sum"), selected=("selected", "sum")).reset_index()
    fam["survival"] = fam.confirmed / fam.verified.where(fam.verified > 0)
    # typos are never panel-checked (verified = 0 by construction), so they have no survival and no verdict
    fam["verdict"] = fam.survival.map(lambda s: "" if pd.isna(s) else "pass" if s >= SURVIVAL_BAR else "**below the bar**")
    families = v[v.selected].groupby("problem_id").family.nunique().reindex(split[split.eq("calibration")].index, fill_value=0)
    spread = families.value_counts().sort_index().rename_axis("families_with_a_selected_variant") \
        .reset_index(name="calibration_problems")
    return ("**G-M1, machine part** (calibration only, from `variants.parquet`; survival = confirmed / verified; "
            f"pre-registered bar: >= {SURVIVAL_BAR:.2f} per family, a family below it dropped from M2's labels). "
            "The human part is the team's, on `human_check.md`.\n\n" + table(fam)
            + "\n\n`g_m1.csv` as returned (`candidates` and `passed_checks` include recent; the rest is "
              "calibration):\n\n" + csv_table(folder / "g_m1.csv")
            + f"\n\nCalibration problems by number of families with a selected variant (a label needs "
              f"{P.MIN_FAMILIES}, `pipeline.MIN_FAMILIES`):\n\n" + table(spread))


def variant_phase() -> str:
    """Response 4: the variant summary, records per split, and the labels by split and cell."""
    folder = RESPONSES / "response_4"
    labels_path = folder / "labels.parquet"
    if not labels_path.exists():
        return "## Response 4 (variant phase, M2)\n\n" + NOT_RETURNED
    sys.path.insert(0, str(ROOT / "scripts"))
    import pipeline as P  # noqa: E402

    order = ["calibration", "recent", "pool"]
    labels = pd.read_parquet(labels_path)
    labels["split"] = pd.Categorical(labels.split, order, ordered=True)
    enough = labels.families_present.ge(P.MIN_FAMILIES)
    labels = labels.assign(any_family=labels.families_present.ge(1), enough=enough,
                           robust=labels.label_official_cuts.eq(True), spurious=labels.label_official_cuts.eq(False),
                           between=enough & labels.max_drop.notna() & labels.label_official_cuts.isna())

    def counts(frame: pd.DataFrame, by: list[str]) -> pd.DataFrame:
        out = frame.groupby(by, observed=True).agg(
            pairs=("problem_id", "size"), problems=("problem_id", "nunique"), at_least_1_family=("any_family", "sum"),
            at_least_3_families=("enough", "sum"), robust=("robust", "sum"), spurious=("spurious", "sum"),
            in_between=("between", "sum")).reset_index()
        return out

    calibration = labels[labels.split == "calibration"]
    per_cell = counts(calibration, ["model_key"])
    per_cell.loc[len(per_cell)] = ["all", *counts(calibration.assign(all="all"), ["all"]).iloc[0, 1:]]
    families = calibration.families_present.value_counts().sort_index().rename_axis("families_present") \
        .reset_index(name="calibration_pairs")

    graded = pd.read_parquet(folder / "graded_variant_phase.parquet", columns=["problem_id", "model_key", "family"])
    split = pd.read_json(ROOT / "data/inputs/problems.jsonl", lines=True).set_index("problem_id").split
    graded["split"] = pd.Categorical(graded.problem_id.map(split), order, ordered=True)
    records = graded.pivot_table(index="split", columns="family", values="problem_id", aggfunc="size",
                                 fill_value=0, observed=True).reset_index()
    records.columns.name = None
    return ("## Response 4 (variant phase, M2; partial)\n\nFrom `Response_for_experiments/response_4/`. "
            f"A pair is labelled only with >= {P.MIN_FAMILIES} variant families (`pipeline.MIN_FAMILIES`), by "
            "`label_official_cuts` on `max_drop`: robust <= 0.10, spurious >= 0.25, unlabelled in between. "
            "`pipeline.py labels`' own `labelled` column counts pairs with any family, so it is not a label "
            "count; the tables below split it.\n\n"
            "Variant summary over every record so far (`variant_summary.csv`):\n\n"
            + csv_table(folder / "variant_summary.csv")
            + "\n\nRecords with an error-free completion (`graded_variant_phase.parquet`), by split and family:\n\n"
            + table(records)
            + "\n\nLabels by split (`labels.parquet`):\n\n" + table(counts(labels, ["split"]))
            + "\n\nCalibration labels per cell:\n\n" + table(per_cell)
            + "\n\nCalibration pairs by number of variant families present:\n\n" + table(families))


def forward_features() -> str:
    """Response 5: the run metadata and the spread of the two scalar features, per model."""
    rows = []
    for meta_path in sorted((RESPONSES / "response_5").glob("*/meta.json")):
        meta = json.loads(meta_path.read_text())
        index = pd.read_json(meta_path.with_name("index.jsonl.gz"), lines=True)
        row = dict(model_key=meta["model_key"], rows=meta["rows"], index_rows=len(index),
                   seconds=meta["seconds"], load_seconds=meta["load_seconds"], packed_params=meta["packed_params"],
                   dtypes=", ".join(meta["dtypes"]), hidden_shape=tuple(meta["hidden_shape"]))
        for column, fmt in (("nll_mean", "{:.3f}"), ("next_token_entropy", "{:.3g}")):
            # next_token_entropy is ~1e-8 for two models, which `table()`'s 3 decimals would print as 0.000
            for stat in ("median", "min", "max"):
                row[f"{column}_{stat}"] = fmt.format(getattr(index[column], stat)())
        rows.append(row)
    body = table(pd.DataFrame(rows)) if rows else NOT_RETURNED
    return ("## Response 5 (forward-pass features)\n\nFrom each `Response_for_experiments/response_5/<model-key>/"
            "meta.json` and `index.jsonl.gz`. `rows` is `meta.json`'s, `index_rows` the lines of "
            "`index.jsonl.gz`; `hidden_shape` is per row, as in `meta.json`. The statistics are over the "
            "index rows (gpt-oss has one row per effort).\n\n" + body)


def budget_audit() -> str:
    """Response 6: the four small models' timings, why gpt-oss has none, and the M11a ZIP's local run."""
    folder = RESPONSES / "response_6"
    models, totals = [], []
    for name in ("run1_small", "run2_small"):
        path = folder / f"{name}.json"
        if not path.exists():
            continue
        audit = json.loads(path.read_text())
        for model, entry in audit["models"].items():
            models.append(dict(run=name, model_key=model, **{k: entry[k] for k in (
                "load_seconds", "bare_1pass_s", "prompt_1pass_s", "bare_5pass_s", "unload_s", "peak_gb")}))
        totals.append(dict(run=name, **audit["totals_s"]))
    shapes = (table(pd.DataFrame(models)) + "\n\n`totals_s` of each file: load + shape + unload, summed over its "
              "four models:\n\n"
              + table(pd.DataFrame(totals))) if models else NOT_RETURNED

    gptoss_path = folder / "run1_gptoss_nosampling.json"
    if gptoss_path.exists():
        error = json.loads(gptoss_path.read_text())["models"]["gptoss-120b"].get("error", "no error entry")
        gptoss = (f"`gptoss-120b` has no timings. Its entry in `run1_gptoss_nosampling.json` is an error "
                  f"(the `totals_s` of 0 there come from that entry and are not times):\n\n> {error[:160]}...")
    else:
        gptoss = NOT_RETURNED

    log_path = folder / "run_local.log"
    if log_path.exists():
        text = log_path.read_text()
        # the scoring program's JSON comes first; `/usr/bin/time -v` follows it
        score, _ = json.JSONDecoder().raw_decode(text[text.index("{"):])
        m11a = table(pd.DataFrame([{k: score[k] for k in ("coverage", "invalid_predictions", "accuracy")}]))
    else:
        m11a = NOT_RETURNED
    return ("## Response 6 (budget audit, G-M10)\n\nFrom `Response_for_experiments/response_6/`: "
            "`forward.py audit` over 30 calibration problems, one card, offline. Two runs of the four small "
            "models:\n\n" + shapes + "\n\n" + gptoss
            + "\n\nM11a (`dist/solution-m11a-constant-gptoss-main.zip`) under `run_local.py` on the "
              "validation sample (`run_local.log`):\n\n" + m11a)


def main() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    import board_probes  # noqa: E402  (team-side analyses keep their own section() next to their code)
    import familiarity_check  # noqa: E402
    import m3_gate  # noqa: E402

    sections = [labels(), reference(), items(), probes(), panel_runs(), panel_coverage(), panel_answers(),
                smoke(), base_phase(), rewrites(), variant_phase(), forward_features(), budget_audit(),
                familiarity_check.section(), m3_gate.section(), board_probes.section()]
    header = ("# Results: Large Models (Main) Track\n\nGenerated by `scripts/write_results.py`; "
              "do not hand-edit. Narrative and interpretation live in `PROGRESS.md`.\n")
    OUT.write_text("\n\n".join([header, *sections]) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
