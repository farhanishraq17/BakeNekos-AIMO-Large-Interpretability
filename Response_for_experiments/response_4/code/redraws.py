"""Response 4: requests of the variant phase re-drawn after an interruption (read-only, CPU, the repository's .venv).

    .venv/bin/python Response_for_experiments/response_4/code/redraws.py [--sacct] [--runs]

Why it exists. A request in flight when its worker, server or allocation stops leaves no record, and
the fleet sends it again later (resume by request_id). The resend uses the same seed, but same-seed
reruns are not bitwise identical (Response 1, Observation 3), so the kept record is a fresh draw. A
first draw cut while it was being generated was a long one (the short ones had finished), so among
re-drawn requests kept lengths and truncation lean short. Response 2 §5.1 counted this for base
(Response_for_experiments/response_2/code/interruptions.py). This does the same for Instruction 4's
two fleet phases, `variants` (the real phase: the early typos from 12 Oct 19:38, then everything after
accept-cal on 15 Oct 11:10 and after each accept-rec<c>) and `variants_spec` (the speculative phase from
13 Oct 21:37, whose records were promoted into the real phase at each accept), and says, for each
labelled group Step C labelled (calibration, and each accepted recent chunk: chunks.py), how many kept
records replaced a first attempt that was interrupted.

**What can be known, and how.**
- The logs never name the requests in flight; vLLM logs no request ids. The worker logs give, per
  unit run, a progress line about once a minute with "k in flight" (requests this worker had sent to
  its engine and not yet recorded), and the server logs give the engine's own "Running: X reqs,
  Waiting: Y reqs". An interrupted run's last reading is the in-flight count, the same new-code
  reading Response 2 used.
- A unit run goes from "<unit>: sending N requests" (or "help <unit>: ...") to "done <unit>" or
  "helped <unit>". It is interrupted if it ends any other way: the log stops, a new worker process
  starts, or a SERVER DIED line (in these two phases every SERVER DIED is a server that failed to
  start, before any request was sent, so none ends a run). A run whose last line is within 5 minutes
  of the newest line of all worker logs is still running and is left out.
- Exact, from the records: a request with an error line had a failed attempt; a request with an
  error-free line other than its kept record had another finished draw (earlier or later than the
  kept one). A request in flight when its worker died leaves no line at all, so the records alone
  cannot say which requests were interrupted.
- Upper bound (no assumption about the sending order). For an interrupted run of worker W on unit
  U, the requests in flight at the cut are among the *candidates*: U's requests (as the request file
  stood when the run started) with no error-free record of that phase by W's last log line, whose
  kept record was sent (record utc minus its seconds) after that line. The union over runs bounds
  the re-drawn calibration ids from above.
- Lower bound. At least k minus W's records written after the k reading were still in flight at the
  cut (a completion can only lower the count); minus the candidates outside the final file (rejected
  rewrites of the speculative phase), that many final ids were lost. Two runs of one unit may lose
  the same request, so per unit the bound sums only over runs whose candidate sets are disjoint
  (the best such subset), and sums over units.
- Reconstruction (the point estimate). An owner claims and sends its to-do list in request-file order
  (fleet.OwnerShare: claims in file order, FIFO slots), so what it has sent is a prefix of the to-do
  list (U's requests minus those recorded when the run started), and the in-flight set is that prefix
  minus what W recorded; the prefix length is W's records in the run plus k. It holds only while no
  helper shares the unit and nothing is skipped; the checks printed per run of each group test it. A
  helper sends from the end of the list (reqs[::-1]); its runs are reconstructed on the reversed
  list. A reconstructed id of a labelled group counts as re-drawn only if its kept record was sent
  after the cut (otherwise the cut attempt was a later duplicate, not an earlier attempt).
- A unit mixes groups when its split does: a recent unit holds every recent chunk's requests. So
  for a group G the lower bound also subtracts the run's candidates outside G, and a run counts
  for G when its to-do list at the start held a request of G.
- "Being generated at the cut" (where the 're-roll if long' bias comes from): of a run's re-drawn
  ids, at least |ids| - Waiting and at most min(|ids|, Running) were in the engine's running batch.
- --runs adds the per-run table behind the event table.

**Sources** (nothing is written; printed output names hosts, Slurm job ids, workers and
repository-relative paths only; times are MDT, UTC-6, unless marked UTC):
- data/fleet/logs/<worker>.worker.log and <worker>.server.log;
- data/fleet/parts/{variants,variants_spec}/<model_key>/<worker>.jsonl: the record parts; the text is
  never parsed (common.meta cuts each line before it). A part file's name is the worker that wrote it;
  parts/variants/<mk>/<promoter>-promoted.jsonl holds copies made by fleet.promote_spec, whose producer
  is column 3 of data/fleet/spec/promoted.tsv. The kept record is pipeline.load_records' (the last
  error-free line in sorted part order: collect.py merges the parts in that order);
- the request file as it stood at each run: data/fleet/early_typos/variant_phase_typos_early.jsonl
  (12 Oct 19:39), variant_phase_typos_keyed_1_oldgrader.jsonl (13 Oct 09:40; byte-identical to the
  21:38 rebuild, checked below), accept-cal's file (15 Oct 11:10), the file each accept-rec<c> wrote,
  and data/fleet/spec/variant_spec.jsonl for the speculative phase, less the real file's ids
  (fleet.units). Only the last accept's file is on disk (data/requests/variant_phase.jsonl). An earlier
  accept's file is the current one less the LLM-family requests of the recent chunks accepted after it
  (Step A adds a chunk's LLM-family requests and changes nothing else): accept-cal's is checked here
  byte for byte against Step A's sha256 of 15 Oct (Response 4 §3), and each one's row count is printed
  beside the count its accept logged. The accept times are read from data/fleet/logs/grn030-2063860-giants.log;
- Response_1/code/fleet.py's BUCKETS line (unit = phase, cell, split, sha1(problem_id) mod buckets);
- data/fleet/observations.md, matched to each event by job id and time for the cause;
- Response_for_experiments/response_4/graded_variant_phase.parquet, to show the kept record found here
  is the one Step C graded;
- Response_for_experiments/response_1/code/giants.py's chunk_of, through chunks.py (read-only);
- with --sacct, Slurm accounting (read-only `sacct`) for the end state of each allocation event.
No official label is read.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True   # before importing chunks/pipeline: a module's own flag comes too late
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from chunks import ACCEPTED_CHUNKS, CAL, LABELLED_GROUPS, chunk_of, group_of  # noqa: E402  (same directory)

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Response_for_experiments" / "response_2" / "code"))
import common as C  # noqa: E402  (Response 2's helpers: meta, md_table, utc/MDT conversions, host map)

DATA = ROOT / "data"
FLEET = DATA / "fleet"
LOGS = FLEET / "logs"
PARTS = FLEET / "parts"
FINAL = DATA / "requests" / "variant_phase.jsonl"
EARLY = FLEET / "early_typos" / "variant_phase_typos_early.jsonl"
KEYED = FLEET / "early_typos" / "variant_phase_typos_keyed_1_oldgrader.jsonl"
KEYED_REBUILT = FLEET / "early_typos" / "variant_phase_typos_keyed.jsonl"
SPEC = FLEET / "spec" / "variant_spec.jsonl"
PROMOTED = FLEET / "spec" / "promoted.tsv"
GIANTS_LOG = LOGS / "grn030-2063860-giants.log"
OBSERVATIONS = FLEET / "observations.md"
FLEET_PY = ROOT / "Response_for_experiments" / "response_1" / "code" / "fleet.py"
GRADED = ROOT / "Response_for_experiments" / "response_4" / "graded_variant_phase.parquet"

PHASES = ("variants", "variants_spec")
CELLS = C.CELLS
SPLITS = ("cal", "rec", "pool")
LIVE_S = 5 * 60          # a run whose last line is this close to the newest log line is still running
# Step A at accept-cal (15 Oct 11:10:50; 77,040 requests), Response 4 §3 as committed in 94b4d6b.
STEP_A_CAL_SHA = "1ccfcea95181b216086fa3591e9485f2bda4add8b37e115269c97bb795923eb8"
# The previous response's run of this script (15 Oct 13:05 MDT): events after it are listed apart.
PREVIOUS_RUN = datetime(2026, 10, 15, 13, 5) + C.MDT
CUT_SLACK = timedelta(seconds=90)   # the cut is at most one progress interval (60 s) after the last line

# Host -> card. common.GPU_OF_HOST (Response 2, sinfo GRES of 13 Oct) plus the hosts the variant
# phases added, read with `sinfo -N -o "%N %G"` (granite) and `sinfo -M notchpeak ...` on 15 Oct
# 2026; each worker's "vram=... GB" log line agrees. grn013's GRES "rtx6000" logged 47 GB: the Ada
# generation. notch501 holds both h100nvl and a6000; its workers logged 93 GB: H100 NVL.
GPU_OF_HOST = dict(C.GPU_OF_HOST) | {
    "grn013": "RTX 6000 Ada", "grn022": "RTX 4500 Ada", "grn076": "L40S",
    "grn083": "RTX PRO 4000 Blackwell", "grn085": "RTX PRO 4000 Blackwell",
    "notch328": "GeForce RTX 3090", "notch366": "A100 80GB PCIe", "notch369": "A100 80GB PCIe",
    "notch370": "A100 80GB PCIe", "notch371": "A100-SXM4-80GB", "notch501": "H100 NVL",
    "grn073": "RTX PRO 6000 Blackwell Max-Q", "grn074": "RTX PRO 6000 Blackwell Max-Q",
    "grn075": "RTX PRO 6000 Blackwell Max-Q", "grn086": "RTX PRO 4000 Blackwell",
}

LINE = re.compile(r"^\[(\d\d-\d\d \d\d:\d\d:\d\d)\] (.*)$")
SEND = re.compile(r"^(help )?((?:variants|variants_spec)__\S+): sending (\d+) requests")
PROG = re.compile(r"^(help )?(\S+?)( retry)?: (\d+)/(\d+) done, \d+ tok/s, (\d+) errors"
                  r"(?:, (\d+) skipped, (\d+) in flight)?")
END = re.compile(r"^(done|helped) (\S+):")
DIED = re.compile(r"^SERVER DIED (?:on|helping) (\S+) \(")
START = re.compile(r"^worker \S+: vram=")
STATS = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) .*Running: (\d+) reqs, Waiting: (\d+) reqs")


# ------------------------------------------------------------------------------------------------
# inputs
# ------------------------------------------------------------------------------------------------

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_requests(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [{k: v for k, v in json.loads(line).items() if k != "messages"} for line in f if line.strip()]


def fleet_buckets() -> dict[str, tuple]:
    """fleet.py's BUCKETS literal, read from the source, so a unit here is the fleet's unit."""
    for node in ast.parse(FLEET_PY.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "BUCKETS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("BUCKETS not found in fleet.py")


_BUCKET: dict[tuple, int] = {}


def unit_of(phase: str, r: dict, buckets: dict) -> str:
    s, n = int(r["priority"]), buckets[phase][int(r["priority"])]
    key = (r["problem_id"], n)
    if key not in _BUCKET:
        _BUCKET[key] = C.bucket_of(r["problem_id"], n)      # fleet.bucket_of: sha1(problem_id) mod n
    return f"{phase}__{r['model_key']}__{SPLITS[s]}__b{_BUCKET[key]:02d}"


def accept_time(name: str) -> datetime:
    """When an accept step's variant-requests rewrote data/requests/variant_phase.jsonl (naive UTC);
    the step's last run in the giants log."""
    step, found = None, None
    for raw in open(GIANTS_LOG, encoding="utf-8", errors="replace"):
        m = LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        if m.group(2) == f"=== step {name}":
            step = m.group(1)
        elif step and m.group(2).startswith("cpu: variant-requests"):
            found, step = C.utc_of_local(m.group(1)), None
    if found is None:
        raise SystemExit(f"{name}'s variant-requests line not found in the giants log")
    return found


