"""Response 3: gate G-M1 on calibration (accept-cal) and on calibration + recent chunk 1 (accept-rec1),
and why rewrites were not confirmed.

Why this script exists. Each accept of `giants.py` runs Step D on a view of the panel records: accept-cal
(grn030, 15 Oct 11:10) on calibration alone, accept-rec1 (grn030, 17 Oct 00:59) on calibration plus
recent chunk 1. So in the g_m1.csv an accept prints, `verified`, `confirmed`, `selected` and `survival`
cover the records of its view, while `candidates` and `passed_checks` count every row of
candidates.parquet (recent included) and the typos row counts all 672 problems. The committed files are
accept-rec1's since collect.py 3 copied them on 17 Oct 01:03; accept-cal's are in git at ACCEPT_CAL.
This script prints the tables as the accepts printed them, then the same columns per split, the survival
verdict against the pre-registered bar, and the facts behind the verdict:

  * why each verified candidate was or was not confirmed, under the grader accept used
    (pipeline.extract_answer on pipeline.reply_content, pipeline.modal, pipeline.panel_confirms):
    which panel model's strict modal answer missed the key, and whether it missed with no answer,
    a tie or another integer; on calibration (section `reasons`) and on recent chunk 1 (`rec1`);
  * each panel model's answered / truncated / finished-without-answer rates on the rewrites and
    originals, and the reply format of every finished reply without an answer (`formats`, `rec1`);
  * how many variants each problem ends up with, per family (`problems`, `rec1`);
  * the record summary on one split alone: pipeline.cmd_summary's table, which the committed
    panel_summary.csv cannot give, because collect.py writes it from merged record files that also
    hold later chunks' records (`summary`, `rec1`);
  * human_check.md, which every accept samples afresh from all selected variants (`rec1`).

It regrades nothing and computes no survival under any other grader: every answer is the one the
graded files already hold (the formats code re-derives them from the reply texts only to prove it is
reading the same replies, and fails loudly if any differ).

Inputs, all read-only:
  Response_for_experiments/response_3/   g_m1.csv, variants.parquet, candidates.parquet, keys.json,
                                         graded_panel_variants.parquet, graded_panel_originals.parquet,
                                         human_check.md, panel_summary.csv (for comparison only)
  the same files at commit ACCEPT_CAL    accept-cal's versions (`git show`, read into memory)
  data/derived/                          the same files as the last accept wrote them (compared by sha256)
  data/fleet/logs/grn030-2063860-giants.log   every accept's printout, compared with the g_m1.csv files
  data/records/panel_variants/<model>.jsonl, data/records/panel_originals/<model>.jsonl
                                         reply texts (formats code only); only the request ids of the
                                         graded file are read, so the numbers of a split do not move
                                         with later merges, but the "Record files read" table (bytes,
                                         mtime, lines) shows the files as the latest merge left them
  data/inputs/problems.jsonl             through giants.chunk_of, which reads it to cut the recent split
  Instructions_for_experiments/instruction_3.md, PLAN.md, protocols/   the G-M1 bar, quoted
  scripts/pipeline.py                    imported for its grading functions
  Response_for_experiments/response_1/code/giants.py   imported for chunk_of (see giants_module)
No bytecode is written by any of these imports.

Keys are the problems' published answers plus Step B's consensus keys, as the graded files carry
them. No official robustness label is read (nothing under data/hf/ or data/official_check/).

    .venv/bin/python Response_for_experiments/response_3/code/gm1_calibration.py [section ...]

Sections: gm1, calibration, reasons, formats, problems, summary, rec1 (default: all). Times are MDT (UTC-6).
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import re
import statistics
import subprocess
import sys
import types
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # importing pipeline and giants must not write any __pycache__
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import pipeline  # noqa: E402

RESP = ROOT / "Response_for_experiments" / "response_3"
RESP_REL = "Response_for_experiments/response_3"
DERIVED = ROOT / "data" / "derived"
RECORDS = ROOT / "data" / "records"
GIANTS_LOG = ROOT / "data" / "fleet" / "logs" / "grn030-2063860-giants.log"
GIANTS_PY = ROOT / "Response_for_experiments" / "response_1" / "code" / "giants.py"
ACCEPT_CAL = "0225c41"  # the commit that holds accept-cal's g_m1.csv, variants.parquet, graded file, human_check.md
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


def git_bytes(commit: str, rel: str) -> bytes:
    return subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT, capture_output=True, check=True).stdout


# ---------------------------------------------------------------------------------------------
# inputs
# ---------------------------------------------------------------------------------------------

_GIANTS: list = []


def giants_module():
    """giants.py, imported read-only, for its own chunk_of (the function that cut the recent split).

    giants.py imports runner and fleet, and runner's module level reads vLLM's package metadata
    (`ENGINE = f"vllm=={importlib.metadata.version('vllm')}"`), which this .venv does not have. So for
    this one import, `runner` and `fleet` are stand-in modules holding only what giants.py's module
    level and chunk_of use: runner.read_jsonl (copied from runner.py), DATA, FLEET, MODELS, log,
    now_iso. giants.py's module level only defines constants, functions and the STEPS table; nothing
    of it runs beyond that, and sys.modules and sys.path are restored afterwards.
    """
    if _GIANTS:
        return _GIANTS[0]

    def read_jsonl(path: Path) -> list[dict]:          # runner.read_jsonl, verbatim
        with open(path, encoding="utf-8") as handle:
            return [json.loads(line) for line in handle if line.strip()]

    runner = types.ModuleType("runner")
    runner.DATA, runner.FLEET, runner.MODELS = ROOT / "data", ROOT / "data" / "fleet", pipeline.MODELS
    runner.read_jsonl, runner.log, runner.now_iso = read_jsonl, (lambda *a, **k: None), (lambda: "")
    saved = {k: sys.modules.get(k) for k in ("runner", "fleet", "giants")}
    path = list(sys.path)
    sys.modules.update(runner=runner, fleet=types.ModuleType("fleet"))
    try:
        spec = importlib.util.spec_from_file_location("giants", GIANTS_PY)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        for k, m in saved.items():
            if m is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = m
        sys.path[:] = path
    _GIANTS.append(mod)
    return mod


_D: dict = {}


def data() -> dict:
    """The committed response files, with each problem's split and recent chunk.

    graded_panel_originals.parquet holds panel-qwen's records for all 672 problems, so it gives every
    problem its priority without reading data/inputs; giants.chunk_of gives a recent problem its chunk.
    `gv` is the calibration part of the graded file (what accept-cal graded), `gv_rec1` its recent
    chunk-1 part; `gv_all` the whole file (what accept-rec1 graded).
    """
    if _D:
        return _D
    go = pd.read_parquet(RESP / "graded_panel_originals.parquet")
    prios = go.groupby("problem_id").priority.agg(lambda p: set(int(x) for x in p))
    assert all(len(s) == 1 for s in prios), "a problem with two priorities"
    prio = {pid: next(iter(s)) for pid, s in prios.items()}
    chunk_of = giants_module().chunk_of
    scope = {pid: ("cal" if p == 0 else f"rec{chunk_of(pid)}" if p == 1 else "pool") for pid, p in prio.items()}
    variants = pd.read_parquet(RESP / "variants.parquet")
    missing = set(variants.problem_id) - set(prio)
    assert not missing, f"{len(missing)} problems without a priority"
    variants["priority"] = variants.problem_id.map(prio).astype(int)
    variants["scope"] = variants.problem_id.map(scope)
    go["scope"] = go.problem_id.map(scope)
    gv_all = pd.read_parquet(RESP / "graded_panel_variants.parquet")
    gv_all["scope"] = gv_all.problem_id.map(scope)
    _D.update(go=go, prio=prio, scope=scope, variants=variants,
              candidates=pd.read_parquet(RESP / "candidates.parquet"), gv_all=gv_all,
              gv=gv_all[gv_all.priority == 0].drop(columns="scope").reset_index(drop=True),
              gv_rec1=gv_all[gv_all.scope == "rec1"].drop(columns="scope").reset_index(drop=True))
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


def accept_printouts() -> list[dict]:
    """Every accept printout in grn030's giants log: its step, stamp, view and table lines."""
    lines = GIANTS_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    out, step = [], None
    for i, line in enumerate(lines):
        m = re.match(r"^\[\d\d-\d\d \d\d:\d\d:\d\d\] === step (\S+)$", line)
        if m:
            step = m.group(1)
        if " cpu: accept --panel-records " in line and i + 1 < len(lines) and lines[i + 1].startswith("| family | candidates"):
            block = []
            for x in lines[i + 1:]:
                if not x.startswith("|"):
                    break
                block.append(x)
            view = re.search(r"/(\.accept-view-[^/]+)/", line)
            out.append(dict(step=step, stamp=line[1:15], view=view.group(1) if view else "(none)", block=block))
    return out


