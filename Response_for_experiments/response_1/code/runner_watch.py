"""The runner session's watcher: gpu_watch.sh watches the allocations, this watches the work on them.

Waits for an event the runner must act on, prints it, and exits, so whoever started it wakes up:
  DONE    a giants step finished (giants/<step>.done appeared): check its errors, the relaunch armed at
          that boundary, and what the team needs next (accept-cal: calibration labels)
  MARK    a giant became unrunnable on a role, its fp8 KV cache failed, or a giants step failed for good
  GIANTS  a giants log shows a failure line (server died, step unfinished, lease lost, errored requests...)
  DEAD    a giants node stopped touching its alive file (giants.py beats every minute in every state)
  STALL   a giants node holding a step lease has not logged for STALE_MIN (95 min while a server
          loads or a reference is measured), or its step's done count has not moved for STALL_MIN
          (FIRST_DONE_MIN while the step has no answer yet)
  IDLE    a giants node logged "nothing to run here": a loaded node with no step is idle cards
  RAY     a holder job of the notch366 Ray node (data/fleet/ray_jobs.txt) is not running: rebuild
  GROUP   a group worker (group_node.sh) logged a server failure
  HANG    a fleet or giants server has had requests running at 0 tok/s for HANG_MIN
  BEAT    MAX_HOURS without an event: a progress summary, so the watch is renewed

Byte offsets, the set of done steps and the events already reported persist in
data/fleet/runner_watch/state.json, so a re-armed watcher neither misses lines written between two
runs nor repeats an event it has reported (first run: everything up to now counts as seen).

    runner_watch.py        POLL=120 STALE_MIN=45 STALL_MIN=60 HANG_MIN=30 MAX_HOURS=4
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FLEET = ROOT / "data" / "fleet"
LOGS, GI = FLEET / "logs", FLEET / "giants"
STATE = FLEET / "runner_watch" / "state.json"
RAY_JOBS = FLEET / "ray_jobs.txt"
POLL = int(os.environ.get("POLL", 120))
STALE_MIN = int(os.environ.get("STALE_MIN", 45))
STALL_MIN = int(os.environ.get("STALL_MIN", 60))
HANG_MIN = int(os.environ.get("HANG_MIN", 30))
FIRST_DONE_MIN = int(os.environ.get("FIRST_DONE_MIN", 180))
MAX_HOURS = float(os.environ.get("MAX_HOURS", 4))
ALIVE_DEAD_S = 300

FAIL = re.compile(r"SERVER DIED|left unfinished|LEASE LOST|fp8 KV check FAILED|fp8 KV cache dropped|errored on a "
                  r"healthy server|Traceback|server failed to start|tick failed|server keeps dying|kept dying|"
                  r"left to another role|but its lease is|heartbeat thread had died|heartbeat: .* failed|"
                  r"'errors': [1-9]")
GROUP_FAIL = re.compile(r"SERVER DIED|Traceback|server exited")
SLOW_START = re.compile(r"start server|measuring the bf16 reference|checking the fp8 KV cache|waiting for")
PROGRESS = re.compile(r"^\[(\d\d-\d\d \d\d:\d\d:\d\d)\] (\S+): (\d+)/(\d+) done")
THROUGHPUT = re.compile(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) \[loggers\.py.*generation throughput: ([\d.]+) tokens/s, "
                        r"Running: (\d+) reqs")


def stamp(s: str) -> float:
    """'MM-DD HH:MM:SS' in this year, local time."""
    year = dt.datetime.now().year
    return dt.datetime.strptime(f"{year}-{s}", "%Y-%m-%d %H:%M:%S").timestamp()


def mtime(p: Path) -> float | None:
    try:
        return p.stat().st_mtime
    except OSError:
        return None


def tail(p: Path, nbytes: int = 200_000) -> list[str]:
    try:
        with open(p, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - nbytes))
            return f.read().decode("utf-8", "replace").splitlines()[1 if size > nbytes else 0:]
    except OSError:
        return []


def new_lines(p: Path, off: dict) -> list[str]:
    """Lines appended since the stored byte offset (all of a log first seen after the first run)."""
    key = str(p)
    try:
        size = p.stat().st_size
    except OSError:
        return []
    start = off.get(key, 0)
    if size < start:            # rewritten: read it again from the top
        start = 0
    if size == start:
        return []
    with open(p, "rb") as f:
        f.seek(start)
        data = f.read(size - start)
    off[key] = size
    return data.decode("utf-8", "replace").splitlines()


def giants_nodes() -> dict[str, Path]:
    """host -> its newest giants log, for every node whose alive file was touched in the last day."""
    out = {}
    for a in GI.glob("node-*.alive"):
        t = mtime(a)
        if t is None or time.time() - t > 86400:
            continue
        host = a.stem.split("-", 2)[2]
        logs = sorted(LOGS.glob(f"{host}-*-giants.log"), key=lambda p: mtime(p) or 0)
        if logs:
            out[host] = logs[-1]
    return out


def lease_holders() -> set[str]:
    held = set()
    for o in GI.glob("*.lease/owner"):
        try:
            held.add(o.read_text().strip())
        except OSError:
            pass
    return held


def done_set() -> set[str] | None:
    try:
        return {p.name for p in GI.iterdir() if p.name.endswith(".done")}
    except OSError:
        return None


def markers() -> set[str] | None:
    try:
        m = {p.name for p in GI.iterdir() if ".unrunnable-" in p.name or ".kv-fp8-failed" in p.name}
        m |= {f"failed/{p.name}" for p in (FLEET / "failed").iterdir() if p.name.startswith("giants")}
        return m
    except OSError:
        return None


def ray_missing() -> list[str] | None:
    try:
        jobs = [j for j in RAY_JOBS.read_text().split() if j.isdigit()]
    except OSError:
        return []
    if not jobs:
        return []
    # Ray sets have been on notchpeak (notch366) and on granite (grn085 + grn074, 19 Oct): ask both
    r = subprocess.run(["squeue", "-h", "-M", "granite,notchpeak", "-u", os.environ.get("USER", ""), "-t", "R",
                        "-o", "%i"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return None             # squeue failed: no judgement this time
    running = {line.strip() for line in r.stdout.splitlines()}
    return [j for j in jobs if j not in running]


def count_since(lines: list[str]) -> tuple[str, int, float] | None:
    """(step, done count, time the count was first logged) from a giants log's progress lines."""
    prog = [m for m in (PROGRESS.match(x) for x in lines) if m]
    if not prog:
        return None
    step, n = prog[-1].group(2), prog[-1].group(3)
    first = prog[-1]
    for m in reversed(prog):
        if m.group(2) != step or m.group(3) != n:
            break
        first = m
    return step, int(n), stamp(first.group(1))