def accept_cal_file() -> tuple[list[dict], bool]:
    """Accept-cal's request file: the current one less its recent LLM-family requests, and whether that
    is byte for byte Step A's file of 15 Oct (its sha256)."""
    h, rows = hashlib.sha256(), []
    with open(FINAL, "rb") as f:
        for line in f:
            r = json.loads(line)
            if int(r["priority"]) == 1 and r["family"] != "typos":
                continue
            h.update(line)
            rows.append({k: v for k, v in r.items() if k != "messages"})
    return rows, h.hexdigest() == STEP_A_CAL_SHA


def file_mtime_utc(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).replace(tzinfo=None, microsecond=0)


def read_records() -> tuple[dict, dict]:
    """Per phase, per request_id, every record line (text dropped) in sorted part order, tagged with
    the part's worker, the producing worker (promoted copies: the speculative source) and times."""
    promoted = {}
    with open(PROMOTED, encoding="utf-8") as f:
        for line in f:
            rid, mk, src, rec_utc, when = line.rstrip("\n").split("\t")
            promoted[rid] = dict(src=src[: -len(".jsonl")], rec_utc=rec_utc, when=C.utc(when))
    lines = {p: defaultdict(list) for p in PHASES}
    for phase in PHASES:
        for mk in CELLS:
            for path in sorted((PARTS / phase / mk).glob("*.jsonl")):
                copy = phase == "variants" and path.stem.endswith("-promoted")
                with open(path, encoding="utf-8") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        m = C.meta(line)
                        t = C.utc(m["utc"])
                        rid = m["request_id"]
                        row = dict(part=path.stem, ok=not m.get("error"), utc=t,
                                   start=t - timedelta(seconds=float(m.get("seconds") or 0)),
                                   tokens=m.get("completion_tokens"), finish=m.get("finish_reason"),
                                   seconds=m.get("seconds"), copy=copy)
                        if copy:
                            p = promoted[rid]
                            row["producer"], row["producer_phase"], row["avail"] = p["src"], "variants_spec", p["when"]
                        else:
                            row["producer"], row["producer_phase"], row["avail"] = path.stem, phase, t
                        lines[phase][rid].append(row)
    return lines, promoted


