"""Response 3, Step C at the calibration boundary: where each panel step ran, on what hardware and KV
cache, what it sent and kept, and what interrupted it, read from what the giants programme left on the
runner's machine.

Why this script: the partial draft of 14 Oct 22:57 stopped in the middle of Step C. Since then Qwen's
rewrite checks moved to another node and card type (notch366's A100s, one pipeline over a Ray cluster),
grn030's programme was restarted at the calibration boundary, DeepSeek-R1's fp8 KV cache was checked
again, accept-cal ran, and the recent split started chunk by chunk on two nodes. The update states each
of these with its evidence, and every number in it must come from a script; `steps.py` reads only
grn030's logs, so this one reads every node's. It only reads:

  data/fleet/giants/*.done, *.lease/, .stale-*.lease-*/   step markers, leases held now, leases taken over
  data/fleet/logs/<node>-<job>-giants.log                 each node's steps, sends, results (MDT)
  data/fleet/logs/<node>-<job>-giants-<model>.server.log  every vLLM launch: header in UTC, vLLM's lines in MDT
  data/fleet/parts/<phase>/<model_key>/<worker>.jsonl     every record line (text cut before parsing)
  data/fleet/ids/<phase>/<model_key>/<worker>.tsv         the runner's id sidecars (written per completion)
  data/requests/panel_variants.jsonl, data/inputs/problems.jsonl
  data/fleet/giants/kvtest/*.json                         fp8 KV references and checks
  data/fleet/observations.md                              the runner's dated notes (quoted by line number)
  Response_for_experiments/response_1/code/giants.py      its DEFERRED set and git history (as text: it
                                                          cannot be imported without vLLM)
  $AIMO_LOGS/relaunch26.log (optional, outside the repository) and a live `squeue` reading of the
  jobs' end times (optional; read-only)

It never reads reply texts or official labels, and it writes nothing: it sets sys.dont_write_bytecode
before importing steps.py, so not even code/__pycache__/ is written. Its subprocesses (`git log`,
`git show`, `squeue`) only read.

    .venv/bin/python Response_for_experiments/response_3/code/stepc_status.py [steps qwen interruptions recent]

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
NOW = datetime.now(MDT)
PV = re.compile(r"^pv-(cal|pool|rec(\d))-(qwen|deepseek|glm)(?:-([hr]))?$")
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
    process restarting or moving to another step first (a cut)."""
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
                again = msg2.startswith("giants: ") or msg2 == f"=== step {step}"
                run.update(end=t2, how="restart" if again else "next step", next_line=msg2[:90])
                break
            p = S.PROGRESS.match(msg2)
            if p and p.group(1) == step and p.group(2) == phase:
                run["last_progress"] = (t2, int(p.group(3)), int(p.group(4)), int(p.group(5)), int(p.group(6)))
        out.append(run)
    return out


def all_runs() -> list[dict]:
    return sorted((r for log in giants_logs() for r in runs(log)), key=lambda r: r["sent_at"])


def step_lines(name: str) -> list[tuple[str, datetime]]:
    return [(node_of(log), t) for log in giants_logs() for t, msg in events(log) if msg == f"=== step {name}"]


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
    return f"leased: {token_text(d)}" if d.is_dir() else None


def deferred() -> set[str]:
    """giants.py's DEFERRED set, read from its text (giants.py cannot be imported without vLLM)."""
    m = re.search(r"^DEFERRED = \{(.*?)\}", GIANTS_PY.read_text(), re.M)
    return set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()


def step_order() -> list[str]:
    """The rewrite-check and accept steps, in the order the latest h200 process logged them."""
    h200 = [p for p in processes() if p["role"] == "h200"]
    return [s for s in h200[-1]["order"] if s.startswith(("pv-", "accept-"))]


def status(name: str) -> str:
    return marker(name) or lease(name) or ("deferred (giants.py DEFERRED)" if name in deferred() else "pending")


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
            name = msg.split()[-1]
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
                split = int(view.split("-")[0])
                print(f"- The accept ran on a view of the merged records, `.accept-view-{view}`: records of splits <= {split} "
                      f"(giants.panel_records_through). Its last field is the pid of the giants.py that ran it.")
                for model in S.MODELS[:3]:
                    later = [r for r in parts("panel_variants", model) if int(r["priority"]) > split and r["_t"] <= cpu_t]
                    print(f"- {model}: records of a later split already in the parts at {mdt(cpu_t)}, which the view "
                          f"left out: {len(later):,}")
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
            print(f"- cut: {run['step']} on {run['node']}, {run['n']:,} sent {mdt(run['sent_at'])}, next line of that log "
                  f"{mdt(run['end'])}: {run['next_line']}")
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
                             "; ".join(f"{a} {b}" for a, b in la["fatal"][:3]) or "-", mdt(la["last_line"])])
    print(table(["server log", "launch", "port", "parallel", "--kv-cache-dtype", "ready", "SIGTERM received", "fatal lines",
                 "last vLLM line"], rows))

    print("\n### fp8 KV cache: the 15 Oct re-check against 14 Oct (data/fleet/giants/kvtest)\n")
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
        print("\nThe 14 Oct bf16 reference survives only as that check's `nll_bf16` (the file was rewritten on 15 Oct). "
              "Two bf16 servers on placement 2, a day apart, scored the same answers:\n")
        prev = {r["request_id"]: r["nll_bf16"] for r in old["records"]}
        rows = [[r["request_id"].split("|", 2)[2], r["answer_tokens"], f"{prev[r['request_id']]:.5f}", f"{r['nll']:.5f}",
                 f"{r['nll_repeat']:.5f}", f"{r['nll'] - prev[r['request_id']]:+.5f}"]
                for r in ref["records"] if r["request_id"] in prev]
        print(table(["answer", "answer tokens", "bf16 14 Oct", "bf16 15 Oct", "15 Oct repeat", "15 Oct - 14 Oct"], rows))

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
            if p:
                last[p.group(1)] = (t, f"{p.group(3)}/{p.group(4)} done, {p.group(5)} tok/s, {p.group(6)} errors", node_of(log))
            elif r:
                last[r.group(1)] = (t, r.group(3), node_of(log))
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


SECTIONS = dict(steps=section_steps, qwen=section_qwen, interruptions=section_interruptions, recent=section_recent)

if __name__ == "__main__":
    for name in sys.argv[1:] or SECTIONS:
        SECTIONS[name]()