# ---------------------------------------------------------------------------------------------
# gm1: the tables as the accepts printed them, and the bar as pre-registered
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
    print("## 1. g_m1.csv and the accept printouts\n")
    names = ("g_m1.csv", "variants.parquet", "graded_panel_variants.parquet", "human_check.md",
             "candidates.parquet", "keys.json", "graded_panel_originals.parquet")
    rows = []
    for name in names:
        ours, theirs = RESP / name, DERIVED / name
        old = hashlib.sha256(git_bytes(ACCEPT_CAL, f"{RESP_REL}/{name}")).hexdigest()
        rows.append([f"`{name}`", ours.stat().st_size, f"`{sha256(ours)}`",
                     "yes" if theirs.exists() and sha256(theirs) == sha256(ours) else "no",
                     "yes" if old == sha256(ours) else "no"])
    print(f"Files read (Response_for_experiments/response_3/), whether each is byte-identical to data/derived/'s, "
          f"and to its version at {ACCEPT_CAL} (accept-cal's):\n")
    print(table(["file", "bytes", "sha256", "= data/derived", f"= {ACCEPT_CAL}"], rows))

    g = pd.read_csv(RESP / "g_m1.csv")
    g_cal = pd.read_csv(io.BytesIO(git_bytes(ACCEPT_CAL, f"{RESP_REL}/g_m1.csv")))
    printed, printed_cal = pipeline.markdown(g), pipeline.markdown(g_cal)
    print("\n`pipeline.markdown(g_m1.csv)`, the call cmd_accept prints with, on the committed file:\n")
    print(printed)
    print(f"\nThe accept printouts in {GIANTS_LOG.relative_to(ROOT)} (`cpu: accept` line, then the table):\n")
    rows = []
    for a in accept_printouts():
        rows.append([a["step"], f"[{a['stamp']}]", f"`{a['view']}`", len(a["block"]),
                     "yes" if a["block"] == printed.splitlines() else "no",
                     "yes" if a["block"] == printed_cal.splitlines() else "no"])
    print(table(["step", "cpu: accept line", "view", "table lines", "= g_m1.csv (committed)",
                 f"= g_m1.csv at {ACCEPT_CAL}"], rows))

    v = data()["variants"]
    again = gm1_table(v.drop(columns=["priority", "scope"]))
    same = again.round(12).equals(g.round(12)) if list(again.columns) == list(g.columns) else False
    v_cal = pd.read_parquet(io.BytesIO(git_bytes(ACCEPT_CAL, f"{RESP_REL}/variants.parquet")))
    again_cal = gm1_table(v_cal)
    same_cal = again_cal.round(12).equals(g_cal.round(12)) if list(again_cal.columns) == list(g_cal.columns) else False
    print(f"\ncmd_accept's aggregation re-run on variants.parquet gives g_m1.csv again: {'yes' if same else 'NO'}; "
          f"on {ACCEPT_CAL}'s variants.parquet it gives {ACCEPT_CAL}'s g_m1.csv: {'yes' if same_cal else 'NO'}\n")
    bar_quotes()