def kept_of(rows: list[dict]) -> dict:
    """pipeline.load_records' rule: the last error-free line, else the last line."""
    out = None
    for r in rows:
        if out is None or r["ok"]:
            out = r
    return out


# ------------------------------------------------------------------------------------------------
# logs
# ------------------------------------------------------------------------------------------------

def log_lines(path: Path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            m = LINE.match(raw.rstrip("\n"))
            if m:
                yield C.utc_of_local(m.group(1)), m.group(2)


def runs_of(log: Path) -> list[dict]:
    """Every variant-phase unit run in one worker log, with how it ended and its last reading."""
    out, cur = [], None

    def close(reason):
        nonlocal cur
        if cur is not None:
            cur["end"] = reason
            out.append(cur)
        cur = None

    for t, msg in log_lines(log):
        if START.match(msg):
            close("new worker process")
            continue
        s = SEND.match(msg)
        if s:
            close("next unit started")
            cur = dict(unit=s.group(2), helper=bool(s.group(1)), n=int(s.group(3)), t0=t, t1=t, tk=None,
                       k=None, skipped=None, done_count=None, stop=None)
            continue
        if cur is None:
            continue
        p = PROG.match(msg)
        if p and p.group(2) == cur["unit"]:
            cur["t1"] = t
            if p.group(8) is not None and not p.group(3):
                cur["tk"], cur["k"], cur["skipped"] = t, int(p.group(8)), int(p.group(7))
                cur["done_count"] = int(p.group(4))
            continue
        e = END.match(msg)
        if e and e.group(2) == cur["unit"]:
            cur["t1"] = t
            close("done")
            continue
        if msg.startswith("stop server"):
            cur["stop"] = t                      # SIGTERM: fleet.worker's finally stops the engine
            continue
        d = DIED.match(msg)
        if d and d.group(1) == cur["unit"]:
            close("server died")
            continue
        if msg.startswith("start server"):
            close("server restarted")
            continue
        if cur["unit"] in msg:
            cur["t1"] = t
    close("log stops")
    return out


def server_stats(path: Path) -> list[tuple]:
    out = []
    if path.exists():
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                if "Running:" in line:
                    s = STATS.search(line)
                    if s:
                        out.append((C.utc_of_local(s.group(1)), int(s.group(2)), int(s.group(3))))
    return out


def newest_log_time() -> datetime:
    newest = datetime.min
    for log in LOGS.glob("*.worker.log"):
        last = None
        for t, _ in log_lines(log):
            last = t
        if last and last > newest:
            newest = last
    return newest


# ------------------------------------------------------------------------------------------------
# observations.md and sacct: the cause of each event
# ------------------------------------------------------------------------------------------------

def observation_entries() -> list[dict]:
    """Each '- ' entry of observations.md (with its continuation lines): line number, time window
    (naive UTC), job ids (ranges such as 2163854-7 expanded), hosts, text."""
    entries, cur = [], None
    for i, raw in enumerate(OBSERVATIONS.read_text(encoding="utf-8").splitlines(), 1):
        if raw.startswith("- "):
            cur = dict(line=i, text=raw[2:])
            entries.append(cur)
        elif raw.startswith("  ") and cur is not None:
            cur["text"] += " " + raw.strip()
        else:
            cur = None
    out = []
    for e in entries:
        m = re.match(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d)(?:-(\d\d:\d\d))?", e["text"])
        if not m:
            continue
        t0 = datetime.strptime(f"{m.group(1)} {m.group(2)}", "%Y-%m-%d %H:%M") + C.MDT
        t1 = datetime.strptime(f"{m.group(1)} {m.group(3)}", "%Y-%m-%d %H:%M") + C.MDT if m.group(3) else t0
        jobs = set(re.findall(r"\b(\d{7,8})\b", e["text"]))
        for a, b in re.findall(r"\b(\d{7,8})-(\d)\b", e["text"]):
            jobs |= {a[:-1] + str(d) for d in range(int(a[-1]), int(b) + 1)}
        out.append(dict(e, t0=t0, t1=t1, jobs=jobs, hosts=set(re.findall(r"\b(grn\d+|notch\d+)\b", e["text"]))))
    return out


def cause_of(host: str, job: str, cut: datetime, entries: list[dict]) -> tuple[str, int | None]:
    """The observations.md entry for an event, and a short cause. Entries that name the cause (the
    user's order on grn023, notch366 moved to Qwen's checks, grn030's giants restarts) win over the
    generic gpu_watch.sh 'gone while holding' lines of the same minute."""
    near = [e for e in entries if e["t0"] - timedelta(minutes=20) <= cut <= e["t1"] + timedelta(minutes=40)]
    near.sort(key=lambda e: abs((e["t0"] - cut).total_seconds()))      # the closest entry first
    if host == "grn030":
        # the giants entries name the card, not the job ("GPU 2's fleet/spare worker")
        hit = [e for e in near if "GPU 2" in e["text"] and ("spare worker" in e["text"] or "fleet worker" in e["text"])]
        if hit:
            return "grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM)", hit[0]["line"]
    hit = [e for e in near if job in e["jobs"]]
    for e in hit:
        if "User order" in e["text"]:
            return "user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node)", e["line"]
    for e in hit:
        if "Qwen on notch366" in e["text"]:
            return "runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM)", e["line"]
    for e in hit:
        return "allocation ended (preempted, requeued, time limit or unreachable)", e["line"]
    return "no matching observations.md entry", None


def sacct_ends(events: list[dict]) -> dict:
    """(host, job) -> list of (state, end as naive UTC) from Slurm accounting (read-only)."""
    out = defaultdict(list)
    if not shutil.which("sacct"):
        return out
    for cluster, pred in ((None, lambda h: h.startswith("grn")), ("notchpeak", lambda h: h.startswith("notch"))):
        jobs = sorted({e["job"] for e in events if pred(e["host"])})
        if not jobs:
            continue
        cmd = ["sacct"] + (["-M", cluster] if cluster else []) + ["-D", "-X", "-P", "-n", "-S", "2026-10-12",
                                                                   "-j", ",".join(jobs), "-o", "JobID,NodeList,State,End"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout
        for line in res.splitlines():
            parts = line.split("|")
            if len(parts) != 4:
                continue
            jid, node, state, end = parts
            if end and end not in ("Unknown", "None"):
                out[(node, jid)].append((state.split()[0], datetime.fromisoformat(end) + C.MDT))
    return out


# ------------------------------------------------------------------------------------------------
# main
# ------------------------------------------------------------------------------------------------

def best_disjoint(runs: list[dict], group: str) -> int:
    """Largest sum of per-run lower bounds (for one labelled group) over runs of one unit whose candidate
    sets are pairwise disjoint (their lost requests then cannot coincide). A unit has at most a few
    interrupted runs."""
    best = 0
    for mask in range(1, 1 << len(runs)):
        pick = [r for i, r in enumerate(runs) if mask >> i & 1]
        sets = [set(r["cand"]) | set(r["cand_other"]) for r in pick]
        if all(not (sets[i] & sets[j]) for i in range(len(sets)) for j in range(i + 1, len(sets))):
            best = max(best, sum(r["lower"][group] for r in pick))
    return best


def main() -> None:
    buckets = fleet_buckets()
    t_keyed, t_cal = file_mtime_utc(KEYED), accept_time("accept-cal")
    keyed_same = sha256(KEYED) == sha256(KEYED_REBUILT)
    final = read_requests(FINAL)
    cal_file, cal_file_same = accept_cal_file()
    # each accept-rec<c>'s file: the final one less the LLM-family requests of chunks accepted after c
    rec_files = [(c, accept_time(f"accept-rec{c}"),
                  [r for r in final if not (int(r["priority"]) == 1 and r["family"] != "typos"
                                            and chunk_of(r["problem_id"]) > c)])
                 for c in ACCEPTED_CHUNKS]
    versions = [(datetime.min, read_requests(EARLY)), (t_keyed, read_requests(KEYED)), (t_cal, cal_file),
                *[(t, rows) for _, t, rows in rec_files]]
    spec = read_requests(SPEC)
    final_ids = {r["request_id"] for r in final}
    group_ids = {g: {r["request_id"] for r in final if group_of(r["priority"], r["problem_id"]) == g}
                 for g in LABELLED_GROUPS}
    labelled_ids = set().union(*group_ids.values())
    group_of_id = {rid: g for g, ids in group_ids.items() for rid in ids}
    cal_ids = group_ids[CAL]
    req_of = {r["request_id"]: r for r in spec} | {r["request_id"]: r for r in final}

    def members(phase: str, unit: str, t0: datetime) -> list[str]:
        """The unit's request ids in file order, as fleet.units() built it when the run started."""
        real_rows = [rows for since, rows in versions if since <= t0][-1]
        if phase == "variants":
            rows = real_rows
        else:                                    # fleet.units: a speculative request leaves once real
            real = {r["request_id"] for r in real_rows}
            rows = [r for r in spec if r["request_id"] not in real]
        return [r["request_id"] for r in rows if unit_of(phase, r, buckets) == unit]

    lines, promoted = read_records()
    kept = {rid: kept_of(lines["variants"][rid]) for rid in labelled_ids if rid in lines["variants"]}

    def kept_start(rid: str) -> datetime | None:
        if rid not in lines["variants"]:
            return None
        k = kept_of(lines["variants"][rid])
        return k["start"] if k["ok"] else None

    def ok_by(phase: str, rid: str, t: datetime) -> bool:
        """An error-free record of that phase existed at t (a promoted copy from its promotion)."""
        return any(x["ok"] and x["avail"] <= t for x in lines[phase].get(rid, []))

    # The kept record found here must be the one Step C graded (same record utc and seconds).
    import pandas as pd
    g = pd.read_parquet(GRADED, columns=["request_id", "priority", "problem_id", "utc", "seconds"])
    g = g[g.request_id.isin(labelled_ids)].set_index("request_id")

    print("# Re-drawn in-flight requests of the variant phase (Instruction 4)\n")
    print(f"- request file versions (unit membership per run): early typos from 12 Oct 19:39 "
          f"({len(versions[0][1]):,} requests); --add-keyed from {C.mdt(t_keyed, '%d Oct %H:%M:%S')} "
          f"({len(versions[1][1]):,}; byte-identical to the 21:38 rebuild: {keyed_same}); accept-cal's file from "
          f"{C.mdt(t_cal, '%d Oct %H:%M:%S')} ({len(cal_file):,}; the current file less its recent LLM-family requests, "
          f"byte-identical to Step A's file of 15 Oct: {cal_file_same}); "
          + "; ".join(f"accept-rec{c}'s file from {C.mdt(t, '%d Oct %H:%M:%S')} ({len(rows):,})" for c, t, rows in rec_files)
          + f" (the last is data/requests/variant_phase.jsonl); speculative file {len(spec):,} requests")
    print(f"- fleet.py BUCKETS (cal, rec, pool): variants {buckets['variants']}, variants_spec {buckets['variants_spec']}")
    print(f"- record lines read: variants {sum(len(v) for v in lines['variants'].values()):,} "
          f"(of which promoted copies {sum(r['copy'] for v in lines['variants'].values() for r in v):,}), "
          f"variants_spec {sum(len(v) for v in lines['variants_spec'].values()):,}; promoted.tsv rows {len(promoted):,}")
    for grp, ids in group_ids.items():
        gg = g[g.index.isin(ids)]
        same = sum(1 for rid in ids if rid in kept and kept[rid]["ok"] and rid in gg.index
                   and C.utc(gg.at[rid, "utc"]) == kept[rid]["utc"]
                   and abs(float(gg.at[rid, "seconds"]) - float(kept[rid]["seconds"])) < 1e-6)
        print(f"- {grp} requests in the final file: {len(ids):,}; with an error-free kept record: "
              f"{sum(1 for rid in ids if rid in kept and kept[rid]['ok']):,}; kept record equal to Step C's graded row "
              f"(record utc and seconds): {same:,} of {len(gg):,} graded {grp} rows")

    # ---- runs --------------------------------------------------------------------------------
    t_read = newest_log_time()
    runs, live = [], []
    for log in sorted(LOGS.glob("*.worker.log")):
        worker = log.name[: -len(".worker.log")]
        stats = None
        for r in runs_of(log):
            if r["end"] == "done":
                continue
            r["worker"], r["host"], r["job"] = worker, C.host_of(worker), worker.split("-")[1]
            r["phase"], r["mk"], r["split"] = r["unit"].split("__")[:3]
            if r["end"] == "log stops" and (t_read - r["t1"]).total_seconds() <= LIVE_S:
                live.append(r)
                continue
            if r["end"] == "server died" and r["k"] is None:
                continue                         # a failed start: nothing was sent
            stats = server_stats(LOGS / f"{worker}.server.log") if stats is None else stats
            st = [x for x in stats if r["t0"] <= x[0] <= r["t1"] + timedelta(seconds=60)]
            r["running"], r["waiting"] = (st[-1][1], st[-1][2]) if st else (None, None)
            r["cut_lo"] = r["stop"] if r["stop"] and r["stop"] >= r["t1"] else r["t1"]
            r["cut_hi"] = r["cut_lo"] + CUT_SLACK if not r["stop"] else r["stop"]
            runs.append(r)

    entries = observation_entries()
    for r in runs:
        r["cause"], r["obs"] = cause_of(r["host"], r["job"], r["cut_lo"], entries)

    # ---- per run: candidates, lower bound, reconstruction ----------------------------------------
    for r in runs:
        phase, W = r["phase"], r["worker"]
        mem = members(phase, r["unit"], r["t0"])
        if r["helper"]:
            mem = mem[::-1]                      # a helper works from the end of the list
        todo = [rid for rid in mem if not ok_by(phase, rid, r["t0"] - timedelta(seconds=1))]
        mine = [(rid, x) for rid in mem for x in lines[phase].get(rid, [])
                if x["part"] == W and r["t0"] <= x["utc"] <= r["cut_hi"]]
        mine_ids = {rid for rid, _ in mine}
        after_k = sum(1 for _, x in mine if r["tk"] and x["utc"] > r["tk"])
        r["todo"], r["recorded"], r["records_after_reading"] = len(todo), len(mine_ids), after_k
        r["todo_groups"] = {grp for grp in LABELLED_GROUPS if any(rid in group_ids[grp] for rid in todo)}
        # candidates: open at the run's last line, and (final ids) a kept record sent after it
        cand, cand_other = [], []
        for rid in todo:
            if rid in mine_ids or ok_by(phase, rid, r["cut_lo"]):
                continue
            if rid in final_ids:
                ks = kept_start(rid)
                if ks is None or ks > r["cut_lo"]:
                    cand.append(rid)
            else:                                # a rejected rewrite (or a chunk not yet accepted)
                cand_other.append(rid)
        r["cand"], r["cand_other"] = cand, cand_other
        k = r["k"] or 0
        # at least k - after_k were lost among the candidates; at most the candidates outside a group
        # were not that group's
        r["lower"] = {grp: max(0, k - after_k - len(cand_other) - sum(1 for x in cand if x not in group_ids[grp]))
                      for grp in LABELLED_GROUPS}
        # Reconstruction: what was sent is a prefix of the to-do list. At the reading, sent = recorded
        # by then + k; each later completion frees a slot that the next request takes, so at the cut
        # sent <= every record of the run + k (fewer once the list is exhausted).
        prefix = todo[: len(mine_ids) + k]
        lost = [rid for rid in prefix if rid not in mine_ids]
        others = sum(1 for rid in mem for x in lines[phase].get(rid, [])
                     if x["part"] != W and not x["copy"] and r["t0"] <= x["utc"] <= r["cut_lo"])
        r["checks"] = dict(inside=mine_ids <= set(prefix),
                           open=all(not ok_by(phase, rid, r["cut_lo"]) for rid in lost),
                           count=k - after_k <= len(lost) <= k,
                           skipped=(r["skipped"] or 0) == 0, alone=others == 0)
        r["lost"], r["others"] = lost, others
        # a lost id of a labelled group is a re-draw only if its kept record was sent after the cut
        r["lost_by"] = {grp: [x for x in lost if x in group_ids[grp] and (kept_start(x) or datetime.min) > r["cut_lo"]]
                        for grp in LABELLED_GROUPS}
        r["dup_by"] = {grp: [x for x in lost if x in group_ids[grp] and (kept_start(x) or datetime.min) <= r["cut_lo"]]
                       for grp in LABELLED_GROUPS}

    if "--runs" in sys.argv:
        print("\n## Interrupted unit runs of the variant phases (--runs)\n")
        rows = []
        for r in sorted(runs, key=lambda r: (r["cut_lo"], r["worker"])):
            rows.append([C.mdt(r["cut_lo"], "%d Oct %H:%M:%S"), r["worker"], ("help " if r["helper"] else "") + r["unit"],
                         r["end"] + (" (TERM: stop server)" if r["stop"] else ""), r["n"], r["recorded"],
                         f"{r['k']} ({C.mdt(r['tk'], '%H:%M:%S')})" if r["k"] is not None else "-",
                         "-" if r["running"] is None else f"{r['running']}/{r['waiting']}"])
        print(C.md_table(["last line (MDT)", "worker", "unit", "ended by", "sent", "recorded", "in flight (reading)",
                          "engine run/wait"], rows, right={4, 5, 6, 7}))

    # ---- events -------------------------------------------------------------------------------
    ev = defaultdict(list)
    for r in runs:
        ev[(r["host"], r["job"], C.mdt(r["cut_lo"], "%d %H:%M")[:-1])].append(r)
    events = [dict(host=h, job=j, runs=rs, t=min(x["cut_lo"] for x in rs))
              for (h, j, _), rs in sorted(ev.items(), key=lambda kv: min(x["cut_lo"] for x in kv[1]))]
    ends = sacct_ends(events) if "--sacct" in sys.argv else {}
    print("\n## 1. Interruption events in the variant phases (host-job, 10-minute window)\n")
    print("A unit run is interrupted when its log ends other than with done/helped. `in flight` is each run's last "
          "progress reading ('k in flight'), summed; `engine running` is vLLM's last 'Running: X reqs' line at most "
          "60 s after the run's last log line (the requests being generated); the last columns count each labelled "
          "group's request ids reconstructed as in flight whose kept record was sent after the cut (section 3).\n")
    rows, tot = [], Counter()
    for e in events:
        rs = e["runs"]
        k = sum(x["k"] or 0 for x in rs)
        running = sum(x["running"] or 0 for x in rs)
        lost = {grp: sum(len(x["lost_by"][grp]) for x in rs) for grp in LABELLED_GROUPS}
        units = "; ".join(f"{'help ' if x['helper'] else ''}{x['unit'].replace('variants_spec__', 'spec ').replace('variants__', '')}: {x['k']}"
                          for x in sorted(rs, key=lambda x: x["unit"]))
        row = [C.mdt(e["t"], "%d Oct %H:%M"), f"{e['host']}-{e['job']}", GPU_OF_HOST.get(e["host"], "?"), units,
               rs[0]["cause"] + (f" [l.{rs[0]['obs']}]" if rs[0]["obs"] else ""), k, running] + [lost[grp] for grp in LABELLED_GROUPS]
        if "--sacct" in sys.argv:
            match = [s for s in ends.get((e["host"], e["job"]), []) if timedelta(0) <= s[1] - e["t"] <= timedelta(minutes=10)]
            row.append(f"{match[0][0]} {C.mdt(match[0][1], '%H:%M:%S')}" if match else "no end in 0-10 min")
            tot["sacct:" + (match[0][0] if match else "none")] += 1
            e["sacct"] = row[-1]
        e["row"] = row
        rows.append(row)
        tot["k"] += k
        tot["run"] += running
        for grp in LABELLED_GROUPS:
            tot[grp] += lost[grp]
    header = ["first cut (MDT)", "host-job", "GPU", "units (phase, cell, split, bucket): in flight",
              "cause [observations.md line]", "in flight", "engine running"] + \
        [f"{grp} ids re-drawn (reconstructed)" for grp in LABELLED_GROUPS]
    if "--sacct" in sys.argv:
        header.append("sacct: state, end (MDT)")
    right = set(range(5, 7 + len(LABELLED_GROUPS)))
    print(C.md_table(header, rows, right=right))
    print(f"\n{len(events)} events, {len(runs)} interrupted runs on {len({r['unit'] for r in runs})} units; "
          f"in flight at the cuts {tot['k']:,} (sum over runs; a request lost twice counts twice); engine running "
          f"{tot['run']:,}; ids re-drawn (reconstructed, summed over events): "
          + ", ".join(f"{grp} {tot[grp]:,}" for grp in LABELLED_GROUPS))
    if "--sacct" in sys.argv:
        print("sacct, per event:", {k[6:]: v for k, v in sorted(tot.items()) if k.startswith("sacct:")})
    print("still running when the logs were read (newest line " + C.mdt(t_read, "%d Oct %H:%M:%S") + "), not counted: " +
          "; ".join(f"{r['worker']} {r['unit']} ({r['k']} in flight)" for r in live))

    since = [e for e in events if e["t"] >= PREVIOUS_RUN]
    print(f"\n### Events after the previous response's run ({C.mdt(PREVIOUS_RUN, '%d Oct %H:%M')})\n")
    print(C.md_table(header, [e["row"] for e in since], right=right) if since else "none")
    sr = [r for e in since for r in e["runs"]]
    print(f"\n{len(since)} events, {len(sr)} interrupted runs; in flight at the cuts "
          f"{sum(r['k'] or 0 for r in sr):,}, of which by phase and split "
          f"{dict(Counter((r['phase'], r['split']) for r in sr))} (runs) / "
          f"{dict(sum((Counter({(r['phase'], r['split']): r['k'] or 0}) for r in sr), Counter()))} (in flight); "
          f"ids re-drawn: " + ", ".join(f"{grp} {sum(len(r['lost_by'][grp]) for r in sr)}" for grp in LABELLED_GROUPS))

    print("\n### By cause\n")
    by = defaultdict(Counter)
    for r in runs:
        b = by[r["cause"]]
        b["runs"] += 1
        b[r["split"]] += r["k"] or 0
        b["events"] = len({(x["host"], x["job"], C.mdt(x["cut_lo"], "%d %H:%M")[:-1]) for x in runs if x["cause"] == r["cause"]})
        for grp in LABELLED_GROUPS:
            b["ids:" + grp] += len(r["lost_by"][grp])
    print(C.md_table(["cause", "events", "runs", "in flight: cal", "rec", "pool"]
                     + [f"{grp} ids re-drawn (reconstructed)" for grp in LABELLED_GROUPS],
                     [[c, v["events"], v["runs"], v["cal"], v["rec"], v["pool"]] + [v["ids:" + grp] for grp in LABELLED_GROUPS]
                      for c, v in sorted(by.items(), key=lambda kv: -kv[1]["runs"])]))
    print("\n### By phase and split\n")
    by = defaultdict(Counter)
    for r in runs:
        by[(r["phase"], r["split"])]["runs"] += 1
        by[(r["phase"], r["split"])]["k"] += r["k"] or 0
        by[(r["phase"], r["split"])]["running"] += r["running"] or 0
    print(C.md_table(["phase", "split", "interrupted runs", "in flight at the cut", "engine running"],
                     [[p, s, v["runs"], f"{v['k']:,}", f"{v['running']:,}"]
                      for (p, s), v in sorted(by.items(), key=lambda kv: (kv[0][0], SPLITS.index(kv[0][1])))]))

    # ---- observations.md entries naming a variant unit with no interrupted run here ------------------
    named = [e for e in entries if e["t0"] >= versions[0][0] and re.search(r"variants(_spec)?__|typo-variant|__pool__b|__rec__b", e["text"])
             and re.search(r"re-drawn|gone|TERM|stopped|killed|Killed", e["text"])]
    unmatched = []
    for e in named:
        hit = [r for r in runs if e["t0"] - timedelta(minutes=20) <= r["cut_lo"] <= e["t1"] + timedelta(minutes=40)
               and (r["job"] in e["jobs"] or (r["host"] == "grn030" and "GPU 2" in e["text"]))]
        e["matched"] = bool(hit)
        if not hit:
            unmatched.append(e)
    print(f"\nobservations.md entries that name a variant unit and an interruption: {len(named)} "
          f"({sum(1 for e in named if e['t0'] >= PREVIOUS_RUN)} after {C.mdt(PREVIOUS_RUN, '%d Oct %H:%M')}); "
          f"with no interrupted run in the logs: {len(unmatched)}")
    for e in unmatched:
        nxt = [r for r in runs if r["cut_lo"] > e["t0"] and (r["host"] == "grn030" if "GPU 2" in e["text"] else r["job"] in e["jobs"])]
        note = (f"; the next such stop in the logs: {C.mdt(nxt[0]['cut_lo'], '%d Oct %H:%M')} {nxt[0]['worker']}, matched to "
                f"l.{nxt[0]['obs']}" if nxt else "")
        print(f"  l.{e['line']} ({C.mdt(e['t0'], '%d Oct %H:%M')}): {e['text'][:110]}...{note}")
    # Entries after the previous run: which interrupted run each matched, or, for a unit held with no
    # run in progress, the last line the job's worker logs wrote about that unit.
    print(f"\nEntries after {C.mdt(PREVIOUS_RUN, '%d Oct %H:%M')} that name a variant unit, and what the worker logs show:")
    for e in [e for e in named if e["t0"] >= PREVIOUS_RUN]:
        hit = [r for r in runs if e["t0"] - timedelta(minutes=20) <= r["cut_lo"] <= e["t1"] + timedelta(minutes=40)
               and r["job"] in e["jobs"]]
        if hit:
            print(f"  l.{e['line']} ({C.mdt(e['t0'], '%d Oct %H:%M')}): interrupted run(s) "
                  + "; ".join(f"{r['worker']} {r['unit']} cut {C.mdt(r['cut_lo'], '%d Oct %H:%M:%S')} ({r['k']} in flight)" for r in hit))
            continue
        units = re.findall(r"(variants(?:_spec)?__\S+?__(?:cal|rec|pool)__b\d+)", e["text"])
        for job in sorted(e["jobs"]):
            for log in sorted(LOGS.glob(f"*-{job}-*.worker.log")):
                last_unit = None
                for t, msg in log_lines(log):
                    if any(u in msg for u in units) and t <= e["t1"] + timedelta(minutes=5):
                        last_unit = (t, msg)
                if last_unit:
                    prior = [r for r in runs if r["worker"] == log.name[: -len(".worker.log")] and r["unit"] in units]
                    print(f"  l.{e['line']} ({C.mdt(e['t0'], '%d Oct %H:%M')}): no run in progress; "
                          f"{log.name[: -len('.worker.log')]}'s last line on {', '.join(units)}: "
                          f"{C.mdt(last_unit[0], '%d Oct %H:%M:%S')} \"{last_unit[1][:90]}\"; "
                          f"that run is counted at its own cut: "
                          + ("; ".join(f"{C.mdt(r['cut_lo'], '%d Oct %H:%M')} [l.{r['obs']}]" for r in prior) or "none"))
    # Jobs an entry names as lost with no interrupted run: what their worker logs show last.
    quiet = []
    for e in named:
        if not re.search(r"gone|lost|ended", e["text"]):
            continue
        # the lost jobs are named before "holding"; later ids in an entry can be new allocations
        head_text = e["text"].split("holding")[0]
        lost_jobs = set(re.findall(r"\b(\d{7,8})\b", head_text))
        for a, b in re.findall(r"\b(\d{7,8})-(\d)\b", head_text):
            lost_jobs |= {a[:-1] + str(d) for d in range(int(a[-1]), int(b) + 1)}
        for job in sorted(lost_jobs):
            if any(r["job"] == job and e["t0"] - timedelta(minutes=20) <= r["cut_lo"] <= e["t1"] + timedelta(minutes=40) for r in runs):
                continue
            last = None
            for log in LOGS.glob(f"*-{job}-*.worker.log"):
                for t, msg in log_lines(log):
                    if t <= e["t1"] + timedelta(minutes=5):
                        last = (t, log.name[: -len(".worker.log")], msg)
            if last:
                quiet.append(f"l.{e['line']} job {job}: last line of {last[1]} before the loss, "
                             f"{C.mdt(last[0], '%d Oct %H:%M:%S')}: {last[2][:70]}")
    print(f"jobs an entry names as lost with no interrupted run (nothing sent yet): {len(quiet)}")
    for q in quiet:
        print("  " + q)

    # ---- per labelled group ------------------------------------------------------------------------
    for grp in LABELLED_GROUPS:
        report_group(grp, group_ids[grp], runs, live, lines, kept, req_of, final_ids, versions, members, ok_by, t_cal,
                     kept_start)

    b = [r for r in runs if r["worker"] == "grn030-2063860-g2" and r["cut_lo"] >= t_cal and r["split"] == "cal"]
    if b:
        r = b[0]
        real = [x for x in r["lost"] if x in final_ids]
        ex = "variants|dsr1-qwen3-8b|tm2:fc29846ba06d|rephrase|c0|0"
        print(f"\n- 15 Oct 11:11 boundary ({r['worker']}, {r['unit']}): reconstructed in flight {len(r['lost'])}, "
              f"of which calibration ids of the final file {len(real)} and rejected rewrites {len(r['lost']) - len(real)}; "
              f"their kept records made by {dict(Counter(kept[x]['producer'] for x in real))} in phase "
              f"{dict(Counter(kept[x]['producer_phase'] for x in real))}; observations.md's example {ex} among them: {ex in real}")


def report_group(grp, ids, runs, live, lines, kept, req_of, final_ids, versions, members, ok_by, t_cal, kept_start) -> None:
    """Sections 2 and 3 for one labelled group: its interrupted runs with the reconstruction checks, and
    per cell how many of its kept records replaced an interrupted first attempt."""
    grp_runs = [r for r in runs if grp in r["todo_groups"]]
    print(f"\n## 2. {grp}: interrupted runs and the reconstruction checks\n")
    print(f"Runs whose to-do list at the start held a {grp} request of the final file. Checks: `inside` every record "
          "the worker wrote in the run lies in the reconstructed sent prefix; `open` no request of the reconstructed "
          "set has a record by the cut; `count` the set has between k - (records after the reading) and k members; "
          "`skipped` the reading shows 0 skipped; `alone` no other worker recorded a request of the unit during the "
          "run (no helper).\n")
    rows = []
    for r in sorted(grp_runs, key=lambda r: r["cut_lo"]):
        c = r["checks"]
        rows.append([C.mdt(r["cut_lo"], "%d Oct %H:%M"), r["worker"], ("help " if r["helper"] else "") + r["unit"],
                     r["todo"], r["recorded"], r["k"], r["records_after_reading"],
                     "-" if r["running"] is None else f"{r['running']}/{r['waiting']}",
                     sum(1 for x in r["cand"] if x in ids), sum(1 for x in r["cand"] if x not in ids), len(r["cand_other"]),
                     r["lower"][grp], len(r["lost"]), len(r["lost_by"][grp]), len(r["dup_by"][grp]),
                     "yes" if all(c.values()) else "NO: " + ",".join(k for k, v in c.items() if not v)])
    print(C.md_table(["cut (MDT)", "worker", "unit", "to-do at start", "recorded in run", "in flight (reading)",
                      "records after reading", "engine run/wait", f"candidates: {grp} ids", "candidates: other final ids",
                      "candidates: not in the final file", "lower bound", "reconstructed in flight",
                      f"of which {grp} ids re-drawn", f"{grp} ids whose kept record was sent before the cut",
                      "checks hold"], rows, right=set(range(3, 15))))
    held = Counter(k for r in grp_runs for k, v in r["checks"].items() if not v)
    print(f"\n{len(grp_runs)} runs; all checks hold in {sum(1 for r in grp_runs if all(r['checks'].values()))}; "
          f"failing checks (runs): {dict(held)}")
    if grp == CAL:
        t_final = t_cal
        for r in [r for r in live if r["split"] == "cal"]:
            # Which list did the run send? fleet.units builds a unit's list when the worker picks it; a
            # list built from the request file before accept-cal still holds the calibration ids that
            # accept-cal moved to the real phase.
            before = [(since, rows) for since, rows in versions if since < t_final][-1][0]
            open_before = [x for x in members(r["phase"], r["unit"], before) if not ok_by(r["phase"], x, r["t0"])]
            open_after = [x for x in members(r["phase"], r["unit"], r["t0"]) if not ok_by(r["phase"], x, r["t0"])]
            recs = [(x_rid, x) for x_rid, xs in lines[r["phase"]].items() for x in xs
                    if x["part"] == r["worker"] and x["utc"] >= r["t0"] and x_rid in set(open_before)]
            dups = [x_rid for x_rid, x in recs if x_rid in ids]
            print(f"\nstill running, not counted: {r['worker']} {r['unit']} sent {r['n']} at {C.mdt(r['t0'], '%d Oct %H:%M:%S')}. "
                  f"Open requests of the unit at that time, by the list built from the file before accept-cal: "
                  f"{len(open_before)} ({sum(1 for x in open_before if x in ids)} calibration ids of the final file, "
                  f"{sum(1 for x in open_before if x not in final_ids)} rejected rewrites); by accept-cal's file: {len(open_after)}. "
                  f"Its records so far: {len(recs)}, of which {len(dups)} calibration ids of the final file, kept from the "
                  f"real phase ({dict(Counter(kept[x]['producer'] for x in dups))}): duplicate draws that are never kept")

    # ---- per cell -------------------------------------------------------------------------------
    redrawn = defaultdict(list)                 # id -> cuts that lost a first attempt
    for r in grp_runs:
        for rid in r["lost_by"][grp]:
            redrawn[rid].append(r["cut_lo"])
    upper = {rid for r in grp_runs for rid in r["cand"] if rid in ids}
    by_unit = defaultdict(list)
    for r in grp_runs:
        by_unit[r["unit"]].append(r)
    lower_unit = {u: best_disjoint(rs, grp) for u, rs in by_unit.items()}

    def gen_bounds(rs):
        """Of the re-drawn ids of these runs, how many first draws were being generated at a cut: a run
        had at least |ids| - Waiting of them running (every request in a worker's engine is its own) and
        at most min(|ids|, Running). An id cut twice must not count twice, so the lower bound takes the
        best run per unit and the upper bound is capped at the distinct ids."""
        lo_unit, hi = defaultdict(int), 0
        for r in rs:
            n = len(r["lost_by"][grp])
            if r["running"] is None:
                hi += n
            else:
                lo_unit[r["unit"]] = max(lo_unit[r["unit"]], max(0, n - r["waiting"]))
                hi += min(n, r["running"])
        return sum(lo_unit.values()), min(hi, len({x for r in rs for x in r["lost_by"][grp]}))

    # exact evidence in the parts: error lines, and finished draws other than the kept one
    err_ids, earlier_ok, later_ok = set(), set(), set()
    for rid in ids:
        k = kept[rid]
        rows_all = [x for p in PHASES for x in lines[p].get(rid, []) if not x["copy"]]
        if any(not x["ok"] for x in rows_all):
            err_ids.add(rid)
        for x in rows_all:
            if x["ok"] and (x["producer"], x["utc"]) != (k["producer"], k["utc"]):
                (earlier_ok if x["utc"] <= k["utc"] else later_ok).add(rid)

    print(f"\n## 3. {grp} request ids whose kept record replaced an interrupted attempt\n")
    rows, tot = [], Counter()
    for mk in CELLS:
        mids = {rid for rid in ids if req_of[rid]["model_key"] == mk}
        rs = [r for r in grp_runs if r["mk"] == mk]
        rec = {rid for rid in redrawn if rid in mids}
        glo, ghi = gen_bounds(rs)
        v = dict(req=len(mids), err=len(err_ids & mids), earlier=len(earlier_ok & mids), later=len(later_ok & mids),
                 runs=len(rs), k=sum(r["k"] or 0 for r in rs),
                 lo=sum(v for u, v in lower_unit.items() if u.split("__")[1] == mk), rec=len(rec),
                 up=len(upper & mids), glo=glo, ghi=ghi,
                 pairs=len({req_of[x]["problem_id"] for x in rec}), allpairs=len({req_of[x]["problem_id"] for x in mids}))
        tot.update(v)
        rows.append([mk, f"{v['req']:,}", v["err"], v["earlier"], v["runs"], v["k"], v["lo"], v["rec"], v["up"],
                     f"{v['glo']}-{v['ghi']}", f"{v['pairs']} of {v['allpairs']}"])
    rows.append(["total", f"{tot['req']:,}", tot["err"], tot["earlier"], tot["runs"], f"{tot['k']:,}", tot["lo"], tot["rec"],
                 tot["up"], f"{tot['glo']}-{tot['ghi']}", f"{tot['pairs']} of {tot['allpairs']}"])
    print(C.md_table(["model_key", f"{grp} requests (all with a kept record)", "with an error line (exact)",
                      "with an earlier finished draw not kept (exact)", "interrupted runs on its units",
                      "in flight at those cuts (sum)", "re-drawn: lower bound", "re-drawn: reconstructed",
                      "re-drawn: upper bound (timing only)", "of the reconstructed: first draw being generated at the cut",
                      "pairs (problem, cell) with a re-drawn sample"], rows))

    fam = Counter("typos" if req_of[x]["family"] == "typos" else "LLM families" for x in redrawn)
    made = Counter(("promoted from variants_spec" if kept[x]["copy"] else "variants") for x in redrawn)
    lo_k, hi_k = gen_bounds([r for r in grp_runs if r["recorded"] > 0])
    cuts = Counter(len(v) for v in redrawn.values())
    print(f"\n- reconstructed re-drawn {grp} ids: {len(redrawn)} of {len(ids):,} "
          f"({len(redrawn) / len(ids):.1%}); interrupted more than once: {sum(1 for v in redrawn.values() if len(v) > 1)} "
          f"(ids by number of cuts: {dict(sorted(cuts.items()))}; cuts summed over ids: "
          f"{sum(len(v) for v in redrawn.values())}); by family {dict(fam)}; kept record made in {dict(made)}")
    # Re-draws come in contiguous blocks of the request file (sorted by problem), so they gather on a
    # few (problem, cell) pairs: the share of each touched pair's variant samples.
    share = []
    for mk in CELLS:
        per = Counter(req_of[x]["problem_id"] for x in redrawn if req_of[x]["model_key"] == mk)
        size = Counter(req_of[x]["problem_id"] for x in ids if req_of[x]["model_key"] == mk)
        share += [(mk, pid, n, size[pid]) for pid, n in per.items()]
    share.sort(key=lambda t: -t[2] / t[3])
    if share:
        print(f"- touched pairs: {len(share)}; re-drawn share of the pair's {grp} variant samples: "
              f"max {share[0][2]}/{share[0][3]} ({share[0][0]}, {share[0][1]}), "
              f"pairs with at least half re-drawn {sum(1 for t in share if 2 * t[2] >= t[3])}, "
              f"at least a quarter {sum(1 for t in share if 4 * t[2] >= t[3])}; per pair (cell, problem, re-drawn/samples): "
              + ", ".join(f"{t[0]} {t[1]} {t[2]}/{t[3]}" for t in share))
    else:
        print("- touched pairs: 0")
    print(f"- first draw being generated at the cut, in runs that had recorded other draws of the unit (the "
          f"'re-roll if long' case): {lo_k}-{hi_k}; the rest of the re-drawn ids were queued in the engine "
          f"(no token generated: no selection) or in runs that recorded nothing")
    print(f"- reconstructed in flight but kept record sent before the cut (a later duplicate, not an earlier "
          f"attempt): {sum(len(r['dup_by'][grp]) for r in grp_runs)}")
    print(f"- {grp} ids with a finished draw after the kept one (a later duplicate, never kept): "
          f"{len(later_ok)}; producers: {dict(Counter(x['producer'] for rid in later_ok for p in PHASES for x in lines[p].get(rid, []) if x['ok'] and not x['copy'] and x['utc'] > kept[rid]['utc']))}")
    errs = Counter((p, SPLITS[int(req_of[rid]['priority'])] if rid in req_of else "?", ok_by(p, rid, datetime.max))
                   for p in PHASES for rid, xs in lines[p].items() for x in xs if not x["ok"] and not x["copy"])
    print(f"- error lines in all variant-phase parts: {sum(errs.values())} "
          f"(phase, split, has an error-free record too: count) {dict(errs)}")


if __name__ == "__main__":
    main()
