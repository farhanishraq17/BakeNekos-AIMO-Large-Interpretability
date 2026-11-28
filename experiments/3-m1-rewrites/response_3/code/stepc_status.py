"""Response 3, Step C: where each panel step ran, on what hardware and KV cache, what it sent and kept,
and what interrupted it, read from what the giants programme left on the runner's machine.

Why this script: the partial draft of 14 Oct 22:57 stopped in the middle of Step C. Since then Qwen's
rewrite checks moved to another node and card type (notch366's A100s, one pipeline over a Ray cluster),
grn030's programme was restarted at the calibration boundary, DeepSeek-R1's fp8 KV cache was checked
again, accept-cal ran, and the recent split started chunk by chunk on two nodes. After accept-cal, two
more nodes came and went (a granite Ray Qwen node on RTX PRO 6000 cards, preempted; an rtx DeepSeek node,
preempted), notch366 reached its holders' walls, and accept-rec1 ran. The response states each of these
with its evidence, and every number in it must come from a script; `steps.py` reads only grn030's logs,
so this one reads every node's. Sections `chunks` (the recent split chunk by chunk, every run of every
recent step), `producers` (records by the node that made them, with its cards from Slurm and the KV cache
of the launches behind them) and `forecast` (grn030's remaining steps against its allocation's end: a
forecast, labelled so, with its inputs printed) were added for the accept-rec1 update. For the accept-rec3
update (18 Oct) it counts DeepSeek's recent parts as giants.py STEPS_VERSION 4 cuts them: chunk 4's part
h lost two problems to a new step, pv-rec4-deepseek-h2 (h 176 + h2 144 + r 584), so a step's requests
come from the installed giants.py's own part_of (steps.part_of, through steps.giants_module) rather than
from a copy of its hash rule. A run now also ends at `SERVER DIED in <step>` or at the same step's next
`sending` line (grn074 re-sent chunk 4's part r to a new server at 17:26:31). The forecast has two
scenarios: "live leases" plays giants.py's own scheduling (pick/mine, ORDER, deps, leases) forward with the
nodes alive now, each at its own measured pace; "grn030 alone" is what happens if every other node is lost.
It lists the steps a live node of another role (by its logged role) holds, and the queued holder jobs. It
only reads:

  data/fleet/giants/*.done, *.lease/, .stale-*.lease-*/   step markers, leases held now, leases taken over
  data/fleet/giants/node-*.alive, *.unrunnable-<role>     the nodes alive now, and the giants no placement
                                                          started on a role's hardware (forecast; giants.py's
                                                          state files of the same names)
  data/fleet/ray_jobs.txt                                 the Ray nodes' Slurm jobs (squeue readings)
  data/fleet/logs/<node>-<job>-giants.log                 each node's steps, sends, results (MDT)
  data/fleet/logs/<node>-<job>-giants-<model>.server.log  every vLLM launch: header in UTC, vLLM's lines in MDT
  data/fleet/parts/<phase>/<model_key>/<worker>.jsonl     every record line (text cut before parsing); the
                                                          file name names the worker that produced it
  data/fleet/ids/<phase>/<model_key>/<worker>.tsv         the runner's id sidecars (written per completion)
  data/requests/panel_variants.jsonl, data/inputs/problems.jsonl
  data/fleet/giants/kvtest/*.json                         fp8 KV references and checks
  data/fleet/observations.md                              the runner's dated notes (quoted by line number)
  Response_for_experiments/response_1/code/giants.py      its DEFERRED set and git history (as text), and
                                                          its part_of, imported read-only with stand-in
                                                          runner/fleet modules (steps.giants_module)
  $AIMO_LOGS/relaunch26.log and $AIMO_LOGS/giants_versions/ (optional, outside the repository: the
  relaunch log, and the giants.py files the runner set aside or installed, matched to git by content);
  live, read-only `squeue` and `sacct` readings of the jobs' cards and times (optional)

It never reads reply texts or official labels, and it writes nothing: it sets sys.dont_write_bytecode
before importing steps.py, so not even code/__pycache__/ is written. Its subprocesses (`git log`,
`git show`, `squeue`, `sacct`) only read.

    .venv/bin/python Response_for_experiments/response_3/code/stepc_status.py \
        [steps qwen interruptions recent chunks producers forecast]

Times are MDT (UTC-6). Running steps are a snapshot: the script prints when it read them.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # importing steps.py must not write code/__pycache__/
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import steps as S  # noqa: E402  (Response 3's own readers: the same clock, kept-record rule and chunking)

DATA = ROOT / "data"
FLEET = DATA / "fleet"
LOGS = FLEET / "logs"
STATE = FLEET / "giants"
GIANTS_PY = ROOT / "Response_for_experiments" / "response_1" / "code" / "giants.py"
AIMO_LOGS = Path(os.environ.get("AIMO_LOGS", "/scratch/general/vast/u1592009/aimo_logs"))
MDT = S.MDT
DRAFT = datetime(2026, 10, 14, 22, 57, tzinfo=MDT)      # collect.py 3's merge behind the 14 Oct draft
ACCEPT_CAL = datetime(2026, 10, 15, 11, 11, 10, tzinfo=MDT)   # accept-cal.done: the 15 Oct update's boundary
NOW = datetime.now(MDT)
# giants.py's LEASE_STALE_S: a step lease without a heartbeat this long belongs to a dead node. A live
# giants.py also logs a progress line every minute while it runs a step, so a log silent this long with a
# run open has lost its process (the node's job ended, or the runner stopped it).
STALE = timedelta(minutes=30)
# The Slurm jobs behind each Ray node, head first (the head runs giants.py and names the worker):
# observations.md, 14 Oct 23:28-23:33 (notch366, l.134-135) and 15 Oct 17:42-17:55 (granite, l.150).
RAY_MEMBERS = {"notch366-16280812": ["16280812", "16252725", "16252881", "16253090", "16253188", "16256359", "16264413"],
               "grn073-2167413": ["2167413", "2174611", "2174750"]}
# The 16 Oct 08:45-09:52 DeepSeek-over-two-RTX-nodes feasibility test (observations.md l.157): its jobs
FEASIBILITY_JOBS = ("2063875", "2176481")
# An 8x RTX PRO 6000 job queued as the rtx node's replacement (observations.md l.165; it started on 18 Oct at
# 17:15 as the rtx node grn074, l.189)
PENDING_RTX = ("2180246",)
# Holder jobs the orchestrating session queued on 18 Oct for the giants after grn030 (data/fleet/RUNNER_STATUS.md,
# 03:35: 2186404 aimo-glm-h200, 2186405 aimo-ds-rtx); the runner launches node.sh giants into either by hand
HOLDER_JOBS = ("2186404", "2186405")
PV = re.compile(r"^pv-(cal|pool|rec(\d))-(qwen|deepseek|glm)(?:-(h2|h|r))?$")   # h2: STEPS_VERSION 4
GIANTS_LINE = re.compile(r"^giants: (\S+) as (\w+); steps it may run, in order: (.*)$")
RAY_LINE = re.compile(r"^giants: Ray mode: (.*)$")
START = re.compile(r"^start server (\S+) tp=(\d+)(?: pp=(\d+))? len=(\d+) port=(\d+) gpus=(\S*)(?: log=(\S+))?")
FAILED = re.compile(r"^(\S+) server failed to start with (\{.*?\}): (.*)$")
LEASE_TAKE = re.compile(r"^lease (\S+): taking it over from (\S+), silent for (\d+)s or gone")


def mdt(t: datetime | None) -> str:
    return S.mdt(t)


def table(head: list[str], rows: list[list]) -> str:
    return S.table(head, rows)


def mask(text: str | None) -> str | None:
    """The Ray head's cluster-internal address is not needed in a committed response."""
    return re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "<head address>", text) if text else text


def node_of(log: Path) -> str:
    """'grn030-2063860' from grn030-2063860-giants.log or grn030-2063860-giants-panel-qwen.server.log."""
    return log.name.split("-giants")[0]


# ---------------------------------------------------------------------------------------------
# requests, records
# ---------------------------------------------------------------------------------------------

_CHUNK: dict[str, int] = {}


def chunk_of(problem_id: str) -> int:
    if not _CHUNK:
        with open(DATA / "inputs" / "problems.jsonl", encoding="utf-8") as fh:
            _CHUNK.update(S.chunk_map([json.loads(x) for x in fh if x.strip()]))
    return _CHUNK.get(problem_id, 0)


def step_filter(name: str) -> dict:
    m = PV.match(name)
    return dict(model="panel-" + m.group(3), priority={"cal": 0, "pool": 2}.get(m.group(1), 1),
                chunk=int(m.group(2)) if m.group(2) else None, part=m.group(4))


_IDS: dict[str, set[str]] = {}


def step_ids(name: str) -> set[str]:
    """giants.requests_for for a rewrite-check step: the request file's rows of its model and split,
    of its recent chunk (chunk_of) and DeepSeek part (part_of) where it has one."""
    if name not in _IDS:
        f = step_filter(name)
        _IDS[name] = {rid for rid, q in S.requests("panel_variants").items()
                      if q["model_key"] == f["model"] and q["priority"] == f["priority"]
                      and (f["chunk"] is None or chunk_of(q["problem_id"]) == f["chunk"])
                      and (f["part"] is None or S.part_of(q["problem_id"]) == f["part"])}
    return _IDS[name]


_PARTS: dict[tuple[str, str], list[dict]] = {}
PARTIAL: Counter = Counter()