# ---------------------------------------------------------------------------------------------
# calibration: the same columns on calibration alone, and the verdict
# ---------------------------------------------------------------------------------------------

def section_calibration() -> None:
    d = data()
    v, cand, gv, gv_all = d["variants"], d["candidates"], d["gv"], d["gv_all"]
    print("## 2. G-M1 restricted to calibration (priority 0)\n")

    # the candidate rows of variants.parquet are candidates.parquet's, plus the accept flags
    vc = v[v.family != "typos"].set_index("variant_id")
    cc = cand.set_index("variant_id")
    same_rows = set(vc.index) == set(cc.index) and (vc.loc[cc.index, "check"] == cc.check).all()
    print(f"- variants.parquet: {len(v)} rows = {len(vc)} candidates + {int((v.family == 'typos').sum())} typos; "
          f"its candidate rows and check results equal candidates.parquet's ({len(cand)} rows): "
          f"{'yes' if same_rows else 'NO'}")
    print(f"- graded_panel_variants.parquet (the committed one): {len(gv_all)} rows, priorities "
          f"{sorted(gv_all.priority.unique().tolist())}; its calibration rows: {len(gv)} rows, priorities "
          f"{sorted(gv.priority.unique().tolist())}, {gv.item_id.nunique()} candidates, errors {int(gv.error.notna().sum())}")
    per_item = gv.groupby(["item_id", "model_key"]).size().unstack(fill_value=0)
    full = bool((per_item[PANEL] == pipeline.PANEL_K).all().all()) and len(per_item.columns) == len(PANEL)
    print(f"- every graded calibration candidate has {pipeline.PANEL_K} completions from each of the {len(PANEL)} panel "
          f"models: {'yes' if full else 'NO'}")
    calv = v[(v.priority == 0) & (v.family != "typos")]
    print(f"- calibration: verified = passed_checks for every family: "
          f"{'yes' if (calv.verified == calv.check.eq('ok')).all() else 'NO'}\n")

    cal = gm1_table(v[v.priority == 0].drop(columns=["priority", "scope"]))
    print("### g_m1 columns, calibration only (`pipeline.markdown`)\n")
    print(pipeline.markdown(cal))

    g = pd.read_csv(io.BytesIO(git_bytes(ACCEPT_CAL, f"{RESP_REL}/g_m1.csv"))).set_index("family")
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
    print(table(["family", "verified", "confirmed", "survival (calibration)",
                 f"survival in accept-cal's g_m1.csv ({ACCEPT_CAL})", "bar", "verdict"], rows))
    print("\n`typos` has verified = 0 by construction (cmd_accept sets verified=False, confirmed=True), "
          "so it has no survival. human_check.md: section `rec1`.\n")


