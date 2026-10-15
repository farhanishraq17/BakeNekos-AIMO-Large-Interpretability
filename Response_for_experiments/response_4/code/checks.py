"""Instruction 4's §4 checks 1-3, and the calibration label table, for the partial Response 4.

Why this exists: Step C's own printouts cannot answer the checks on calibration alone. pipeline.py's
`summary` counts completions over every split, and its `labels` table counts as "labelled" every
pair with ANY variant family (max_drop not null), which takes in the recent and pool pairs that so
far have only the typos family. A label (label_official_cuts) needs MIN_FAMILIES (3) families. The
team's M3 gate needs calibration for all 7 cells, so every table here separates calibration from
the splits still in progress.

Reads (nothing is written, CPU only, the repository's .venv):
- data/requests/variant_phase.jsonl (Step A's file, 11:10-11:11 on 15 Oct);
- data/records/variants/<model_key>.jsonl (the merged snapshot Step C labelled; its sha256 is
  compared with response_4/sha256.md, so the check describes exactly the files the response lists);
- response_4/graded_variant_phase.parquet, graded_base.parquet, labels.parquet, variant_summary.csv;
- Response_for_experiments/response_2/base_summary.csv (Instruction 2's truncation);
- data/derived/variants.parquet (Step A's selected rewrites: why a family is missing);
- Response_for_experiments/response_1/code/fleet.py, its SKIPPED line only (which units the fleet
  no longer claims, so a pool shortfall reads as a decision, not a fault).
No official label is read anywhere.

    .venv/bin/python Response_for_experiments/response_4/code/checks.py

Prints markdown:
1. check 1: requests vs error-free records per cell and split, errors, duplicates, extras, and
   record fields that differ from their request;
2. check 2: truncation on calibration rewrites vs the same cells' base truncation;
3. check 3: families_present on calibration rows, and which families are missing and why;
4. the calibration label table, the reconciliation with the printed "labelled" column, and the
   max_drop_family distribution of labelled rows.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from pipeline import FAMILIES, LLM_FAMILIES, MIN_FAMILIES, VARIANT_K  # noqa: E402

DATA = ROOT / "data"
RESP4 = ROOT / "Response_for_experiments" / "response_4"
RESP2 = ROOT / "Response_for_experiments" / "response_2"
REQUESTS = DATA / "requests" / "variant_phase.jsonl"
RECORDS = DATA / "records" / "variants"
VARIANTS = DATA / "derived" / "variants.parquet"
FLEET_PY = ROOT / "Response_for_experiments" / "response_1" / "code" / "fleet.py"

CELLS = ["qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b",
         "gptoss-120b-low", "gptoss-120b-medium", "gptoss-120b-high"]
SPLITS = ("calibration", "recent", "pool")        # a request's priority 0 / 1 / 2 (pipeline.PRIORITY)
# Every request field but `messages` must come back unchanged in its record (runner contract).
REQUEST_FIELDS = ("phase", "model_key", "problem_id", "item_id", "family", "sample", "seed", "priority")


def md_table(header: list[str], rows: list[list], right: set[int] | None = None) -> str:
    right = right if right is not None else set(range(1, len(header)))
    lines = ["| " + " | ".join(header) + " |",
             "| " + " | ".join("---:" if i in right else "---" for i in range(len(header))) + " |"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def rate(k: int, n: int) -> str:
    return f"{k / n:.4f} ({k}/{n})" if n else "n/a (0/0)"


def sha_listed() -> dict[str, str]:
    """response_4/sha256.md as collect.py wrote it: repository-relative path -> sha256."""
    out = {}
    for line in (RESP4 / "sha256.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| `([^`]+)` \| \d+ \| `([0-9a-f]{64})` \|", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def read_requests() -> dict[str, dict]:
    out = {}
    with open(REQUESTS, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            r.pop("messages")
            out[r["request_id"]] = r
    return out


def read_records(cell: str) -> tuple[list[dict], str]:
    """Every line of a cell's merged record file (text dropped), in file order, and the file's sha256.

    The runner writes `text` last, so the line is cut there before parsing; the reasoning traces
    run to ~900 MB per cell and are not needed here.
    """
    h, out = hashlib.sha256(), []
    with open(RECORDS / f"{cell}.jsonl", "rb") as f:
        for line in f:
            h.update(line)
            if not line.strip():
                continue
            cut = line.find(b', "text": ')
            try:
                row = json.loads(line[:cut] + b"}") if cut > 0 else None
            except json.JSONDecodeError:
                row = None
            if row is None:
                row = json.loads(line)
                row.pop("text", None)
            out.append(row)
    return out, h.hexdigest()


# ---------------------------------------------------------------------------------------------
# check 1
# ---------------------------------------------------------------------------------------------

def check_1(reqs: dict[str, dict]) -> None:
    print("## Check 1: every request has an error-free record (Instruction 4 §4.1)\n")
    print(f"`data/requests/variant_phase.jsonl`: {len(reqs)} requests, sha256 "
          f"`{hashlib.sha256(REQUESTS.read_bytes()).hexdigest()}`.\n")
    listed = sha_listed()
    expected = defaultdict(set)                    # (cell, split) -> request ids
    for r in reqs.values():
        expected[(r["model_key"], SPLITS[r["priority"]])].add(r["request_id"])

    rows, totals, files, fam_records = [], {}, [], Counter()
    for cell in CELLS:
        lines, digest = read_records(cell)
        rel = (RECORDS / f"{cell}.jsonl").relative_to(ROOT).as_posix()
        files.append([f"`{rel}`", len(lines), "yes" if listed.get(rel) == digest else "NO", f"`{digest[:16]}...`"])
        by_id = defaultdict(list)
        for m in lines:
            by_id[m["request_id"]].append(m)
        ok_ids = {rid for rid, ms in by_id.items() if any(not m.get("error") for m in ms)}
        extra = set(by_id) - set(reqs)
        totals[cell] = len(ok_ids & set(reqs))
        for rid in ok_ids & set(reqs):
            fam_records[(SPLITS[reqs[rid]["priority"]], reqs[rid]["family"])] += 1
        for split in SPLITS:
            want = expected[(cell, split)]
            mine = {rid: ms for rid, ms in by_id.items() if rid in want}
            ok = ok_ids & want
            err_lines = sum(1 for ms in mine.values() for m in ms if m.get("error"))
            only_err = sum(1 for ms in mine.values() if all(m.get("error") for m in ms))
            multi = sum(1 for ms in mine.values() if len(ms) > 1)
            multi_ok = sum(1 for ms in mine.values() if sum(1 for m in ms if not m.get("error")) > 1)
            # pipeline.load_records keeps the last error-free line per id; compare that one
            differ = 0
            for rid in ok:
                kept = [m for m in mine[rid] if not m.get("error")][-1]
                differ += any(kept.get(k) != reqs[rid][k] for k in REQUEST_FIELDS)
            missing = len(want) - len(ok)
            fams = {reqs[rid]["family"] for rid in want}
            status = ("complete" if missing == 0 else f"SHORTFALL {missing}") if split == "calibration" \
                else "in progress" + (" (typos only so far)" if fams == {"typos"} else "")
            extra_here = sum(1 for rid in extra if by_id[rid][-1].get("priority") == SPLITS.index(split))
            rows.append([cell, split, len(want), len(ok), missing, err_lines, only_err, multi, multi_ok,
                         differ, extra_here, status])
    print("Record files read (the snapshot Step C labelled; `listed` = sha256 equals `response_4/sha256.md`):\n")
    print(md_table(["file", "lines", "listed", "sha256"], files, right={1}))
    print("\nPer cell and split. `error-free` = request ids with at least one error-free record; "
          "`only errors` = ids whose every line has `error` set; `2+ lines` / `2+ error-free` = duplicates; "
          "`fields differ` = kept record whose request fields (" + ", ".join(REQUEST_FIELDS) +
          ") differ from the request; `extra` = record ids not in the request file.\n")
    print(md_table(["model_key", "split", "requests", "error-free", "missing", "error lines", "only errors",
                    "2+ lines", "2+ error-free", "fields differ", "extra", "status"], rows,
                   right=set(range(2, 11))))
    cal = [r for r in rows if r[1] == "calibration"]
    print(f"\ncalibration, all cells: {sum(r[2] for r in cal)} requests, {sum(r[3] for r in cal)} with an "
          f"error-free record, {sum(r[4] for r in cal)} missing")
    for split in ("recent", "pool"):
        sr = [r for r in rows if r[1] == split]
        print(f"{split}, all cells: {sum(r[2] for r in sr)} requests, {sum(r[3] for r in sr)} with an "
              f"error-free record, {sum(r[4] for r in sr)} missing")
    # The pool's missing records are not a fault: the fleet stopped claiming pool variant units by
    # decision, so say which (phase, split) it skips, read from the runner code itself.
    m = re.search(r"^SKIPPED = (.*)$", FLEET_PY.read_text(encoding="utf-8"), re.M)
    print(f"runner code `{FLEET_PY.relative_to(ROOT).as_posix()}`: `SKIPPED = {m.group(1) if m else '(not found)'}` "
          f"(phase, priority) units are not claimed")
    graded = len(pd.read_parquet(RESP4 / "graded_variant_phase.parquet", columns=["request_id"]))
    print(f"`graded_variant_phase.parquet` rows: {graded}; error-free records on a request, all cells and "
          f"splits: {sum(totals.values())}")

    print("\nThe instruction's form of the check (`completions` in `variant_summary.csv` against the request "
          "count per `model_key`, all splits):\n")
    with open(RESP4 / "variant_summary.csv", encoding="utf-8") as f:
        summary = {row["model_key"]: row for row in csv.DictReader(f)}
    srows = []
    for cell in CELLS:
        n_req = sum(len(expected[(cell, s)]) for s in SPLITS)
        comp = int(summary[cell]["completions"])
        srows.append([cell, n_req, comp, int(summary[cell]["errors"]), totals[cell], n_req - comp])
    print(md_table(["model_key", "requests (all splits)", "completions (variant_summary.csv)",
                    "errors (variant_summary.csv)", "error-free records on a request", "requests - completions"],
                   srows))

    print("\nRequests and error-free records by split and family (all cells):\n")
    req_fam = Counter((SPLITS[r["priority"]], r["family"]) for r in reqs.values())
    frows = []
    for split in SPLITS:
        frows.append([split] + [f"{fam_records[(split, f)]} / {req_fam[(split, f)]}" for f in FAMILIES]
                     + [f"{sum(fam_records[(split, f)] for f in FAMILIES)} / {sum(req_fam[(split, f)] for f in FAMILIES)}"])
    print(md_table(["split"] + [f"{f} (records / requests)" for f in FAMILIES] + ["all"], frows))


# ---------------------------------------------------------------------------------------------
# check 2
# ---------------------------------------------------------------------------------------------

def check_2() -> None:
    print("\n## Check 2: truncation on rewrites vs Instruction 2 (Instruction 4 §4.2)\n")
    var = pd.read_parquet(RESP4 / "graded_variant_phase.parquet")
    base = pd.read_parquet(RESP4 / "graded_base.parquet")
    with open(RESP2 / "base_summary.csv", encoding="utf-8") as f:
        r2 = {row["model_key"]: float(row["truncated"]) for row in csv.DictReader(f)}
    vcal = var[var.priority == 0]
    bcal = base[base.priority == 0]
    rows = []
    for cell in CELLS:
        b, bc, v, vc = (base[base.model_key == cell], bcal[bcal.model_key == cell],
                        var[var.model_key == cell], vcal[vcal.model_key == cell])
        pairs = set(vc.problem_id)
        bsame = bc[bc.problem_id.isin(pairs)]
        vc_rate = vc.truncated.mean() if len(vc) else float("nan")
        bs_rate = bsame.truncated.mean() if len(bsame) else float("nan")
        rows.append([cell, f"{r2[cell]:.4f}", rate(int(b.truncated.sum()), len(b)),
                     rate(int(bc.truncated.sum()), len(bc)),
                     rate(int(bsame.truncated.sum()), len(bsame)),
                     rate(int(vc.truncated.sum()), len(vc)),
                     f"{100 * (vc_rate - bs_rate):+.2f}",
                     rate(int(v.truncated.sum()), len(v))])
    print(f"Calibration problems in the base records: {bcal.problem_id.nunique()}, of which without a key "
          f"(gold null): {bcal[bcal.gold.isna()].problem_id.nunique()}; `base, calibration` includes them, "
          f"labels.parquet does not.\n")
    print("`truncated` = finish_reason `length`. `same pairs` = the calibration problems this cell has "
          "variant records on (the pairs it solved at least once).\n")
    print(md_table(["model_key", "base, all (Response 2 base_summary.csv)", "base, all (graded_base)",
                    "base, calibration", "base, calibration, same pairs", "rewrites, calibration",
                    "rewrites - base same pairs (points)", "rewrites, all records so far"], rows))
    print("\nTruncation on calibration rewrites by family:\n")
    frows = []
    for cell in CELLS:
        vc = vcal[vcal.model_key == cell]
        frows.append([cell] + [rate(int(vc[vc.family == f].truncated.sum()), int((vc.family == f).sum()))
                               for f in FAMILIES])
    tot = [rate(int(vcal[vcal.family == f].truncated.sum()), int((vcal.family == f).sum())) for f in FAMILIES]
    print(md_table(["model_key"] + list(FAMILIES), frows + [["all cells"] + tot]))


# ---------------------------------------------------------------------------------------------
# checks 3 and 4
# ---------------------------------------------------------------------------------------------

def selected_families() -> dict[str, set[str]]:
    """Step A's variants.parquet: problem -> families with at least one selected rewrite."""
    v = pd.read_parquet(VARIANTS)
    sel = v[v.selected]
    out = defaultdict(set)
    for pid, fam in zip(sel.problem_id, sel.family):
        out[pid].add(fam)
    return out


