"""Response 3 (partial): the numbers it quotes about Steps A-C, read from what the run left.

CPU only, the repository's .venv, any working directory. It changes nothing in the repository: the
one section that re-runs a pipeline.py command (`stepb`) writes into a temporary directory, compares
and removes it, and no bytecode is written (sys.dont_write_bytecode). Sources, all on the runner's
machine:

  data/fleet/parts/<phase>/<model_key>/*.jsonl   every record line a worker wrote, errors included
                                                 (records are written with `text` last, so every
                                                 section but `answers` cuts it before parsing)
  data/fleet/ids/<phase>/<model_key>/*.tsv       the runner's id sidecars (max_tokens per request)
  data/requests/<phase>.jsonl                    the request files: expected counts
  data/inputs/problems.jsonl                     the problems (stepb: splits, chunks and parts)
  data/fleet/giants/*.done                       the step markers (errors)
  data/fleet/logs/grn030-2063860-giants.log      the giants' steps, sends and results (MDT)
  data/fleet/logs/grn030-2063860-giants-<model_key>.server.log
                                                 every vLLM launch; header lines in UTC, vLLM's own
                                                 lines in MDT
  data/fleet/giants/kvtest/*.json                the fp8 KV cache references and checks
  data/derived/, data/records/                   Step B's outputs and the merged records
  data/fleet/invalid/glm_oom_10121934/           the files set aside after the 12 Oct incident
  Response_for_experiments/response_1/code/giants.py
                                                 imported read-only (giants_module) for part_of:
                                                 DeepSeek's recent parts h, h2 and r as the installed
                                                 programme cuts them (STEPS_VERSION 4 added h2)
  scripts/pipeline.py                            imported read-only (giants_module; stepb: its solve
                                                 rule, and Step B's command re-run; answers: its
                                                 reply readers)

    .venv/bin/python Response_for_experiments/response_3/code/steps.py [section ...]

Sections: records, errors, runs, launches, kv, stepb, answers (default: all). Times are MDT (UTC-6).
`answers` is the only one that reads reply texts, and it only counts them.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # `stepb` and `answers` import pipeline: no scripts/__pycache__ either

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
FLEET = DATA / "fleet"
LOGS = FLEET / "logs"
GIANTS_LOG = LOGS / "grn030-2063860-giants.log"
MODELS = ("panel-qwen", "panel-deepseek", "panel-glm", "generator")
PHASES = ("smoke", "panel_originals", "generation", "panel_variants")
SPLIT = {0: "cal", 1: "rec", 2: "pool"}
MDT = timezone(timedelta(hours=-6))       # October 2026, before the change to MST on 1 Nov
YEAR = 2026
STEP_MODEL = {"qwen": "panel-qwen", "deepseek": "panel-deepseek", "glm": "panel-glm", "generation": "generator"}
INVALID = FLEET / "invalid" / "glm_oom_10121934"


def mdt(ts: datetime | None) -> str:
    return "-" if ts is None else ts.astimezone(MDT).strftime("%d %b %H:%M:%S")


def utc(s: str) -> datetime:
    return datetime.fromisoformat(s)


def local(month_day: str, hms: str) -> datetime:
    """A 'MM-DD HH:MM:SS' stamp of the giants log or of vLLM's own lines (both MDT)."""
    return datetime.strptime(f"{YEAR}-{month_day} {hms}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=MDT)


def table(head: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


# ---------------------------------------------------------------------------------------------
# records
# ---------------------------------------------------------------------------------------------

def read_parts(phase: str, model: str) -> list[dict]:
    """Every line of every part file, in file order, without its text."""
    out = []
    for part in sorted((FLEET / "parts" / phase / model).glob("*.jsonl")):
        with open(part, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                cut = line.rfind(', "text": ')
                r = json.loads(line[:cut] + "}" if cut > 0 else line)
                r.pop("text", None)
                r["_worker"] = part.stem
                out.append(r)
    return out


# Step B wrote today's panel_variants.jsonl at 13 Oct 09:35:38-51; the one before is the set-aside 12 Oct file
STEP_B = datetime(2026, 10, 13, 9, 35, 38, tzinfo=MDT)


def requests(phase: str, when: datetime | None = None) -> dict[str, dict]:
    """request_id -> (model_key, priority, problem_id, item_id) of a request file (as it was at `when`)."""
    out = {}
    path = DATA / "requests" / f"{phase}.jsonl"
    if phase == "panel_variants" and when is not None and when < STEP_B:
        path = INVALID / "panel_variants.jsonl"
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                out[r["request_id"]] = dict(model_key=r["model_key"], priority=int(r["priority"]),
                                            problem_id=r["problem_id"], item_id=r["item_id"])
    return out


_ALL: dict = {}


def all_records() -> dict[tuple[str, str], list[dict]]:
    if not _ALL:
        for phase in PHASES:
            for model in MODELS:
                lines = read_parts(phase, model)
                if lines:
                    _ALL[(phase, model)] = lines
    return _ALL


def kept(lines: list[dict]) -> dict[str, dict]:
    """pipeline.load_records' rule: per request_id the last error-free line, else the last line."""
    out = {}
    for r in lines:
        if r["request_id"] not in out or not r.get("error"):
            out[r["request_id"]] = r
    return out


def section_records() -> None:
    print("## Records per phase, model and split (data/fleet/parts; the kept record is pipeline.load_records')\n")
    req = {phase: requests(phase) for phase in PHASES}
    rows, kv_rows = [], []
    for (phase, model), lines in all_records().items():
        keep = kept(lines)
        wanted = {rid: q for rid, q in req[phase].items() if q["model_key"] == model}
        for pr in sorted({q["priority"] for q in wanted.values()} | {int(r["priority"]) for r in lines}):
            w = {rid for rid, q in wanted.items() if q["priority"] == pr}
            ls = [r for r in lines if int(r["priority"]) == pr]
            k = {rid: r for rid, r in keep.items() if int(r["priority"]) == pr}
            ok = {rid: r for rid, r in k.items() if not r.get("error")}
            extra = sorted(set(ok) - w)
            t = [utc(r["utc"]) for r in ok.values()]
            fin = Counter(r["finish_reason"] for r in ok.values())
            dup = sum(1 for c in Counter(r["request_id"] for r in ls if not r.get("error")).values() if c > 1)
            rows.append([phase, model, SPLIT[pr], len(w), len(ls), sum(1 for r in ls if r.get("error")),
                         len(set(ok) & w), len(w - set(ok)), len(extra), dup,
                         f"{fin.get('stop', 0)} / {fin.get('length', 0)}",
                         f"{sum(r['completion_tokens'] for r in ok.values()):,}",
                         mdt(min(t)) if t else "-", mdt(max(t)) if t else "-"])
            kv = Counter(r.get("kv_cache_dtype", "(no field)") for r in ok.values())
            kv_all = Counter(r.get("kv_cache_dtype", "(no field)") for r in ls)
            kv_rows.append([phase, model, SPLIT[pr], len(ok), kv.get("fp8", 0), kv.get("auto", 0),
                            kv.get("(no field)", 0), ", ".join(f"{a}: {b}" for a, b in sorted(kv_all.items()))])
    print(table(["phase", "model_key", "split", "requests in file", "record lines", "error lines",
                 "requests with an error-free record", "requests without one", "error-free ids not in the file",
                 "ids with 2+ error-free lines", "finish stop / length", "completion tokens", "first", "last"], rows))
    print("\n## kv_cache_dtype of the error-free kept records (giants.py writes the field for the fp8 models' "
          "steps since db82394; a record without it was made before)\n")
    print(table(["phase", "model_key", "split", "kept error-free", "fp8", "auto", "no field", "every line (errors too)"],
                kv_rows))
    print("\n## engine field of every line, and max_tokens from the runner's id sidecars (data/fleet/ids)\n")
    rows = []
    for (phase, model), lines in all_records().items():
        mt = Counter()
        for side in sorted((FLEET / "ids" / phase / model).glob("*.tsv")):
            with open(side, encoding="utf-8") as fh:
                for line in fh:
                    f = line.rstrip("\n").split("\t")
                    if len(f) >= 3:
                        mt[f[2]] += 1
        rows.append([phase, model, dict(Counter(r.get("engine") for r in lines)), dict(mt)])
    print(table(["phase", "model_key", "engine (lines)", "max_tokens (sidecar lines)"], rows))
    print()


def section_errors() -> None:
    print("## Error lines: when, and whether each request has a later error-free line\n")
    rows = []
    for (phase, model), lines in all_records().items():
        errs = [r for r in lines if r.get("error")]
        if not errs:
            continue
        good = defaultdict(list)
        for r in lines:
            if not r.get("error"):
                good[r["request_id"]].append(utc(r["utc"]))
        by_min = defaultdict(list)
        for r in errs:
            by_min[utc(r["utc"]).astimezone(MDT).strftime("%d %b %H:%M")].append(r)
        for minute, rs in sorted(by_min.items()):
            later = sum(1 for r in rs if any(t > utc(r["utc"]) for t in good.get(r["request_id"], [])))
            msgs = Counter(str(r["error"])[:90] for r in rs).most_common(2)
            # every kind, by the exception's class name (the text before its first parenthesis)
            kinds = Counter(str(r["error"]).split("(", 1)[0] for r in rs).most_common()
            rows.append([phase, model, minute, len(rs), len({r["request_id"] for r in rs}), later,
                         Counter(SPLIT[int(r["priority"])] for r in rs).most_common(),
                         sum(1 for r in rs if r.get("completion_tokens")), ", ".join(f"{k} {n}" for k, n in kinds),
                         "; ".join(f"{m} (x{c})" for m, c in msgs)])
    print(table(["phase", "model_key", "minute", "error lines", "distinct ids", "with a later error-free line",
                 "split", "with completion_tokens > 0", "error kinds (exception class: lines)",
                 "the two commonest errors (first 90 chars)"], rows))
    print("\n## Set aside after the 12 Oct 18:40 incident (data/fleet/invalid/glm_oom_10121934)\n")
    rows = []
    for f in sorted(p for p in INVALID.rglob("*") if p.is_file()):
        twin = INVALID / f.name if f.parent != INVALID else INVALID / "live_copies_moved_10130051" / f.name
        same = "-" if not twin.exists() or twin == f else ("identical" if twin.read_bytes() == f.read_bytes() else "differs")
        info = ""
        if f.suffix == ".done":
            info = f.read_text().strip()
        elif f.name == "keys.json":
            info = f"{len(json.loads(f.read_text()))} keys"
        rows.append([f.relative_to(DATA.parent).as_posix(), f.stat().st_size,
                     hashlib.sha256(f.read_bytes()).hexdigest(), mdt(datetime.fromtimestamp(f.stat().st_mtime, timezone.utc)),
                     same, info])
    print(table(["file", "bytes", "sha256", "modified", "against its twin", "content"], rows))
    print("\nStep markers now (data/fleet/giants/*.done: UTC time, seconds in the process that finished it, node):\n")
    for f in sorted((FLEET / "giants").glob("*.done")):
        print(f"- {f.name}: {f.read_text().strip()}")
    # the 12 Oct request file that the incident built, against today's
    old = INVALID / "panel_variants.jsonl"
    if old.exists():
        now = requests("panel_variants")
        old_ids = {}
        with open(old, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    r = json.loads(line)
                    old_ids[r["request_id"]] = (r["model_key"], int(r["priority"]))
        print(f"\nThe 12 Oct panel_variants.jsonl (set aside): {len(old_ids)} requests, "
              f"{Counter(old_ids.values())}; in today's file: {sum(1 for i in old_ids if i in now)}; "
              f"today's file: {len(now)} requests")
    print()


# ---------------------------------------------------------------------------------------------
# the giants' log: runs of a step's phase
# ---------------------------------------------------------------------------------------------

LINE = re.compile(r"^\[(\d\d-\d\d) (\d\d:\d\d:\d\d)\] (.*)$")
SEND = re.compile(r"^(\S+)/(\S+): sending (\d+) requests")
RESULT = re.compile(r"^(\S+)/(\S+): (\{'sent'.*\})$")
PROGRESS = re.compile(r"^(\S+)/(\S+): (\d+)/(\d+) done, (\d+) tok/s, (\d+) errors")
START = re.compile(r"^start server (\S+) tp=(\d+)(?: pp=(\d+))? len=(\d+) port=(\d+) gpus=(\S+)")


def giants_events() -> list[tuple[datetime, str]]:
    out = []
    with open(GIANTS_LOG, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = LINE.match(line.rstrip("\n"))
            if m:
                out.append((local(m.group(1), m.group(2)), m.group(3)))
    return out


def model_of(step: str) -> str:
    return next(v for k, v in STEP_MODEL.items() if k in step)


def runs() -> list[dict]:
    """One run per `sending N requests` line: until its result line, or until the programme
    restarts or moves to another step first (an interruption)."""
    ev = giants_events()
    out = []
    for i, (t, msg) in enumerate(ev):
        m = SEND.match(msg)
        if not m:
            continue
        step, phase, n = m.group(1), m.group(2), int(m.group(3))
        run = dict(step=step, phase=phase, model=model_of(step), sent_at=t, n=n, end=None, how="open",
                   result=None, last_progress=None, server=None)
        for t2, msg2 in reversed(ev[:i]):
            s = START.match(msg2)
            if s:
                run["server"] = dict(port=int(s.group(5)), tp=int(s.group(2)), pp=int(s.group(3) or 1), gpus=s.group(6))
                break
        for t2, msg2 in ev[i + 1:]:
            r = RESULT.match(msg2)
            if r and r.group(1) == step and r.group(2) == phase:
                run.update(end=t2, how="result", result=r.group(3))
                break
            if msg2.startswith("=== step") or msg2.startswith("giants: "):
                # a giants.py from before leases logs no `giants:` line at its start, only `=== step <its step>`
                again = msg2.startswith("giants: ") or msg2 == f"=== step {step}"
                run.update(end=t2, how="restart" if again else "next step")
                break
            p = PROGRESS.match(msg2)
            if p and p.group(1) == step and p.group(2) == phase:
                run["last_progress"] = (t2, int(p.group(3)), int(p.group(4)), int(p.group(5)))
        out.append(run)
    return out


def section_runs() -> None:
    print("## Runs (giants log): each `sending` line to its result line or the cut\n")
    launches = {m: server_launches(m) for m in MODELS}
    rows = []
    for run in runs():
        lines = all_records().get((run["phase"], run["model"]), [])
        end = run["end"] or datetime.now(MDT)
        inside = [r for r in lines if run["sent_at"] < utc(r["utc"]) <= end + timedelta(seconds=1)]
        ok = [r for r in inside if not r.get("error")]
        toks = sum(r["completion_tokens"] for r in ok)
        secs = (end - run["sent_at"]).total_seconds()
        la = next((x for x in launches[run["model"]] if run["server"] and x["port"] == run["server"]["port"]), None)
        place = "-"
        if run["server"]:
            s = run["server"]
            place = f"tp{s['tp']} pp{s['pp']} gpus {s['gpus']}"
            if la:
                place += f"; mem {la['mem']}, seqs {la['seqs']}" + (f", chunk {la['chunk']}" if la["chunk"] else "") \
                    + (f", kv {la['kv']}" if la["kv"] else "") + (f", KV {la['kv_tokens']:,} tok" if la["kv_tokens"] else "")
        cut = ""
        if run["how"] != "result":
            # what the run sent: every request of the step without an error-free line yet (all splits before the
            # pool was deferred, calibration and recent after), and of those, what had none at the cut
            first_ok = {}
            for r in lines:
                if not r.get("error"):
                    t = utc(r["utc"])
                    first_ok[r["request_id"]] = min(t, first_ok.get(r["request_id"], t))
            mine = {rid: q for rid, q in requests(run["phase"], run["sent_at"]).items() if q["model_key"] == run["model"]}
            todo = {rid: q for rid, q in mine.items() if not first_ok.get(rid) or first_ok[rid] > run["sent_at"]}
            for keep in (lambda q: q["priority"] <= 1, lambda q: q["priority"] == 0):   # pool deferred; a pv-cal step
                if len(todo) != run["n"]:
                    todo = {rid: q for rid, q in todo.items() if keep(q)}
            word = "open now" if run["how"] == "open" else "open at the cut"
            if len(todo) == run["n"]:
                left = Counter(SPLIT[q["priority"]] for rid, q in todo.items() if not first_ok.get(rid) or first_ok[rid] > end)
                cut = f"{word}: " + ", ".join(f"{k} {v}" for k, v in sorted(left.items())) + "; "
            else:
                cut = f"{word}: ?; "
        if run["how"] != "result" and la:
            # the last reading inside the run with anything in the engine: a stopped server logs 0/0
            busy = [s for s in la["stats"] if run["sent_at"] <= s[0] <= end and s[2] + s[3] > 0]
            cut += f"vLLM {mdt(busy[-1][0])}: Running {busy[-1][2]}, Waiting {busy[-1][3]}" if busy \
                else "no busy vLLM reading in the run"
        rows.append([run["step"], run["phase"], mdt(run["sent_at"]), mdt(run["end"]), run["how"], run["n"],
                     run["result"] or (f"{run['last_progress'][1]}/{run['last_progress'][2]} at {mdt(run['last_progress'][0])}"
                                       if run["last_progress"] else "-"),
                     len(ok), len(inside) - len(ok), f"{toks:,}", f"{toks / secs:.0f}" if secs > 0 else "-", place, cut])
    print(table(["step", "phase", "sent", "ended", "how", "requests sent", "result / last progress",
                 "error-free lines in the run", "error lines in the run", "completion tokens", "tok/s (records)",
                 "placement", "at the cut"], rows))
    print()


# ---------------------------------------------------------------------------------------------
# vLLM server logs
# ---------------------------------------------------------------------------------------------

HEADER = re.compile(r"^=== (\S+) (.*)$")
VTIME = re.compile(r"(?:INFO|WARNING|ERROR) (\d\d-\d\d) (\d\d:\d\d:\d\d)")
STATS = re.compile(r"Avg generation throughput: ([\d.]+) tokens/s, Running: (\d+) reqs, Waiting: (\d+) reqs, "
                   r"(?:Deferred: \d+ reqs, )?GPU KV cache usage: ([\d.]+)%")
KV = re.compile(r"GPU KV cache size: ([\d,]+) tokens")
UNEVEN = re.compile(r"Hidden layers were unevenly partitioned: (\[[\d,]+\])")
LOADED = re.compile(r"\(Worker_PP(\d+)[^)]*\).*Model loading took ([\d.]+) GiB")
ENGINE_KV = re.compile(r"kv_cache_dtype=(\w+)")
FATAL = re.compile(r"OutOfMemoryError|CUDA out of memory|WorkerProc hit an exception|EngineCore failed to start"
                   r"|EngineDeadError|Watchdog caught collective operation timeout")
EXC = re.compile(r"\] ((?:torch\.)?\w*(?:Error|Exception)\b: .*)$")
# torch's allocator, before it raises (or recovers): "[rank5]:[W1012 18:40:12.88 CUDACachingAllocator.cpp:3933]
# memory allocation failed with OOM on device 5 while trying to allocate N bytes (free: F, total: T)"
ALLOC_OOM = re.compile(r"^\[rank(\d+)\]:\[W(\d\d)(\d\d) (\d\d:\d\d:\d\d)\.\d+ CUDACachingAllocator.*"
                       r"OOM on device (\d+) while trying to allocate (\d+) bytes \(free: (\d+)")


def flag(cmd: str, name: str) -> str | None:
    m = re.search(rf"--{name}(?:\s+(\S+))?", cmd)
    if not m:
        return None
    return m.group(1) if m.group(1) and not m.group(1).startswith("--") else "on"


_LAUNCHES: dict = {}


def server_launches(model: str) -> list[dict]:
    if model in _LAUNCHES:
        return _LAUNCHES[model]
    path = LOGS / f"grn030-2063860-giants-{model}.server.log"
    out = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            h = HEADER.match(line)
            if h and " serve " in h.group(2):
                cmd = h.group(2)
                out.append(dict(start=utc(h.group(1)), port=int(flag(cmd, "port")), tp=flag(cmd, "tensor-parallel-size"),
                                pp=flag(cmd, "pipeline-parallel-size") or "1", mem=flag(cmd, "gpu-memory-utilization"),
                                seqs=flag(cmd, "max-num-seqs"), chunk=flag(cmd, "max-num-batched-tokens"),
                                kv=flag(cmd, "kv-cache-dtype"), eager=flag(cmd, "enforce-eager"),
                                profiler="--profiler-config" in cmd, kv_tokens=None, uneven=None, stage_gib={},
                                engine_kv=None, quant=None, dtype=None, ready=False, fatal=[], exc=[], stats=[],
                                graphs_off=False, attn=None, kv_format=None, alloc_oom=[]))
                continue
            if not out:
                continue
            la = out[-1]
            if "Application startup complete" in line:
                la["ready"] = True
            if "CUDA graph memory profiling is disabled" in line:     # set in the environment, not the launch line
                la["graphs_off"] = True
            m = ALLOC_OOM.match(line)
            if m:
                la["alloc_oom"].append((local(f"{m.group(2)}-{m.group(3)}", m.group(4)), int(m.group(1)), int(m.group(5)),
                                        int(m.group(6)), int(m.group(7))))
            m = re.search(r"Using (\w+) attention backend", line)
            if m and la["attn"] is None:
                la["attn"] = m.group(1)
            m = re.search(r"Using (\w+) KV cache format", line)
            if m and la["kv_format"] is None:
                la["kv_format"] = m.group(1)
            m = KV.search(line)
            if m:
                la["kv_tokens"] = int(m.group(1).replace(",", ""))
            m = UNEVEN.search(line)
            if m and not la["uneven"]:
                la["uneven"] = m.group(1)
            m = LOADED.search(line)
            if m:
                la["stage_gib"][int(m.group(1))] = float(m.group(2))
            if "Initializing a V1 LLM engine" in line and la["engine_kv"] is None:
                m = ENGINE_KV.search(line)
                la["engine_kv"] = m.group(1) if m else None
                m = re.search(r"quantization=(\w+)", line)
                la["quant"] = m.group(1) if m else None
                m = re.search(r"dtype=torch\.(\w+)", line)
                la["dtype"] = m.group(1) if m else None
            t = VTIME.search(line)
            m = STATS.search(line)
            if m and t:
                la["stats"].append((local(t.group(1), t.group(2)), float(m.group(1)), int(m.group(2)), int(m.group(3)),
                                    float(m.group(4))))
            m = FATAL.search(line)
            if m:
                when = mdt(local(t.group(1), t.group(2))) if t else ""
                if not la["fatal"] or la["fatal"][-1][0] != m.group(0):
                    la["fatal"].append((m.group(0), when))
            m = EXC.search(line)
            if m and len(la["exc"]) < 3 and m.group(1)[:80] not in [e[:80] for e in la["exc"]]:
                la["exc"].append(m.group(1)[:160])
    _LAUNCHES[model] = out
    return out


def gpus_by_port() -> dict[int, str]:
    out = {}
    for t, msg in giants_events():
        s = START.match(msg)
        if s:
            out[int(s.group(5))] = s.group(6)
    return out


def section_launches() -> None:
    print("## vLLM launches (server logs; the launch line's flags, then what vLLM logged)\n")
    gp = gpus_by_port()
    for model in MODELS:
        rows = []
        for i, la in enumerate(server_launches(model)):
            run = [s for s in la["stats"] if s[2] > 0]
            stages = ", ".join(f"{la['stage_gib'][k]:g}" for k in sorted(la["stage_gib"])) if la["stage_gib"] else "-"
            rows.append([i, mdt(la["start"]), la["port"], gp.get(la["port"], "?"), f"tp{la['tp']} pp{la['pp']}", la["mem"],
                         la["seqs"], la["chunk"] or "-", la["kv"] or "-",
                         f"{la['engine_kv'] or '-'} / {la['quant'] or '-'} / {la['dtype'] or '-'} / {la['attn'] or '-'}"
                         + (f" ({la['kv_format']})" if la["kv_format"] else ""),
                         " ".join(x for x, on in (("eager", la["eager"] == "on"), ("profiler", la["profiler"]),
                                                  ("graph-estimate-off", la["graphs_off"])) if on) or "-",
                         la["uneven"] or ("none logged" if la["pp"] != "1" and la["stage_gib"] else "-"), stages,
                         f"{la['kv_tokens']:,}" if la["kv_tokens"] else "-", "yes" if la["ready"] else "no",
                         f"{mdt(run[0][0])} - {mdt(run[-1][0])}" if run else "-",
                         f"{statistics.median(s[1] for s in run):.0f}" if run else "-",
                         f"{statistics.median(s[2] for s in run):.0f} / {max(s[2] for s in run)}" if run else "-",
                         f"{statistics.median(s[3] for s in run):.0f}" if run else "-",
                         f"{max(s[4] for s in run):.1f}" if run else "-",
                         "; ".join(f"{a} {b}" for a, b in la["fatal"][:3]) or "-",
                         " / ".join(la["exc"][:2]) or "-"])
        print(f"### {model}\n")
        for i, la in enumerate(server_launches(model)):
            for t, rank, dev, want, free in la["alloc_oom"]:
                print(f"- launch {i}: allocator OOM at {mdt(t)}, rank {rank}, device {dev}: wanted {want:,} bytes "
                      f"({want / 2**30:.2f} GiB), free {free:,} ({free / 2**30:.2f} GiB)")
        print()
        print(table(["#", "launch", "port", "gpus", "parallel", "mem", "seqs", "chunk", "--kv-cache-dtype",
                     "engine kv_cache_dtype / quantization / dtype / attention", "other", "vLLM's layer split", "GiB loaded per stage", "KV cache tokens",
                     "ready", "stats window (Running > 0)", "median gen tok/s", "Running median / max",
                     "Waiting median", "max KV usage %", "fatal lines", "exceptions"], rows))
        print()


# ---------------------------------------------------------------------------------------------
# the fp8 KV cache checks
# ---------------------------------------------------------------------------------------------

def section_kv() -> None:
    print("## fp8 KV cache: references and checks (data/fleet/giants/kvtest)\n")
    d = FLEET / "giants" / "kvtest"
    rows = []
    for ref in sorted(d.glob("*_bf16_ref.json")):
        j = json.loads(ref.read_text())
        for r in j["records"]:
            rows.append([ref.name, mdt(utc(j["utc"])), j.get("placement"), f"{j.get('kv_tokens'):,}", r["request_id"],
                         r["prompt_tokens"], r["answer_tokens"], f"{r['nll']:.5f}", f"{r['nll_repeat']:.5f}",
                         f"{r['nll_repeat'] - r['nll']:+.5f}"])
    print(table(["reference", "written", "placement index", "bf16 KV tokens", "request", "prompt tokens", "answer tokens",
                 "NLL/token", "repeat", "repeat - first"], rows))
    rows = []
    for chk in sorted(d.glob("check-*.json")):
        j = json.loads(chk.read_text())
        for r in j["records"]:
            tol = j["tol_abs"] + j["tol_rel"] * r["nll_bf16"]
            rows.append([chk.name, mdt(utc(j["utc"])), j.get("model", "(panel-glm: the file predates the field)"),
                         f"{j['kv_tokens']:,}", f"{j['bf16_kv_tokens']:,}", f"{j['kv_tokens'] / j['bf16_kv_tokens']:.3f}",
                         j["min_gain"], r["request_id"], f"{r['nll_bf16']:.5f}", f"{r['nll_fp8']:.5f}",
                         f"{r['nll_fp8'] - r['nll_bf16']:+.5f}", f"{tol:.5f}", r["ok"], j["ok"]])
    print()
    print(table(["check", "run", "model", "fp8 KV tokens", "bf16 KV tokens", "ratio", "min ratio", "request",
                 "NLL bf16", "NLL fp8", "fp8 - bf16", "tolerance", "record ok", "check ok"], rows))
    print()


# ---------------------------------------------------------------------------------------------
# Step B
# ---------------------------------------------------------------------------------------------

REC_CHUNKS = 6      # giants.py's (steps versions 3 and 4)
GIANTS_PY = ROOT / "Response_for_experiments" / "response_1" / "code" / "giants.py"
_GIANTS: list = []


def giants_module():
    """giants.py as installed, imported read-only, for the functions that cut the work: chunk_of and,
    since STEPS_VERSION 4 (18 Oct), part_of with its third part "h2" (H2_PROBLEMS, H2_CHUNK). Importing
    it keeps this response's step counts in step with the programme that ran them, instead of a copy
    of its hash rule that a new version silently outdates (the v3 copy that lived here counted chunk
    4's h2 problems as part h).

    giants.py imports runner and fleet, and runner's module level reads vLLM's package metadata
    (`ENGINE = f"vllm=={importlib.metadata.version('vllm')}"`), which this .venv does not have. So for
    this one import, `runner` and `fleet` are stand-in modules holding only what giants.py's module
    level, chunk_of and part_of use: runner.read_jsonl (copied from runner.py), DATA, FLEET, MODELS,
    log, now_iso. giants.py's module level only defines constants, functions and the STEPS table;
    nothing of it runs beyond that, and sys.modules and sys.path are restored afterwards.
    gm1_calibration.py and stepc_status.py use this same loader.
    """
    if _GIANTS:
        return _GIANTS[0]
    import importlib.util
    import types

    def read_jsonl(path: Path) -> list[dict]:          # runner.read_jsonl, verbatim
        with open(path, encoding="utf-8") as handle:
            return [json.loads(line) for line in handle if line.strip()]

    path = list(sys.path)
    sys.path.insert(0, str(ROOT / "scripts"))
    import pipeline
    runner = types.ModuleType("runner")
    runner.DATA, runner.FLEET, runner.MODELS = ROOT / "data", ROOT / "data" / "fleet", pipeline.MODELS
    runner.read_jsonl, runner.log, runner.now_iso = read_jsonl, (lambda *a, **k: None), (lambda: "")
    saved = {k: sys.modules.get(k) for k in ("runner", "fleet", "giants")}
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


def chunk_map(problems: list[dict]) -> dict[str, int]:
    """giants.chunk_of: recent problems in order of sha1(problem_id), cut into REC_CHUNKS equal shares.
    Response 3's own copy; gm1_calibration.py checks it against the installed giants.chunk_of."""
    rec = sorted((p["problem_id"] for p in problems if int(p["priority"]) == 1),
                 key=lambda pid: hashlib.sha1(pid.encode()).hexdigest())
    return {pid: i * REC_CHUNKS // len(rec) + 1 for i, pid in enumerate(rec)}


def part_of(pid: str) -> str:
    """DeepSeek's recent checks by problem: h (grn030), r (an rtx node) or, for H2_PROBLEMS, h2 (either
    node). The installed giants.part_of itself, not a copy (see giants_module)."""
    return giants_module().part_of(pid)


DS_PARTS = ("h", "h2", "r")      # giants.part_of's values since STEPS_VERSION 4


def section_stepb() -> None:
    import pandas as pd
    sys.path.insert(0, str(ROOT / "scripts"))
    import pipeline as P

    problems = P.read_jsonl(P.INPUTS / "problems.jsonl")
    split_of = {p["problem_id"]: SPLIT[int(p["priority"])] for p in problems}
    keys = json.loads((DATA / "derived" / "keys.json").read_text())
    unkeyed = [p["problem_id"] for p in problems if p["answer"] is None]
    print("## Step B outputs (data/derived, data/requests; written 13 Oct 09:35)\n")
    print(f"unkeyed problems: {len(unkeyed)} ({Counter(split_of[p] for p in unkeyed)}); keys.json: {len(keys)}; "
          f"still unkeyed: {len(set(unkeyed) - set(keys))}")
    graded = pd.read_parquet(DATA / "derived" / "graded_panel_originals.parquet")
    gold = P.gold_answers()
    graded["answer"] = graded.answer.map(lambda a: None if a is None or pd.isna(a) else int(a))   # saved as text
    rows = []
    for split in ("cal", "rec", "pool"):
        pids = [p for p in sorted(set(graded.problem_id)) if split_of[p] == split]
        full = [p for p in pids if set(graded[graded.problem_id == p].model_key) == set(P.PANEL)]
        solved = [p for p in full if P.panel_confirms(graded[graded.problem_id == p], gold.get(p))]
        per_model = Counter(m for p in pids for m in set(graded[graded.problem_id == p].model_key))
        rows.append([split, sum(1 for p in problems if split_of[p["problem_id"]] == split), len(pids), dict(per_model),
                     len(full), len(solved)])
    print(table(["split", "problems", "with any panel record", "problems per panel model", "with all three",
                 "panel solves"], rows))
    # why the other calibration and recent problems are not solvable: each model's strict modal answer
    fails, why = Counter(), Counter()
    for pid, part in graded[graded.problem_id.map(split_of).isin(["cal", "rec"])].groupby("problem_id"):
        g = gold.get(pid)
        if g is None:
            fails[("no key",)] += 1
            continue
        bad = []
        for model, mp in part.groupby("model_key"):
            mode = P.modal(mp.answer.tolist())
            if mode != g:
                bad.append(model)
                why[(model, "tie" if mode == "tie" else "no answer" if mode == "none" else "another integer")] += 1
        if bad:
            fails[tuple(sorted(bad))] += 1
    print("\ncalibration and recent problems the panel does not solve, by the models whose strict modal answer "
          "is not the key:\n")
    print(table(["models", "problems"], [[", ".join(k), v] for k, v in sorted(fails.items(), key=lambda x: -x[1])]))
    print()
    print(table(["model", "modal answer", "problems"], [[*k, v] for k, v in sorted(why.items())]))
    cand = pd.read_parquet(DATA / "derived" / "candidates.parquet")
    cand["split"] = cand.problem_id.map(split_of)
    print("\ncandidates by split, family and check:\n")
    t = cand.groupby(["split", "family", "check"]).size().unstack(fill_value=0).reset_index()
    print(P.markdown(t))
    print("\ndistinct problems behind each check result: " + ", ".join(
        f"{c} {n}" for c, n in cand.groupby("check").problem_id.nunique().items()))
    print(f"candidates without a <problem> block: {int(cand.text.isna().sum())}")
    pv = requests("panel_variants")
    chunks = chunk_map(problems)
    c = Counter((q["model_key"], SPLIT[q["priority"]]) for q in pv.values())
    print("\npanel_variants.jsonl: " + ", ".join(f"{m} {s} {n}" for (m, s), n in sorted(c.items())))
    cc = Counter((chunks.get(q["problem_id"], 0), q["model_key"]) for q in pv.values() if q["priority"] == 1)
    ds = Counter((chunks.get(q["problem_id"], 0), part_of(q["problem_id"])) for q in pv.values()
                 if q["priority"] == 1 and q["model_key"] == "panel-deepseek")
    rows = [[ch, cc[(ch, "panel-glm")], cc[(ch, "panel-deepseek")], cc[(ch, "panel-qwen")]]
            + [ds[(ch, p)] for p in DS_PARTS] + [sum(1 for p, k in chunks.items() if k == ch)]
            for ch in range(1, REC_CHUNKS + 1)]
    gm = giants_module()
    print(f"\nrecent split by chunk (giants.chunk_of) and DeepSeek's parts (the installed giants.part_of: "
          f"STEPS_VERSION {gm.STEPS_VERSION}, H2_PROBLEMS {sorted(gm.H2_PROBLEMS)} in chunk {gm.H2_CHUNK}; "
          f"{GIANTS_PY.relative_to(ROOT)} sha256 {hashlib.sha256(GIANTS_PY.read_bytes()).hexdigest()[:16]}…):\n")
    print(table(["chunk", "glm", "deepseek", "qwen"] + [f"deepseek part {p}" for p in DS_PARTS] + ["problems"], rows))
    print(f"\nDeepSeek part-h2 requests outside chunk {gm.H2_CHUNK} (giants.requests_for asserts there are none): "
          f"{sum(n for (ch, p), n in ds.items() if p == 'h2' and ch != gm.H2_CHUNK)}")

    # Step B again, in a temporary directory, with the pipeline.py of this checkout
    print("\n## Step B re-run with the current scripts/pipeline.py (temporary directory; compared, then removed)\n")
    tmp = Path(tempfile.mkdtemp(prefix="stepb-"))
    try:
        # pipeline.py names its outputs relative to DATA.parent, so the whole data root moves
        P.DATA = tmp / "data"
        P.DERIVED, P.REQUESTS = P.DATA / "derived", P.DATA / "requests"
        P.REQUESTS.mkdir(parents=True)
        P.write_manifest = lambda: None        # data/manifest.json stays as it is
        import argparse
        P.cmd_panel_requests(argparse.Namespace(
            generation_records=[str(DATA / "records" / "generation" / "*.jsonl")],
            panel_records=[str(DATA / "records" / "panel_originals" / "*.jsonl")]))
        same_keys = json.loads((P.DERIVED / "keys.json").read_text()) == keys
        new_c = pd.read_parquet(P.DERIVED / "candidates.parquet")
        same_c = new_c.equals(pd.read_parquet(DATA / "derived" / "candidates.parquet"))
        same_r = (P.REQUESTS / "panel_variants.jsonl").read_bytes() == \
            (DATA / "requests" / "panel_variants.jsonl").read_bytes()
        new_g = pd.read_parquet(P.DERIVED / "graded_panel_originals.parquet")
        old_g = pd.read_parquet(DATA / "derived" / "graded_panel_originals.parquet")
        m = new_g.merge(old_g, on="request_id", suffixes=("_new", "_old"))
        # plain lists: a pandas str column turns None back into NaN, and NaN != NaN
        txt = lambda a: None if a is None or pd.isna(a) else str(a)     # noqa: E731  (answers are saved as text)
        pairs = [(model, txt(o), txt(n)) for model, o, n in zip(m.model_key_new, m.answer_old, m.answer_new)]
        changed = [x for x in pairs if x[1] != x[2]]
        kinds = Counter((model, "none" if o is None else "int", "none" if n is None else "int")
                        for model, o, n in changed)
        print(f"answers without an integer, 13 Oct / now: {sum(1 for x in pairs if x[1] is None)} / "
              f"{sum(1 for x in pairs if x[2] is None)}")
        print(f"\nkeys.json identical: {same_keys}; candidates.parquet identical: {same_c}; "
              f"panel_variants.jsonl byte-identical: {same_r}; graded answers that differ: {len(changed)} of {len(m)}")
        for (model, o, n), k in sorted(kinds.items()):
            print(f"  {model}: {o} on 13 Oct -> {n} now: {k}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print()


def section_answers() -> None:
    """Why a panel reply has no answer, with pipeline.py's own reply_content and extract_answer (texts are read
    here, and only counted)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import pipeline as P
    from answers import last_boxed
    print("## Panel replies without an integer answer (kept records; pipeline.reply_content / extract_answer)\n")
    rows = []
    for phase in ("panel_originals", "panel_variants"):
        for model in ("panel-qwen", "panel-deepseek", "panel-glm"):
            keep = {}
            for part in sorted((FLEET / "parts" / phase / model).glob("*.jsonl")):
                with open(part, encoding="utf-8") as fh:
                    for line in fh:
                        if line.strip():
                            r = json.loads(line)
                            if r["request_id"] not in keep or not r.get("error"):
                                keep[r["request_id"]] = r
            for pr in sorted({int(r["priority"]) for r in keep.values()}):
                c = Counter()
                for r in keep.values():
                    if int(r["priority"]) != pr or r.get("error"):
                        continue
                    c["kept"] += 1
                    content = P.reply_content(r["text"], P.MODELS[model]["reply"])
                    if P.extract_answer(content) is not None:
                        continue
                    if r["finish_reason"] == "length":
                        c["truncated"] += 1
                    elif "</think>" not in r["text"]:
                        c["finished without </think>"] += 1
                    elif last_boxed(content) is None:
                        c["reply without \\boxed"] += 1
                    else:
                        c["boxed, not an integer"] += 1
                rows.append([phase, model, SPLIT[pr], c["kept"],
                             sum(v for k, v in c.items() if k != "kept"), c["truncated"], c["finished without </think>"],
                             c["reply without \\boxed"], c["boxed, not an integer"]])
    print(table(["phase", "model_key", "split", "kept", "no integer answer", "truncated", "finished without </think>",
                 "reply without \\boxed", "boxed, not an integer"], rows))
    print()


SECTIONS = dict(records=section_records, errors=section_errors, runs=section_runs, launches=section_launches,
                kv=section_kv, stepb=section_stepb, answers=section_answers)

if __name__ == "__main__":
    for name in sys.argv[1:] or SECTIONS:
        SECTIONS[name]()
