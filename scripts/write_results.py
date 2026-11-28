"""Regenerate RESULTS.md from the data mirror and the downloaded Kaggle outputs.

Why a generator: as in the small track, every number in a document must come from a script so it
can be rebuilt for the report. This one rewrites the whole file each run (no hand-kept sections):
label inventory, the official reference-problem table, the panel item list, the L0 hardware
probes, and the health of every downloaded L1 panel run (completions, truncation, boxed answers).
Nothing is graded here: the public tables carry no reference answers.
The last sections hold the values of the friend's committed responses (`experiments/<n>-*/response_<n>/`).

The official files (data/hf: the labels and the aimo-interp mirror), runs/ and data/panel/ live only on
the team's machine; the GPU side never sees official labels (leakage guard). Run elsewhere, a section
whose inputs are absent keeps its text from the RESULTS.md being replaced, and the header names it.

Run: python scripts/write_results.py   (with .venv; see README.md)
"""

from __future__ import annotations

import hashlib
import itertools
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HF = ROOT / "data" / "hf"
RUNS = ROOT / "runs"
EXP = ROOT / "experiments"
OUT = EXP / "RESULTS.md"
# What the friend returns, one folder per GPU experiment (small files only; its instruction_<n>.md
# says what each holds).
RESPONSES = {
    1: EXP / "1-m0-setup-smoke-test" / "response_1",
    2: EXP / "2-m2-base-phase" / "response_2",
    3: EXP / "3-m1-rewrites" / "response_3",
    4: EXP / "4-m2-variants-and-labels" / "response_4",
    5: EXP / "5-forward-features" / "response_5",
    6: EXP / "6-m10-budget-audit" / "response_6",
}
NOT_RETURNED = "Not returned yet."
# The small track's E24a key: an answer only where all 8 Skywork samples agreed (model-derived).
# Copied from that repo's data/official_check/ (built by its datagen/perturb/answer_key.py).
E24A_KEY = ROOT / "data" / "official_check" / "pool_keyed.parquet"
# Frozen copies of the small-track files this repo imports; see README.md, "Vendored files".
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
    tokens = RESPONSES[1] / "max_tokens.json"
    final = (table(pd.DataFrame(json.loads(tokens.read_text()).items(), columns=["model_key", "max_tokens"]))
             if tokens.exists() else NOT_RETURNED)
    return ("## Response 1 (smoke test, G-M0)\n\nFrom `experiments/1-m0-setup-smoke-test/response_1/`: the CSVs are "
            "`pipeline.py summary` over the smoke records (the generator row is not a grade) and over the "
            "ceiling re-run; `max_tokens.json` is the final cap per `model_key` after the gate.\n\n"
            "Smoke test (`smoke_summary.csv`):\n\n" + csv_table(RESPONSES[1] / "smoke_summary.csv")
            + "\n\nCeiling re-run (`smoke_ceiling_summary.csv`):\n\n"
            + csv_table(RESPONSES[1] / "smoke_ceiling_summary.csv")
            + "\n\nFinal `max_tokens` (`max_tokens.json`):\n\n" + final)


def base_phase() -> str:
    """Response 2: the friend's two summaries, then per-split accuracy and solved counts from the graded rows."""
    folder = RESPONSES[2]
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
    return ("## Response 2 (base phase)\n\nFrom `experiments/2-m2-base-phase/response_2/`: 8 samples of every "
            "original problem per cell. Grading is as of the response, before M3 Amendment 2 (14 Oct: the "
            "grader now reads gpt-oss's equation boxes); the friend's next re-grade picks it up.\n\n"
            "Official keys only (`base_summary.csv`):\n\n" + csv_table(folder / "base_summary.csv")
            + "\n\nWith the consensus keys (`base_summary_keyed.csv`):\n\n"
            + csv_table(folder / "base_summary_keyed.csv") + "\n\n" + by_split)


# giants.REC_CHUNKS. The runner's giants.py is not imported: it calls os.uname() and os.getuid() at
# import, which Windows (the team's machine) lacks. Its chunk_of rule is short and fixed since chunk 1
# was accepted, so groups() applies it here (checked equal to giants.chunk_of on all recent problems).
REC_CHUNKS = 6
GROUPS = ["calibration", *(f"recent chunk {c}" for c in range(1, REC_CHUNKS + 1)), "pool"]