def check_3(labels: pd.DataFrame, reqs: dict[str, dict]) -> None:
    print("\n## Check 3: families_present on calibration rows (Instruction 4 §4.3)\n")
    print(f"`data/derived/variants.parquet` (Step A's selected rewrites): sha256 "
          f"`{hashlib.sha256(VARIANTS.read_bytes()).hexdigest()}`.\n")
    cal = labels[labels.split == "calibration"].copy()
    req_pairs = Counter((r["problem_id"], r["model_key"]) for r in reqs.values())
    sel = selected_families()
    present = {f: cal[f"{f}_n"] > 0 for f in FAMILIES}
    cal["typos_only"] = (cal.families_present == 1) & present["typos"]

    rows = []
    for cell in CELLS + ["all cells"]:
        c = cal if cell == "all cells" else cal[cal.model_key == cell]
        fp = Counter(c.families_present)
        rows.append([cell, len(c), fp[0], int(c.typos_only.sum()), fp[1] - int(c.typos_only.sum()),
                     fp[2], fp[3], fp[4], fp[5]])
    print(md_table(["model_key", "rows", "0", "1 (typos only)", "1 (other)", "2", "3", "4", "5"], rows))

    # rows with 0 families: why there are no records
    zero = cal[cal.families_present == 0]
    unsolved = zero[zero.base_correct == 0]
    solved_no_sel = zero[(zero.base_correct > 0) & ~zero.problem_id.map(lambda p: bool(sel.get(p)))]
    other = len(zero) - len(unsolved) - len(solved_no_sel)
    reqs_on_zero = sum(req_pairs[(p, m)] for p, m in zip(zero.problem_id, zero.model_key))
    print(f"\nRows with 0 families: {len(zero)}; base_correct = 0 (not solved at least once in Instruction 2, "
          f"so Step A made no requests): {len(unsolved)}; solved but no selected rewrite of any family: "
          f"{len(solved_no_sel)}; other: {other}. Requests in variant_phase.jsonl on these pairs: {reqs_on_zero}.\n")
    zrows = [[cell, int((zero.model_key == cell).sum()), int((unsolved.model_key == cell).sum())] for cell in CELLS]
    print(md_table(["model_key", "rows with 0 families", "of which base_correct = 0"], zrows))

    # rows with 1-4 families: which are missing, and is that verification (no selected rewrite) or a gap
    part = cal[(cal.families_present > 0) & (cal.families_present < len(FAMILIES))]
    print(f"\nRows with 1-4 families: {len(part)} (typos only: {int(part.typos_only.sum())}; "
          f"3-4 families: {int((part.families_present >= MIN_FAMILIES).sum())}). Missing families, counted per "
          f"row; `no selected rewrite` = the problem has no selected rewrite of that family in variants.parquet "
          f"(no candidate passed the checks and the panel), `selected, no records` would be a sampling gap.\n")
    mrows = []
    for label, sub in (("typos-only rows", part[part.typos_only]),
                       ("rows with 2-4 families", part[~part.typos_only])):
        for f in FAMILIES:
            miss = sub[~(sub[f"{f}_n"] > 0)]
            no_sel = int(sum(1 for p in miss.problem_id if f not in sel.get(p, set())))
            mrows.append([label, f, len(miss), no_sel, len(miss) - no_sel])
    print(md_table(["rows", "family missing", "rows missing it", "no selected rewrite", "selected, no records"],
                   mrows, right={2, 3, 4}))
    print("\nThe same by cell (rows with 1-4 families, each family's count of rows missing it):\n")
    crows = []
    for cell in CELLS:
        sub = part[part.model_key == cell]
        crows.append([cell, len(sub), int(sub.typos_only.sum())] +
                     [int((~(sub[f"{f}_n"] > 0)).sum()) for f in FAMILIES])
    print(md_table(["model_key", "rows with 1-4", "typos only"] + [f"no {f}" for f in FAMILIES], crows))

    # the problem view: families are missing because of the problem's rewrites, not the cell
    pids = sorted(set(cal.problem_id))
    nsel = Counter(len(sel.get(p, set())) for p in pids)
    print(f"\nCalibration problems (keyed, in labels.parquet): {len(pids)}. By number of families with a selected "
          f"rewrite: " + ", ".join(f"{k}: {nsel[k]}" for k in sorted(nsel)) + ".")
    prow = [[f, sum(1 for p in pids if f in sel.get(p, set())), sum(1 for p in pids if f not in sel.get(p, set()))]
            for f in FAMILIES]
    print()
    print(md_table(["family", "calibration problems with a selected rewrite", "without"], prow))
    vk = Counter()
    for r in reqs.values():
        if r["priority"] == 0:
            vk[(r["problem_id"], r["model_key"], r["item_id"])] += 1
    print(f"\nCalibration (pair, rewrite) request groups: {len(vk)}; with exactly {VARIANT_K} samples: "
          f"{sum(1 for n in vk.values() if n == VARIANT_K)}.")