# ---------------------------------------------------------------------------------------------
# reasons: why verified candidates were not confirmed
# ---------------------------------------------------------------------------------------------

def kind(modal_answer, gold: int) -> str:
    if modal_answer == "tie":
        return "tie"
    if modal_answer == "none":
        return "none"
    return "key" if modal_answer == gold else "wrong"


def reasons_frame(gv: pd.DataFrame) -> pd.DataFrame:
    v = data()["variants"]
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


def reasons_report(gv: pd.DataFrame, label: str, head: str) -> None:
    r = reasons_frame(gv)
    print(f"{head} Verified {label} candidates: confirmed, and why not\n")
    gold_now = pipeline.gold_answers()
    pid_gold = gv.groupby("problem_id").gold.first()
    agree = sum(int(g) == gold_now.get(pid) for pid, g in pid_gold.items())
    print(f"- keys: the graded file's `gold` equals pipeline.gold_answers() (data/inputs/problems.jsonl + "
          f"data/derived/keys.json) for {agree} of {len(pid_gold)} {label} problems with candidates")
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


def section_reasons() -> None:
    reasons_report(data()["gv"], "calibration", "## 3.")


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


def formats_report(gv: pd.DataFrame, go: pd.DataFrame, label: str, head: str) -> None:
    graded = {"rewrites": gv, "originals": go}
    sources = {"rewrites": "panel_variants", "originals": "panel_originals"}
    print(f"{head} Answered, truncated and finished-without-answer replies, {label}\n")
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
    print(f"### Rates per panel model ({label} problems only)\n")
    print(table(["phase", "model", "replies", "answered", "truncated (finish length)", "truncated with an answer",
                 "finished without an answer"], rate_rows))
    print(f"\n### Record metadata ({label} records used above)\n")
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
    # the link to the reasons: Qwen's no-answer samples inside the candidates that fail only on Qwen
    r = reasons_frame(gv)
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
          f"because of panel-qwen's none/tie modal answer (the reasons tables)\n")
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


def section_formats() -> None:
    d = data()
    formats_report(d["gv"], d["go"][d["go"].priority == 0].drop(columns="scope"), "calibration", "## 4.")


# ---------------------------------------------------------------------------------------------
# problems: selected variants per problem
# ---------------------------------------------------------------------------------------------