def groups() -> dict[str, str]:
    """problem_id -> calibration, recent chunk c, or pool. A chunk is giants.chunk_of's: the recent
    problems in sha1(problem_id) order, cut into REC_CHUNKS equal shares."""
    problems = pd.read_json(ROOT / "data/inputs/problems.jsonl", lines=True)
    recent = sorted(problems.problem_id[problems.priority == 1], key=lambda q: hashlib.sha1(q.encode()).hexdigest())
    group = dict(zip(problems.problem_id, problems.split))
    group.update({q: f"recent chunk {i * REC_CHUNKS // len(recent) + 1}" for i, q in enumerate(recent)})
    return group


def grouped(frame: pd.DataFrame) -> pd.Series:
    return pd.Series(pd.Categorical(frame.problem_id.map(groups()), GROUPS, ordered=True), index=frame.index)


def panel_programme() -> str:
    """Response 3: generator and panel summaries, G-M1 as of the last accept, and what each group holds."""
    heading = "## Response 3 (generator, panel and G-M1)"
    folder = RESPONSES[3]
    if not (folder / "graded_panel_variants.parquet").exists():
        return f"{heading}\n\n{NOT_RETURNED}"
    graded = pd.read_parquet(folder / "graded_panel_variants.parquet", columns=[
        "request_id", "model_key", "problem_id", "priority", "error", "answered", "truncated", "correct"])
    graded["group"] = grouped(graded)
    # `correct` is NA where the variant has no key, so the mean runs over keyed rows only
    checks = graded.groupby(["group", "model_key"], observed=True).agg(
        records=("request_id", "size"), errors=("error", lambda s: int(s.notna().sum())),
        answered=("answered", "mean"), truncated=("truncated", "mean"), accuracy=("correct", "mean")).reset_index()
    variants = pd.read_parquet(folder / "variants.parquet", columns=["problem_id", "family", "selected"])
    variants["group"] = grouped(variants)
    selected = (variants[variants.selected.astype(bool)].groupby(["family", "group"], observed=True).size()
                .unstack(fill_value=0).reset_index())
    selected.columns = [str(c) for c in selected.columns]
    return (f"{heading}\n\nFrom `experiments/3-m1-rewrites/response_3/`. Groups: calibration, the {REC_CHUNKS} recent "
            "chunks the panel checks one at a time (`giants.chunk_of`'s rule) and pool; a problem's group "
            "comes from `data/inputs/problems.jsonl`. The last accept is chunk 4's second, `accept-rec4b` (23 Oct), "
            "which includes hmmt-nov-2025:27 once its last DeepSeek checks had run. Recent chunks 5-6, re-opened on "
            "23 Oct and stopped that evening by the user, have no accept, and the pool's checks are deferred "
            "(Response 3, \"Update of 23 Oct\").\n\n"
            "Generator and panel originals (`generation_summary.csv`; the generator row is not a grade, and "
            "panel-qwen's originals include the pool's problems, the other two models' do not):\n\n"
            + csv_table(folder / "generation_summary.csv")
            + "\n\nPanel checks of the rewrites (`panel_summary.csv`: `pipeline.py summary` over every panel record "
              "merged when the response was collected, so groups not yet accepted, and error lines left by servers "
              "that died, whose requests were sent again; the accepted, error-free records are the per-group table "
              "below):\n\n" + csv_table(folder / "panel_summary.csv")
            + "\n\nG-M1 as of the last accept (`g_m1.csv`; Response 3 §6.2). For the four rewrite families, "
              "`candidates` and `passed_checks` cover calibration and recent (the pool is deferred) and `verified` to "
              "`problems_with_4` the accepted groups; the `typos` row covers all problems in every column:\n\n"
            + csv_table(folder / "g_m1.csv")
            + "\n\n" + gate_m1(folder)
            + "\n\nPanel check records per group and panel model (`graded_panel_variants.parquet`; `accuracy` over "
              "keyed rows):\n\n" + table(checks)
            + "\n\nSelected variants per family and group (`variants.parquet`, `selected`):\n\n" + table(selected))


# G-M1's bar, pre-registered in instruction_3.md §4 before Step C began.
SURVIVAL_BAR = 0.90