def parts(phase: str, model: str) -> list[dict]:
    """Every complete line of every worker's part file, without its text. A last line without its
    newline is a record being written at this moment: left out, and counted."""
    if (phase, model) not in _PARTS:
        out = []
        for part in sorted((FLEET / "parts" / phase / model).glob("*.jsonl")):
            with open(part, encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    if not line.endswith("\n"):
                        PARTIAL[(phase, model, part.stem)] += 1
                        continue
                    cut = line.rfind(', "text": ')
                    r = json.loads(line[:cut] + "}" if cut > 0 else line)
                    r.pop("text", None)
                    r["_worker"], r["_t"] = part.stem, S.utc(r["utc"])
                    out.append(r)
        _PARTS[(phase, model)] = out
    return _PARTS[(phase, model)]


def sidecar(phase: str, model: str) -> list[tuple[str, str, datetime]]:
    """(request_id, worker, utc) of every id-sidecar line: the runner writes one per completion."""
    out = []
    for side in sorted((FLEET / "ids" / phase / model).glob("*.tsv")):
        with open(side, encoding="utf-8") as fh:
            for line in fh:
                f = line.rstrip("\n").split("\t")
                if len(f) >= 5 and line.endswith("\n"):
                    out.append((f[0], f[3], S.utc(f[4])))
    return out


def step_records(name: str) -> dict:
    ids = step_ids(name)
    lines = [r for r in parts("panel_variants", step_filter(name)["model"]) if r["request_id"] in ids]
    keep = S.kept(lines)
    ok = {rid: r for rid, r in keep.items() if not r.get("error")}
    return dict(ids=ids, lines=lines, ok=ok, errors=sum(1 for r in lines if r.get("error")),
                kv=Counter(r.get("kv_cache_dtype", "(no field)") for r in ok.values()),
                workers=Counter(r["_worker"] for r in ok.values()),
                engine=Counter(r.get("engine") for r in ok.values()),
                finish=Counter(r["finish_reason"] for r in ok.values()),
                tokens=sum(r["completion_tokens"] for r in ok.values()),
                first=min((r["_t"] for r in ok.values()), default=None),
                last=max((r["_t"] for r in ok.values()), default=None))


def fmt_counter(c: Counter) -> str:
    return ", ".join(f"{k}: {v:,}" for k, v in sorted(c.items(), key=lambda kv: str(kv[0]))) or "-"


# ---------------------------------------------------------------------------------------------
# the giants' logs
# ---------------------------------------------------------------------------------------------

def giants_logs() -> list[Path]:
    return sorted(LOGS.glob("*-giants.log"))


_EV: dict[Path, list] = {}


def events(path: Path) -> list[tuple[datetime, str]]:
    if path not in _EV:
        out = []
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = S.LINE.match(line.rstrip("\n"))
                if m:
                    out.append((S.local(m.group(1), m.group(2)), m.group(3)))
        _EV[path] = out
    return _EV[path]


def processes() -> list[dict]:
    """Each start of giants.py: its `giants: <name> as <role>` line (and Ray mode line)."""
    out = []
    for log in giants_logs():
        ev = events(log)
        for i, (t, msg) in enumerate(ev):
            g = GIANTS_LINE.match(msg)
            if g:
                ray = next((RAY_LINE.match(m2).group(1) for t2, m2 in ev[i + 1:i + 3] if RAY_LINE.match(m2)), None)
                out.append(dict(log=log, t=t, name=g.group(1), role=g.group(2), order=[s.strip() for s in g.group(3).split(",")],
                                ray=ray))
    return out


def role_at(log: Path, t: datetime) -> str:
    """The role of the process that wrote the log at t (its last `giants:` line before t)."""
    roles = [p["role"] for p in processes() if p["log"] == log and p["t"] <= t]
    return roles[-1] if roles else "h200 (before giants: lines)"


def runs(log: Path) -> list[dict]:
    """Every `sending N requests` line of a log, until its result line, or until this log shows the
    process restarting or moving to another step first (a cut). A run also ends at giants.py's
    `SERVER DIED in <step>` line, or at the same step's next `sending` line in this log (giants.py
    re-sends to a new server): without that, the run sent to a dead server stays open and is
    credited with the next server's records (grn074, 18 Oct 17:24:09 and 17:26:31)."""
    ev, out = events(log), []
    for i, (t, msg) in enumerate(ev):
        m = S.SEND.match(msg)
        if not m:
            continue
        step, phase = m.group(1), m.group(2)
        run = dict(log=log, node=node_of(log), role=role_at(log, t), step=step, phase=phase, sent_at=t, n=int(m.group(3)),
                   end=None, how="open", result=None, last_progress=None, server=None, next_line=None)
        for t2, msg2 in reversed(ev[:i]):
            s = START.match(msg2)
            if s:
                run["server"] = dict(t=t2, hf=s.group(1), tp=int(s.group(2)), pp=int(s.group(3) or 1), port=int(s.group(5)),
                                     gpus=s.group(6), log=LOGS / Path(s.group(7)).name if s.group(7) else None)
                break
        for t2, msg2 in ev[i + 1:]:
            r = S.RESULT.match(msg2)
            if r and r.group(1) == step and r.group(2) == phase:
                run.update(end=t2, how="result", result=r.group(3))
                break
            if msg2.startswith("=== step") or msg2.startswith("giants: "):
                again = msg2.startswith("giants: ") or step_name(msg2) == step
                run.update(end=t2, how="restart" if again else "next step", next_line=msg2[:90])
                break
            if msg2.startswith(f"SERVER DIED in {step} "):
                run.update(end=t2, how="server died", next_line=msg2[:90])
                break
            again = S.SEND.match(msg2)
            if again and again.group(1) == step and again.group(2) == phase:
                run.update(end=t2, how="sent again", next_line=msg2[:90])
                break
            p = S.PROGRESS.match(msg2)
            if p and p.group(1) == step and p.group(2) == phase:
                run["last_progress"] = (t2, int(p.group(3)), int(p.group(4)), int(p.group(5)), int(p.group(6)))
        if run["how"] == "open" and NOW - ev[-1][0] > STALE:
            # no result line, no later step, and the log silent since: the process is gone
            run.update(end=ev[-1][0], how="log ends")
        out.append(run)
    return out


def all_runs() -> list[dict]:
    return sorted((r for log in giants_logs() for r in runs(log)), key=lambda r: r["sent_at"])


def step_name(msg: str) -> str | None:
    """The step a `=== step <name>` line starts. cpu_step.py (accept-rec4, run with no giants node alive)
    adds a "(cpu_step.py, lease ...)" suffix to it."""
    m = re.match(r"=== step (\S+)(?: \(.*\))?$", msg)
    return m.group(1) if m else None


def step_lines(name: str) -> list[tuple[str, datetime]]:
    return [(node_of(log), t) for log in giants_logs() for t, msg in events(log) if step_name(msg) == name]


# ---------------------------------------------------------------------------------------------
# vLLM server logs
# ---------------------------------------------------------------------------------------------

EXTRA = dict(
    engine=re.compile(r"Initializing a V1 LLM engine \(v([\d.]+)\)"),
    fp8_linear=re.compile(r"Selected (\w+) for Fp8LinearMethod"),
    moe=re.compile(r"Using (\w+) Fp8 MoE backend"),
    attn=re.compile(r"Using (\w+) attention backend"),
    fa=re.compile(r"Using FlashAttention version (\d)"),
    gdn=re.compile(r"Using (.+?) GDN prefill kernel"),
    kv_mem=re.compile(r"Available KV cache memory: ([\d.]+) GiB"),
)
NO_FP8 = "does not have native support for FP8 computation"
DEVICE = re.compile(r"device_name=(\w+)")
_LAUNCHES: dict[Path, list[dict]] = {}


def launches(path: Path) -> list[dict]:
    """Every `vllm serve` launch in a server log: its flags, what vLLM logged while starting (engine
    version, precision, kernels, KV cache), its stats readings and its fatal lines."""
    if path in _LAUNCHES:
        return _LAUNCHES[path]
    out: list[dict] = []
    if path.exists():
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.rstrip("\n")
                h = S.HEADER.match(line)
                if h and " serve " in h.group(2):
                    cmd = h.group(2)
                    out.append(dict(start=S.utc(h.group(1)), exe=cmd.split()[0], port=int(S.flag(cmd, "port")),
                                    tp=S.flag(cmd, "tensor-parallel-size"), pp=S.flag(cmd, "pipeline-parallel-size") or "1",
                                    mem=S.flag(cmd, "gpu-memory-utilization"), seqs=S.flag(cmd, "max-num-seqs"),
                                    chunk=S.flag(cmd, "max-num-batched-tokens"), kv_flag=S.flag(cmd, "kv-cache-dtype"),
                                    len=S.flag(cmd, "max-model-len"), backend=S.flag(cmd, "distributed-executor-backend"),
                                    dcp=S.flag(cmd, "decode-context-parallel-size"),
                                    revision=S.flag(cmd, "revision"), engine=None, quant=None, dtype=None, engine_kv=None,
                                    fp8_linear=None, moe=None, attn=None, fa=None, gdn=None, kv_mem=[], no_fp8=0,
                                    devices=set(), uneven=None, kv_tokens=None, ready=None, last_line=None, stats=[],
                                    fatal=[], exc=[], alloc_oom=[], graphs_off=False, sigterm=None))
                    continue
                if not out:
                    continue
                la = out[-1]
                t = S.VTIME.search(line)
                if t:
                    la["last_line"] = S.local(t.group(1), t.group(2))
                if "trigger received signal=SIGTERM" in line and la["sigterm"] is None:
                    la["sigterm"] = la["last_line"]     # a stop from outside: giants.py's, or a kill
                if "Application startup complete" in line and la["ready"] is None:
                    la["ready"] = la["last_line"]
                if "CUDA graph memory profiling is disabled" in line:
                    la["graphs_off"] = True
                if NO_FP8 in line:
                    la["no_fp8"] += 1
                for d in DEVICE.findall(line):
                    la["devices"].add(d)
                for key, rx in EXTRA.items():
                    m = rx.search(line)
                    if m:
                        if key == "kv_mem":
                            la["kv_mem"].append(float(m.group(1)))
                        elif la[key] is None:
                            la[key] = m.group(1)
                if "Initializing a V1 LLM engine" in line and la["quant"] is None:
                    for key, rx in (("quant", r"quantization=(\w+)"), ("dtype", r"dtype=torch\.(\w+)"),
                                    ("engine_kv", r"kv_cache_dtype=(\w+)")):
                        m = re.search(rx, line)
                        la[key] = m.group(1) if m else None
                m = S.KV.search(line)
                if m:
                    la["kv_tokens"] = int(m.group(1).replace(",", ""))
                m = S.UNEVEN.search(line)
                if m and not la["uneven"]:
                    la["uneven"] = m.group(1)
                m = S.ALLOC_OOM.match(line)
                if m:
                    la["alloc_oom"].append((S.local(f"{m.group(2)}-{m.group(3)}", m.group(4)), int(m.group(1)), int(m.group(6)),
                                            int(m.group(7))))
                m = S.STATS.search(line)
                if m and t:
                    la["stats"].append((S.local(t.group(1), t.group(2)), float(m.group(1)), int(m.group(2)), int(m.group(3))))
                m = S.FATAL.search(line)
                if m and (not la["fatal"] or la["fatal"][-1][0] != m.group(0)):
                    la["fatal"].append((m.group(0), mdt(la["last_line"]) if t else ""))
                m = S.EXC.search(line)
                if m and len(la["exc"]) < 2 and m.group(1)[:60] not in [e[:60] for e in la["exc"]]:
                    la["exc"].append(m.group(1)[:150])
    _LAUNCHES[path] = out
    return out


def launch_for(run: dict) -> dict | None:
    """The launch a run's `start server` line started: same port, header within 5 minutes."""
    s = run["server"]
    if not s or not s["log"]:
        return None
    near = [la for la in launches(s["log"]) if la["port"] == s["port"] and abs((la["start"] - s["t"]).total_seconds()) < 300]
    return near[-1] if near else None


def placement(run: dict) -> str:
    s = run["server"]
    if not s:
        return "-"
    out = f"tp {s['tp']}, pp {s['pp']}, gpus={s['gpus'] or '(none)'} (port {s['port']})"
    la = launch_for(run)
    if la and la["backend"] == "ray":
        # runner logs the process's CUDA_VISIBLE_DEVICES: in Ray mode the head job's own card, while
        # the pipeline's stages are the Ray cluster's cards, one per stage
        out += " [Ray: gpus= is the head job's own CUDA_VISIBLE_DEVICES; the stages are the cluster's cards]"
    if la:
        out += f"; mem {la['mem']}, seqs {la['seqs']}" + (f", chunk {la['chunk']}" if la["chunk"] else "") \
            + (f", executor {la['backend']}" if la["backend"] else "") \
            + f"; --kv-cache-dtype {la['kv_flag'] or '(unset)'}, engine kv_cache_dtype={la['engine_kv']}" \
            + (f"; KV {la['kv_tokens']:,} tokens" if la["kv_tokens"] else "")
    return out


def hardware(run: dict) -> str:
    la = launch_for(run)
    bits = [f"{run['node']} ({run['role']})"]
    if la:
        if la["devices"]:
            bits.append("vLLM device_name " + "/".join(sorted(la["devices"])))
        if la["no_fp8"]:
            bits.append(f"vLLM: no native FP8 compute, Marlin weight-only ({la['no_fp8']} lines)")
    return "; ".join(bits)


# ---------------------------------------------------------------------------------------------
# markers and leases
# ---------------------------------------------------------------------------------------------

def marker(name: str) -> str | None:
    p = STATE / f"{name}.done"
    if not p.exists():
        return None
    f = p.read_text().split()
    return f"done {mdt(S.utc(f[0]))}, {f[1]} in the step" + (f", {f[2]}" if len(f) > 2 else "")


def token_text(d: Path) -> str:
    tok = (d / "token").read_text().strip() if (d / "token").exists() else ""
    f = tok.split("|")
    when = mdt(datetime.fromtimestamp(float(f[3]), timezone.utc)) if len(f) == 4 else "?"
    hb = mdt(datetime.fromtimestamp((d / "hb").stat().st_mtime, timezone.utc)) if (d / "hb").exists() else "-"
    return f"owner {f[0] if f else '?'}, pid {f[2] if len(f) > 2 else '?'}, taken {when}, heartbeat {hb}"


def lease(name: str) -> str | None:
    d = STATE / f"{name}.lease"
    if not d.is_dir():
        return None
    hb = datetime.fromtimestamp((d / "hb").stat().st_mtime, timezone.utc) if (d / "hb").exists() else None
    stale = hb is not None and NOW - hb > STALE
    return f"{'lease STALE (its node is gone; the next node to reach the step takes it over)' if stale else 'leased'}: " \
           f"{token_text(d)}"


def deferred() -> set[str]:
    """giants.py's DEFERRED set as the module builds it (the pool, then recent chunks 5-6, accept-final and
    pv-rec4-deepseek-h2 by later `|=` lines), through steps.giants_module."""
    return set(S.giants_module().DEFERRED)


def step_order() -> list[str]:
    """The rewrite-check and accept steps, in the order the latest h200 process logged them."""
    h200 = [p for p in processes() if p["role"] == "h200"]
    return [s for s in h200[-1]["order"] if s.startswith(("pv-", "accept-"))]


def status(name: str) -> str:
    """A deferred step's lease, if one is left from a run before the deferral, is no longer taken over by
    any node (giants.runnable skips DEFERRED): it is shown after the deferral, as what the last run left."""
    if marker(name):
        return marker(name)
    if name in deferred():
        left = lease(name)
        return "deferred (giants.py DEFERRED)" + (f"; lease left by its last run, " + left.split(": ", 1)[1] if left else "")
    return lease(name) or "pending"


# ---------------------------------------------------------------------------------------------
# sections
# ---------------------------------------------------------------------------------------------

def section_steps() -> None:
    print(f"# Step C status, read {mdt(NOW)} MDT\n")
    for log in giants_logs():
        ev = events(log)
        print(f"- {log.relative_to(ROOT).as_posix()}: {len(ev):,} timestamped lines, the last at {mdt(ev[-1][0]) if ev else '-'}")
    print("\n## giants.py process starts (`giants: <name> as <role>` lines)\n")
    rows = [[node_of(p["log"]), mdt(p["t"]), p["name"], p["role"], len(p["order"]), mask(p["ray"]) or "-"] for p in processes()]
    print(table(["log", "start", "name", "role", "steps it may run", "Ray mode line"], rows))

    print("\n## Every rewrite-check and accept step (order of the latest h200 process)\n")
    rows = []
    for name in step_order():
        st = status(name)
        tries = "; ".join(f"{n} {mdt(t)}" for n, t in step_lines(name)) or "-"
        if PV.match(name):
            rec = step_records(name)
            rows.append([name, f"{len(rec['ids']):,}", st, f"{len(rec['ok']):,}", rec["errors"],
                         f"{len(rec['ids']) - len(rec['ok']):,}", fmt_counter(rec["kv"]), fmt_counter(rec["workers"]), tries])
        else:
            rows.append([name, "-", st, "-", "-", "-", "-", "-", tries])
    print(table(["step", "requests", "status now", "error-free records", "error lines", "requests without one",
                 "kv_cache_dtype of the records", "worker (part file)", "`=== step` lines (node, time)"], rows))
    if PARTIAL:
        print("\nlines being written at the reading (left out): " + ", ".join(f"{k}: {v}" for k, v in PARTIAL.items()))

    print("\n## Runs of the rewrite-check steps: each `sending` line to its result line, or to the cut\n")
    print("Records in the run: that step's records written by that node's worker between the send and the end.\n")
    rows = []
    for run in all_runs():
        if not PV.match(run["step"]):
            continue
        ids = step_ids(run["step"])
        end = run["end"] or NOW
        inside = [r for r in parts("panel_variants", step_filter(run["step"])["model"])
                  if r["request_id"] in ids and r["_worker"] == f"{run['node']}-giants"
                  and run["sent_at"] < r["_t"] <= end + timedelta(seconds=1)]
        ok = [r for r in inside if not r.get("error")]
        secs = (end - run["sent_at"]).total_seconds()
        toks = sum(r["completion_tokens"] for r in ok)
        lp = run["last_progress"]
        res = run["result"] or (f"last progress {mdt(lp[0])}: {lp[1]}/{lp[2]} done, {lp[3]} tok/s, {lp[4]} errors" if lp else "-")
        rows.append([run["step"], hardware(run), mdt(run["sent_at"]), mdt(run["end"]) if run["end"] else f"running at {mdt(NOW)}",
                     run["how"] + (f" ({run['next_line']})" if run["next_line"] else ""), f"{run['n']:,}", res, f"{len(ok):,}",
                     len(inside) - len(ok), fmt_counter(Counter(r.get("kv_cache_dtype", "(no field)") for r in ok)),
                     f"{toks:,}", f"{toks / secs:.0f}" if secs > 0 else "-", placement(run)])
    print(table(["step", "node (role); hardware in the server log", "sent", "ended (result line, or this log's next line after a cut)", "how", "requests sent",
                 "result / last progress", "error-free records in the run", "error lines in the run",
                 "kv_cache_dtype of those records", "completion tokens", "tok/s (records)", "placement (start server line; launch flags)"],
                rows))

    print("\n## The accept steps, as their node logged them\n")
    for log in giants_logs():
        ev = events(log)
        for i, (t, msg) in enumerate(ev):
            if not msg.startswith("=== step accept-"):
                continue
            name = step_name(msg)
            print(f"### {name} on {node_of(log)} ({status(name)})\n\n```text")
            print(f"[{t.strftime('%m-%d %H:%M:%S')}] {msg}")
            with open(log, encoding="utf-8", errors="replace") as fh:
                lines = fh.read().splitlines()
            # the printout of the cpu steps has no timestamps: print every line until the next step
            start = next(k for k, line in enumerate(lines) if line.startswith(f"[{t.strftime('%m-%d %H:%M:%S')}] {msg}"))
            for line in lines[start + 1:]:
                m = S.LINE.match(line)
                if m and (m.group(3).startswith("=== step") or m.group(3).startswith("giants: ")):
                    break
                print(line)
            print("```\n")
            view = next((re.search(r"\.accept-view-(\S+?)/", m2).group(1) for t2, m2 in ev[i:i + 3]
                         if ".accept-view-" in m2), None)
            cpu_t = next((t2 for t2, m2 in ev[i:i + 3] if m2.startswith("cpu: accept")), t)
            if view:
                split, ch = view.split("-")[:2]
                split, ch = int(split), (None if ch == "None" else int(ch))
                # giants.panel_records_through's filter: splits <= split, and of the recent split chunks <= ch
                # and, since 21 Oct, every record of a giants.UNCHECKED problem (chunk 4's hmmt-nov-2025:27):
                # no earlier view held a chunk-4 problem, so the filter is the same for every accept
                unchecked = S.giants_module().UNCHECKED
                in_split = (lambda r: int(r["priority"]) <= split and (ch is None or int(r["priority"]) != 1
                                                                        or chunk_of(r["problem_id"]) <= ch))
                inside = (lambda r: r["problem_id"] not in unchecked and in_split(r))
                print(f"- The accept ran on a view of the merged records, `.accept-view-{view}`: records of splits <= {split}"
                      + (f", of the recent split only chunks <= {ch}" if ch is not None else "")
                      + " (giants.panel_records_through). Its last field is the pid of the giants.py that ran it.")
                for model in S.MODELS[:3]:
                    before = [r for r in parts("panel_variants", model) if r["_t"] <= cpu_t and not r.get("error")]
                    later = [r for r in before if not inside(r)]
                    by = Counter("pool" if int(r["priority"]) == 2 else f"rec{chunk_of(r['problem_id'])}"
                                 + (f" {r['problem_id']} (giants.UNCHECKED)" if r["problem_id"] in unchecked and in_split(r) else "")
                                 for r in later)
                    print(f"- {model}: error-free records outside the view already in the parts at {mdt(cpu_t)}, which "
                          f"the view left out: {len(later):,}" + (f" ({fmt_counter(by)})" if later else "")
                          + f"; inside it: {sum(1 for r in before if inside(r)):,}")
            print()


def section_qwen() -> None:
    print("## panel-qwen: originals (Step A) against calibration and recent rewrite checks (Step C)\n")
    rows = []
    for phase in ("panel_originals", "panel_variants"):
        lines = parts(phase, "panel-qwen")
        for (pr, worker) in sorted({(int(r["priority"]), r["_worker"]) for r in lines}):
            ls = [r for r in lines if int(r["priority"]) == pr and r["_worker"] == worker]
            keep = {rid: r for rid, r in S.kept(ls).items() if not r.get("error")}
            fin = Counter(r["finish_reason"] for r in keep.values())
            toks = [r["completion_tokens"] for r in keep.values()]
            rows.append([phase, S.SPLIT[pr], worker, f"{len(keep):,}", sum(1 for r in ls if r.get("error")),
                         fmt_counter(Counter(r.get("engine") for r in keep.values())),
                         fmt_counter(Counter(r.get("kv_cache_dtype", "(no field)") for r in keep.values())),
                         f"{fin.get('stop', 0):,} / {fin.get('length', 0):,}", f"{sum(toks):,}",
                         f"{statistics.mean(toks):,.0f}" if toks else "-",
                         mdt(min(r["_t"] for r in keep.values())) if keep else "-",
                         mdt(max(r["_t"] for r in keep.values())) if keep else "-"])
    print(table(["phase", "split", "worker (part file)", "error-free kept", "error lines", "engine field", "kv_cache_dtype field",
                 "finish stop / length", "completion tokens", "mean", "first", "last"], rows))
    print("\nWhich run, and so which launch, wrote them (records of that worker between the run's send and its end):\n")
    used = []
    rows = []
    for run in all_runs():
        if "qwen" not in run["step"] or run["phase"] not in ("panel_originals", "panel_variants"):
            continue
        lines = parts(run["phase"], "panel-qwen")
        end = run["end"] or NOW
        n = sum(1 for r in lines if not r.get("error") and r["_worker"] == f"{run['node']}-giants"
                and run["sent_at"] < r["_t"] <= end + timedelta(seconds=1))
        if n:
            la = launch_for(run)
            if la and all(la is not u[1] for u in used):
                used.append((run, la))
            rows.append([run["step"], run["phase"], run["node"], mdt(run["sent_at"]), mdt(run["end"]) if run["end"] else "running",
                         f"{n:,}", f"{run['server']['port']} ({mdt(la['start'])})" if la else "-"])
    print(table(["step", "phase", "node", "sent", "ended", "error-free records in the run", "launch (port, header time)"], rows))

    print("\n### The launches side by side (server logs; Ray deduplicates repeated worker lines, so A100 counts are lower bounds)\n")
    head = ["", *[f"{u[0]['node']}: {u[0]['step']}" for u in used]]
    attrs = [
        ("server log", lambda r, la: r["server"]["log"].name),
        ("launch (header, MDT)", lambda r, la: mdt(la["start"])),
        ("ready", lambda r, la: mdt(la["ready"])),
        ("node role (giants log)", lambda r, la: r["role"]),
        ("executable", lambda r, la: la["exe"]),
        ("vLLM version (engine line)", lambda r, la: la["engine"]),
        ("revision", lambda r, la: la["revision"]),
        ("start server line", lambda r, la: f"tp {r['server']['tp']}, pp {r['server']['pp']}, gpus={r['server']['gpus']}"),
        ("--distributed-executor-backend", lambda r, la: la["backend"] or "(unset: multiprocessing)"),
        ("mem / seqs / chunk / max-model-len", lambda r, la: f"{la['mem']} / {la['seqs']} / {la['chunk'] or '-'} / {la['len']}"),
        ("quantization / dtype", lambda r, la: f"{la['quant']} / {la['dtype']}"),
        ("--kv-cache-dtype / engine kv_cache_dtype", lambda r, la: f"{la['kv_flag'] or '(unset)'} / {la['engine_kv']}"),
        ("Fp8LinearMethod kernel", lambda r, la: la["fp8_linear"] or "-"),
        ("Fp8 MoE backend", lambda r, la: la["moe"] or "-"),
        ("attention backend / FlashAttention version", lambda r, la: f"{la['attn']} / {la['fa']}"),
        ("GDN prefill kernel", lambda r, la: la["gdn"] or "-"),
        ("'no native support for FP8 computation' lines", lambda r, la: la["no_fp8"]),
        ("device_name in vLLM's lines", lambda r, la: ", ".join(sorted(la["devices"])) or "(none logged)"),
        ("vLLM's layer split", lambda r, la: la["uneven"] or "-"),
        ("GPU KV cache size (tokens)", lambda r, la: f"{la['kv_tokens']:,}" if la["kv_tokens"] else "-"),
    ]
    rows = [[label, *[f(r, la) for r, la in used]] for label, f in attrs]
    print(table(head, rows))
    print()
    squeue_section(["2063860"] + (FLEET / "ray_jobs.txt").read_text().split() if (FLEET / "ray_jobs.txt").exists() else ["2063860"])


def squeue_section(jobs: list[str]) -> None:
    """A live, read-only reading of the jobs' cards and end times. Optional: printed only where Slurm answers."""
    print(f"### Slurm's view of the jobs (live `squeue` at {mdt(datetime.now(MDT))}; data/fleet/ray_jobs.txt lists the Ray node's jobs)\n")
    if not shutil.which("squeue"):
        print("squeue is not available here\n")
        return
    try:
        # -M all: grn030 is a granite job and notch366's are notchpeak jobs, two Slurm clusters
        out = subprocess.run(["squeue", "-h", "-M", "all", "-j", ",".join(jobs), "-o", "%i|%N|%b|%S|%e|%L|%T"],
                             capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"squeue failed: {exc!r}\n")
        return
    rows = sorted({tuple(x.split("|")) for x in out.stdout.splitlines() if x.count("|") == 6}, key=lambda r: r[4])
    print(table(["job", "node", "gres", "start", "end", "time left", "state"], [list(r) for r in rows]) if rows
          else f"no rows (rc {out.returncode}: {out.stderr.strip()[:200]})")
    print()


def section_interruptions() -> None:
    print(f"## Interruptions since the draft ({mdt(DRAFT)})\n")
    print("### Process starts and cut runs since then\n")
    for p in sorted(processes(), key=lambda p: p["t"]):
        if p["t"] >= DRAFT:
            print(f"- {mdt(p['t'])}: {p['name']} started as {p['role']}" + (f"; Ray mode: {mask(p['ray'])}" if p["ray"] else ""))
    for run in all_runs():
        if run["how"] not in ("result", "open") and run["end"] >= DRAFT:
            print(f"- cut: {run['step']} on {run['node']}, {run['n']:,} sent {mdt(run['sent_at'])}, "
                  + (f"next line of that log {mdt(run['end'])}: {run['next_line']}" if run["next_line"] else
                     f"that log ends at {mdt(run['end'])} with no result line"))
    for log in giants_logs():
        for t, msg in events(log):
            if t >= DRAFT and (LEASE_TAKE.match(msg) or FAILED.match(msg) or "stopping the server" in msg
                               or "fp8 KV cache dropped" in msg):
                print(f"- {node_of(log)} {mdt(t)}: {msg[:200]}")

    print("\n### The calibration boundary on grn030 (15 Oct 11:10-11:36)\n")
    rl = AIMO_LOGS / "relaunch26.log"
    if rl.exists():
        print(f"`{rl}` (the relaunch script's own log, local times):\n\n```text\n{rl.read_text().rstrip()}\n```\n")
    else:
        print(f"{rl} is not readable here\n")
    print("Leases set aside by a takeover since the draft (`.stale-<step>.lease-<n>`; token: owner|host|pid|time):\n")
    for d in sorted(STATE.glob(".stale-*.lease-*")):
        made = datetime.fromtimestamp(d.stat().st_mtime, timezone.utc)
        if made >= DRAFT - timedelta(hours=1):
            print(f"- {d.name}: {token_text(d)}")
    for name in ("pv-rec1-deepseek-r",):
        sends = [r for r in all_runs() if r["step"] == name]
        if len(sends) < 2:
            continue
        old, new = sends[0], sends[-1]
        ids = step_ids(name)
        lines = [r for r in parts("panel_variants", "panel-deepseek") if r["request_id"] in ids]
        side = [x for x in sidecar("panel_variants", "panel-deepseek") if x[0] in ids]
        print(f"\n`{name}` ({len(ids):,} requests in the file):\n")
        print(f"- the old process sent {old['n']:,} at {mdt(old['sent_at'])} ({old['role']} on {old['node']}); the next line of "
              f"that log is at {mdt(old['end'])}: {old['next_line']}")
        la = launch_for(old) or next((x for x in reversed(launches(LOGS / f"{old['node']}-giants-panel-deepseek.server.log"))
                                      if x["start"] <= old["sent_at"]), None)
        if la:
            after = [s for s in la["stats"] if s[0] > old["sent_at"]]
            print(f"- the server it sent to: launch of {mdt(la['start'])} (port {la['port']}); its last vLLM line is at "
                  f"{mdt(la['last_line'])}; last stats reading {mdt(la['stats'][-1][0])}: Running {la['stats'][-1][2]}, "
                  f"Waiting {la['stats'][-1][3]}; readings after the send: {len(after)}; SIGTERM shutdown lines: "
                  f"{mdt(la['sigterm']) if la['sigterm'] else 'none'}")
        print(f"- record lines of these {len(ids):,} requests before the new send ({mdt(new['sent_at'])}): "
              f"{sum(1 for r in lines if r['_t'] < new['sent_at'])} in the parts, "
              f"{sum(1 for x in side if x[2] < new['sent_at'])} in the id sidecars")
        ev = events(new["log"])
        take = next((t for t, msg in ev if t > old["sent_at"] and LEASE_TAKE.match(msg)), None)
        first_start = next((t for t, msg in ev if take and t >= take and START.match(msg)), None)
        busy = [msg for t, msg in ev if take and first_start and take <= t <= first_start and "cards still in use" in msg]
        # giants.wait_cards_free logs "cards still in use" when a card holds > 1 GiB; none means the old
        # server's memory was gone when the new process started its first server
        print(f"- the new process took the lease at {mdt(take)} and started its first server at {mdt(first_start)}; "
              f"'cards still in use' lines in between: {len(busy)}")
        print(f"- the new process ({new['role']} on {new['node']}) sent {new['n']:,} at {mdt(new['sent_at'])}; "
              f"first record of the step at {mdt(min((r['_t'] for r in lines), default=None))}; now "
              f"{sum(1 for r in lines if not r.get('error')):,} error-free, {sum(1 for r in lines if r.get('error'))} error lines")

    print("\n### DeepSeek-R1 server launches since the draft (placement failures and the starts that followed)\n")
    path = LOGS / "grn030-2063860-giants-panel-deepseek.server.log"
    fails = {}
    for t, msg in events(LOGS / "grn030-2063860-giants.log"):
        m = FAILED.match(msg)
        if m and t >= DRAFT:
            fails[t] = m.group(3)[:110]
    rows = []
    for i, la in enumerate(launches(path)):
        if la["start"] < DRAFT:
            continue
        ooms = la["alloc_oom"]
        oom = (f"{len(ooms)} warnings {mdt(ooms[0][0])}, ranks {sorted({o[1] for o in ooms})}, wanted "
               f"{sorted({round(o[2] / 2**30, 2) for o in ooms})} GiB, free {min(o[3] for o in ooms) / 2**30:.2f}-"
               f"{max(o[3] for o in ooms) / 2**30:.2f} GiB") if ooms else "-"
        fail = next((f"{mdt(t)}: {why}" for t, why in fails.items() if la["start"] < t < la["start"] + timedelta(minutes=15)), "-")
        rows.append([i, mdt(la["start"]), f"tp {la['tp']}, pp {la['pp']}", la["mem"], la["seqs"], la["chunk"] or "-",
                     la["kv_flag"] or "-", "off" if la["graphs_off"] else "on",
                     f"{la['kv_tokens']:,}" if la["kv_tokens"] else "-", oom, mdt(la["ready"]), mdt(la["sigterm"]),
                     "; ".join(f"{a} {b}" for a, b in la["fatal"][:3]) or "-", " / ".join(la["exc"][:1]) or "-", fail])
    print(table(["#", "launch", "parallel", "mem", "seqs", "chunk", "--kv-cache-dtype", "CUDA-graph memory estimate",
                 "KV cache sized (tokens)", "torch allocator OOM warnings", "ready", "SIGTERM received (a stop from outside)",
                 "fatal lines", "first exception", "giants log"], rows))
    stops = [f"{mdt(t)}" for t, msg in events(LOGS / "grn030-2063860-giants.log") if t >= DRAFT
             and msg.startswith("stop server deepseek-ai/")]
    print(f"\ngiants log `stop server deepseek-ai/DeepSeek-R1-0528` lines since the draft: {', '.join(stops) or 'none'} "
          "(a fatal line logged at that moment is the engine's shutdown, not a failure)")

    print("\n### Every vLLM launch since the draft, every node and model\n")
    rows = []
    for path in sorted(LOGS.glob("*-giants-*.server.log")):
        for la in launches(path):
            if la["start"] >= DRAFT:
                rows.append([path.name, mdt(la["start"]), la["port"], f"tp {la['tp']}, pp {la['pp']}",
                             la["kv_flag"] or "-", mdt(la["ready"]), mdt(la["sigterm"]),
                             "; ".join(f"{a} {b}" for a, b in la["fatal"][:3]) or "-",
                             mask(" / ".join(la["exc"][:1])) or "-", mdt(la["last_line"])])
    print(table(["server log", "launch", "port", "parallel", "--kv-cache-dtype", "ready", "SIGTERM received", "fatal lines",
                 "first exception", "last vLLM line"], rows))
    node_ends()

    print("\n### fp8 KV cache: every check, and the 15 Oct re-check against 14 Oct (data/fleet/giants/kvtest)\n")
    d = STATE / "kvtest"
    ref = json.loads((d / "deepseek_bf16_ref.json").read_text())
    print(f"- deepseek_bf16_ref.json now: written {mdt(S.utc(ref['utc']))}, placement {ref.get('placement')}, "
          f"kv_cache_dtype {ref.get('kv_cache_dtype')}, bf16 KV {ref['kv_tokens']:,} tokens (file modified "
          f"{mdt(datetime.fromtimestamp((d / 'deepseek_bf16_ref.json').stat().st_mtime, timezone.utc))})")
    checks = {p.name: json.loads(p.read_text()) for p in sorted(d.glob("check-*.json"))}
    rows = []
    for name, j in checks.items():
        for r in j["records"]:
            tol = j["tol_abs"] + j["tol_rel"] * r["nll_bf16"]
            rows.append([name, mdt(S.utc(j["utc"])), j.get("model", "(panel-glm: predates the field)"), f"{j['kv_tokens']:,}",
                         f"{j['bf16_kv_tokens']:,}", f"{j['kv_tokens'] / j['bf16_kv_tokens']:.3f}", r["request_id"].split("|", 2)[2],
                         f"{r['nll_bf16']:.5f}", f"{r['nll_fp8']:.5f}", f"{r['nll_fp8'] - r['nll_bf16']:+.5f}", f"{tol:.4f}",
                         r["ok"], j["ok"]])
    print()
    print(table(["check", "run", "model", "fp8 KV tokens", "bf16 KV tokens", "ratio", "answer", "NLL bf16", "NLL fp8",
                 "fp8 - bf16", "tolerance", "answer ok", "check ok"], rows))
    old = checks.get("check-deepseek-1014131217.json")
    if old:
        # The columns are named after the reference file as it is now: giants rewrites it at each bf16 reference
        # run (15 Oct, and again 19 Oct 07:01 on grn030), so a fixed "15 Oct" label would misname later values.
        day = mdt(S.utc(ref["utc"]))[:6]
        print(f"\nThe 14 Oct bf16 reference survives only as that check's `nll_bf16` (deepseek_bf16_ref.json has been "
              f"rewritten since; the current file is from {mdt(S.utc(ref['utc']))}, placement {ref.get('placement')}). "
              f"Two bf16 servers scored the same answers, 14 Oct and {day}:\n")
        prev = {r["request_id"]: r["nll_bf16"] for r in old["records"]}
        rows = [[r["request_id"].split("|", 2)[2], r["answer_tokens"], f"{prev[r['request_id']]:.5f}", f"{r['nll']:.5f}",
                 f"{r['nll_repeat']:.5f}", f"{r['nll'] - prev[r['request_id']]:+.5f}"]
                for r in ref["records"] if r["request_id"] in prev]
        print(table(["answer", "answer tokens", "bf16 14 Oct", f"bf16 {day}", f"{day} repeat", f"{day} - 14 Oct"], rows))

    print("\n### observations.md entries since the draft about the giants (line: first 240 characters)\n")
    obs = (FLEET / "observations.md").read_text(encoding="utf-8").splitlines()
    for k, line in enumerate(obs, 1):
        m = re.match(r"^- (\d{4}-\d\d-\d\d \d\d:\d\d)", line)
        if m and datetime.strptime(m.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=MDT) >= DRAFT - timedelta(minutes=5) \
                and re.search(r"giants|pv-|notch366|Qwen|DeepSeek|accept|relaunch", line):
            print(f"- line {k}: {mask(line[2:242])}")

    print("\n### giants.py: commits, and the one in force at each process start\n")
    rel = GIANTS_PY.relative_to(ROOT).as_posix()
    log = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%h|%cI|%s", "--", rel], capture_output=True, text=True).stdout
    commits = [(h, datetime.fromisoformat(t).astimezone(MDT), s) for h, t, s in (x.split("|", 2) for x in log.splitlines())]
    for h, t, s in commits[:3]:
        print(f"- {h} {mdt(t)}: {s}")
    blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{commits[0][0]}:{rel}"], capture_output=True).stdout
    print(f"- working copy sha256 {hashlib.sha256(GIANTS_PY.read_bytes()).hexdigest()}, {commits[0][0]}'s "
          f"{hashlib.sha256(blob).hexdigest()}; modified {mdt(datetime.fromtimestamp(GIANTS_PY.stat().st_mtime, timezone.utc))}")
    for p in processes():
        if p["t"] >= DRAFT - timedelta(days=1):
            before = next(((h, t) for h, t, s in commits if t <= p["t"]), None)
            print(f"- {p['name']} started {mdt(p['t'])}: the last giants.py commit before it is "
                  f"{before[0]} ({mdt(before[1])})" if before else "-")
    # The copies the runner kept when it replaced the installed file (18 Oct: v3 out, v4 in), outside the
    # repository; each is matched to the giants.py commits by content, because a restart can run a file
    # that was committed only after the process started (v4: started 08:56:29, committed 08:57:06).
    kept = sorted((AIMO_LOGS / "giants_versions").glob("*")) if (AIMO_LOGS / "giants_versions").is_dir() else []
    if kept:
        by_sha = {}
        for h, t, s in commits:
            b = subprocess.run(["git", "-C", str(ROOT), "show", f"{h}:{rel}"], capture_output=True).stdout
            by_sha.setdefault(hashlib.sha256(b).hexdigest(), []).append(h)
        print(f"\nCopies of giants.py kept outside the repository ({AIMO_LOGS / 'giants_versions'}), by content:\n")
        for f in kept:
            sha = hashlib.sha256(f.read_bytes()).hexdigest()
            print(f"- {f.name}: {f.stat().st_size:,} bytes, modified {mdt(datetime.fromtimestamp(f.stat().st_mtime, timezone.utc))}, "
                  f"sha256 {sha[:16]}…; giants.py at {', '.join(by_sha.get(sha, [])) or 'no commit'}")
    print()


def section_recent() -> None:
    print(f"## The recent split, chunk by chunk (read {mdt(NOW)})\n")
    order = step_order()
    rows = []
    last = {}
    for log in giants_logs():
        for t, msg in events(log):
            p = S.PROGRESS.match(msg)
            r = S.RESULT.match(msg)
            got = (p and (p.group(1), (t, f"{p.group(3)}/{p.group(4)} done, {p.group(5)} tok/s, {p.group(6)} errors",
                                       node_of(log)))) or (r and (r.group(1), (t, r.group(3), node_of(log))))
            # a step can run on two nodes, one after the other: keep the latest line of any log
            if got and (got[0] not in last or last[got[0]][0] <= t):
                last[got[0]] = got[1]
    for name in order:
        m = re.match(r"^(?:pv|accept)-rec(\d)", name)
        if not m:
            continue
        if PV.match(name):
            rec = step_records(name)
            lp = last.get(name)
            rows.append([m.group(1), name, f"{len(rec['ids']):,}", status(name), f"{len(rec['ok']):,}", rec["errors"],
                         f"{len(rec['ids']) - len(rec['ok']):,}", fmt_counter(rec["kv"]), fmt_counter(rec["workers"]),
                         f"{lp[2]} {mdt(lp[0])}: {lp[1]}" if lp else "-"])
        else:
            rows.append([m.group(1), name, "-", status(name), "-", "-", "-", "-", "-", "-"])
    print(table(["chunk", "step", "requests", "status now", "error-free records", "error lines", "requests without one",
                 "kv_cache_dtype", "worker", "last progress or result line (node, time)"], rows))
    tot = Counter()
    for name in order:
        if PV.match(name) and step_filter(name)["priority"] == 1:
            rec = step_records(name)
            tot[(step_filter(name)["model"], "requests")] += len(rec["ids"])
            tot[(step_filter(name)["model"], "error-free")] += len(rec["ok"])
    print("\nRecent split per model: " + "; ".join(
        f"{m} {tot[(m, 'error-free')]:,} of {tot[(m, 'requests')]:,}" for m in ("panel-qwen", "panel-deepseek", "panel-glm")))
    print()
    squeue_section(["2063860"] + ((FLEET / "ray_jobs.txt").read_text().split() if (FLEET / "ray_jobs.txt").exists() else []))


# ---------------------------------------------------------------------------------------------
# Slurm, read-only: what each producing job held, and when it ended
# ---------------------------------------------------------------------------------------------

_SACCT: dict[str, dict] = {}


def cluster_of(job: str, host: str | None = None) -> str:
    """notchpeak's job ids here are 8 digits, granite's 7; a host name settles it where known."""
    if host:
        return "notchpeak" if host.startswith("notch") else "granite"
    return "notchpeak" if len(job) >= 8 else "granite"


def sacct(jobs: list[str]) -> dict[str, dict]:
    """A read-only `sacct` reading (allocation lines only), one cluster at a time: job ids of the two
    clusters are separate sequences. Times are the clusters' local time (MDT)."""
    want = [j for j in dict.fromkeys(jobs) if j not in _SACCT]
    by_cluster: dict[str, list[str]] = {}
    for j in want:
        by_cluster.setdefault(cluster_of(j), []).append(j)
    for cl, ids in by_cluster.items():
        if not shutil.which("sacct"):
            break
        try:
            out = subprocess.run(["sacct", "-M", cl, "-X", "-P", "-n", "-j", ",".join(ids), "-o",
                                  "JobID,JobName,NodeList,AllocTRES,Start,End,State,QOS,Partition"],
                                 capture_output=True, text=True, timeout=60).stdout
        except (OSError, subprocess.TimeoutExpired):
            continue
        for line in out.splitlines():
            f = line.split("|")
            if len(f) == 9 and f[0] in ids:
                gres = ", ".join(x for x in f[3].split(",") if x.startswith("gres/gpu")) or "-"
                _SACCT[f[0]] = dict(job=f[0], cluster=cl, name=f[1], node=f[2], gres=gres, start=f[4].replace("T", " "),
                                    end=f[5].replace("T", " "), state=f[6], qos=f[7], partition=f[8])
    return {j: _SACCT[j] for j in jobs if j in _SACCT}


def worker_jobs(worker: str) -> list[str]:
    """The Slurm jobs behind a worker name '<host>-<job>-giants': the job itself, or the Ray node's jobs."""
    key = worker.replace("-giants", "")
    return RAY_MEMBERS.get(key, [key.split("-")[1]])


def job_rows(jobs: list[str]) -> list[list]:
    s = sacct(jobs)
    return [[j, s[j]["name"], s[j]["node"], s[j]["gres"], s[j]["start"], s[j]["end"], s[j]["state"], s[j]["qos"]]
            if j in s else [j, "(sacct gave no line)", "-", "-", "-", "-", "-", "-"] for j in jobs]


JOB_HEAD = ["job", "name", "node", "GPUs (AllocTRES)", "start", "end", "state", "QOS"]


# ---------------------------------------------------------------------------------------------
# node ends since accept-cal: what each cut run kept, and who sent the rest again
# ---------------------------------------------------------------------------------------------

def node_ends() -> None:
    print(f"\n### Runs whose node ended since accept-cal ({mdt(ACCEPT_CAL)}): what each kept, and who sends the rest\n")
    print(f"A run 'ends with its log' when the log has no result line and has been silent for over {STALE} "
          "(a live giants.py logs a progress line every minute). Re-draws: a request being generated at the cut "
          "(vLLM's Running) is drawn again by the step's next owner, beside finished siblings that are kept.\n")
    for run in all_runs():
        if run["how"] != "log ends" or run["end"] < ACCEPT_CAL:
            continue
        model = step_filter(run["step"])["model"]
        ids = step_ids(run["step"])
        worker = f"{run['node']}-giants"
        mine = [r for r in parts("panel_variants", model) if r["request_id"] in ids and r["_worker"] == worker
                and run["sent_at"] < r["_t"]]
        ok = [r for r in mine if not r.get("error")]
        la = launch_for(run)
        lp = run["last_progress"]
        print(f"#### {run['step']} on {run['node']} ({run['role']})\n")
        print(f"- sent {run['n']:,} at {mdt(run['sent_at'])}; the log's last line {mdt(run['end'])}"
              + (f"; last progress line {mdt(lp[0])}: {lp[1]:,}/{lp[2]:,} done, {lp[4]} errors" if lp else ""))
        print(f"- error-free records of the run (part {worker}.jsonl): {len(ok):,}, error lines {len(mine) - len(ok)}"
              + (f", first {mdt(min(r['_t'] for r in ok))}, last {mdt(max(r['_t'] for r in ok))}" if ok else "")
              + f"; kv_cache_dtype {fmt_counter(Counter(r.get('kv_cache_dtype', '(no field)') for r in ok))}")
        if la:
            st = la["stats"][-1] if la["stats"] else None
            print(f"- its server (launch {mdt(la['start'])}, port {la['port']}): last vLLM stats reading "
                  + (f"{mdt(st[0])}: Running {st[2]}, Waiting {st[3]}, generation {st[1]:.1f} tok/s" if st else "none")
                  + f"; SIGTERM received {mdt(la['sigterm']) if la['sigterm'] else 'no'}; last vLLM line {mdt(la['last_line'])}")
            if st:
                print(f"- so at the cut: {len(ok):,} recorded, {st[2]} being generated, {st[3]} waiting in the engine, "
                      f"{run['n'] - len(ok) - st[2] - st[3]:,} not yet passed to the engine by the runner")
        rows = job_rows(worker_jobs(worker))
        print(f"- the node's Slurm jobs (sacct):\n")
        print(table(JOB_HEAD, rows))
        later = [r for r in all_runs() if r["step"] == run["step"] and r["sent_at"] > run["sent_at"]]
        for r2 in later:
            lp2 = r2["last_progress"]
            print(f"\n- sent again by {r2['node']} ({r2['role']}) at {mdt(r2['sent_at'])}: {r2['n']:,} requests; "
                  + (f"result {mdt(r2['end'])}: {r2['result']}" if r2["how"] == "result" else
                     f"{r2['how']}" + (f", last progress {mdt(lp2[0])}: {lp2[1]:,}/{lp2[2]:,}" if lp2 else "")))
        rec = step_records(run["step"])
        print(f"{'' if later else chr(10)}- the step now: {status(run['step'])}; {len(rec['ok']):,} of {len(rec['ids']):,} "
              f"requests with an error-free record ({fmt_counter(rec['workers'])}); "
              f"{len(rec['ids']) - len(rec['ok']):,} without one\n")

    print("#### The 16 Oct DeepSeek feasibility test on two RTX PRO 6000 nodes (observations.md l.157)\n")
    print(table(JOB_HEAD, job_rows(list(FEASIBILITY_JOBS))))
    hits = {"giants logs": [p.name for p in LOGS.glob("*-giants*.log") if any(j in p.name for j in FEASIBILITY_JOBS)],
            "panel part files": [p.as_posix() for ph in ("panel_originals", "panel_variants")
                                 for p in (FLEET / "parts" / ph).glob("*/*.jsonl") if any(j in p.name for j in FEASIBILITY_JOBS)],
            "panel id-sidecar lines": [x for ph in ("panel_originals", "panel_variants") for m in S.MODELS[:3]
                                       for x in sidecar(ph, m) if any(j in x[1] for j in FEASIBILITY_JOBS)]}
    print("\nWhat these jobs left in the giants' state: " + "; ".join(f"{k}: {len(v)}" for k, v in hits.items()) + "\n")


# ---------------------------------------------------------------------------------------------
# chunks: the recent split, chunk by chunk and step by step
# ---------------------------------------------------------------------------------------------

KINDS = ("qwen", "deepseek-r", "deepseek-h", "deepseek-h2", "glm")     # h2: chunk 4 only (STEPS_VERSION 4)


def short_node(node: str) -> str:
    return node.split("-")[0]


def cell(name: str) -> str:
    rec = step_records(name)
    mk = STATE / f"{name}.done"
    if mk.exists():
        f = mk.read_text().split()
        st = f"done {mdt(S.utc(f[0]))} ({short_node(f[2]) if len(f) > 2 else '?'})"
    elif name in deferred():
        st = "deferred"
    elif (STATE / f"{name}.lease").is_dir():
        d = STATE / f"{name}.lease"
        owner = (d / "token").read_text().split("|")[0] if (d / "token").exists() else "?"
        hb = datetime.fromtimestamp((d / "hb").stat().st_mtime, timezone.utc) if (d / "hb").exists() else None
        st = (f"lease stale since {mdt(hb)} ({short_node(owner)} gone)" if hb and NOW - hb > STALE
              else f"running on {short_node(owner)}")
    else:
        st = "pending"
    sends = [r for r in all_runs() if r["step"] == name]
    sent = " + ".join(f"{short_node(r['node'])} {r['n']:,}" for r in sends) or "none"
    return (f"{st}; sent {sent}; {len(rec['ok']):,} of {len(rec['ids']):,} recorded"
            + (f" ({', '.join(f'{short_node(w)} {n:,}' for w, n in sorted(rec['workers'].items()))})"
               if len(rec["workers"]) > 1 else "") + f"; errors {rec['errors']}")


def section_chunks() -> None:
    print(f"## The recent split by chunk and step (read {mdt(NOW)})\n")
    print("Each cell: status (done marker time and node; a lease; or pending); the sends of the step (node and "
          "requests, every run); error-free records out of the step's requests; error lines.\n")
    chunks = Counter(chunk_of(json.loads(x)["problem_id"]) for x in open(DATA / "inputs" / "problems.jsonl", encoding="utf-8")
                     if x.strip() and int(json.loads(x)["priority"]) == 1)
    order = step_order()
    rows = []
    for c in range(1, 7):
        acc = STATE / f"accept-rec{c}.done"
        if acc.exists():
            f = acc.read_text().split()
            a = f"done {mdt(S.utc(f[0]))} ({short_node(f[2])}), {f[1]} in the step"
        else:
            a = status(f"accept-rec{c}")
        rows.append([c, chunks[c]] + [cell(f"pv-rec{c}-{k}") if f"pv-rec{c}-{k}" in order else "-" for k in KINDS]
                    + [a])
    print(table(["chunk", "problems", *KINDS, "accept"], rows))

    print("\n### Every run of a recent step (giants logs), by chunk\n")
    rows = []
    for run in sorted((r for r in all_runs() if re.match(r"^pv-rec\d", r["step"])),
                      key=lambda r: (int(r["step"][6]), KINDS.index(r["step"].split("-", 2)[2]), r["sent_at"])):
        model = step_filter(run["step"])["model"]
        ids = step_ids(run["step"])
        end = run["end"] or NOW
        ok = [r for r in parts("panel_variants", model) if r["request_id"] in ids and r["_worker"] == f"{run['node']}-giants"
              and run["sent_at"] < r["_t"] <= end + timedelta(seconds=1) and not r.get("error")]
        lp = run["last_progress"]
        rows.append([run["step"], f"{run['node']} ({run['role']})", mdt(run["sent_at"]), f"{run['n']:,}",
                     mdt(run["end"]) if run["end"] else f"running at {mdt(NOW)}", run["how"],
                     run["result"] or (f"last progress {mdt(lp[0])}: {lp[1]:,}/{lp[2]:,}, {lp[4]} errors" if lp else "-"),
                     f"{len(ok):,}", f"{(end - run['sent_at']).total_seconds() / 3600:.2f}"])
    print(table(["step", "node (role)", "sent", "requests sent", "ended", "how", "result line, or last progress",
                 "error-free records in the run", "hours"], rows))
    print()


# ---------------------------------------------------------------------------------------------
# producers: records by the node that made them, with its hardware and KV cache
# ---------------------------------------------------------------------------------------------

def section_producers() -> None:
    print(f"## Step C records by producing node (data/fleet/parts/panel_variants/<model>/<worker>.jsonl; read {mdt(NOW)})\n")
    scopes = ["cal"] + [f"rec{c}" for c in range(1, 7)]
    rows, workers = [], []
    for model in S.MODELS[:3]:
        by_w: dict[str, list[dict]] = {}
        for r in parts("panel_variants", model):
            by_w.setdefault(r["_worker"], []).append(r)
        for w, ls in sorted(by_w.items()):
            keep = {rid: r for rid, r in S.kept(ls).items() if not r.get("error")}
            sc = Counter("cal" if int(r["priority"]) == 0 else f"rec{chunk_of(r['problem_id'])}" if int(r["priority"]) == 1
                         else "pool" for r in keep.values())
            rows.append([model, w, f"{len(keep):,}", sum(1 for r in ls if r.get("error"))] + [sc.get(s, 0) for s in scopes]
                        + [fmt_counter(Counter(r.get("kv_cache_dtype", "(no field)") for r in keep.values())),
                           fmt_counter(Counter(r.get("engine") for r in keep.values())),
                           f"{mdt(min(r['_t'] for r in keep.values()))} → {mdt(max(r['_t'] for r in keep.values()))}" if keep else "-"])
            if w not in workers:
                workers.append(w)
    print(table(["model", "worker (part file)", "error-free kept", "error lines", *scopes, "kv_cache_dtype field",
                 "engine field", "first → last record"], rows))
    side = Counter((m, x[1]) for m in S.MODELS[:3] for x in sidecar("panel_variants", m))
    print("\nId-sidecar lines per worker (data/fleet/ids/panel_variants; column 4 names the worker that made the record): "
          + "; ".join(f"{m} {w} {n:,}" for (m, w), n in sorted(side.items())))

    print("\n### Each producing node: its Slurm jobs and cards (sacct, read-only), and the launches that wrote its records\n")
    for w in workers:
        node = w.replace("-giants", "")
        log = LOGS / f"{node}-giants.log"
        roles = sorted({p["role"] for p in processes() if p["log"] == log})
        ray = next((mask(p["ray"]) for p in processes() if p["log"] == log and p["ray"]), None)
        print(f"#### {w}: role {', '.join(roles) or '?'}" + (f"; Ray mode: {ray}" if ray else "") + "\n")
        print(table(JOB_HEAD, job_rows(worker_jobs(w))))
        by_launch: dict[tuple, list] = {}       # (launch start, port) -> its row; steps appended in run order
        for run in all_runs():
            if run["node"] != node or run["phase"] != "panel_variants" or not PV.match(run["step"]):
                continue
            model = step_filter(run["step"])["model"]
            ids = step_ids(run["step"])
            end = run["end"] or NOW
            n = sum(1 for r in parts("panel_variants", model) if r["request_id"] in ids and r["_worker"] == w
                    and run["sent_at"] < r["_t"] <= end + timedelta(seconds=1) and not r.get("error"))
            la = launch_for(run)
            if not n or not la:
                continue
            row = by_launch.setdefault((la["start"], la["port"]), [
                f"{mdt(la['start'])} (port {la['port']})", [],
                f"tp {la['tp']}, pp {la['pp']}" + (f", dcp {la['dcp']}" if la["dcp"] else "")
                + (", " + la["backend"] if la["backend"] else "") + f"; mem {la['mem']}, seqs {la['seqs']}"
                + (f", chunk {la['chunk']}" if la["chunk"] else ""),
                f"{la['quant']} / {la['dtype']}", f"{la['kv_flag'] or '(unset)'} / {la['engine_kv']}",
                f"{la['fp8_linear'] or '-'} / {la['moe'] or '-'}", la["attn"] or "-", la["no_fp8"],
                f"{la['kv_tokens']:,}" if la["kv_tokens"] else "-"])
            row[1].append(f"{run['step']} {n:,}")
        rows = [[r[0], ", ".join(r[1]), *r[2:]] for r in by_launch.values()]
        print()
        print(table(["launch", "steps and error-free records it wrote", "parallel", "quantization / dtype",
                     "--kv-cache-dtype / engine kv_cache_dtype", "FP8 linear kernel / MoE backend", "attention",
                     "'no native FP8' lines", "KV cache (tokens)"], rows))
        print()


# ---------------------------------------------------------------------------------------------
# forecast: grn030's remaining steps against its allocation's end
# ---------------------------------------------------------------------------------------------

def squeue_end(job: str) -> datetime | None:
    if not shutil.which("squeue"):
        return None
    try:
        out = subprocess.run(["squeue", "-h", "-M", "granite", "-j", job, "-o", "%e"], capture_output=True, text=True,
                             timeout=60).stdout.split()
    except (OSError, subprocess.TimeoutExpired):
        return None
    ends = [x for x in out if re.match(r"^\d{4}-\d\d-\d\dT", x)]
    return datetime.fromisoformat(ends[0]).replace(tzinfo=MDT) if ends else None


ALIVE_STALE = timedelta(minutes=10)   # giants.py's ALIVE_STALE_S: a node whose alive file is older is gone


def owner_role(owner: str) -> str | None:
    """The role a lease owner's giants.py logged at its latest start (`giants: <name> as <role>`)."""
    roles = [p["role"] for p in processes() if p["name"] == owner]
    return roles[-1] if roles else None


def live_nodes() -> list[dict]:
    """The giants nodes alive now (giants.live_roles' rule: a fresh node-<role>-<host>.alive file),
    each with its worker name, Slurm job and the job's end (live `squeue`)."""
    out = []
    for f in sorted(STATE.glob("node-*.alive")):
        role, _, host = f.name[len("node-"):-len(".alive")].partition("-")
        if role == "none" or NOW - datetime.fromtimestamp(f.stat().st_mtime, timezone.utc) > ALIVE_STALE:
            continue
        procs = [p for p in processes() if p["role"] == role and p["name"].startswith(host + "-")]
        if not procs:
            continue
        node = procs[-1]["name"].replace("-giants", "")
        out.append(dict(role=role, host=host, worker=procs[-1]["name"], node=node, job=node.split("-")[1],
                        end=squeue_end(node.split("-")[1])))
    return out


def live_lease(name: str) -> str | None:
    """The owner of a step's lease if its heartbeat is fresh (giants.lease_holder's rule), else None."""
    d = STATE / f"{name}.lease"
    if not d.is_dir() or not (d / "token").exists() or not (d / "hb").exists():
        return None
    hb = datetime.fromtimestamp((d / "hb").stat().st_mtime, timezone.utc)
    return (d / "token").read_text().split("|")[0] if NOW - hb <= STALE else None


def node_rate(node: str, model: str) -> tuple[int, float] | None:
    """A node's own pace on a model: error-free records over hours of every recent run of that model
    on that node, a run still open counted to now."""
    n, h = 0, 0.0
    for r in all_runs():
        if r["node"] != node or not PV.match(r["step"]) or step_filter(r["step"])["model"] != model \
                or step_filter(r["step"])["priority"] != 1:
            continue
        end = r["end"] or NOW
        ids = step_ids(r["step"])
        n += sum(1 for x in parts("panel_variants", model) if x["request_id"] in ids and x["_worker"] == f"{node}-giants"
                 and r["sent_at"] < x["_t"] <= end + timedelta(seconds=1) and not x.get("error"))
        h += (end - r["sent_at"]).total_seconds() / 3600
    return (n, h) if n and h > 0 else None


def model_loads() -> dict[tuple[str, str], float]:
    """(node, model) -> the last measured load on that node: a step's `=== step` line to its `sending`
    line, where a server was started in between."""
    load: dict[tuple[str, str], float] = {}
    for log in giants_logs():
        ev = events(log)
        for i, (t, msg) in enumerate(ev):
            if not msg.startswith("=== step pv-"):
                continue
            name = msg.split()[-1]
            nxt = ev[i + 1:i + 40]
            started = next((t2 for t2, m2 in nxt if START.match(m2)), None)
            sent = next((t2 for t2, m2 in nxt if S.SEND.match(m2) and m2.startswith(name + "/")), None)
            if started and sent and PV.match(name):
                load[(node_of(log), step_filter(name)["model"])] = (sent - t).total_seconds()
    return load


def simulate_live(nodes: list[dict], rate_of, load: dict, accept_s: float, todo: list[tuple]) -> dict:
    """giants.py's own scheduling, played forward from now: each live node keeps the step it holds,
    then takes its next own step as pick() and mine() do (its role's ORDER; a step another live role
    prefers is left to it; deps settled; no step on two nodes). A step finishes at its node's pace
    (rate_of(node, model), requests per hour), plus that node's load when its model changes; an accept
    costs accept_s on whichever node takes it. A node's job end cuts its step: the requests done by then
    keep their records, and the rest wait for the lease to go stale (STALE) before another node may take
    them. Returns step -> (node, finish time or None, note)."""
    gm = S.giants_module()
    steps = {s["name"]: s for s in gm.STEPS}
    scope = {name for name, _, _ in todo}
    left = {name: n for name, m, n in todo if m}
    fin: dict[str, datetime] = {n: NOW for n in steps if n not in scope}     # settled, or outside the forecast
    out: dict[str, tuple] = {}
    free_from: dict[str, datetime] = {}
    running: dict[str, tuple] = {}          # step -> (node state, end time, "done" or "cut")
    st = [dict(n, t=NOW, model=None, busy=None, dead=False, stuck=None) for n in nodes]

    def unrunnable(model, role):
        return model is not None and (STATE / f"{model}.unrunnable-{role}").exists()

    def start(nd, name, t):
        s = steps[name]
        model = s["model_key"]
        if model is None:
            ld, work = 0.0, accept_s
        else:
            r = rate_of(nd, model)
            if r is None:
                nd["stuck"] = f"stops at {name}: no measured rate for {model} on {nd['node']}"
                out[name] = (nd["node"], None, f"no measured rate for {model} on {nd['node']} ({nd['role']})")
                return
            ld = 0.0 if nd["model"] == model else load.get((nd["node"], model), 0.0)
            work = left[name] / r * 3600
            nd["model"] = model
        end = t + timedelta(seconds=ld + work)
        if nd["end"] and end > nd["end"]:
            if model:   # the requests finished before the cut keep their records
                worked = max(0.0, (nd["end"] - t).total_seconds() - ld)
                left[name] = max(0, left[name] - int(worked / 3600 * rate_of(nd, model)))
            running[name] = (nd, nd["end"], "cut")
        else:
            running[name] = (nd, end, "done")
        nd["busy"] = name

    for nd in st:                            # the steps the live nodes hold now, their model loaded
        for name in sorted(scope):
            if live_lease(name) == nd["worker"] and name in left:
                nd["model"] = steps[name]["model_key"]
                start(nd, name, NOW)
                break
    while True:
        alive = [nd for nd in st if not nd["dead"] and not nd["stuck"]]
        idle = [nd for nd in alive if nd["busy"] is None and nd["t"] is not None]
        t_run = min((e for _, e, _ in running.values()), default=None)
        t_idle = min((nd["t"] for nd in idle), default=None)
        if t_run is None and t_idle is None:
            break
        if t_run is not None and (t_idle is None or t_run <= t_idle):
            name = min(running, key=lambda k: running[k][1])
            nd, t, kind = running.pop(name)
            nd["busy"], nd["t"] = None, t
            if kind == "done":
                fin[name] = t
                out[name] = (nd["node"], t, "")
            else:
                nd["dead"] = True
                free_from[name] = t + STALE
                out[name] = (nd["node"], None, f"cut by {nd['node']}'s job end ({mdt(t)}); {left.get(name, 0):,} left")
            continue
        nd = min(idle, key=lambda x: x["t"])
        t = nd["t"]
        if nd["end"] and t >= nd["end"]:
            nd["dead"] = True
            continue
        live = {x["role"] for x in st if not x["dead"] and (x["end"] is None or t < x["end"])}
        cands = [s for name, s in steps.items()
                 if name in scope and name not in fin and name not in running and free_from.get(name, NOW) <= t
                 and nd["role"] in s["roles"] and all(d in fin and fin[d] <= t for d in s["deps"])
                 and not unrunnable(s["model_key"], nd["role"])
                 and (nd["role"] in s["prefer"] or not any(r in live and not unrunnable(s["model_key"], r)
                                                          for r in s["prefer"]))]
        cands = [s for s in cands if s["name"] in gm.ORDER[nd["role"]]]
        if cands:
            s = min(cands, key=lambda s: gm.ORDER[nd["role"]].index(s["name"]))
            start(nd, s["name"], t)
            if nd["stuck"]:
                nd["busy"] = None
            continue
        # nothing of its own yet: wait for the next step another node finishes, else stop
        later = [e for _, e, _ in running.values() if e > t] + [f for f in free_from.values() if f > t]
        nd["t"] = min(later) if later else None
        if nd["t"] is None:
            nd["dead"] = True
    for nd in st:
        if nd["stuck"]:
            out.setdefault("_notes", []).append(f"{nd['node']} {nd['stuck']}")
    return out


def section_forecast() -> None:
    print(f"## Forecast, not a measurement: the remaining steps against grn030's allocation's end (read {mdt(NOW)})\n")
    left = [s for s in step_order() if not marker(s) and s not in deferred()]
    if not left:
        print("Nothing is left to run: every rewrite-check and accept step is done or deferred (giants.py DEFERRED). "
              "No forecast.\n")
        return
    end = squeue_end("2063860")
    if end is None:
        print("squeue gave no end time for job 2063860: no forecast\n")
        return
    print(f"- grn030's job 2063860 ends {mdt(end)} (live `squeue`): {(end - NOW).total_seconds() / 3600:.1f} h from now")
    print("- two scenarios, each with grn030's rates at three paces (pooled, slowest run, fastest run):")
    print("  - **live leases**: giants.py's own scheduling played forward with the nodes alive now; each node keeps "
          "the step it holds and finishes it at its own measured pace, then takes its next own step as "
          "pick()/mine() would; an accept runs on whichever node takes it first;")
    print("  - **grn030 alone**: what happens if every other node is lost now: grn030 runs every remaining step, "
          "in its order (giants.py: 'with no rtx or a100 node alive, the h200 node runs every step, in the order "
          "of STEPS'; a stale lease is taken over)")
    print("- a change of model costs that node's last measured load (its `=== step` line to its `sending` line); "
          "an accept costs its marker's seconds\n")
    fin_runs = [r for r in all_runs() if r["node"].startswith("grn030") and r["how"] == "result" and PV.match(r["step"])
                and step_filter(r["step"])["priority"] == 1]
    rates: dict[str, list[tuple[str, int, float]]] = {}
    for r in fin_runs:
        model = step_filter(r["step"])["model"]
        n = len([x for x in parts("panel_variants", model) if x["request_id"] in step_ids(r["step"])
                 and x["_worker"] == f"{r['node']}-giants" and r["sent_at"] < x["_t"] <= r["end"] + timedelta(seconds=1)
                 and not x.get("error")])
        rates.setdefault(model, []).append((r["step"], n, (r["end"] - r["sent_at"]).total_seconds() / 3600))
    rows = [[m, s, f"{n:,}", f"{h:.2f}", f"{n / h:.1f}"] for m, xs in rates.items() for s, n, h in xs]
    print("Inputs: grn030's finished recent runs\n")
    print(table(["model", "step", "error-free records in the run", "hours", "requests per hour"], rows))
    scen = {"pooled": {m: sum(n for _, n, _ in xs) / sum(h for _, _, h in xs) for m, xs in rates.items()},
            "slowest run": {m: min(n / h for _, n, h in xs) for m, xs in rates.items()},
            "fastest run": {m: max(n / h for _, n, h in xs) for m, xs in rates.items()}}
    print("\nRates used (requests per hour): " + "; ".join(
        f"{k}: " + ", ".join(f"{m} {v:.1f}" for m, v in sc.items()) for k, sc in scen.items()))
    loads = model_loads()
    load = {m: s for (nd, m), s in loads.items() if nd.startswith("grn030")}
    acc = [int(p.read_text().split()[1].rstrip("s")) for p in STATE.glob("accept-*.done")]
    accept_s = statistics.median(acc) if acc else 60
    print("Model loads (s, last measured on grn030): " + ", ".join(f"{m} {s:.0f}" for m, s in load.items())
          + f"; accept: {accept_s:.0f} s (median of the accept markers)\n")

    order = [s for s in step_order() if s not in deferred() and s != "accept-final"]
    todo = []
    for name in order:
        if (STATE / f"{name}.done").exists():
            continue
        if PV.match(name):
            rec = step_records(name)
            todo.append((name, step_filter(name)["model"], len(rec["ids"]) - len(rec["ok"])))
        else:
            todo.append((name, None, 0))
    rec_chunks = Counter(chunk_of(json.loads(x)["problem_id"]) for x in open(DATA / "inputs" / "problems.jsonl", encoding="utf-8")
                         if x.strip() and int(json.loads(x)["priority"]) == 1)
    done_acc = [c for c in range(1, 7) if (STATE / f"accept-rec{c}.done").exists()]

    # --- scenario 1: live leases ---------------------------------------------------------------
    nodes = live_nodes()
    print("### Scenario 1, live leases: the nodes alive now, each at its own pace\n")
    nrows = []
    for nd in nodes:
        held = next((n for n, _, _ in todo if live_lease(n) == nd["worker"]), None)
        own = {m: node_rate(nd["node"], m) for m in ("panel-glm", "panel-deepseek", "panel-qwen")}
        nrows.append([nd["node"], nd["role"], mdt(nd["end"]) if nd["end"] else "?", held or "-",
                      "; ".join(f"{m} {n:,} in {h:.2f} h = {n / h:.1f}/h" for m, x in own.items() if x for n, h in [x]) or "-",
                      ", ".join(f"{m} {s:.0f} s" for (nn, m), s in loads.items() if nn == nd["node"]) or "-"])
    print(table(["node", "role", "job ends (live `squeue`)", "step it holds now", "its own recent runs per model (every run, an open one to now)",
                 "its last measured loads"], nrows))
    print("\ngrn030 goes at each scenario's rates; every other node at its own pace above (no pace, no forecast for "
          "that node's step).\n")
    live_out = {}
    for k, sc in scen.items():
        def rate_of(nd, model, sc=sc):
            if nd["node"].startswith("grn030"):
                return sc.get(model)
            x = node_rate(nd["node"], model)
            return x[0] / x[1] if x else None
        live_out[k] = simulate_live(nodes, rate_of, loads, accept_s, todo)
    rows = []
    for name, model, left in todo:
        cells = []
        for k in scen:
            o = live_out[k].get(name)
            cells.append("-" if o is None else (f"{mdt(o[1])} ({o[0].split('-')[0]})" + (" (after grn030's end)" if o[1] > end else "")
                                                 if o[1] else f"{o[2]}"))
        rows.append([name, model or "(cpu)", f"{left:,}" if model else "-"] + cells)
    print(table(["step", "model", "requests without a record now", *[f"finishes ({k}; node)" for k in scen]], rows))
    print("\n('-': not reached in that scenario: a step it needs is not done, or no live node may run it.)")
    for k in scen:
        notes = live_out[k].get("_notes", [])
        acc_t = {int(n[10]): live_out[k][n][1] for n, _, _ in todo if n.startswith("accept-rec") and live_out[k].get(n)
                 and live_out[k][n][1]}
        before = sorted(done_acc + [c for c, t in acc_t.items() if t <= end])
        after = sorted(c for c, t in acc_t.items() if t > end)
        never = [c for c in range(1, 7) if c not in before and c not in after]
        print(f"- {k}: recent chunks accepted by grn030's end: {before} ({sum(rec_chunks[c] for c in before)} of "
              f"{sum(rec_chunks.values())} recent problems); accepted later, by another node: "
              + (", ".join(f"{c} at {mdt(acc_t[c])}" for c in after) or "none")
              + f"; not accepted: {never} ({sum(rec_chunks[c] for c in never)} problems)"
              + (f"; {'; '.join(notes)}" if notes else ""))

    # --- scenario 2: grn030 alone ------------------------------------------------------------
    print("\n### Scenario 2, grn030 alone: what happens if every other node is lost now\n")
    running = next((n for n in order if (STATE / f"{n}.lease").is_dir()
                    and owner_role((STATE / f"{n}.lease" / "token").read_text().split("|")[0]) == "h200"
                    and (STATE / f"{n}.lease" / "token").read_text().startswith("grn030")), None)
    loaded0 = step_filter(running)["model"] if running and PV.match(running) else None
    print(f"Running on grn030 now: {running or 'nothing'}; remaining steps in order: {len(todo)}\n")
    finish: dict[str, dict[str, str]] = {}
    for k, sc in scen.items():
        t, loaded, unknown, beyond = NOW, loaded0, False, False
        for name, model, left in todo:
            if unknown or beyond:
                # no time can be given past a step without a rate; "after the end" still holds once one was
                finish.setdefault(name, {})[k] = "after the end" if beyond else "-"
                continue
            if model is None:
                t += timedelta(seconds=accept_s)
            elif model not in sc:
                # no grn030 rate for this model's rewrite checks (it never ran them there)
                beyond, unknown = t > end, t <= end
                finish.setdefault(name, {})[k] = (f"after the end (starts after {mdt(t)}; no grn030 rate for {model})"
                                                  if beyond else f"unknown: no grn030 rate for {model}")
                continue
            else:
                if model != loaded:
                    t += timedelta(seconds=load.get(model, 0))
                    loaded = model
                t += timedelta(hours=left / sc[model])
            finish.setdefault(name, {})[k] = (mdt(t) + (" (after the end)" if t > end else ""))
    rows = [[name, model or "(cpu)", f"{left:,}" if model else "-"] + [finish[name][k] for k in scen]
            for name, model, left in todo]
    print(table(["step", "model", "requests without a record now", *[f"finishes ({k})" for k in scen]], rows))
    print()
    for k in scen:
        ok = done_acc + [int(n[10]) for n, _, _ in todo if n.startswith("accept-rec") and finish[n][k] != "-"
                         and "after" not in finish[n][k] and not finish[n][k].startswith("unknown")]
        print(f"- {k}: recent chunks accepted by the end: {sorted(ok)} ({sum(rec_chunks[c] for c in ok)} of "
              f"{sum(rec_chunks.values())} recent problems); not accepted: {[c for c in range(1, 7) if c not in ok]} "
              f"({sum(rec_chunks[c] for c in range(1, 7) if c not in ok)} problems)")

    # what scenario 2 leaves out: steps a live node of another role holds now (giants.py gives a held
    # step to no other node while its lease is fresh), and the jobs that could become giants nodes
    held = []
    for name, model, left in todo:
        owner = live_lease(name)
        if owner is None or owner_role(owner) in (None, "h200"):
            continue
        rec = step_records(name) if PV.match(name) else None
        hb = datetime.fromtimestamp((STATE / f"{name}.lease" / "hb").stat().st_mtime, timezone.utc)
        held.append([name, owner, owner_role(owner), mdt(hb), f"{len(rec['ok']):,} of {len(rec['ids']):,}" if rec else "-",
                     f"{left:,}" if model else "-"])
    print("\nScenario 2 counts on grn030 the steps that a live node of another role holds now (role as its giants.py "
          "logged it):\n")
    print(table(["step", "lease owner", "owner's role", "last heartbeat", "error-free records", "requests without one"], held)
          if held else "(none)")
    print("\nNot counted in either scenario: the 8x RTX PRO 6000 job(s) that dispatch21 places giants on as an rtx node, "
          "and the holder jobs queued for the giants, until they start (live `squeue`):\n")
    try:
        out = subprocess.run(["squeue", "-h", "-M", "granite", "-j", ",".join(PENDING_RTX + HOLDER_JOBS),
                              "-o", "%i|%j|%T|%r|%S|%b"], capture_output=True, text=True, timeout=60).stdout
        lines = [x.split("|") for x in out.splitlines() if x.count("|") == 5]
        print(table(["job", "name", "state", "reason", "Slurm's start time or estimate", "GPUs"], lines) if lines
              else "(none listed)")
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"squeue failed: {exc!r}")
    print()


SECTIONS = dict(steps=section_steps, qwen=section_qwen, interruptions=section_interruptions, recent=section_recent,
                chunks=section_chunks, producers=section_producers, forecast=section_forecast)

if __name__ == "__main__":
    for name in sys.argv[1:] or SECTIONS:
        SECTIONS[name]()