def problems_report(pids: list[str], label: str, head: str) -> None:
    d = data()
    v, go = d["variants"], d["go"]
    gold = {pid: (None if is_none(g) else int(g)) for pid, g in go.groupby("problem_id").gold.first().items()}
    solvable = {pid for pid, part in go.groupby("problem_id") if pipeline.panel_confirms(part, gold.get(pid))}
    solv = [pid for pid in pids if pid in solvable]
    print(f"{head} Selected variants per {label} problem\n")
    print(f"- {label} problems: {len(pids)}; keyed: {sum(gold.get(p) is not None for p in pids)}; "
          f"the panel solves the original (pipeline.panel_confirms on graded_panel_originals.parquet): "
          f"{len(solv)} (all splits: {len(solvable)})")
    cv = v[v.problem_id.isin(pids)]
    sel = cv[cv.selected].groupby(["problem_id", "family"]).size().unstack(fill_value=0)
    sel = sel.reindex(index=pids, columns=list(pipeline.FAMILIES), fill_value=0)

    for name, ps in ((f"all {len(pids)} {label} problems", pids), (f"the {len(solv)} the panel solves", solv)):
        print(f"\n### Problems by number of selected variants per family, {name}\n")
        rows = []
        for f in pipeline.FAMILIES:
            c = Counter(int(x) for x in sel.loc[ps, f])
            rows.append([f] + [c.get(k, 0) for k in range(5)] + [c.get(4, 0)])
        print(table(["family", "0", "1", "2", "3", "4", "problems_with_4"], rows))

    present = (sel > 0).sum(axis=1)
    full = (sel >= pipeline.KEEP_PER_FAMILY).sum(axis=1)
    print(f"\n### Families with at least one selected variant (typos included), per {label} problem\n")
    rows = []
    for k in range(len(pipeline.FAMILIES) + 1):
        rows.append([k, int((present == k).sum()), int((present.loc[solv] == k).sum()),
                     int((full == k).sum()), int((full.loc[solv] == k).sum())])
    print(table(["families", "problems with this many families >= 1 selected", "of them solvable",
                 "problems with this many families at 4 selected", "of them solvable"], rows))
    print(f"\npipeline.cmd_labels labels a (problem, model) only when its variant-phase records cover >= "
          f"pipeline.MIN_FAMILIES = {pipeline.MIN_FAMILIES} families. {label.capitalize()} problems with >= "
          f"{pipeline.MIN_FAMILIES} families with a selected variant: {int((present >= pipeline.MIN_FAMILIES).sum())} "
          f"of {len(pids)}.\n")

    print("### Per problem: passed checks / confirmed / selected per family, and typos selected\n")
    rows = []
    for pid in pids:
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


def section_problems() -> None:
    d = data()
    problems_report(sorted(pid for pid, p in d["prio"].items() if p == 0), "calibration", "## 5.")


# ---------------------------------------------------------------------------------------------
# summary: pipeline.cmd_summary's table on one split alone
# ---------------------------------------------------------------------------------------------

def summary_table(graded: pd.DataFrame) -> pd.DataFrame:
    """cmd_summary's `graded.groupby(["phase", "model_key"]).agg(...)`, copied verbatim."""
    return graded.groupby(["phase", "model_key"]).agg(
        completions=("request_id", "size"), errors=("error", lambda e: int(e.notna().sum())),
        answered=("answered", "mean"), truncated=("truncated", "mean"),
        keyed=("correct", lambda c: int(c.notna().sum())), accuracy=("correct", lambda c: c.dropna().astype(float).mean()),
        mean_completion_tokens=("completion_tokens", "mean")).reset_index()