def gate_m1(folder: Path) -> str:
    """G-M1's machine part against its bar: survival per family over the accepted groups, and per group.

    why: `g_m1.csv`'s `candidates` and `passed_checks` also count groups not yet accepted, so the
    verdict is recomputed from `variants.parquet` on the groups the panel has checked.
    """
    v = pd.read_parquet(folder / "variants.parquet", columns=["problem_id", "family", "verified", "confirmed"])
    v = v[v.family != "typos"]  # never panel-checked (verified = 0 by construction): no survival
    v["group"] = grouped(v)
    accepted = v.groupby("group", observed=True).verified.any()
    v = v[v.group.isin(accepted[accepted].index)].assign(survived=lambda f: f.verified & f.confirmed)

    def survival(by: list[str]) -> pd.DataFrame:
        out = v.groupby(by, observed=True).agg(verified=("verified", "sum"), confirmed=("survived", "sum")).reset_index()
        return out.assign(survival=out.confirmed / out.verified)

    pooled = survival(["family"])
    pooled["verdict"] = pooled.survival.map(lambda s: "pass" if s >= SURVIVAL_BAR else "**below the bar**")
    per_group = survival(["family", "group"]).pivot(index="family", columns="group", values="survival").reset_index()
    per_group.columns = [str(c) for c in per_group.columns]
    return (f"**G-M1, machine part** (survival = confirmed / verified, from `variants.parquet`, over the accepted "
            f"groups; pre-registered bar >= {SURVIVAL_BAR:.2f} per family, a family below it dropped from M2's "
            "labels; the human part is the team's, on `human_check.md`):\n\n" + table(pooled)
            + "\n\nSurvival per accepted group:\n\n" + table(per_group))


def variant_labels() -> str:
    """Response 4: the variant phase per cell and group, and the labels per group and cell."""
    from pipeline import MIN_FAMILIES  # noqa: PLC0415  (scripts/ is on the path from main())
    heading = "## Response 4 (variant phase and labels)"
    folder = RESPONSES[4]
    if not (folder / "labels.parquet").exists():
        return f"{heading}\n\n{NOT_RETURNED}"
    graded = pd.read_parquet(folder / "graded_variant_phase.parquet", columns=["model_key", "problem_id"])
    graded["group"] = grouped(graded)
    records = graded.groupby(["model_key", "group"], observed=True).size().unstack(fill_value=0).reset_index()
    records.columns = [str(c) for c in records.columns]
    labels = pd.read_parquet(folder / "labels.parquet")
    labels["group"] = grouped(labels)
    label = labels.label_official_cuts
    labels["enough"] = labels.families_present.ge(MIN_FAMILIES)
    labels["robust"], labels["spurious"] = label.eq(True), label.eq(False)
    labels["labelled"] = labels.robust | labels.spurious
    labels["in_between"] = labels.enough & ~labels.labelled
    counts = dict(rows=("problem_id", "size"), families_ok=("enough", "sum"), labelled=("labelled", "sum"),
                  robust=("robust", "sum"), spurious=("spurious", "sum"), in_between=("in_between", "sum"))
    by_group = labels.groupby("group", observed=True).agg(**counts).reset_index()
    labelled = [str(g) for g in by_group.group[by_group.labelled > 0]]
    by_cell = labels[labels.group.isin(labelled)].groupby("model_key").agg(**counts).reset_index()
    return (f"{heading}\n\nFrom `experiments/4-m2-variants-and-labels/response_4/`. Groups with labels: {', '.join(labelled)} "
            "(the last accept was chunk 4's second, `accept-rec4b`, 23 Oct; chunks 5-6 and the pool have none). "
            "Labels are `label_official_cuts` "
            f"(robust <= 0.10, spurious >= 0.25, in between unlabelled; at least {MIN_FAMILIES} families, "
            "`families_ok`). Groups as in Response 3.\n\n"
            "Variant phase (`variant_summary.csv`: every group recorded, in proportions that differ by cell, "
            "so per-group values come from the records table below):\n\n" + csv_table(folder / "variant_summary.csv")
            + "\n\nVariant-phase records per cell and group (`graded_variant_phase.parquet`):\n\n" + table(records)
            + "\n\nLabels per group (`labels.parquet`):\n\n" + table(by_group)
            + "\n\nLabels per cell, over the groups with labels:\n\n"
            + table(by_cell))


