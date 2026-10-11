"""Spread the evaluated cells' requests over every GPU we hold, and keep the gates honest.

Every request file of the evaluated cells (smoke, base, variant phase) is cut into *units*:
(phase, model_key, split, bucket), where the bucket is a hash of the problem id, so a unit's
membership never moves when pipeline.py regenerates a file with more requests. One worker runs
per GPU on every allocation; each claims the best unit it can serve with an atomic mkdir lease
(flock does not work across nodes on this NFS mount), runs it with runner.py, and marks it done.

Order: calibration before recent before pool, and inside a split smoke -> base -> variants, which
is the priority every instruction asks for. A worker keeps its loaded checkpoint while that
checkpoint still has work in the best tier (a gpt-oss server serves all three efforts); a free
worker joins the checkpoint with the most open requests per running server; gpt-oss goes only to
cards of >= 80 GB.

Gate G-M0 (Instruction 1 §8) runs per cell the moment its smoke unit finishes: truncated > 0.05
queues the ceiling re-run (data/records/smoke-ceiling/) and adopts the ceiling whatever it gives;
answered < 0.95 without truncation blocks the cell; otherwise the default max_tokens stands. A
cell's base and variant units open only after its gate has decided.

    fleet.py worker --slot g0 --vram 96      one GPU (CUDA_VISIBLE_DEVICES), until the programme ends
    fleet.py status                          what is done, running and waiting
    fleet.py merge [--phase P]               parts -> data/records/<phase>/<model_key>.jsonl
    fleet.py gate <model_key>                re-evaluate one cell's gate
    fleet.py max-tokens                      write response_1/max_tokens.json once all 7 gates decided
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import socket
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner  # noqa: E402
from runner import FLEET, DATA, MODELS, ROOT, log, now_iso  # noqa: E402

EVALUATED = [k for k, m in MODELS.items() if m["role"] == "evaluated"]
REQUEST_FILE = {"smoke": "smoke.jsonl", "smoke-ceiling": "smoke.jsonl", "base": "base.jsonl",
                "variants": "variant_phase.jsonl"}
# buckets per split (calibration, recent, pool): units of a few hundred requests
BUCKETS = {"smoke": (1, 1, 1), "smoke-ceiling": (1, 1, 1), "base": (1, 4, 12), "variants": (4, 16, 48)}
PHASE_RANK = {"smoke": 0, "smoke-ceiling": 0, "base": 1, "variants": 2, "job": 8}
SPLITS = ("cal", "rec", "pool")
DOWNLOAD_KEY = {k: ("gptoss-120b" if k.startswith("gptoss") else k) for k in EVALUATED}
STALE_LEASE_S = 20 * 60
IDLE_STOP_S = 10 * 60
FLAGS = FLEET / "flags"


def bucket_of(problem_id: str, n: int) -> int:
    return int(hashlib.sha1(problem_id.encode()).hexdigest(), 16) % n


def unit_id(phase: str, model_key: str, split: int, bucket: int) -> str:
    return f"{phase}__{model_key}__{SPLITS[split]}__b{bucket:02d}"


# ---------------------------------------------------------------------------------------------
# plan
# ---------------------------------------------------------------------------------------------

_FILES: dict[str, tuple[float, list[dict]]] = {}


def requests_of(phase: str) -> list[dict]:
    path = DATA / "requests" / REQUEST_FILE[phase]
    if not path.exists():
        return []
    mtime = path.stat().st_mtime
    if path.name not in _FILES or _FILES[path.name][0] != mtime:
        for _ in range(5):  # pipeline.py may be rewriting it right now
            try:
                rows = [r for r in runner.read_jsonl(path) if r["model_key"] in EVALUATED]
                break
            except (json.JSONDecodeError, KeyError):
                time.sleep(10)
        else:
            return _FILES.get(path.name, (0, []))[1]
        _FILES[path.name] = (mtime, rows)
    return _FILES[path.name][1]


def units() -> dict[str, dict]:
    out = {}
    for phase in REQUEST_FILE:
        for r in requests_of(phase):
            split = int(r["priority"])
            uid = unit_id(phase, r["model_key"], split, bucket_of(r["problem_id"], BUCKETS[phase][split]))
            u = out.setdefault(uid, dict(id=uid, phase=phase, model_key=r["model_key"], split=split,
                                         hf_id=MODELS[r["model_key"]]["hf_id"], reqs=[]))
            u["reqs"].append(r)
    for u in out.values():
        u["big"] = runner.PLACEMENT[u["hf_id"]].get("big", False)
        u["key"] = (u["split"], PHASE_RANK[u["phase"]], EVALUATED.index(u["model_key"]), u["id"])
        u["n"], u["kind"] = len(u["reqs"]), "requests"
    for j in JOBS:
        out[j["id"]] = dict(j, kind="job", n=1, reqs=[], big=False, hf_id=None, phase="job",
                            model_key=j.get("model_key", "-"), split=1, key=(1, 8, 0, j["id"]))
    return out


# Instructions 5 and 6 (comp_job.sh). They come after the calibration and recent splits of the
# labelling phases and before pool. `scope` slot: one card; alloc: a whole allocation, whose other
# workers drain first (gpt-oss in the competition runtime dequantizes to ~240 GB bf16; the audit
# needs a one-card allocation, as at evaluation).
JOBS = [dict(id=f"features__{k}", model_key=k, args=["features", k], scope="slot", min_vram=40)
        for k in ("qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b")] + [
    dict(id="features__gptoss-120b", model_key="gptoss-120b", args=["features", "gptoss-120b"], scope="alloc",
         min_ngpu=3, min_total_vram=300),
    dict(id="audit", args=["audit"], scope="alloc", exact_ngpu=1, min_vram=80),
]


def gate_state(model_key: str) -> dict:
    path = FLEET / "gate" / f"{model_key}.json"
    return json.loads(path.read_text()) if path.exists() else {"status": "none"}


def done_marker(uid: str) -> int:
    path = FLEET / "done" / uid
    return int(path.read_text().split()[0]) if path.exists() else -1


def lease_dir(uid: str) -> Path:
    return FLEET / "leases" / uid


def lease_owner(uid: str) -> str | None:
    """The live holder of a unit, or None if free or stale."""
    d = lease_dir(uid)
    try:
        hb = (d / "hb").stat().st_mtime
    except FileNotFoundError:
        try:
            hb = d.stat().st_mtime
        except FileNotFoundError:
            return None
    if time.time() - hb > STALE_LEASE_S:
        return None
    try:
        return (d / "owner").read_text().strip() or "?"
    except FileNotFoundError:
        return "?"


def downloaded(model_key: str) -> bool:
    return (Path(runner.HF_HOME) / "done" / DOWNLOAD_KEY[model_key]).exists()


def open_for(u: dict) -> bool:
    if u["kind"] == "job":
        return True
    gate = gate_state(u["model_key"])["status"]
    if u["phase"] == "smoke":
        return downloaded(u["model_key"])
    if u["phase"] == "smoke-ceiling":
        return gate == "ceiling-pending"
    return gate in ("pass", "ceiling")


def claimable(all_units: dict) -> list[dict]:
    return [u for u in all_units.values()
            if done_marker(u["id"]) < u["n"] and open_for(u) and lease_owner(u["id"]) is None
            and not (FLEET / "failed" / u["id"]).exists()]


def running_by_hf() -> dict[str, int]:
    counts = {}
    leases = FLEET / "leases"
    if leases.exists():
        for d in leases.iterdir():
            parts = d.name.split("__")
            if len(parts) == 4 and parts[1] in MODELS and lease_owner(d.name):   # request units only
                hf = MODELS[parts[1]]["hf_id"]
                counts[hf] = counts.get(hf, 0) + 1
    return counts


def fits(u: dict, vram: float, alloc_ngpu: int) -> bool:
    if u["kind"] == "requests":
        return not u["big"] or vram >= 80
    if u["scope"] == "slot":
        return vram >= u.get("min_vram", 0)
    return (alloc_ngpu >= u.get("min_ngpu", 1) and alloc_ngpu * vram >= u.get("min_total_vram", 0)
            and vram >= u.get("min_vram", 0) and alloc_ngpu == u.get("exact_ngpu", alloc_ngpu))


def choose(cands: list[dict], vram: float, loaded: str | None, alloc_ngpu: int = 1) -> dict | None:
    ok = [u for u in cands if fits(u, vram, alloc_ngpu)]
    if any(u["kind"] == "job" and u["scope"] == "alloc" for u in ok):   # a whole-allocation job first in its tier
        ok = [u for u in ok if not (u["kind"] == "job" and u["scope"] == "slot")]
    if not ok:
        return None
    tier = min(u["key"][:2] for u in ok)
    best = [u for u in ok if u["key"][:2] == tier]
    same = [u for u in best if u["hf_id"] == loaded]
    if same:
        return min(same, key=lambda u: u["key"])
    # Join the checkpoint with the most open requests per running server, so the slots spread in
    # proportion to the work (the gpt-oss server carries three cells).
    running, work = running_by_hf(), {}
    for u in best:
        work[u["hf_id"]] = work.get(u["hf_id"], 0) + u["n"]
    hf = max(work, key=lambda h: work[h] / (running.get(h, 0) + 1))
    return min((u for u in best if u["hf_id"] == hf), key=lambda u: u["key"])


def claim(uid: str, owner: str) -> bool:
    d = lease_dir(uid)
    d.parent.mkdir(parents=True, exist_ok=True)
    if d.exists() and lease_owner(uid) is None:         # stale: move it aside atomically, then race on mkdir
        try:
            d.rename(d.parent / f".stale-{uid}-{int(time.time())}")
        except OSError:
            return False
    try:
        d.mkdir()
    except FileExistsError:
        return False
    (d / "owner").write_text(owner)
    (d / "hb").touch()
    return True


def release(uid: str) -> None:
    shutil.rmtree(lease_dir(uid), ignore_errors=True)


# ---------------------------------------------------------------------------------------------
# gate G-M0
# ---------------------------------------------------------------------------------------------

def _health(phase_dir: str, model_key: str) -> dict:
    import pipeline
    graded = pipeline.grade(pipeline.load_records([str(FLEET / "parts" / phase_dir / model_key / "*.jsonl")]))
    return dict(completions=int(len(graded)), errors=int(graded.error.notna().sum()),
                answered=float(graded.answered.mean()), truncated=float(graded.truncated.mean()),
                keyed=int(graded.correct.notna().sum()),
                accuracy=float(graded.correct.dropna().astype(float).mean()) if graded.correct.notna().any() else None,
                mean_completion_tokens=float(graded.completion_tokens.mean()))


def gate(model_key: str) -> dict:
    path = FLEET / "gate" / f"{model_key}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    state = gate_state(model_key)
    m = MODELS[model_key]
    if state["status"] in ("none", "smoke-incomplete"):
        h = _health("smoke", model_key)
        state = {"status": None, "smoke": h, "default_max_tokens": m["max_tokens"], "ceiling": m["ceiling"],
                 "decided_utc": now_iso()}
        if h["completions"] < 72:
            state["status"] = "smoke-incomplete"
        elif h["truncated"] > 0.05:
            state["status"], state["max_tokens"] = "ceiling-pending", m["ceiling"]
        elif h["answered"] < 0.95:
            state["status"] = "blocked"      # a format problem: the runner needs fixing (Instruction 1 §8)
        else:
            state["status"], state["max_tokens"] = "pass", m["max_tokens"]
    elif state["status"] == "ceiling-pending":
        h = _health("smoke-ceiling", model_key)
        if h["completions"] >= 72:
            state |= {"status": "ceiling", "max_tokens": m["ceiling"], "smoke_ceiling": h, "decided_utc": now_iso()}
    path.write_text(json.dumps(state, indent=1))
    log(f"gate {model_key}: {state['status']} max_tokens={state.get('max_tokens')}")
    return state


def heal_gates() -> None:
    """A gate left undecided by a worker that died after its smoke unit: decide it now."""
    for k in EVALUATED:
        status = gate_state(k)["status"]
        smoke_done = done_marker(unit_id("smoke", k, 0, 0)) >= 72
        ceiling_done = done_marker(unit_id("smoke-ceiling", k, 0, 0)) >= 72
        if (status in ("none", "smoke-incomplete") and smoke_done) or (status == "ceiling-pending" and ceiling_done):
            gate(k)
    write_max_tokens()


def write_max_tokens() -> bool:
    states = {k: gate_state(k) for k in EVALUATED}
    if not all(s["status"] in ("pass", "ceiling") for s in states.values()):
        return False
    out = {k: (int(states[k]["max_tokens"]) if k in states else int(m["max_tokens"])) for k, m in MODELS.items()}
    runner.MAX_TOKENS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not runner.MAX_TOKENS_FILE.exists():
        runner.MAX_TOKENS_FILE.write_text(json.dumps(out, indent=1) + "\n")
        log(f"wrote {runner.MAX_TOKENS_FILE}")
    return True


# ---------------------------------------------------------------------------------------------
# merge and the CPU steps that follow a phase
# ---------------------------------------------------------------------------------------------

def merge(phase: str | None = None) -> None:
    parts = FLEET / "parts"
    for phase_dir in sorted(parts.iterdir()) if parts.exists() else []:
        if phase and phase_dir.name != phase:
            continue
        for mk_dir in sorted(phase_dir.iterdir()):
            out = DATA / "records" / phase_dir.name / f"{mk_dir.name}.jsonl"
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix(f".jsonl.tmp-{socket.gethostname()}-{os.getpid()}")
            with open(tmp, "wb") as dst:
                for part in sorted(mk_dir.glob("*.jsonl")):
                    data = part.read_bytes()      # another node may be appending: whole lines only
                    dst.write(data[: data.rfind(b"\n") + 1])
            tmp.replace(out)


def phase_split_done(phase: str, split: int | None = None) -> bool:
    us = [u for u in units().values() if u["phase"] == phase and (split is None or u["split"] == split)]
    return bool(us) and all(done_marker(u["id"]) >= u["n"] for u in us)


def cpu(*args: str) -> None:
    """A pipeline.py step, in the CPU environment it was written for."""
    import subprocess
    cmd = [str(ROOT / ".venv" / "bin" / "python"), str(ROOT / "scripts" / "pipeline.py"), *args]
    log("cpu:", " ".join(args))
    subprocess.run(cmd, check=True, cwd=ROOT)


def after_unit(u: dict) -> None:
    if u["phase"] in ("smoke", "smoke-ceiling"):
        gate(u["model_key"])
        write_max_tokens()
    # The last variant-requests pass of the giants node may have run before base was complete;
    # whoever finishes base re-runs it once, so no eligible pair is missed.
    if u["phase"] == "base" and (FLAGS / "accept_final").exists() and not (FLAGS / "variants_final").exists() \
            and phase_split_done("base"):
        try:
            (FLAGS / "variants_final.lock").mkdir()
        except FileExistsError:
            return
        merge("base")
        cpu("variant-requests", "--base-records", "data/records/base/*.jsonl")
        (FLAGS / "variants_final").write_text(now_iso())


# ---------------------------------------------------------------------------------------------
# worker
# ---------------------------------------------------------------------------------------------

CODE_FILES = [Path(__file__), Path(runner.__file__), Path(__file__).with_name("comp_job.sh")]


def code_stamp() -> tuple:
    return tuple(p.stat().st_mtime for p in CODE_FILES)


def alloc_gpus() -> int:
    """Cards in this allocation (the srun step's cgroup shows exactly the job's cards)."""
    import subprocess
    out = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout
    return sum(1 for line in out.splitlines() if line.startswith("GPU "))


def run_job(u: dict, gpus: str, name: str, heartbeat) -> int:
    """Instruction 5/6 work in the competition runtime (comp_job.sh), heartbeat kept alive."""
    import subprocess
    log_path = FLEET / "logs" / f"{u['id']}.log"
    log(f"job {u['id']} on GPUs {gpus}, log {log_path}")
    with open(log_path, "a") as fh:
        fh.write(f"\n=== {now_iso()} {name} gpus={gpus}\n")
        fh.flush()
        proc = subprocess.Popen(["bash", str(Path(__file__).with_name("comp_job.sh")), *u["args"]], stdout=fh,
                                stderr=subprocess.STDOUT, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpus),
                                start_new_session=True)
        try:
            while proc.poll() is None:
                heartbeat()
                time.sleep(60)
        except BaseException:
            import signal as sg
            os.killpg(proc.pid, sg.SIGTERM)
            raise
    return proc.returncode


def worker(slot: str, vram: float) -> None:
    import signal

    def on_term(*_):
        raise SystemExit(143)       # run the finally blocks: stop the vLLM server, release the lease
    signal.signal(signal.SIGTERM, on_term)

    host = socket.gethostname().split(".")[0]
    job = os.environ.get("SLURM_JOB_ID", "nojob")
    name = f"{host}-{job}-{slot}"
    ngpu = alloc_gpus()
    drain = FLEET / "drain" / f"{host}-{job}"
    drain.parent.mkdir(parents=True, exist_ok=True)
    stamp = code_stamp()
    no_alloc = bool(os.environ.get("AIMO_NO_ALLOC_JOBS"))   # spare cards beside a running giant
    log(f"worker {name}: vram={vram} GB, gpus={os.environ.get('CUDA_VISIBLE_DEVICES')}, allocation cards={ngpu}")
    server, idle_since, failures = None, time.time(), {}
    try:
        while not (FLAGS / "all_done").exists():
            if code_stamp() != stamp:
                log(f"worker {name}: code changed, exiting for a restart")
                return
            if drain.exists():                      # a sibling runs a whole-allocation job
                leader_slot, leader_unit = (drain.read_text().split() + ["", ""])[:2]
                if leader_slot != slot:
                    if lease_owner(leader_unit) is None and time.time() - drain.stat().st_mtime > STALE_LEASE_S:
                        drain.unlink(missing_ok=True)   # the leader died
                        continue
                    if server:
                        server.stop()
                        server = None
                    ack = drain.with_name(f"{drain.name}.{slot}.ack")
                    ack.touch()
                    while drain.exists():
                        time.sleep(30)
                    ack.unlink(missing_ok=True)
                    continue
            heal_gates()
            cands = [u for u in claimable(units()) if failures.get(u["hf_id"] or u["id"], 0) < 3
                     and not (no_alloc and u["kind"] == "job" and u["scope"] == "alloc")]
            u = choose(cands, vram, server.hf_id if server else None, ngpu)
            if u is None or not claim(u["id"], name):
                if server and time.time() - idle_since > IDLE_STOP_S:
                    server.stop()
                    server = None
                time.sleep(120 if u is None else 5)
                continue
            hb = lambda: (lease_dir(u["id"]) / "hb").touch()  # noqa: E731
            try:
                if u["kind"] == "job":
                    if server:
                        server.stop()
                        server = None
                    gpus = os.environ.get("CUDA_VISIBLE_DEVICES", "0")
                    if u["scope"] == "alloc" and ngpu > 1:
                        drain.write_text(f"{slot} {u['id']} {now_iso()}\n")
                        while len(list(drain.parent.glob(f"{drain.name}.*.ack"))) < ngpu - 1:
                            hb()
                            time.sleep(30)
                        gpus = ",".join(str(i) for i in range(ngpu))
                    try:
                        rc = run_job(u, gpus, name, hb)
                    finally:
                        if u["scope"] == "alloc":
                            drain.unlink(missing_ok=True)
                    if rc != 0:                       # a failed job waits for a person: no other worker retries it
                        (FLEET / "failed").mkdir(parents=True, exist_ok=True)
                        (FLEET / "failed" / u["id"]).write_text(f"rc={rc} {now_iso()} {name}\n")
                        log(f"JOB FAILED {u['id']} rc={rc}")
                        continue
                    res = {"rc": rc}
                else:
                    mt_of = (lambda _k: MODELS[_k]["ceiling"]) if u["phase"] == "smoke-ceiling" else runner.max_tokens_for
                    need = max(mt_of(r["model_key"]) for r in u["reqs"])
                    if server and (server.hf_id != u["hf_id"] or server.max_model_len < need + 4096 or not server.alive()):
                        server.stop()
                        server = None
                    if server is None:
                        m = MODELS[u["model_key"]]
                        # a gpt-oss server serves all three efforts: size it for the largest max_tokens of any
                        mt = max([need] + [runner.max_tokens_for(k) for k in EVALUATED if MODELS[k]["hf_id"] == u["hf_id"]])
                        server = runner.Server(u["hf_id"], m["revision"], runner.server_len(u["hf_id"], mt), 1,
                                               FLEET / "logs" / f"{name}.server.log", max_num_seqs=256 if vram >= 80 else 128)
                        server.wait_ready()
                    res = runner.run_requests(server, u["reqs"], u["phase"], name, mt_of, label=u["id"], heartbeat=hb)
                    tries = FLEET / "attempts" / u["id"]
                    tries.parent.mkdir(parents=True, exist_ok=True)
                    n_try = (int(tries.read_text()) if tries.exists() else 0) + 1
                    tries.write_text(str(n_try))
                    if res.get("errors") and n_try < 3:    # errors left after the retry: open again, later
                        log(f"unit {u['id']} has {res['errors']} errored requests after attempt {n_try}; left open")
                        continue
                (FLEET / "done").mkdir(parents=True, exist_ok=True)
                (FLEET / "done" / u["id"]).write_text(f"{u['n']} {now_iso()} {name} {json.dumps(res)}\n")
                log(f"done {u['id']}: {res}")
                idle_since = time.time()
                after_unit(u)
            except runner.ServerDied as exc:
                failures[u["hf_id"]] = failures.get(u["hf_id"], 0) + 1
                log(f"SERVER DIED on {u['id']} ({failures[u['hf_id']]}x): {exc}")
                if server:
                    server.stop()
                server = None
                time.sleep(30)
            finally:
                release(u["id"])
    finally:
        if server:
            server.stop()
    log(f"worker {name}: stopped")


# ---------------------------------------------------------------------------------------------
# status
# ---------------------------------------------------------------------------------------------

def status() -> None:
    us = units()
    rows = {}
    for u in us.values():
        k = (u["phase"], u["model_key"], SPLITS[u["split"]])
        r = rows.setdefault(k, dict(units=0, done=0, running=0, reqs=0, recorded=0))
        r["units"] += 1
        r["reqs"] += u["n"]
        r["done"] += done_marker(u["id"]) >= u["n"]
        r["running"] += lease_owner(u["id"]) is not None
    recorded = {}
    for (phase, mk, _), r in rows.items():
        if (phase, mk) not in recorded:
            recorded[(phase, mk)] = runner.done_ids(phase, mk)
    for (phase, mk, split), r in rows.items():
        ids = {q["request_id"] for u in us.values() if (u["phase"], u["model_key"], SPLITS[u["split"]]) == (phase, mk, split)
               for q in u["reqs"]}
        r["recorded"] = len(ids & recorded[(phase, mk)])
    print(f"{'phase':14} {'model_key':20} {'split':5} {'units':>5} {'done':>5} {'run':>4} {'requests':>9} {'ok':>9}")
    for (phase, mk, split), r in sorted(rows.items(), key=lambda kv: (PHASE_RANK[kv[0][0]], kv[0][0], SPLITS.index(kv[0][2]), kv[0][1])):
        print(f"{phase:14} {mk:20} {split:5} {r['units']:5} {r['done']:5} {r['running']:4} {r['reqs']:9} {r['recorded']:9}")
    print()
    for k in EVALUATED:
        s = gate_state(k)
        h = s.get("smoke", {})
        print(f"gate {k:20} {s['status']:16} max_tokens={s.get('max_tokens')} answered={h.get('answered')} "
              f"truncated={h.get('truncated')}")
    leases = FLEET / "leases"
    if leases.exists():
        print()
        for d in sorted(leases.iterdir()):
            if not d.name.startswith(".") and lease_owner(d.name):
                print(f"lease {d.name:44} {lease_owner(d.name)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worker")
    w.add_argument("--slot", required=True)
    w.add_argument("--vram", type=float, required=True)
    sub.add_parser("status")
    m = sub.add_parser("merge")
    m.add_argument("--phase")
    g = sub.add_parser("gate")
    g.add_argument("model_key")
    sub.add_parser("max-tokens")
    args = ap.parse_args()
    if args.cmd == "worker":
        worker(args.slot, args.vram)
    elif args.cmd == "status":
        status()
    elif args.cmd == "merge":
        merge(args.phase)
    elif args.cmd == "gate":
        print(json.dumps(gate(args.model_key), indent=1))
    elif args.cmd == "max-tokens":
        print(write_max_tokens())


if __name__ == "__main__":
    main()