def check_4(labels: pd.DataFrame) -> None:
    print("\n## Calibration labels per cell (label_official_cuts: robust <= 0.10, spurious >= 0.25)\n")
    lab = labels["label_official_cuts"]
    # pipeline.py's own comparison (an object column of True / False / None)
    labels = labels.assign(robust=(lab == True).astype(bool), spurious=(lab == False).astype(bool),  # noqa: E712
                           any_family=labels.max_drop.notna(), three=labels.families_present >= MIN_FAMILIES)
    labels["between"] = labels.three & ~labels.robust & ~labels.spurious
    cal = labels[labels.split == "calibration"]
    rows = []
    for cell in CELLS + ["all cells"]:
        c = cal if cell == "all cells" else cal[cal.model_key == cell]
        rows.append([cell, len(c), int(c.any_family.sum()), int(c.three.sum()), int(c.robust.sum()),
                     int(c.spurious.sum()), int(c.between.sum()), int((c.three & c.max_drop.isna()).sum())])
    print(md_table(["model_key", "pairs", ">= 1 family (printed 'labelled')", f">= {MIN_FAMILIES} families",
                    "robust", "spurious", "in between", f">= {MIN_FAMILIES} families, max_drop null"], rows))

    print("\nThe printed `labels` table's columns by split (`labelled` there = max_drop not null = at least one "
          "family):\n")
    srows = []
    for cell in CELLS:
        c = labels[labels.model_key == cell]
        row = [cell, len(c), int(c.any_family.sum())]
        for split in SPLITS:
            s = c[c.split == split]
            row.append(f"{len(s)} / {int(s.any_family.sum())} / {int(s.three.sum())} / "
                       f"{int(s.robust.sum())} / {int(s.spurious.sum())}")
        srows.append(row)
    print(md_table(["model_key", "pairs", "labelled (printed)"] +
                   [f"{s}: pairs / >=1 family / >={MIN_FAMILIES} / robust / spurious" for s in SPLITS], srows,
                   right={1, 2}))

    # max_drop_family: pipeline takes max(drops, key=drops.get), so a tie goes to the first family in
    # FAMILIES order; count ties so the distribution is not read as more than it is.
    def tied(row) -> bool:
        drops = [row.base_acc - getattr(row, f"{f}_acc") for f in FAMILIES if getattr(row, f"{f}_n") > 0]
        return sum(1 for d in drops if abs(d - row.max_drop) < 1e-12) > 1

    three = cal[cal.three].copy()
    three["tied"] = [tied(r) for r in three.itertuples()]
    three["cls"] = ["robust" if r else "spurious" if s else "in between"
                    for r, s in zip(three.robust, three.spurious)]
    print(f"\nmax_drop_family of calibration rows with >= {MIN_FAMILIES} families, by label (a tie between "
          f"families goes to the first in {', '.join(FAMILIES)} order; `tied` counts those):\n")
    frows = []
    for f in FAMILIES:
        row = [f]
        for cls in ("robust", "spurious", "in between"):
            s = three[(three.cls == cls) & (three.max_drop_family == f)]
            row.append(f"{len(s)} ({int(s.tied.sum())} tied)")
        frows.append(row)
    frows.append(["all"] + [f"{int((three.cls == c).sum())} ({int(three[three.cls == c].tied.sum())} tied)"
                            for c in ("robust", "spurious", "in between")])
    print(md_table(["max_drop_family", "robust", "spurious", "in between"], frows))
    print("\nLabelled rows (robust or spurious) by cell and max_drop_family (untied / tied):\n")
    lab3 = three[three.cls != "in between"]
    crows = []
    for cell in CELLS:
        c = lab3[lab3.model_key == cell]
        crows.append([cell, len(c)] + [f"{int(((c.max_drop_family == f) & ~c.tied).sum())} / "
                                       f"{int(((c.max_drop_family == f) & c.tied).sum())}" for f in FAMILIES])
    print(md_table(["model_key", "labelled"] + list(FAMILIES), crows))
    print("\nLLM families (" + ", ".join(LLM_FAMILIES) + ") vs typos as max_drop_family among labelled rows "
          f"(untied only): LLM {int((lab3.max_drop_family.isin(LLM_FAMILIES) & ~lab3.tied).sum())}, "
          f"typos {int(((lab3.max_drop_family == 'typos') & ~lab3.tied).sum())}, tied {int(lab3.tied.sum())}.")


def main() -> None:
    reqs = read_requests()
    check_1(reqs)
    check_2()
    labels = pd.read_parquet(RESP4 / "labels.parquet")
    check_3(labels, reqs)
    check_4(labels)


if __name__ == "__main__":
    main()