def label_agreement() -> str:
    """Response 4's labels across cells: does LF-12 (every model gives a problem the same label) hold on them?"""
    heading = "## Our labels across cells (LF-12 on Response 4)"
    path = RESPONSES[4] / "labels.parquet"
    if not path.exists():
        return f"{heading}\n\n{NOT_RETURNED}"
    labels = pd.read_parquet(path, columns=["problem_id", "model_key", "split", "label_official_cuts"])
    labels = labels[labels.label_official_cuts.notna()].reset_index(drop=True)
    labels["robust"] = labels.label_official_cuts.astype(bool).astype(int)
    per_problem = labels.groupby(["split", "problem_id"]).robust.agg(cells="size", robust="sum").reset_index()
    per_problem["two_or_more_cells"] = per_problem.cells.ge(2)
    per_problem["all_robust"] = per_problem.two_or_more_cells & per_problem.robust.eq(per_problem.cells)
    per_problem["all_spurious"] = per_problem.two_or_more_cells & per_problem.robust.eq(0)
    counts = dict(problems=("problem_id", "size"), pairs=("cells", "sum"), robust_pairs=("robust", "sum"),
                  two_or_more_cells=("two_or_more_cells", "sum"), all_robust=("all_robust", "sum"),
                  all_spurious=("all_spurious", "sum"))
    coverage = pd.concat([per_problem.groupby("split").agg(**counts).reset_index(),
                          per_problem.assign(split="all").groupby("split").agg(**counts).reset_index()])
    coverage["unanimous"] = coverage.all_robust + coverage.all_spurious
    # why: a per-problem predictor broadcast to every cell can at best give a pair the label its problem gets
    # from the other cells; that ceiling is what LF-12's 0.986 promised. Ties go robust, the default answer.
    robust, cells = (labels.problem_id.map(per_problem.set_index("problem_id")[c]) for c in ("robust", "cells"))
    rest_robust, rest = robust - labels.robust, cells - 1
    scored = rest.gt(0)
    scores = pd.DataFrame(dict(
        rule=["always robust", "majority of the problem's labelled cells, own cell included",
              "majority of the problem's other labelled cells"],
        pairs=[len(labels), len(labels), int(scored.sum())],
        accuracy=[labels.robust.mean(), (2 * robust >= cells).astype(int).eq(labels.robust).mean(),
                  (2 * rest_robust >= rest).astype(int).eq(labels.robust)[scored].mean()]))
    wide = labels.pivot(index="problem_id", columns="model_key", values="robust")
    pairs = []
    for a, b in itertools.combinations(sorted(wide.columns), 2):
        both = wide[[a, b]].dropna()
        pairs.append(dict(cells=f"{a} vs {b}", shared_problems=len(both), agreement=float(both[a].eq(both[b]).mean())))
    return (f"{heading}\n\nFrom `experiments/4-m2-variants-and-labels/response_4/labels.parquet`: the labelled pairs "
            "(`label_official_cuts`), all from calibration and recent chunks 1-4. LF-12 found all 11 official problems "
            "labelled for two or more models agreeing. Here a problem is unanimous when every cell that labels it "
            "gives the same label.\n\nCoverage per split:\n\n" + table(coverage)
            + "\n\nPer-problem rules scored on the labelled pairs:\n\n" + table(scores)
            + "\n\nAgreement per pair of cells, over the problems both label:\n\n" + table(pd.DataFrame(pairs)))


def forward_features() -> str:
    """Response 5: the run metadata and the spread of the two scalar features, per model."""
    rows = []
    for meta_path in sorted(RESPONSES[5].glob("*/meta.json")):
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
    return ("## Response 5 (forward-pass features)\n\nFrom each `experiments/5-forward-features/response_5/<model-key>/"
            "meta.json` and `index.jsonl.gz`. `rows` is `meta.json`'s, `index_rows` the lines of "
            "`index.jsonl.gz`; `hidden_shape` is per row, as in `meta.json`. The statistics are over the "
            "index rows (gpt-oss has one row per effort).\n\n" + body)


def budget_audit() -> str:
    """Response 6: the four small models' timings, why gpt-oss has none, and the M11a ZIP's local run."""
    folder = RESPONSES[6]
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
        params = re.search(r"([\d,]+) parameters × 2 bytes", (RESPONSES[6].parent / "response_6.md").read_text(encoding="utf-8"))
        gptoss += (f"\n\nDequantized to bf16 the checkpoint is {int(params[1].replace(',', '')) * 2 / 2**30:.1f} GiB "
                   f"({params[1]} parameters × 2 bytes, `response_6.md`).")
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
    return ("## Response 6 (budget audit, G-M10)\n\nFrom `experiments/6-m10-budget-audit/response_6/`: "
            "`forward.py audit` over 30 calibration problems, one card, offline. Two runs of the four small "
            "models:\n\n" + shapes + "\n\n" + gptoss
            + "\n\nM11a (`dist/solution-m11a-constant-gptoss-main.zip`) under `run_local.py` on the "
              "validation sample (`run_local.log`):\n\n" + m11a)