def merged_counts() -> dict[str, Counter]:
    """Kept error-free records per scope in each merged panel_variants file (text cut before parsing)."""
    scope = data()["scope"]
    out = {}
    for m in PANEL:
        keep: dict[str, tuple[bool, str]] = {}
        with open(RECORDS / "panel_variants" / f"{m}.jsonl", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                cut = line.rfind(', "text": ')
                r = json.loads(line[:cut] + "}" if cut > 0 else line)
                rid = r["request_id"]
                if rid not in keep or not r.get("error"):
                    keep[rid] = (bool(r.get("error")), scope[r["problem_id"]])
        out[m] = Counter(s for err, s in keep.values() if not err)
    return out


def section_summary() -> None:
    """The record summary on complete calibration records, and what the merged files behind the
    committed panel_summary.csv hold.

    cmd_summary computes grade(load_records(records)) and aggregates it. Each accept saved exactly
    that frame for the records it read, as graded_panel_variants.parquet (cmd_accept:
    `panel = grade(load_records(args.panel_records))`; save() only turns `answer` and `gold` into
    text, which the aggregation does not use). So cmd_summary's groupby and aggregation, copied
    below line for line, give the summary of any split of it without reading a record file. The
    committed panel_summary.csv is not that table: collect.py writes it from the merged files,
    which also hold later chunks' records.
    """
    d = data()
    gv = d["gv"]
    print("## 6. Record summary, calibration only (pipeline.cmd_summary's table)\n")
    print(f"- source: the calibration rows of graded_panel_variants.parquet: {len(gv)} rows, phases "
          f"{sorted(gv.phase.unique().tolist())}, priorities {sorted(gv.priority.unique().tolist())}, "
          f"{gv.request_id.nunique()} distinct request ids")
    print("- cmd_summary's `graded.groupby([\"phase\", \"model_key\"]).agg(...)`, copied verbatim, printed with "
          "pipeline.markdown, as `pipeline.py summary` prints it:\n")
    summary = summary_table(gv)
    print(pipeline.markdown(summary))
    committed = pd.read_csv(RESP / "panel_summary.csv").set_index("model_key")
    counts = merged_counts()
    scopes = ["cal"] + [f"rec{c}" for c in range(1, 7)] + ["pool"]
    print("\nThe committed panel_summary.csv (collect.py's `pipeline.py summary` over the merged record files) and "
          "what those files hold: kept error-free records per split and recent chunk (data/records/panel_variants, "
          "read now):\n")
    rows = [[m, int(committed.at[m, "completions"]) if m in committed.index else "-",
             int(summary.set_index("model_key").at[m, "completions"]), sum(counts[m].values())]
            + [counts[m].get(s, 0) for s in scopes] for m in PANEL]
    print(table(["model", "panel_summary.csv completions", "calibration completions (above)",
                 "merged file: kept error-free"] + scopes, rows))
    print()


# ---------------------------------------------------------------------------------------------
# rec1: accept-rec1, on calibration + recent chunk 1
# ---------------------------------------------------------------------------------------------

def sample_rule(variants: pd.DataFrame) -> list[str]:
    """cmd_accept's human_check.md sample: per family, the 10 selected variants first by pipeline.key."""
    s = variants[variants.selected].assign(h=lambda d: d.variant_id.map(pipeline.key))
    return [vid for f in pipeline.FAMILIES for vid in s[s.family == f].sort_values("h").head(10).variant_id]


def human_check_report(v_now: pd.DataFrame, v_cal: pd.DataFrame) -> None:
    scope = data()["scope"]
    texts = {"accept-rec1 (committed)": (RESP / "human_check.md").read_text(encoding="utf-8"),
             f"accept-cal ({ACCEPT_CAL})": git_bytes(ACCEPT_CAL, f"{RESP_REL}/human_check.md").decode("utf-8")}
    rules = {"accept-rec1 (committed)": sample_rule(v_now), f"accept-cal ({ACCEPT_CAL})": sample_rule(v_cal)}
    ids = {}
    vi = v_now.set_index("variant_id")
    rows = []
    for name, text in texts.items():
        found = re.findall(r"^## (.+)$", text, re.M)
        ids[name] = found
        blank = len(re.findall(r"^Answer-preserving: `yes / no` — reason:$", text, re.M))
        by = Counter(scope[vi.at[i, "problem_id"]] for i in found if i in vi.index)
        rows.append([name, hashlib.sha256(text.encode("utf-8")).hexdigest()[:16] + "…", len(found),
                     sum(i in vi.index for i in found), f"{blank} of {len(found)}",
                     "yes" if all(bool(vi.at[i, "selected"]) for i in found if i in vi.index) else "NO",
                     "yes" if found == rules[name] else "NO", ", ".join(f"{k} {n}" for k, n in sorted(by.items()))])
    print(table(["version", "sha256", "variants", "found in variants.parquet (committed)", "answer lines left blank",
                 "all selected", "= cmd_accept's sample rule re-applied to that accept's variants.parquet", "by split"],
                rows))
    now, old = ids["accept-rec1 (committed)"], ids[f"accept-cal ({ACCEPT_CAL})"]
    print("\nPer family: the committed file against accept-cal's (same 10-per-family rule; a newly selected variant "
          "with a smaller hash displaces one):\n")
    rows = []
    for f in pipeline.FAMILIES:
        a = [i for i in now if vi.at[i, "family"] == f]
        b = [i for i in old if vi.at[i, "family"] == f]
        new = [i for i in a if i not in b]
        rows.append([f, len(a), len(set(a) & set(b)),
                     ", ".join(f"{k} {n}" for k, n in sorted(Counter(scope[vi.at[i, "problem_id"]] for i in new).items())) or "-",
                     ", ".join(f"{k} {n}" for k, n in sorted(Counter(scope[vi.at[i, "problem_id"]] for i in b if i not in a).items())) or "-"])
    print(table(["family", "variants now", "also in accept-cal's file", "new: by split", "dropped: by split"], rows))
    print(f"\nIn both files: {len(set(now) & set(old))} of {len(now)} variants.\n")


def section_rec1() -> None:
    d = data()
    v, gv_all, gv1, go, scope = d["variants"], d["gv_all"], d["gv_rec1"], d["go"], d["scope"]
    gm = giants_module()
    print("## 7. accept-rec1: G-M1 on calibration + recent chunk 1\n")

    # the chunks: giants.py's own chunk_of against Response 3's copy of it (steps.chunk_map)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import steps as S
    probs = [json.loads(x) for x in open(ROOT / "data" / "inputs" / "problems.jsonl", encoding="utf-8") if x.strip()]
    rec = [p["problem_id"] for p in probs if int(p["priority"]) == 1]
    copy = S.chunk_map(probs)
    print(f"- giants.chunk_of (imported from {GIANTS_PY.relative_to(ROOT)}, sha256 {sha256(GIANTS_PY)[:16]}…; "
          f"REC_CHUNKS = {gm.REC_CHUNKS}): agrees with steps.chunk_map for {sum(gm.chunk_of(p) == copy[p] for p in rec)} "
          f"of {len(rec)} recent problems; problems per chunk: "
          + ", ".join(f"{c}: {n}" for c, n in sorted(Counter(gm.chunk_of(p) for p in rec).items())))

    # what accept-rec1 graded, and that calibration did not move
    print(f"- graded_panel_variants.parquet (accept-rec1's): {len(gv_all)} rows; by split: "
          + ", ".join(f"{s} {n} rows, {gv_all[gv_all.scope == s].item_id.nunique()} candidates"
                      for s, n in sorted(Counter(gv_all.scope).items()))
          + f"; errors {int(gv_all.error.notna().sum())}")
    per_item = gv1.groupby(["item_id", "model_key"]).size().unstack(fill_value=0)
    full = bool((per_item[PANEL] == pipeline.PANEL_K).all().all()) and len(per_item.columns) == len(PANEL)
    print(f"- every graded chunk-1 candidate has {pipeline.PANEL_K} completions from each of the {len(PANEL)} panel models: "
          f"{'yes' if full else 'NO'}; chunk-1 kv_cache_dtype by model: "
          + "; ".join(f"{m} " + ", ".join(f"{k} {n}" for k, n in Counter(gv1[gv1.model_key == m].kv_cache_dtype.fillna("(no field)")).items())
                      for m in PANEL))
    old = pd.read_parquet(io.BytesIO(git_bytes(ACCEPT_CAL, f"{RESP_REL}/graded_panel_variants.parquet")))
    a = d["gv"].sort_values("request_id").reset_index(drop=True)
    b = old.sort_values("request_id").reset_index(drop=True)
    print(f"- its calibration rows equal accept-cal's whole graded file ({ACCEPT_CAL}, {len(old)} rows), column for "
          f"column: {'yes' if a.equals(b) else 'NO'}")
    v_cal = pd.read_parquet(io.BytesIO(git_bytes(ACCEPT_CAL, f"{RESP_REL}/variants.parquet")))
    m = v.merge(v_cal, on="variant_id", suffixes=("", "_cal"))
    changed = m[(m.verified != m.verified_cal) | (m.confirmed != m.confirmed_cal) | (m.selected != m.selected_cal)
                | (m.text.fillna("") != m.text_cal.fillna("")) | (m.check != m.check_cal)]
    print(f"- variants.parquet against {ACCEPT_CAL}'s: {len(m)} of {len(v)} variant ids in both; rows whose text, check "
          f"or flags differ, by split: " + (", ".join(f"{k} {n}" for k, n in sorted(Counter(changed.scope).items())) or "none")
          + f" (verified {int((changed.verified != changed.verified_cal).sum())}, confirmed "
          f"{int((changed.confirmed != changed.confirmed_cal).sum())}, selected {int((changed.selected != changed.selected_cal).sum())})\n")

    g = pd.read_csv(RESP / "g_m1.csv")
    print("### 7.1 g_m1.csv as accept-rec1 printed it (cumulative: calibration + recent chunk 1)\n")
    print(pipeline.markdown(g))
    print("\n(Identical to the giants log's accept-rec1 printout: section `gm1`.)\n")

    def scope_group(s: str) -> str:
        return s if s in ("cal", "rec1", "pool") else "rec2-6"

    print("### 7.2 By split: cmd_accept's columns per split (g_m1.csv sums the rows of each family)\n")
    v2 = v.assign(group=v.scope.map(scope_group))
    rows = []
    for grp in ("cal", "rec1", "rec2-6", "pool"):
        part = v2[v2.group == grp]
        for t in gm1_table(part.drop(columns=["priority", "scope", "group"])).itertuples():
            rows.append([grp, t.family, part[part.family == t.family].problem_id.nunique(), int(t.candidates),
                         int(t.passed_checks), int(t.verified), int(t.confirmed), int(t.selected),
                         f"{t.survival:.3f}" if pd.notna(t.survival) else "nan", int(t.problems_with_4)])
    print(table(["split", "family", "problems", "candidates", "passed_checks", "verified", "confirmed", "selected",
                 "survival", "problems_with_4"], rows))

    cal = gm1_table(v[v.scope == "cal"].drop(columns=["priority", "scope"]))
    r1 = gm1_table(v[v.scope == "rec1"].drop(columns=["priority", "scope"]))
    both = gm1_table(v[v.scope.isin(["cal", "rec1"])].drop(columns=["priority", "scope"]))
    print("\n### 7.3 g_m1 columns, calibration only (`pipeline.markdown`)\n")
    print(pipeline.markdown(cal))
    print("\n### 7.4 g_m1 columns, recent chunk 1 only (`pipeline.markdown`)\n")
    print(pipeline.markdown(r1))
    print("\n### 7.5 g_m1 columns, calibration + recent chunk 1 (the records accept-rec1 saw; `pipeline.markdown`)\n")
    print(pipeline.markdown(both))
    gi = g.set_index("family")
    # the four LLM families only: typos rows (and every family's candidates, passed_checks) count all splits
    same = all(int(both.set_index("family").at[f, c]) == int(gi.at[f, c]) for f in LLM
               for c in ("verified", "confirmed", "selected", "problems_with_4"))
    print(f"\nFor the four LLM families its verified, confirmed, selected and problems_with_4 equal g_m1.csv's: "
          f"{'yes' if same else 'NO'} (g_m1.csv's candidates and passed_checks, and its typos row, count every split).\n")

    print("### 7.6 Survival per family per split against the bar\n")
    rows = []
    tots = {k: [0, 0] for k in ("cal", "rec1", "both")}
    for f in LLM:
        row = [f]
        for k, t in (("cal", cal), ("rec1", r1), ("both", both)):
            x = t.set_index("family").loc[f]
            s = x.confirmed / x.verified
            tots[k][0] += int(x.verified)
            tots[k][1] += int(x.confirmed)
            row += [f"{int(x.confirmed)} / {int(x.verified)}", f"{s:.3f}", "meets the bar" if s >= BAR else "below the bar"]
        row.insert(len(row), f"{gi.at[f, 'survival']:.3f}")
        rows.append(row)
    rows.append(["all four (not a gate quantity)"] + [x for k in ("cal", "rec1", "both")
                                                      for x in (f"{tots[k][1]} / {tots[k][0]}", f"{tots[k][1] / tots[k][0]:.3f}", "-")]
                + ["-"])
    print(table(["family", "calibration: confirmed / verified", "survival", f"verdict (>= {BAR:.2f})",
                 "recent chunk 1: confirmed / verified", "survival", "verdict",
                 "calibration + chunk 1: confirmed / verified", "survival", "verdict", "survival in g_m1.csv"], rows))
    print()

    reasons_report(gv1, "recent chunk-1", "### 7.7")
    formats_report(gv1, go[go.scope == "rec1"].drop(columns="scope"), "recent chunk 1", "### 7.8")
    problems_report(sorted(pid for pid, s in scope.items() if s == "rec1"), "recent chunk-1", "### 7.9")

    print("### 7.10 problems_with_4 per split and family (cmd_accept's column)\n")
    rows = []
    for grp in ("cal", "rec1", "cal+rec1", "rec2-6", "pool", "all (g_m1.csv)"):
        part = (v2 if grp == "all (g_m1.csv)" else v2[v2.group.isin(["cal", "rec1"])] if grp == "cal+rec1"
                else v2[v2.group == grp])
        t = gm1_table(part.drop(columns=["priority", "scope", "group"])).set_index("family")
        rows.append([grp, part.problem_id.nunique()] + [int(t.at[f, "problems_with_4"]) if f in t.index else 0
                                                         for f in pipeline.FAMILIES])
    print(table(["split", "problems"] + list(pipeline.FAMILIES), rows))

    print("\n### 7.11 Record summary (pipeline.cmd_summary's table, copied verbatim; section `summary` explains)\n")
    print("Recent chunk 1 alone:\n")
    print(pipeline.markdown(summary_table(gv1)))
    print("\nThe whole accept-rec1 graded file (calibration + recent chunk 1):\n")
    print(pipeline.markdown(summary_table(gv_all.drop(columns="scope"))))

    print("\n### 7.12 human_check.md: sampled afresh by every accept\n")
    human_check_report(v, v_cal)


SECTIONS = {"gm1": section_gm1, "calibration": section_calibration, "reasons": section_reasons,
            "formats": section_formats, "problems": section_problems, "summary": section_summary,
            "rec1": section_rec1}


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
