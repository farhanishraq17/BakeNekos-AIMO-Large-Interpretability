"""Response 3: gate G-M1 on the calibration split, and why calibration rewrites were not confirmed.

Why this script exists. `accept-cal` (grn030, 15 Oct 11:10) ran Step D on a calibration-only view of
the panel records, so in the g_m1.csv it printed, `verified`, `confirmed`, `selected` and `survival`
are calibration numbers, while `candidates` and `passed_checks` count every row of
candidates.parquet (recent included) and the typos row counts all 672 problems. This script prints
that table as accept printed it, then the same columns restricted to calibration, the survival
verdict against the pre-registered bar, and the facts behind the verdict:

  * why each verified calibration candidate was or was not confirmed, under the grader accept used
    (pipeline.extract_answer on pipeline.reply_content, pipeline.modal, pipeline.panel_confirms):
    which panel model's strict modal answer missed the key, and whether it missed with no answer,
    a tie or another integer;
  * each panel model's answered / truncated / finished-without-answer rates on the calibration
    rewrites and originals, and the reply format of every finished reply without an answer;
  * how many variants each calibration problem ends up with, per family;
  * the record summary on calibration alone: pipeline.cmd_summary's table, which the committed
    panel_summary.csv cannot give, because collect.py wrote it from merged record files that
    already held recent-chunk records.

It regrades nothing and computes no survival under any other grader: every answer is the one the
graded files already hold (the `formats` section re-derives them from the reply texts only to prove
it is reading the same replies, and fails loudly if any differ).

Inputs, all read-only:
  Response_for_experiments/response_3/   g_m1.csv, variants.parquet, candidates.parquet, keys.json,
                                         graded_panel_variants.parquet, graded_panel_originals.parquet,
                                         panel_summary.csv (section `summary`, for comparison only)
  data/derived/                          the same files as accept-cal wrote them (compared by sha256)
  data/fleet/logs/grn030-2063860-giants.log   accept-cal's printout, compared with g_m1.csv
  data/records/panel_variants/<model>.jsonl, data/records/panel_originals/<model>.jsonl
                                         reply texts (section `formats` only); these merged files
                                         also hold recent-chunk records, which are skipped. So the
                                         calibration numbers do not move with later merges, but the
                                         "Record files read" table (bytes, mtime, lines) shows the
                                         files as the latest merge left them
  Instructions_for_experiments/instruction_3.md, PLAN.md, protocols/   the G-M1 bar, quoted
  scripts/pipeline.py                    imported for its grading functions; no bytecode is written

Keys are the problems' published answers plus Step B's consensus keys, as the graded files carry
them. No official robustness label is read (nothing under data/hf/ or data/official_check/).

    .venv/bin/python Response_for_experiments/response_3/code/gm1_calibration.py [section ...]

Sections: gm1, calibration, reasons, formats, problems, summary (default: all). Times are MDT (UTC-6).
"""

from __future__ import annotations

import hashlib
import json
import re
import statistics
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # importing pipeline must not write into scripts/__pycache__
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import pipeline  # noqa: E402

RESP = ROOT / "Response_for_experiments" / "response_3"
DERIVED = ROOT / "data" / "derived"
RECORDS = ROOT / "data" / "records"
GIANTS_LOG = ROOT / "data" / "fleet" / "logs" / "grn030-2063860-giants.log"
MDT = timezone(timedelta(hours=-6))  # October 2026, before the change to MST on 1 Nov
BAR = 0.90  # G-M1, quoted from its pre-registration by section `gm1`
SPLIT = {0: "cal", 1: "rec", 2: "pool"}
SHORT = {"panel-qwen": "qwen", "panel-deepseek": "deepseek", "panel-glm": "glm"}
PANEL = list(pipeline.PANEL)
LLM = list(pipeline.LLM_FAMILIES)
BOXES = ("\\boxed", "\\fbox")  # the commands the vendored grader's last_boxed looks for