def previous(prefix: str) -> str | None:
    """The section of the RESULTS.md being replaced whose heading starts with `prefix`, if it holds values."""
    text = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
    for part in re.split(r"(?m)^(?=## )", text):
        heading, _, body = part.partition("\n")
        if heading.startswith(prefix) and not body.lstrip().startswith("Not run"):
            return part.rstrip("\n")
    return None


def m3_not_here(m3_gate) -> str:
    found = next((p for p in m3_gate.LABELS if p.exists()), None)
    labels = (f" On the team's machine `python scripts/m3_gate.py` reads `{found.relative_to(ROOT).as_posix()}` "
              f"(sha256 `{hashlib.sha256(found.read_bytes()).hexdigest()}`).") if found else ""
    return (f"{m3_gate.HEADING}\n\nNot run on this machine: the official labels "
            f"(`{m3_gate.OFFICIAL.relative_to(ROOT).as_posix()}`) are not here, by the leakage guard (the GPU side "
            "never sees official labels)." + labels)


def main() -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    import board_probes  # noqa: E402  (team-side analyses keep their own section() next to their code)
    import e66_gate  # noqa: E402
    import familiarity_check  # noqa: E402
    import generalisation_check  # noqa: E402
    import m3_gate  # noqa: E402
    import whitebox_ablation  # noqa: E402

    # data/inputs/ is git-ignored (pipeline.py inputs builds it): a fresh clone carries these sections too
    problems = ROOT / "data/inputs/problems.jsonl"
    full = HF / "aimo-interp-challenge-sample-full/data/validation-00000-of-00001.parquet"
    train = HF / "train-main-v2/data/train-00000-of-00001.parquet"
    panel = ROOT / "data/panel/items.jsonl"
    # heading prefix, builder, the inputs it needs, what to write when they are absent and nothing is kept
    plan = [
        ("## Official labels: `train-main-v2`", labels, [train], None),
        ("## Official reference problems:", reference, [full], None),
        ("## Panel items", items, [panel], None),
        ("## L0:", probes, [RUNS], None),
        ("## L1: panel run health", panel_runs, [RUNS], None),
        ("## L1: panel coverage", panel_coverage, [RUNS, panel], None),
        ("## L1: answer stability", panel_answers, [RUNS, full], None),
        ("## Response 1", smoke, [], None),
        ("## Response 2", base_phase, [problems], None),
        ("## Response 3", panel_programme, [problems], None),
        ("## Response 4", variant_labels, [problems], None),
        ("## Our labels across cells", label_agreement, [], None),
        ("## Response 5", forward_features, [], None),
        ("## Response 6", budget_audit, [], None),
        ("## Familiarity against the official labels", familiarity_check.section, [familiarity_check.TRAIN],
         familiarity_check.section),
        (m3_gate.HEADING, m3_gate.section, [m3_gate.OFFICIAL], lambda: m3_not_here(m3_gate)),
        (generalisation_check.HEADING, generalisation_check.section, [], None),
        (e66_gate.HEADING, e66_gate.section, [e66_gate.X.TRAIN], None),
        (whitebox_ablation.HEADING, whitebox_ablation.section, [whitebox_ablation.X.TRAIN], None),
        ("## Main-Track board probes", board_probes.section, [], None),
    ]
    sections, kept = [], []
    for prefix, build, needs, fallback in plan:
        missing = [p.relative_to(ROOT).as_posix() for p in needs if not p.exists()]
        if not missing:
            sections.append(build())
        elif (old := previous(prefix)) is not None:
            sections.append(old)
            kept.append(old.partition("\n")[0].removeprefix("## "))
        else:
            sections.append(fallback() if fallback else f"{prefix}\n\nNot run on this machine: {', '.join(missing)} absent.")
    header = ("# Results: Large Models (Main) Track\n\nGenerated by `scripts/write_results.py`; "
              "do not hand-edit. Interpretation: the findings (LF-n) in `README.md`.\n")
    if kept:
        header += ("\nCarried over unchanged from the previous `RESULTS.md`, because their inputs (the official "
                   "files, `runs/`, `data/panel/`, `data/inputs/`) are not on the machine that last ran this: "
                   + "; ".join(kept) + ".\n")
    OUT.write_text("\n\n".join([header, *sections]) + "\n", encoding="utf-8")
    print(f"wrote {OUT}" + (f" ({len(kept)} sections carried over)" if kept else ""))


if __name__ == "__main__":
    main()