def hung_server(p: Path) -> str | None:
    """Requests running at 0 tok/s for all of the last HANG_MIN minutes of a vLLM log."""
    rows = [m for m in (THROUGHPUT.search(x) for x in tail(p)) if m]
    if not rows:
        return None
    since = time.time() - HANG_MIN * 60
    recent = [m for m in rows if stamp(m.group(1)) >= since]
    older = [m for m in rows if stamp(m.group(1)) < since]
    if len(recent) >= 6 and older and all(float(m.group(2)) == 0.0 and int(m.group(3)) > 0 for m in recent):
        return f"{len(recent)} readings since {recent[0].group(1)}: 0 tok/s with {recent[-1].group(3)} running"
    return None


def main() -> int:
    state = {}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text())
        except (OSError, json.JSONDecodeError):
            state = {}
    first = not state
    off = state.setdefault("off", {})
    reported = set(state.get("reported", []))
    nodes = giants_nodes()
    group_logs = lambda: sorted(LOGS.glob("*-p[0-9]*.worker.log"))  # noqa: E731
    if first:
        for p in list(nodes.values()) + group_logs():
            try:
                off[str(p)] = p.stat().st_size
            except OSError:
                pass
    done0 = done_set()
    while done0 is None:
        time.sleep(30)
        done0 = done_set()
    before = set(state.get("done", [])) if not first else done0
    marks0 = set(state.get("marks", [])) if not first else (markers() or set())
    t0 = time.time()
    print(f"{time.strftime('%m-%d %H:%M')} runner_watch: giants nodes {', '.join(sorted(nodes)) or 'none'}; "
          f"{len(before)} done steps; Ray jobs {RAY_JOBS.read_text().split() if RAY_JOBS.exists() else []}; "
          f"group logs {len(group_logs())}; state {'new' if first else 'resumed'}", flush=True)

    def once(key: str) -> bool:
        if key in reported:
            return False
        reported.add(key)
        return True

    while True:
        events = []
        now = time.time()
        nodes = giants_nodes() or nodes
        ds = done_set()
        if ds is not None:
            new = sorted(ds - before)
            if new:
                events.append(f"DONE    {', '.join(n[:-5] for n in new)}")
            before = ds | before
        mk = markers()
        if mk is not None:
            new = sorted(mk - marks0)
            if new:
                events.append(f"MARK    {', '.join(new)}")
            marks0 |= mk
        held = lease_holders()
        for host, log in nodes.items():
            fresh = new_lines(log, off)
            hits = [x for x in fresh if FAIL.search(x)]
            if hits:
                events.append(f"GIANTS  {log.name}:\n" + "\n".join(h[:300] for h in hits[-3:]))
            idle = [x for x in fresh if "nothing to run here" in x]
            if idle:
                events.append(f"IDLE    {host}: {idle[-1][:240]}")
            alive = next(iter(GI.glob(f"node-*-{host}.alive")), None)
            at = mtime(alive) if alive else None
            if at is not None and now - at > ALIVE_DEAD_S and once(f"dead:{host}:{int(at)}"):
                events.append(f"DEAD    {host}: alive file not touched for {(now - at) / 60:.0f} min")
            last = tail(log, 20_000)
            if at is not None and now - at > ALIVE_DEAD_S:
                continue            # a dead node is reported once (DEAD); its silence and stuck count are no news
            if log.stem in held and last:
                lt = mtime(log) or now
                limit = 95 if SLOW_START.search(last[-1]) else STALE_MIN
                if now - lt >= limit * 60 and once(f"stale:{log.name}:{int(lt)}"):
                    events.append(f"STALL   {log.name}: holds a step lease, silent for {(now - lt) / 60:.0f} min; "
                                  f"last: {last[-1][:160]}")
            c = count_since(last)
            # a step's first answers can take hours (DeepSeek's panel answers run ~20k tokens at a few tok/s
            # each: pv-rec1-deepseek-r had none after 61 min on 15 Oct while generating 750 tok/s); an engine
            # that truly stops is caught by HANG below
            limit = STALL_MIN if c and c[1] > 0 else FIRST_DONE_MIN
            if c and log.stem in held and now - c[2] >= limit * 60 and once(f"count:{log.name}:{c[0]}:{c[1]}"):
                events.append(f"STALL   {log.name}: {c[0]} done count {c[1]} unchanged for {(now - c[2]) / 60:.0f} min")
        miss = ray_missing()
        for j in miss or []:
            if once(f"ray:{j}"):
                events.append(f"RAY     notch366 holder job {j} is not running")
        for p in group_logs():
            hits = [x for x in new_lines(p, off) if GROUP_FAIL.search(x)]
            if hits:
                events.append(f"GROUP   {p.name}:\n" + "\n".join(h[:300] for h in hits[-2:]))
        for p in list(LOGS.glob("*-[gp][0-9]*.server.log")) + list(LOGS.glob("*-giants-*.server.log")):
            t = mtime(p)
            if t is None or now - t > 2 * HANG_MIN * 60:
                continue
            h = hung_server(p)
            if h and once(f"hang:{p.name}:{h.split(' since ')[1][:14]}"):
                events.append(f"HANG    {p.name}: {h}")
        if not events and now - t0 >= MAX_HOURS * 3600:
            events.append(f"BEAT    no event for {MAX_HOURS:g} h")
        if events:
            STATE.parent.mkdir(parents=True, exist_ok=True)
            state.update(off=off, done=sorted(before), marks=sorted(marks0), reported=sorted(reported),
                         saved=time.strftime("%Y-%m-%d %H:%M:%S"))
            tmp = STATE.with_suffix(".tmp")
            tmp.write_text(json.dumps(state, indent=1))
            os.replace(tmp, STATE)
            print(f"{time.strftime('%m-%d %H:%M')} runner events:")
            print("\n".join(events))
            print("--- giants now:")
            for host, log in sorted(nodes.items()):
                lines = tail(log, 50_000)
                sent = [x for x in lines if "{'sent'" in x]
                print(f"{log.name}  {(lines[-1] if lines else '')[:170]}")
                if sent:
                    print(f"    last result: {sent[-1][:170]}")
            print("--- group workers now:")
            for p in group_logs():
                prog = [x for x in tail(p, 30_000) if re.search(r"done, |server ready|start server|helping", x)]
                print(f"{p.name}  {(prog[-1] if prog else '')[:150]}")
            sys.stdout.flush()
            return 0
        time.sleep(POLL)


if __name__ == "__main__":
    sys.exit(main())