def table(head: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mdt(stamp: str) -> str:
    return datetime.fromisoformat(stamp).astimezone(MDT).strftime("%d %b %H:%M:%S")


def rate(n: int, d: int) -> str:
    return f"{n} ({n / d:.3f})" if d else str(n)


def is_none(a) -> bool:
    return a is None or (not isinstance(a, str) and pd.isna(a))


# ---------------------------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------------------------

_D: dict = {}


def data() -> dict:
    """The committed response files, with each problem's split from the graded originals.

    graded_panel_originals.parquet holds panel-qwen's records for all 672 problems, so it gives every
    problem its priority without reading data/inputs.
    """
    if _D:
        return _D
    go = pd.read_parquet(RESP / "graded_panel_originals.parquet")
    prios = go.groupby("problem_id").priority.agg(lambda p: set(int(x) for x in p))
    assert all(len(s) == 1 for s in prios), "a problem with two priorities"
    prio = {pid: next(iter(s)) for pid, s in prios.items()}
    variants = pd.read_parquet(RESP / "variants.parquet")
    missing = set(variants.problem_id) - set(prio)
    assert not missing, f"{len(missing)} problems without a priority"
    variants["priority"] = variants.problem_id.map(prio).astype(int)
    _D.update(go=go, prio=prio, variants=variants,
              candidates=pd.read_parquet(RESP / "candidates.parquet"),
              gv=pd.read_parquet(RESP / "graded_panel_variants.parquet"))
    return _D


def gm1_table(variants: pd.DataFrame) -> pd.DataFrame:
    """pipeline.cmd_accept's G-M1 aggregation, line for line, on any subset of variants.parquet."""
    t = variants.groupby("family").agg(candidates=("variant_id", "size"),
                                       passed_checks=("check", lambda c: int((c == "ok").sum())),
                                       verified=("verified", "sum"), confirmed=("confirmed", "sum"),
                                       selected=("selected", "sum")).reset_index()
    t["survival"] = t.confirmed / t.verified.where(t.verified > 0)
    per_problem = variants[variants.selected].groupby(["problem_id", "family"]).size().unstack(fill_value=0)
    t["problems_with_4"] = t.family.map(lambda f: int((per_problem.get(f, pd.Series(dtype=int)) >= 4).sum()))
    return t


# ---------------------------------------------------------------------------------------------
# gm1: the table as accept printed it, and the bar as pre-registered
# ---------------------------------------------------------------------------------------------

def bar_quotes() -> None:
    print("### The G-M1 bar as pre-registered (quoted lines)\n")
    for rel in ("Instructions_for_experiments/instruction_3.md", "PLAN.md"):
        lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if "survival ≥ 0.90" not in line:
                continue
            quote = [line.strip()]
            # a prose sentence wraps; a table row does not
            j = i
            while not line.lstrip().startswith("|") and not quote[-1].endswith(".") and j + 1 < len(lines) and j < i + 3:
                j += 1
                quote.append(lines[j].strip())
            print(f"- `{rel}` lines {i + 1}-{j + 1}: {' '.join(quote)}")
    hits = []
    for p in sorted((ROOT / "protocols").glob("*.md")):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if "G-M1" in line or "0.90" in line:
                hits.append(f"`protocols/{p.name}` line {n}: {line.strip()}")
    print(f"- protocols/ ({', '.join(sorted(q.name for q in (ROOT / 'protocols').glob('*.md')))}): "
          f"{len(hits)} line(s) mention G-M1 or 0.90:")
    for h in hits:
        print(f"  - {h}")
    log = subprocess.run(["git", "log", "--reverse", "--format=%h %cI %s", "-S", "survival ≥ 0.90", "--",
                          "PLAN.md", "Instructions_for_experiments/instruction_3.md"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    print("- commits that add or remove the text `survival ≥ 0.90` in those two files (`git log -S`):")
    for line in log:
        h, when, subject = line.split(" ", 2)
        print(f"  - `{h}` {mdt(when)} MDT ({when}): {subject}")
    dirty = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "PLAN.md",
                            "Instructions_for_experiments/instruction_3.md"], cwd=ROOT).returncode
    print(f"- working tree of those two files differs from HEAD: {'yes' if dirty else 'no'}")
    print(f"- bar used below: survival >= {BAR:.2f} per family\n")


def section_gm1() -> None:
    print("## 1. g_m1.csv as accept-cal printed it\n")
    names = ("g_m1.csv", "variants.parquet", "graded_panel_variants.parquet", "human_check.md",
             "candidates.parquet", "keys.json", "graded_panel_originals.parquet")
    rows = []
    for name in names:
        ours, theirs = RESP / name, DERIVED / name
        rows.append([f"`{name}`", ours.stat().st_size, f"`{sha256(ours)}`",
                     "yes" if theirs.exists() and sha256(theirs) == sha256(ours) else "no"])
    print("Files read (Response_for_experiments/response_3/), and whether each is byte-identical to "
          "data/derived/'s:\n")
    print(table(["file", "bytes", "sha256", "= data/derived"], rows))

    g = pd.read_csv(RESP / "g_m1.csv")
    printed = pipeline.markdown(g)
    print("\n`pipeline.markdown(g_m1.csv)`, the call cmd_accept prints with:\n")
    print(printed)

    lines = GIANTS_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    starts = [i for i, line in enumerate(lines[:-1]) if " cpu: accept --panel-records " in line
              and lines[i + 1].startswith("| family | candidates")]
    i = starts[-1]
    block = []
    for line in lines[i + 1:]:
        if not line.startswith("|"):
            break
        block.append(line)
    stamp = lines[i][1:15]
    print(f"\nThe giants log's accept printout ({GIANTS_LOG.relative_to(ROOT)}, the line stamped [{stamp}], "
          f"{len(starts)} accept printout(s) in the log): {len(block)} table lines, identical to the above: "
          f"{'yes' if block == printed.splitlines() else 'NO'}")

    v = data()["variants"]
    again = gm1_table(v.drop(columns="priority"))
    same = again.round(12).equals(g.round(12)) if list(again.columns) == list(g.columns) else False
    print(f"cmd_accept's aggregation re-run on variants.parquet gives g_m1.csv again: {'yes' if same else 'NO'}\n")
    bar_quotes()


# ---------------------------------------------------------------------------------------------
# calibration: the same columns on calibration alone, and the verdict
# ---------------------------------------------------------------------------------------------

def section_calibration() -> None:
    d = data()
    v, cand, gv = d["variants"], d["candidates"], d["gv"]
    print("## 2. G-M1 restricted to calibration (priority 0)\n")

    # the candidate rows of variants.parquet are candidates.parquet's, plus the accept flags
    vc = v[v.family != "typos"].set_index("variant_id")
    cc = cand.set_index("variant_id")
    same_rows = set(vc.index) == set(cc.index) and (vc.loc[cc.index, "check"] == cc.check).all()
    print(f"- variants.parquet: {len(v)} rows = {len(vc)} candidates + {int((v.family == 'typos').sum())} typos; "
          f"its candidate rows and check results equal candidates.parquet's ({len(cand)} rows): "
          f"{'yes' if same_rows else 'NO'}")
    print(f"- graded_panel_variants.parquet: {len(gv)} rows, priorities {sorted(gv.priority.unique().tolist())}, "
          f"{gv.item_id.nunique()} candidates, errors {int(gv.error.notna().sum())}")
    per_item = gv.groupby(["item_id", "model_key"]).size().unstack(fill_value=0)
    full = bool((per_item[PANEL] == pipeline.PANEL_K).all().all()) and len(per_item.columns) == len(PANEL)
    print(f"- every graded candidate has {pipeline.PANEL_K} completions from each of the {len(PANEL)} panel models: "
          f"{'yes' if full else 'NO'}")
    by_split = v.groupby("priority").verified.sum().to_dict()
    print(f"- verified candidates by split: " + ", ".join(f"{SPLIT[k]} {int(n)}" for k, n in sorted(by_split.items())))
    calv = v[(v.priority == 0) & (v.family != "typos")]
    print(f"- calibration: verified = passed_checks for every family: "
          f"{'yes' if (calv.verified == calv.check.eq('ok')).all() else 'NO'}\n")

    print("### By split (cmd_accept's columns per split; g_m1.csv sums the rows of each family)\n")
    rows = []
    for (pr, fam), part in v.groupby(["priority", "family"]):
        t = gm1_table(part).iloc[0]
        rows.append([SPLIT[pr], fam, int(t.candidates), int(t.passed_checks), int(t.verified), int(t.confirmed),
                     int(t.selected)])
    print(table(["split", "family", "candidates", "passed_checks", "verified", "confirmed", "selected"], rows))

    cal = gm1_table(v[v.priority == 0].drop(columns="priority"))
    print("\n### g_m1 columns, calibration only (`pipeline.markdown`)\n")
    print(pipeline.markdown(cal))

    g = pd.read_csv(RESP / "g_m1.csv").set_index("family")
    print("\n### Survival per family against the bar\n")
    rows = []
    for t in cal.itertuples():
        if t.family == "typos":
            continue
        s = t.confirmed / t.verified
        rows.append([t.family, int(t.verified), int(t.confirmed), f"{s:.3f}", f"{g.loc[t.family, 'survival']:.3f}",
                     f">= {BAR:.2f}", "meets the bar" if s >= BAR else "below the bar"])
    tot_v, tot_c = int(cal[cal.family != "typos"].verified.sum()), int(cal[cal.family != "typos"].confirmed.sum())
    rows.append(["all four", tot_v, tot_c, f"{tot_c / tot_v:.3f}", "-", "-", "(not a gate quantity)"])
    print(table(["family", "verified", "confirmed", "survival (calibration)", "survival in g_m1.csv", "bar",
                 "verdict"], rows))
    print("\n`typos` has verified = 0 by construction (cmd_accept sets verified=False, confirmed=True), "
          "so it has no survival.\n")

    # human_check.md samples selected variants of every split, so its typos may not be calibration ones
    text = (RESP / "human_check.md").read_text(encoding="utf-8")
    ids = re.findall(r"^## (.+)$", text, re.M)
    blank = len(re.findall(r"^Answer-preserving: `yes / no` — reason:$", text, re.M))
    vi = v.set_index("variant_id")
    rows = []
    for f in pipeline.FAMILIES:
        mine = [i for i in ids if i in vi.index and vi.at[i, "family"] == f]
        c = Counter(SPLIT[int(vi.at[i, "priority"])] for i in mine)
        rows.append([f, len(mine), ", ".join(f"{k} {n}" for k, n in sorted(c.items())),
                     "yes" if all(bool(vi.at[i, "selected"]) for i in mine) else "NO"])
    print(f"### human_check.md: {len(ids)} variants ({sum(i in vi.index for i in ids)} found in variants.parquet), "
          f"answer lines left blank: {blank} of {len(ids)}\n")
    print(table(["family", "variants", "by split", "all selected"], rows))
    print()


# ---------------------------------------------------------------------------------------------
# reasons: why verified calibration candidates were not confirmed
# ---------------------------------------------------------------------------------------------

def kind(modal_answer, gold: int) -> str:
    if modal_answer == "tie":
        return "tie"
    if modal_answer == "none":
        return "none"
    return "key" if modal_answer == gold else "wrong"


def reasons_frame() -> pd.DataFrame:
    d = data()
    gv, v = d["gv"], d["variants"]
    golds = gv.groupby("item_id").gold.agg(lambda g: set(g))
    assert all(len(s) == 1 for s in golds), "a candidate with two keys"
    rows = []
    for item, part in gv.groupby("item_id"):
        gold = int(part.gold.iloc[0])
        row = dict(item_id=item, problem_id=part.problem_id.iloc[0], family=part.family.iloc[0],
                   confirmed=pipeline.panel_confirms(part, gold))
        for m, mp in part.groupby("model_key"):
            answers = mp.answer.tolist()
            k = kind(pipeline.modal(answers), gold)
            none = [is_none(a) for a in answers]
            n_key = sum(1 for a, n in zip(answers, none) if not n and int(a) == gold)
            n_none = sum(none)
            n_trunc = int(sum(n and t for n, t in zip(none, mp.truncated.tolist())))
            row[f"{SHORT[m]}_kind"] = k
            row[f"{SHORT[m]}_mix"] = f"key {n_key}, none {n_none} (truncated {n_trunc}), other {len(answers) - n_key - n_none}"
        rows.append(row)
    r = pd.DataFrame(rows)
    flags = v.set_index("variant_id").confirmed
    r["accept_confirmed"] = r.item_id.map(flags)
    r["misses"] = r.apply(lambda x: tuple(SHORT[m] for m in PANEL if x[f"{SHORT[m]}_kind"] != "key"), axis=1)
    return r


def section_reasons() -> None:
    d = data()
    gv = d["gv"]
    r = reasons_frame()
    print("## 3. Verified calibration candidates: confirmed, and why not\n")
    gold_now = pipeline.gold_answers()
    pid_gold = gv.groupby("problem_id").gold.first()
    agree = sum(int(g) == gold_now.get(pid) for pid, g in pid_gold.items())
    print(f"- keys: the graded file's `gold` equals pipeline.gold_answers() (data/inputs/problems.jsonl + "
          f"data/derived/keys.json) for {agree} of {len(pid_gold)} calibration problems with candidates")
    print(f"- pipeline.panel_confirms re-applied to graded_panel_variants.parquet agrees with variants.parquet's "
          f"`confirmed` for {int((r.confirmed == r.accept_confirmed).sum())} of {len(r)} candidates")
    print("- a model 'misses' when its strict modal answer over its 4 samples (pipeline.modal: 'no answer' counts "
          "as an answer) is not the key: `none` = the modal answer is 'no answer', `tie` = no strict mode, "
          "`wrong` = the modal answer is another integer\n")

    fams = LLM + ["all four"]
    sub = {f: (r[r.family == f] if f != "all four" else r) for f in fams}

    print("### Not-confirmed candidates by who misses (mutually exclusive)\n")
    rows = []
    for f in fams:
        x = sub[f]
        nc = x[~x.confirmed]
        only_q = nc[nc.misses.map(lambda c: c == ("qwen",))]
        rows.append([f, len(x), int(x.confirmed.sum()), len(nc),
                     int((only_q.qwen_kind == "none").sum()), int((only_q.qwen_kind == "tie").sum()),
                     int((only_q.qwen_kind == "wrong").sum()),
                     int(nc.misses.map(lambda c: c == ("deepseek",)).sum()), int(nc.misses.map(lambda c: c == ("glm",)).sum()),
                     int((nc.misses.map(len) == 2).sum()), int((nc.misses.map(len) == 3).sum())])
    print(table(["family", "verified", "confirmed", "not confirmed", "only qwen misses: none",
                 "only qwen misses: tie", "only qwen misses: another integer", "only deepseek misses",
                 "only glm misses", "two models miss", "all three miss"], rows))

    print("\n### The count asked for: not confirmed only because panel-qwen's modal answer is 'no answer' or a tie, "
          "while panel-deepseek's and panel-glm's modal answers equal the key\n")
    rows = []
    for f in fams:
        nc = sub[f][~sub[f].confirmed]
        q = nc[nc.misses.map(lambda c: c == ("qwen",)) & nc.qwen_kind.isin(["none", "tie"])]
        rows.append([f, len(nc), len(q), f"{len(q) / len(nc):.3f}" if len(nc) else "-", q.problem_id.nunique(),
                     len(nc) - len(q)])
    print(table(["family", "not confirmed", "qwen-only none/tie", "share of not confirmed",
                 "problems they come from", "every other reason"], rows))

    print("\n### Every combination of models that miss (not-confirmed candidates)\n")
    combos = sorted({c for c in r.misses if c}, key=lambda c: (len(c), [PANEL.index(f"panel-{m}") for m in c]))
    rows = [[f] + [int(sub[f][~sub[f].confirmed].misses.map(lambda x, c=c: x == c).sum()) for c in combos] for f in fams]
    print(table(["family"] + [" + ".join(c) for c in combos], rows))

    print("\n### Per panel model: in how many not-confirmed candidates its modal answer misses, and how\n")
    rows = []
    for f in fams:
        nc = sub[f][~sub[f].confirmed]
        for m in PANEL:
            k = nc[f"{SHORT[m]}_kind"]
            rows.append([f, m, int((k != "key").sum()), int((k == "none").sum()), int((k == "tie").sum()),
                         int((k == "wrong").sum())])
    print(table(["family", "model", "misses", "none", "tie", "another integer"], rows))

    print("\n### Not-confirmed candidates where some model's modal answer is another integer, against those whose "
          "misses are all 'no answer' or ties\n")
    rows = []
    for f in fams:
        nc = sub[f][~sub[f].confirmed]
        wrong = nc[[f"{SHORT[m]}_kind" for m in PANEL]].eq("wrong").any(axis=1)
        rows.append([f, len(nc), int(wrong.sum()), int((~wrong).sum())])
    print(table(["family", "not confirmed", "some model's modal answer is another integer",
                 "misses only 'no answer' or tie"], rows))

    print("\n### Sample make-up of each miss: the model's 4 answers as key / no answer (of which truncated) / "
          "other integer, all families\n")
    rows = []
    nc = r[~r.confirmed]
    for m in PANEL:
        s = SHORT[m]
        miss = nc[nc[f"{s}_kind"] != "key"]
        for (k, mix), n in miss.groupby([f"{s}_kind", f"{s}_mix"]).size().sort_index().items():
            only = int(((miss[f"{s}_kind"] == k) & (miss[f"{s}_mix"] == mix) & miss.misses.map(lambda c, s=s: c == (s,))).sum())
            rows.append([m, k, mix, n, only])
    print(table(["model", "modal", "4 answers", "candidates", "of which this model is the only miss"], rows))

    q = nc[nc.misses.map(lambda c: c == ("qwen",)) & nc.qwen_kind.isin(["none", "tie"])]
    print(f"\n### The {len(q)} qwen-only none/tie candidates by problem\n")
    rows = []
    for pid, part in q.groupby("problem_id"):
        total = r[r.problem_id == pid]
        rows.append([pid, len(part), ", ".join(f"{f} {int((part.family == f).sum())}" for f in LLM if (part.family == f).any()),
                     len(total), int(total.confirmed.sum())])
    rows.sort(key=lambda x: (-x[1], x[0]))
    print(table(["problem", "qwen-only none/tie", "by family", "verified candidates of the problem",
                 "confirmed"], rows))
    print()


# ---------------------------------------------------------------------------------------------
# formats: answered / truncated / finished without an answer, and the format of the last
# ---------------------------------------------------------------------------------------------

_RID = re.compile(r'^\{"request_id": "([^"\\]+)"')


def read_kept(path: Path, wanted: set[str]) -> tuple[dict[str, dict], int]:
    """pipeline.load_records' rule (last error-free line per request_id), on the wanted ids only."""
    rows, lines = {}, 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            lines += 1
            m = _RID.match(line)
            rid = m.group(1) if m else json.loads(line)["request_id"]
            if rid not in wanted:
                continue
            row = json.loads(line)
            if rid not in rows or not row.get("error"):
                rows[rid] = row
    return rows, lines


def reply_format(text: str) -> str:
    """Where a finished reply without an answer put (or did not put) its \\boxed{}."""
    if "</think>" not in text:
        return "no </think>"
    thinking, final = text.rsplit("</think>", 1)
    if any(b in final for b in BOXES):
        return "boxed after </think>, rejected by the grader"
    if any(b in thinking for b in BOXES):
        return "no boxed after </think>; boxed inside the thinking"
    return "no boxed anywhere"


# Instruction 3 §3's record fields: the request's (less `messages`) plus the runner's
CONTRACT = {"request_id", "phase", "model_key", "problem_id", "item_id", "family", "sample", "seed", "priority",
            "text", "finish_reason", "prompt_tokens", "completion_tokens", "error", "engine", "seconds", "utc"}
FORMATS = ("no </think>", "boxed after </think>, rejected by the grader",
           "no boxed after </think>; boxed inside the thinking", "no boxed anywhere")


def section_formats() -> None:
    d = data()
    graded = {"rewrites": d["gv"], "originals": d["go"][d["go"].priority == 0]}
    sources = {"rewrites": "panel_variants", "originals": "panel_originals"}
    print("## 4. Answered, truncated and finished-without-answer replies, calibration\n")
    print("Reply texts are read from the merged record files (read-only), keeping pipeline.load_records' record "
          "per request id, only for the request ids in the graded file.\n")
    rate_rows, fmt_rows, file_rows, meta_rows = [], [], [], []
    keep: dict = {}
    for phase in ("rewrites", "originals"):
        for m in PANEL:
            g = graded[phase][graded[phase].model_key == m].set_index("request_id")
            path = RECORDS / sources[phase] / f"{m}.jsonl"
            st = path.stat()
            rows, nlines = read_kept(path, set(g.index))
            file_rows.append([f"`{path.relative_to(ROOT)}`", st.st_size,
                              datetime.fromtimestamp(st.st_mtime, MDT).strftime("%d %b %H:%M:%S"), nlines, len(rows),
                              len(g)])
            same = 0
            for rid, row in rows.items():
                a = pipeline.extract_answer(pipeline.reply_content(row.get("text", ""), pipeline.MODELS[m]["reply"]))
                a = None if a is None else str(a)
                b = g.at[rid, "answer"]
                b = None if is_none(b) else str(b)
                same += (a == b) and row["finish_reason"] == g.at[rid, "finish_reason"]
            assert len(rows) == len(g) and same == len(g), f"{m} {phase}: {same} of {len(g)} replies match the graded file"
            n = len(g)
            answered = int(g.answered.sum())
            trunc = int(g.truncated.sum())
            trunc_ans = int((g.truncated & g.answered).sum())
            fin_none = [rid for rid in g.index if not g.at[rid, "answered"] and not g.at[rid, "truncated"]]
            assert answered + (trunc - trunc_ans) + len(fin_none) == n
            rate_rows.append([phase, m, n, rate(answered, n), rate(trunc, n), trunc_ans, rate(len(fin_none), n)])
            counts = Counter(reply_format(rows[rid]["text"]) for rid in fin_none)
            finals = [rows[rid]["text"].rsplit("</think>", 1)[1] for rid in fin_none if "</think>" in rows[rid]["text"]]
            blank = sum(1 for f in finals if not f.strip())
            lens = [len(f) for f in finals]
            fmt_rows.append([phase, m, len(fin_none)] + [counts.get(k, 0) for k in FORMATS]
                            + [blank, int(statistics.median(lens)) if lens else "-"])
            fields = sorted({k for row in rows.values() for k in row} - CONTRACT)
            eng = Counter(row.get("engine") for row in rows.values())
            kv = Counter(row.get("kv_cache_dtype", "(no field)") for row in rows.values())
            utcs = sorted(row["utc"] for row in rows.values())
            meta_rows.append([phase, m, ", ".join(f"{k} {v}" for k, v in eng.items()),
                              ", ".join(f"{k} {v}" for k, v in kv.items()),
                              f"{mdt(utcs[0])} → {mdt(utcs[-1])}",
                              ", ".join(fields) or "none"])
            keep[(phase, m)] = (rows, fin_none)
            assert sum(counts.values()) == len(fin_none)
    print("### Record files read\n")
    print(table(["file", "bytes", "modified (MDT)", "lines", "kept records used", "graded rows"], file_rows))
    print("\nEvery kept record's answer, re-derived with pipeline.extract_answer(pipeline.reply_content(...)), and its "
          "finish_reason equal the graded file's (asserted).\n")
    print("### Rates per panel model (calibration problems only)\n")
    print(table(["phase", "model", "replies", "answered", "truncated (finish length)", "truncated with an answer",
                 "finished without an answer"], rate_rows))
    print("\n### Record metadata (calibration records used above)\n")
    print(table(["phase", "model", "engine", "kv_cache_dtype", "utc of first → last record (MDT)",
                 "fields beyond the runner contract"], meta_rows))
    print("\n### Format of every finished reply without an answer (mutually exclusive)\n")
    print(table(["phase", "model", "finished without an answer"] + list(FORMATS)
                + ["of which nothing after </think>", "median characters after </think>"], fmt_rows))

    print("\n### panel-qwen: what the grader rejected in the boxed-after-</think> replies (last box's content)\n")
    for phase in ("rewrites", "originals"):
        rows, fin_none = keep[(phase, "panel-qwen")]
        rej = [rid for rid in fin_none if reply_format(rows[rid]["text"]) == FORMATS[1]]
        for rid in sorted(rej):
            final = rows[rid]["text"].rsplit("</think>", 1)[1]
            box = pipeline.last_boxed(final)
            shown = "(unbalanced braces: last_boxed returns nothing)" if box is None else repr(" ".join(box.split())[:80])
            print(f"- {phase} `{rid}`: {shown}")
    # the link to section `reasons`: Qwen's no-answer samples inside the candidates that fail only on Qwen
    r = reasons_frame()
    nc = r[~r.confirmed]
    only_q = nc[nc.misses.map(lambda c: c == ("qwen",)) & nc.qwen_kind.isin(["none", "tie"])]
    items = set(only_q.item_id)
    gq = graded["rewrites"][graded["rewrites"].model_key == "panel-qwen"]
    gq = gq[gq.item_id.isin(items)]
    rows, fin_none = keep[("rewrites", "panel-qwen")]
    no_ans = gq[~gq.answered]
    fmt = Counter("truncated (finish length)" if t else reply_format(rows[rid]["text"])
                  for rid, t in zip(no_ans.request_id, no_ans.truncated))
    print(f"\n### panel-qwen's samples without an answer inside the {len(items)} candidates not confirmed only "
          f"because of panel-qwen's none/tie modal answer (section `reasons`)\n")
    print(f"- {len(gq)} panel-qwen samples on those candidates; {int(gq.answered.sum())} answered "
          f"({int(gq.correct.fillna(False).astype(bool).sum())} equal to the key); {len(no_ans)} without an answer:")
    for k in ("truncated (finish length)",) + FORMATS:
        print(f"  - {k}: {fmt.get(k, 0)}")
    print(f"- that is {sum(v for k, v in fmt.items() if k != 'truncated (finish length)')} of the {len(fin_none)} "
          f"finished panel-qwen rewrite replies without an answer")

    none_ids = sorted((rid for rid in fin_none if reply_format(rows[rid]["text"]) == FORMATS[3]),
                      key=lambda rid: hashlib.sha1(rid.encode()).hexdigest())
    print(f"\n### panel-qwen rewrites, 'no boxed anywhere': the last 100 characters after </think> of 6 of the "
          f"{len(none_ids)} (the first 6 by sha1 of the request id)\n")
    for rid in none_ids[:6]:
        final = " ".join(rows[rid]["text"].rsplit("</think>", 1)[1].split())
        print(f"- `{rid}`: {final[-100:]!r}")
    print()


# ---------------------------------------------------------------------------------------------
# problems: selected variants per calibration problem
# ---------------------------------------------------------------------------------------------

def section_problems() -> None:
    d = data()
    v, go = d["variants"], d["go"]
    cal = sorted(pid for pid, p in d["prio"].items() if p == 0)
    gold = {pid: (None if is_none(g) else int(g)) for pid, g in go.groupby("problem_id").gold.first().items()}
    solvable = {pid for pid, part in go.groupby("problem_id") if pipeline.panel_confirms(part, gold.get(pid))}
    cal_solv = [pid for pid in cal if pid in solvable]
    print("## 5. Selected variants per calibration problem\n")
    print(f"- calibration problems: {len(cal)}; keyed: {sum(gold.get(p) is not None for p in cal)}; "
          f"the panel solves the original (pipeline.panel_confirms on graded_panel_originals.parquet): "
          f"{len(cal_solv)} (all splits: {len(solvable)})")
    cv = v[v.priority == 0]
    sel = cv[cv.selected].groupby(["problem_id", "family"]).size().unstack(fill_value=0)
    sel = sel.reindex(index=cal, columns=list(pipeline.FAMILIES), fill_value=0)

    for label, pids in (("all 36 calibration problems", cal), (f"the {len(cal_solv)} the panel solves", cal_solv)):
        print(f"\n### Problems by number of selected variants per family, {label}\n")
        rows = []
        for f in pipeline.FAMILIES:
            c = Counter(int(x) for x in sel.loc[pids, f])
            rows.append([f] + [c.get(k, 0) for k in range(5)] + [c.get(4, 0)])
        print(table(["family", "0", "1", "2", "3", "4", "problems_with_4"], rows))

    present = (sel > 0).sum(axis=1)
    full = (sel >= pipeline.KEEP_PER_FAMILY).sum(axis=1)
    print(f"\n### Families with at least one selected variant (typos included), per calibration problem\n")
    rows = []
    for k in range(len(pipeline.FAMILIES) + 1):
        rows.append([k, int((present == k).sum()), int((present.loc[cal_solv] == k).sum()),
                     int((full == k).sum()), int((full.loc[cal_solv] == k).sum())])
    print(table(["families", "problems with this many families >= 1 selected", "of them solvable",
                 "problems with this many families at 4 selected", "of them solvable"], rows))
    print(f"\npipeline.cmd_labels labels a (problem, model) only when its variant-phase records cover >= "
          f"pipeline.MIN_FAMILIES = {pipeline.MIN_FAMILIES} families. Calibration problems with >= "
          f"{pipeline.MIN_FAMILIES} families with a selected variant: {int((present >= pipeline.MIN_FAMILIES).sum())} "
          f"of {len(cal)}.\n")

    print("### Per problem: passed checks / confirmed / selected per family, and typos selected\n")
    rows = []
    for pid in cal:
        p = cv[cv.problem_id == pid]
        cells = []
        for f in LLM:
            q = p[p.family == f]
            cells.append(f"{int((q.check == 'ok').sum())} / {int(q.confirmed.sum())} / {int(q.selected.sum())}")
        rows.append([pid, "yes" if gold.get(pid) is not None else "no", "yes" if pid in solvable else "no"] + cells
                    + [int(sel.at[pid, "typos"]), int(present[pid]), int(full[pid])])
    print(table(["problem", "keyed", "panel solves the original"] + LLM
                + ["typos selected", "families >= 1 selected", "families at 4"], rows))
    print()


# ---------------------------------------------------------------------------------------------
# summary: pipeline.cmd_summary's table on calibration alone
# ---------------------------------------------------------------------------------------------

def section_summary() -> None:
    """The record summary the 14 Oct draft promised on complete calibration records.

    cmd_summary computes grade(load_records(records)) and aggregates it. accept-cal saved exactly
    that frame for the calibration records it read, as graded_panel_variants.parquet (cmd_accept:
    `panel = grade(load_records(args.panel_records))`; save() only turns `answer` and `gold` into
    text, which the aggregation does not use). So cmd_summary's groupby and aggregation, copied
    below line for line, give the calibration-only summary without reading a record file. The
    committed panel_summary.csv is not that table: collect.py writes it from the merged files,
    which also hold recent-chunk records.
    """
    gv = data()["gv"]
    print("## 6. Record summary, calibration only (pipeline.cmd_summary's table)\n")
    print(f"- source: graded_panel_variants.parquet (accept-cal's graded file): {len(gv)} rows, phases "
          f"{sorted(gv.phase.unique().tolist())}, priorities {sorted(gv.priority.unique().tolist())}, "
          f"{gv.request_id.nunique()} distinct request ids")
    print("- cmd_summary's `graded.groupby([\"phase\", \"model_key\"]).agg(...)`, copied verbatim, printed with "
          "pipeline.markdown, as `pipeline.py summary` prints it:\n")
    graded = gv
    summary = graded.groupby(["phase", "model_key"]).agg(
        completions=("request_id", "size"), errors=("error", lambda e: int(e.notna().sum())),
        answered=("answered", "mean"), truncated=("truncated", "mean"),
        keyed=("correct", lambda c: int(c.notna().sum())), accuracy=("correct", lambda c: c.dropna().astype(float).mean()),
        mean_completion_tokens=("completion_tokens", "mean")).reset_index()
    print(pipeline.markdown(summary))
    committed = pd.read_csv(RESP / "panel_summary.csv").set_index("model_key")
    print("\nFor comparison, completions per model in the committed panel_summary.csv (collect.py's "
          "`pipeline.py summary` over the merged record files) against calibration alone:\n")
    rows = [[m, int(committed.at[m, "completions"]) if m in committed.index else "-",
             int(summary.set_index("model_key").at[m, "completions"])] for m in PANEL]
    print(table(["model", "panel_summary.csv completions", "calibration completions"], rows))
    print()


SECTIONS = {"gm1": section_gm1, "calibration": section_calibration, "reasons": section_reasons,
            "formats": section_formats, "problems": section_problems, "summary": section_summary}


def main() -> None:
    wanted = sys.argv[1:] or list(SECTIONS)
    unknown = [s for s in wanted if s not in SECTIONS]
    if unknown:
        raise SystemExit(f"unknown section(s) {unknown}; choose from {list(SECTIONS)}")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"# gm1_calibration.py, run {datetime.now(MDT).strftime('%d %b %Y %H:%M:%S')} MDT at repository HEAD "
          f"`{head}`; scripts/pipeline.py sha256 `{sha256(ROOT / 'scripts' / 'pipeline.py')}`\n")
    for s in wanted:
        SECTIONS[s]()


if __name__ == "__main__":
    main()
