"""Response 2 §5.1, §5.3 and §6.5: interrupted base unit runs and what they re-sent (read-only).

    .venv/bin/python Response_for_experiments/response_2/code/interruptions.py [--sacct]

**Unit runs.** A unit run is one worker's run of one base unit. It starts at "<unit>: sending N
requests" (or "help <unit>: ...") and ends at "done <unit>" or "helped <unit>". A run that ends
any other way is interrupted:
- SERVER DIED during the run;
- a new worker process ("worker ...: vram=");
- the next unit starting;
- the log stopping.

Whatever an interrupted run had sent and not recorded was lost. Some worker sent it again later.

**In flight at the interruption.**
- Old code (no "in flight" in the progress lines): the runner sends its todo list in base.jsonl
  order through 1.5 x --max-num-seqs FIFO slots. So in flight = min(slots, N - this run's
  error-free records of the unit), counting records up to 120 s after the run's last log line.
- New code (f8b975b): the last "k in flight" progress reading.

**Being generated at the cut.** vLLM's last "Running: X reqs" line in the worker's server log, at
most 60 s after the run's last log line. X + Y ("Waiting") cross-checks the in-flight count.

**Distinct requests re-sent.**
- Old code: the sent set is a prefix of todo, which is the unit's requests minus those with an
  error-free record before the run began.
- New code: approximated by the first k requests still open.

**The 10 Oct 18:06-18:07 rows** (Response 1 §7.6) come from the abort records instead. The only
interrupted run the logs show then (grn075-g3, low rec b03) had every request fail to connect, so
no draw was lost there.

**--sacct** also checks each "allocation preempted / time limit" event against Slurm accounting
(read-only `sacct`).
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CELLS, FLEET, GPU_OF_HOST, LOGS, MDT, PARTS, host_of, md_table, mdt, meta,  # noqa: E402
                    requests, unit_of, unit_requests, utc, utc_of_local)

LINE = re.compile(r"^\[(\d\d-\d\d \d\d:\d\d:\d\d)\] (.*)$")
SEND = re.compile(r"^(help )?(\S+): sending (\d+) requests")
PROG = re.compile(r"^(help )?(\S+): (\d+)/(\d+) done, \d+ tok/s, \d+ errors(?:, (\d+) skipped, (\d+) in flight)?")
END = re.compile(r"^(done|helped) (\S+):")
DIED = re.compile(r"^SERVER DIED (?:on|helping) (\S+) \((\d+)x\)")
START = re.compile(r"^worker \S+: vram=")
CAUSES = {
    "A": "10 Oct 18:18 grn073 worker restart (first evening)",
    "B": "10 Oct 20:22 grn030 fleet workers stopped",
    "C": "allocation preempted / time limit",
    "D": "11 Oct 19:06 grn030 restart",
    "E": "11 Oct 21:05 operator SIGTERM of grn074 (features)",
    "F": "12 Oct 01:08 dispatch13 died",
    "G": "12 Oct 03:03 SIGTERM of 9 old-code workers (user-approved)",
    "H": "12 Oct 03:33 grn030 fleet worker stopped (relaunch gap)",
}


def log_lines(path: Path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            m = LINE.match(raw.rstrip("\n"))
            if m:
                yield utc_of_local(m.group(1)), m.group(2)


def runs_of(log: Path) -> list[dict]:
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
        elif (s := SEND.match(msg)):
            close("next unit started")
            cur = dict(unit=s.group(2), helper=bool(s.group(1)), n=int(s.group(3)), t0=t, t1=t, inflight=None)
        elif cur is None:
            continue
        elif (p := PROG.match(msg)) and p.group(2) == cur["unit"]:
            cur["t1"] = t
            if p.group(6) is not None:
                cur["inflight"] = int(p.group(6))
        elif (e := END.match(msg)) and e.group(2) == cur["unit"]:
            cur["t1"] = t
            close("done")
        elif (d := DIED.match(msg)) and d.group(1) == cur["unit"]:
            close("server died")
        elif cur["unit"] in msg:                    # "<unit>: retrying ...", "<unit> retry: ..."
            cur["t1"] = t
    close("log stops")
    return out


def server_info(path: Path):
    heads, stats = [], []
    if not path.exists():
        return heads, stats
    hre = re.compile(r"^=== (\S+) .*--max-num-seqs (\d+)")
    sre = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) .*Running: (\d+) reqs, Waiting: (\d+) reqs")
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("=== "):
                h = hre.match(line)
                if h:
                    heads.append((utc(h.group(1)), int(h.group(2))))
            elif "Running:" in line:
                s = sre.search(line)
                if s:
                    stats.append((utc_of_local(s.group(1)), int(s.group(2)), int(s.group(3))))
    return heads, stats


def cause(worker: str, t1: datetime) -> str | None:
    t = mdt(t1, "%m-%d %H:%M")
    if worker == "grn075-2153193-g3" and t.startswith("10-10 18:07"):
        return None
    if worker == "grn073-2155457-g0" and t.startswith("10-10 18:18"):
        return "A"
    if worker.startswith("grn030") and t.startswith("10-10 20:22"):
        return "B"
    if worker.startswith("grn030") and t.startswith("10-11 19:06"):
        return "D"
    if worker.startswith("grn074") and t.startswith("10-11 21:0"):
        return "E"
    if t.startswith("10-12 01:08"):
        return "F"
    if t.startswith("10-12 03:0"):
        return "G"
    if worker.startswith("grn030") and t.startswith("10-12 03:3"):
        return "H"
    return "C"


def main() -> None:
    units = unit_requests()
    unit_set = {u: set(v) for u, v in units.items()}
    unit_by_id = {r["request_id"]: unit_of(r) for r in requests()}
    by_worker, first_ok, kept_start = defaultdict(list), {}, {}
    aborted = defaultdict(list)          # (worker, unit) -> abort records (10 Oct 18:06-18:07)
    for cell in CELLS:
        for path in sorted((PARTS / cell).glob("*.jsonl")):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    m = meta(line)
                    t = utc(m["utc"])
                    ok = not m.get("error")
                    by_worker[path.stem].append((m["request_id"], t, ok))
                    if m.get("finish_reason") == "abort":
                        aborted[(path.stem, unit_by_id[m["request_id"]])].append((m["request_id"], t, m.get("completion_tokens") or 0))
                    if ok:
                        first_ok[m["request_id"]] = min(first_ok.get(m["request_id"], t), t)
                        kept_start[m["request_id"]] = t - timedelta(seconds=float(m.get("seconds") or 0))

    rows = []
    for log in sorted(LOGS.glob("*.worker.log")):
        worker = log.name[: -len(".worker.log")]
        runs = [r for r in runs_of(log) if r["unit"].startswith("base__") and r["end"] != "done"]
        if not runs:
            continue
        heads, stats = server_info(LOGS / f"{worker}.server.log")
        for r in runs:
            c = cause(worker, r["t1"])
            if c is None:
                continue
            ids, t0, t1 = unit_set[r["unit"]], r["t0"], r["t1"]
            mine = {rid for rid, t, ok in by_worker.get(worker, []) if ok and rid in ids
                    and t0 - timedelta(seconds=5) <= t <= t1 + timedelta(seconds=120)}
            head = [h for h in heads if h[0] <= t0]
            slots = int(head[-1][1] * 1.5) if head else r["n"]
            todo = [rid for rid in units[r["unit"]] if not (rid in first_ok and first_ok[rid] < t0)]
            if r["inflight"] is None:
                inflight = min(slots, r["n"] - len(mine))
                lost = [rid for rid in todo[: len(mine) + inflight] if rid not in mine]
            else:
                inflight = r["inflight"]
                open_ = [rid for rid in todo if not (rid in first_ok and first_ok[rid] <= t1 + timedelta(seconds=120))]
                lost = open_[:inflight]
            st = [x for x in stats if t0 <= x[0] <= t1 + timedelta(seconds=60)]
            running, waiting = (st[-1][1], st[-1][2]) if st else (0, 0)
            still_open = [rid for rid in ids if not (rid in first_ok and first_ok[rid] <= t1 + timedelta(seconds=120))]
            back_later = all(kept_start[rid] > t1 for rid in still_open)
            rows.append(dict(cell=r["unit"].split("__")[1], unit=r["unit"], worker=worker, cause=c, t1=t1,
                             end=r["end"], new_code=r["inflight"] is not None, recorded=len(mine), inflight=inflight,
                             lost=lost, running=running, waiting=waiting, back_later=back_later))

    print("## Interrupted base unit runs (§5.1)\n")
    print(md_table(["last log line (MDT)", "worker", "unit", "cause", "ended by", "recorded in run", "in flight",
                    "engine running", "engine waiting"],
                   [[mdt(r["t1"], "%d Oct %H:%M:%S"), r["worker"], r["unit"], r["cause"], r["end"], r["recorded"],
                     r["inflight"], r["running"], r["waiting"]] for r in sorted(rows, key=lambda r: r["t1"])],
                   right={5, 6, 7, 8}))

    # The 10 Oct 18:06-18:07 aborts (Response 1 §7.6), from the records: per (worker, unit) run,
    # "being generated" = aborted with completion_tokens > 0; "kept other draws" = that worker had
    # error-free records of the same unit before the first abort.
    abort_rows = []
    for (worker, unit), ab in sorted(aborted.items()):
        t_first = min(t for _, t, _ in ab)
        kept_before = sum(1 for rid, t, ok in by_worker[worker] if ok and rid in unit_set[unit] and t < t_first)
        abort_rows.append(dict(cell=unit.split("__")[1], worker=worker, unit=unit, n=len(ab),
                               ids={rid for rid, _, _ in ab}, generating=sum(1 for _, _, tok in ab if tok > 0),
                               kept_before=kept_before, when=mdt(t_first, "%d Oct %H:%M:%S")))
    print("\n## 10 Oct 18:06-18:07 aborted runs (from the records; §5.1, §5.2)\n")
    print(md_table(["first abort (MDT)", "worker", "unit", "aborted", "with tokens > 0", "error-free records of the unit before"],
                   [[a["when"], a["worker"], a["unit"], a["n"], a["generating"], a["kept_before"]] for a in abort_rows],
                   right={3, 4, 5}))

    print("\n## Per cell (§5.1)\n")
    keys = ("runs", "resent", "distinct", "generating", "kept_other", "engine")
    out, tot = [], Counter()
    for cell in CELLS:
        rs = [r for r in rows if r["cell"] == cell]
        ab = [a for a in abort_rows if a["cell"] == cell]
        v = dict(runs=len(rs) + len(ab), resent=sum(r["inflight"] for r in rs) + sum(a["n"] for a in ab),
                 distinct=len({x for r in rs for x in r["lost"]} | {x for a in ab for x in a["ids"]}),
                 generating=sum(r["running"] for r in rs) + sum(a["generating"] for a in ab),
                 kept_other=sum(r["running"] for r in rs if r["recorded"] > 0)
                 + sum(a["generating"] for a in ab if a["kept_before"] > 0),
                 engine=sum(r["running"] + r["waiting"] for r in rs))
        tot.update(v)
        out.append([cell] + [f"{v[k]:,}" for k in keys])
    out.append(["total"] + [f"{tot[k]:,}" for k in keys])
    print(md_table(["model_key", "interrupted runs", "in flight, re-sent", "distinct re-sent", "being generated at the cut",
                    "of which in runs that kept other draws", "engine running + waiting (cross-check; no 18:06 rows)"], out))
    n_req = sum(len(v) for v in units.values())
    print(f"\nrequests whose kept draw replaced a first draw cut while generating, in a run that kept others: "
          f"{tot['kept_other']:,} of {n_req:,} = {tot['kept_other'] / n_req:.1%}")
    print(f"log-based rows only: in flight {sum(r['inflight'] for r in rows):,}, engine running + waiting "
          f"{sum(r['running'] + r['waiting'] for r in rows):,}")

    print("\n## Per cause (§5.1)\n")
    out = []
    for c in sorted(CAUSES):
        rs = [r for r in rows if r["cause"] == c]
        out.append([c, CAUSES[c], len(rs), f"{sum(r['inflight'] for r in rs):,}", sum(r["running"] for r in rs),
                    sum(1 for r in rs if r["recorded"] == 0)])
    print(md_table(["", "cause", "runs", "re-sent", "being generated", "runs with nothing kept"], out, right={2, 3, 4, 5}))
    events = sorted({(r["worker"].rsplit("-", 1)[0], mdt(r["t1"], "%d Oct %H:%M")[:-1]) for r in rows if r["cause"] == "C"})
    print(f"\ncause C: {sum(1 for r in rows if r['cause'] == 'C')} runs, "
          f"{len({(w, t) for w, t in events})} allocation events (host-job, 10-minute window), "
          f"{len({w.split('-')[1] for w, t in events})} jobs")
    print("every request open at an interruption has a kept record that started after it:",
          all(r["back_later"] for r in rows))
    print("runs counted with the new code's in-flight reading:", sum(1 for r in rows if r["new_code"]))
    print("distinct-request reconstruction equal to the in-flight count in every run:",
          all(len(r["lost"]) == r["inflight"] for r in rows),
          [(r["worker"], r["unit"], len(r["lost"]), r["inflight"]) for r in rows if len(r["lost"]) != r["inflight"]])
    done = FLEET / "giants" / "orig-deepseek.done"
    if done.exists():
        print("giants orig-deepseek.done written at", mdt(datetime.fromtimestamp(os.stat(done).st_mtime, timezone.utc).replace(tzinfo=None), "%d Oct %H:%M:%S"))

    print("\n## Worker processes started on grn030 on 12 Oct 03:35-03:36 (the stray node.sh) and base requests they sent\n")
    for log in sorted(LOGS.glob("grn030-*.worker.log")):
        seg_start, sent = None, 0
        for t, msg in list(log_lines(log)) + [(None, "worker END: vram=")]:
            if START.match(msg):
                if seg_start is not None:
                    print(f"  {log.name[:-11]}: process started {mdt(seg_start, '%d Oct %H:%M:%S')}, base units sent: {sent}")
                seg_start, sent = None, 0
                if t is not None and mdt(t, "%m-%d %H:%M") in ("10-12 03:35", "10-12 03:36"):
                    seg_start = t
            elif seg_start is not None and SEND.match(msg) and "base__" in msg:
                sent += 1

    print("\n## SERVER DIED lines naming a base unit (§5.1 method, §6.5)\n")
    tally, kinds = Counter(), {}
    for log in sorted(LOGS.glob("*.worker.log")):
        worker, state, deaths, times = log.name[: -len(".worker.log")], None, 0, []
        for t, msg in log_lines(log):
            if msg.startswith("start server"):
                state = "starting"
            elif msg.startswith("server ready"):
                state = "ready"
            elif (d := DIED.match(msg)) and d.group(1).startswith("base__"):
                deaths += 1
                times.append(t)
                tally[(d.group(1).split("__")[1], state, GPU_OF_HOST.get(host_of(worker), "?"),
                       mdt(t, "%d Oct") if host_of(worker) == "grn030" else "")] += 1
        if deaths:
            failed, kv, free = set(), set(), set()
            with open(LOGS / f"{worker}.server.log", encoding="utf-8", errors="replace") as f:
                for line in f:
                    pid = re.match(r"\(EngineCore pid=(\d+)\)", line)
                    if not pid:
                        continue
                    if "EngineCore failed to start" in line:
                        failed.add(pid.group(1))
                    if "To serve at least one request with the model's max seq len" in line:
                        kv.add(pid.group(1))
                    if "Free memory on device" in line:
                        free.add(pid.group(1))
            kinds[worker] = (deaths, f"{mdt(min(times), '%d Oct %H:%M')} – {mdt(max(times), '%d Oct %H:%M')}",
                             len(failed), len(failed & kv), len(failed & free))
    print(md_table(["model_key", "server state when it died", "GPU", "date (grn030)", "lines"],
                   [list(k) + [n] for k, n in sorted(tally.items(), key=lambda kv: (kv[0][0], str(kv[0][1])))], right={4}))
    print(f"\ntotal {sum(tally.values())}; while starting {sum(n for k, n in tally.items() if k[1] == 'starting')}")
    print(md_table(["worker", "base SERVER DIED lines", "when (MDT)", "failed engines in its server log (all phases)",
                    "of which KV-cache ValueError", "of which free-memory ValueError"],
                   [[w] + list(v) for w, v in sorted(kinds.items())], right={1, 3, 4, 5}))

    print("\n## Code-change restarts and helper runs (§5.3)\n")
    prev_kind, open_at_restart, helpers = Counter(), 0, Counter()
    for log in sorted(LOGS.glob("*.worker.log")):
        prev, cur_open = None, None
        for t, msg in log_lines(log):
            if "code changed, exiting for a restart" in msg:
                prev_kind[re.sub(r"\s.*", "", re.sub(r"^(help )?\S+: (sending|\d+/\d+ done).*", r"progress", prev or ""))] += 1
                open_at_restart += cur_open is not None
            if (s := SEND.match(msg)):
                cur_open = s.group(2)
                if s.group(1) and "base__" in s.group(2):
                    helpers["help runs started"] += 1
            elif END.match(msg) or START.match(msg) or DIED.match(msg):
                if (e := END.match(msg)) and e.group(1) == "helped" and "base__" in e.group(2):
                    helpers["help runs finished (helped)"] += 1
                cur_open = None
            prev = msg
    print("code-change restart lines, by the first word of the line before:", dict(prev_kind))
    print("code-change restarts while a unit run was open:", open_at_restart)
    print("base helper runs:", dict(helpers))

    if "--sacct" in sys.argv:
        sacct_check(rows)


def sacct_check(rows: list[dict]) -> None:
    """Each cause-C event against Slurm accounting: a PREEMPTED/TIMEOUT record of its job ending
    0-180 s after the run's last log line."""
    print("\n## sacct check of cause C (read-only Slurm accounting)\n")
    if not shutil.which("sacct"):
        print("sacct not available here")
        return
    recs = []
    for cluster, pred in ((None, lambda h: h.startswith("grn")), ("notchpeak", lambda h: h.startswith("notch"))):
        jobs = sorted({r["worker"].split("-")[1] for r in rows if r["cause"] == "C" and pred(host_of(r["worker"]))})
        if not jobs:
            continue
        out = subprocess.run(["sacct"] + (["-M", cluster] if cluster else []) + ["-D", "-X", "-P", "-n", "-S", "2026-10-10", "-j", ",".join(jobs),
                              "-o", "JobID,NodeList,State,End"], capture_output=True, text=True, timeout=120).stdout
        for line in out.splitlines():
            jid, node, state, end = line.split("|")
            if end and end not in ("Unknown", "None"):
                recs.append((jid, node, state.split()[0], datetime.fromisoformat(end) + MDT))
    events = defaultdict(list)
    for r in rows:
        if r["cause"] == "C":
            events[(r["worker"].rsplit("-", 1)[0], mdt(r["t1"], "%d %H:%M")[:-1])].append(r)
    states, unmatched = Counter(), []
    for (wj, _), rs in sorted(events.items()):
        host, job = wj.split("-")
        t1 = max(r["t1"] for r in rs)
        match = [x for x in recs if x[0] == job and x[1] == host and timedelta(0) <= x[3] - t1 <= timedelta(seconds=180)]
        if match:
            states[match[0][2]] += 1
        else:
            unmatched.append((wj, mdt(t1, "%d Oct %H:%M:%S")))
    print(f"events: {len(events)}; matched by state: {dict(states)}; unmatched: {unmatched}")


if __name__ == "__main__":
    main()
