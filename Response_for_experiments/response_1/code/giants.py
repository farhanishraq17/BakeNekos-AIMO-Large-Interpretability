"""The giants' programme: generator, panel, and the CPU steps between them (Instruction 3), then the
evaluated cells (Instructions 2 and 4) once the giants are done. One to three nodes run it at once:

  h200  grn030, 8xH200 (power-capped): the only node that holds GLM-5.1 (705 GB) and the
        generator, Kimi-K2 (1 TB), which do not fit 8 x 96 GB; DeepSeek's calibration checks and
        60% of its recent ones, which it runs two to three times as fast as rtx.
  rtx   grn074, 8x RTX PRO 6000 Blackwell (96 GB, PCIe): Qwen's rewrite checks and the other 40%
        of DeepSeek's recent ones, beside grn030's work instead of after it; and the accept steps.
  a100  notch366, 8x A100 80GB PCIe: Qwen's calibration and recent rewrite checks only. 640 GB
        holds Qwen3.5-397B-FP8 (~400 GB; on sm80 vLLM serves its FP8 weights through Marlin) but
        neither DeepSeek-R1 (~690 GB) nor GLM-5.1 (~750 GB). The cards are seven Slurm jobs of
        one or two cards, so Qwen runs as one pipeline over a Ray cluster with a node in each job
        (Ray mode: AIMO_RAY_ADDRESS and AIMO_RAY_PP); giants.py runs in the job of the Ray head.
  rtxray  a Ray cluster of sm120 Blackwell cards (RTX PRO 6000, 96 GB; RTX PRO 4000, 24 GB) over
        several Slurm jobs and nodes (18 Oct): GLM-5.1's recent rewrite checks, beside grn030 and
        after its job ends, and the accept steps; with AIMO_RAY_LAYER_PARTITION_DEEPSEEK also DeepSeek's
        recent checks while no h200 or rtx node can (19 Oct, after the rtx node was preempted). No single job of these cards holds GLM. Ray mode
        as a100's; the role is given (AIMO_GIANTS_ROLE=rtxray), never read from the cards.

The four giants (0.4-1 TB each) take a whole node, one at a time. Calibration comes before recent
on every node, as Instructions 3 and 4 ask:

  originals  panel-qwen, panel-deepseek  (each with its 4 smoke requests)          h200
  generation generator                   (with its 4 smoke requests)               h200
  originals  panel-glm                                                             h200
  CPU        panel-requests              keys.json, candidates.parquet, panel_variants.jsonl
  rewrites   calibration: glm, deepseek (h200); qwen (rtx or a100)
  CPU        accept + variant-requests   (Instruction 4 starts)                    h200 or rtx
  rewrites   recent:      glm, deepseek part h (h200); qwen (rtx or a100), deepseek part r (rtx)
  CPU        accept + variant-requests                                             h200 or rtx
  rewrites   pool:        glm, deepseek, qwen, then accept + variant-requests (final)
  then each node runs fleet workers on the evaluated cells like every other node.

A node runs a step under a lease (data/fleet/giants/<step>.lease), so no step runs on two nodes,
and marks it done (<step>.done). Every step is resumable (the runner skips finished request_ids),
so a restart, or a node taking over a dead node's lease, picks up where it stopped. A step goes to
another role only while no live node of its own can run it; with no rtx or a100 node alive, the
h200 node runs every step, in the order of STEPS.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet  # noqa: E402
import runner  # noqa: E402
from runner import DATA, FLEET, MODELS, log, now_iso  # noqa: E402

STATE = FLEET / "giants"
DOWNLOAD_KEY = {"panel-qwen": "panel-qwen", "panel-deepseek": "panel-deepseek", "panel-glm": "panel-glm",
                "generator": "generator"}
# os.uname/os.getuid exist only on POSIX: the response scripts import this module (chunk_of, part_of) on
# the team's Windows machine too, where only the constants matter
HOST = (os.uname().nodename if hasattr(os, "uname") else __import__("platform").node()).split(".")[0]
JOB = os.environ.get("SLURM_JOB_ID", "nojob")
NAME = f"{HOST}-{JOB}-giants"

H200, RTX, A100, RTXRAY = "h200", "rtx", "a100", "rtxray"
# a whole word of nvidia-smi's card name -> role ("NVIDIA A100 80GB PCIe" is a100, "NVIDIA RTX A1000" is not)
GPU_ROLES = {"H200": H200, "RTX PRO 6000": RTX, "A100": A100}
POLL_S = 60               # how often a node with nothing to run looks again
BEAT_S = 60               # the node's alive file and the heartbeat of the lease it holds
LEASE_STALE_S = 30 * 60   # a step lease without a heartbeat this long belongs to a dead node
ALIVE_STALE_S = 10 * 60   # a node whose alive file is older is gone; this only steers preference
LEGACY_S = 45 * 60        # see legacy_giants: a server start logs nothing for up to ~30 min
LOST_AFTER = 2            # beats in a row that find the lease another's before the step stops
CLAIM_RETRY_S = 5
STUCK_S = 20 * 60         # a running server that generates nothing this long with requests queued is hung
CARDS_FREE_S = 3 * 60     # how long a start waits for its cards' memory to be released
CARDS_POLL_S = 10
FREE_MIB = 1024           # a card holding more is still in use by some process
# Lines after which vLLM's API server has been seen to hang instead of exiting (grn074, 12 Oct:
# Qwen at pp=8 OOMed in FlashInfer's kernel warmup and the server never went away): a start or a
# run that logs one is over, whatever the process does next.
FATAL = re.compile(rb"OutOfMemoryError|CUDA out of memory|WorkerProc hit an exception"
                   rb"|Engine core initialization failed|EngineCore failed to start|EngineDeadError")
# The step list's version, in every node's alive file (the giants.py before versions leaves it empty:
# version 1, where DeepSeek's recent checks were one step). Nodes of different versions name the
# same work differently and see neither each other's leases nor done markers for it, so no node
# runs a recent check while a live node runs another version (versioned_out). Version 2 split
# DeepSeek's recent checks between the nodes; version 3 splits the recent split into chunks of
# problems (REC_CHUNKS). Version 4 (18 Oct) moves two of chunk 4's part-h problems into a step
# either node may take (pv-rec4-deepseek-h2) and lets grn030 take chunk 5's GLM checks before its
# DeepSeek ones. Every other step is the same in all four. The rtxray role (18 Oct) only lets one
# more role run GLM's recent checks and the recent accepts: no step's name or requests change, so
# nodes with and without it run the same step list, version 4. Version 5 (23 Oct) adds accept-rec4b,
# chunk 4's second accept once h2 is done, before accept-rec5.
STEPS_VERSION = 5


class Abandon(RuntimeError):
    """This node must stop the step and leave it, unfinished and unmarked, to whoever may run it."""


class LeaseLost(Abandon):
    """The step's lease passed to another node: this node stops the step and leaves it to that one."""


class VersionClash(Abandon):
    """A live node runs another step list: no DeepSeek recent work until every node runs this one."""


class Unrunnable(RuntimeError):
    """No placement of a giant starts on this node's hardware."""


def accept_and_request(split: int | None, final: bool = False, chunk: int | None = None):
    def run():
        fleet.merge("panel_variants")
        view = panel_records_through(split, chunk) if split is not None else None
        try:
            fleet.cpu("accept", "--panel-records", f"{view}/*.jsonl" if view else "data/records/panel_variants/*.jsonl")
        finally:
            if view:
                shutil.rmtree(view, ignore_errors=True)
        if final:
            (fleet.FLAGS).mkdir(parents=True, exist_ok=True)
            (fleet.FLAGS / "accept_final").write_text(now_iso())
        else:
            while not all(fleet.phase_split_done("base", s) for s in range(split + 1)):
                if BEAT is not None:            # a wait of hours: the lease must stay this node's
                    BEAT.ensure()
                    if BEAT.lost:
                        raise LeaseLost("while waiting for the base phase")
                log(f"waiting for base phase through split {split} before variant-requests")
                time.sleep(300)
        fleet.merge("base")
        fleet.cpu("variant-requests", "--base-records", "data/records/base/*.jsonl")
        if final and fleet.phase_split_done("base"):
            (fleet.FLAGS / "variants_final").write_text(now_iso())
    return run


def panel_records_through(split: int, chunk: int | None = None) -> Path:
    """The merged panel_variants records of splits <= `split` (of the recent split, only chunks <=
    `chunk` when given), for that split's or chunk's accept.

    With two nodes, the next split's checks are under way when a split's accept runs. accept takes
    a variant as confirmed once every panel model has a record of it, on the modal answer of
    whatever samples are in, and variant-requests then sends its variant-phase requests; the rest
    of its samples would land after that. Alone, this node ran no later split before an accept, so
    the view holds exactly what accept saw then."""
    view = STATE / f".accept-view-{split}-{chunk}-{HOST}-{os.getpid()}"
    shutil.rmtree(view, ignore_errors=True)
    view.mkdir(parents=True)
    skip = unchecked()
    for path in sorted((DATA / "records" / "panel_variants").glob("*.jsonl")):
        with open(path, encoding="utf-8") as src, open(view / path.name, "w", encoding="utf-8") as dst:
            for line in src:
                if not line.strip():
                    continue
                r = json.loads(line)
                if r["problem_id"] in skip:
                    continue
                if int(r["priority"]) <= split and (chunk is None or int(r["priority"]) != 1
                                                    or chunk_of(r["problem_id"]) <= chunk):
                    dst.write(line)
    return view


def panel_requests():
    fleet.merge("panel_originals")
    fleet.merge("generation")
    fleet.cpu("panel-requests", "--generation-records", "data/records/generation/*.jsonl",
              "--panel-records", "data/records/panel_originals/*.jsonl")


def gpu(step: str, model_key: str, parts: list[tuple[str, int | None]], deps=(), roles=(H200,), prefer=None,
        part: str | None = None, chunk: int | None = None) -> dict:
    """A step on a giant. `roles` may run it; `prefer`, if given, get it while a live node of theirs
    can; `part`, only the requests of problems in that part (part_of); `chunk`, only the recent
    problems of that chunk (chunk_of)."""
    return dict(kind="gpu", name=step, model_key=model_key, parts=parts, deps=list(deps), roles=tuple(roles),
                prefer=tuple(prefer or roles), part=part, chunk=chunk)


def cpu(step: str, fn, deps=(), roles=(H200, RTX)) -> dict:
    return dict(kind="cpu", name=step, fn=fn, model_key=None, deps=list(deps), roles=tuple(roles), prefer=tuple(roles),
                part=None, chunk=None)


# DeepSeek's recent checks are split by problem between the nodes, in proportion to their speed
# (12 Oct: ~600-900 tok/s on grn030's 7-stage pipeline, ~270 on grn074, where the TRITON_MLA decode
# buffer limits it to 32 sequences): GLM's ~180M recent tokens and DeepSeek's ~190M on grn030 alone
# would outlast its allocation (19 Oct 13:23). A hash of the problem id, so the parts never move
# when pipeline.py regenerates the request file, and a problem's variants stay together.
H_SHARE = 60


# Two of chunk 4's part-h problems (144 DeepSeek requests) form a part of their own, "h2", whose step
# both h200 and rtx prefer (STEPS_VERSION 4, 18 Oct; asked by the orchestrating session, whose
# simulation has chunk 4 accepted before grn030's wall only if an rtx node that has finished its
# part r can also take some of part h). Scheduling only: the requests are the same.
H2_PROBLEMS = frozenset({"hmmt-nov-2025:27", "hmmt-nov-2025:5"})
H2_CHUNK = 4
# accept-rec4 ran on 21 Oct without part h2's last problem (UNCHECKED); this second accept of chunk 4
# runs once h2 is done (STEPS_VERSION 5), and the next chunk's accept waits for it
REACCEPT = f"accept-rec{H2_CHUNK}b"


def part_of(problem_id: str) -> str:
    if problem_id in H2_PROBLEMS:
        return "h2"
    return "h" if int(hashlib.sha1(problem_id.encode()).hexdigest(), 16) % 100 < H_SHARE else "r"


# The recent split's rewrite checks, chunk by chunk (user decision, 13 Oct). A rewrite is confirmed
# only once all three panel models have checked it, and at grn030's measured rates (GLM and
# DeepSeek ~250 tok/s, Qwen ~1,000; answers of 16-22k tokens) the recent split needs some 12-17
# days of one node, past the 25 Oct deadline. Model by model, a cut-off would leave no recent
# rewrite confirmed; chunk by chunk, every finished chunk is accepted and its variant phase starts
# (accept-rec<c>). Chunks are equal shares of the 141 recent problems in the order of a hash of
# the problem id: fixed whatever pipeline.py regenerates, and no chunk leans to any source.
REC_CHUNKS = 6
_CHUNK: dict[str, int] = {}


def chunk_of(problem_id: str) -> int:
    """The recent problem's chunk, 1..REC_CHUNKS; 0 for a problem of another split."""
    if not _CHUNK:
        rec = sorted((p["problem_id"] for p in runner.read_jsonl(DATA / "inputs" / "problems.jsonl")
                      if int(p["priority"]) == 1), key=lambda pid: hashlib.sha1(pid.encode()).hexdigest())
        _CHUNK.update({pid: i * REC_CHUNKS // len(rec) + 1 for i, pid in enumerate(rec)})
    return _CHUNK.get(problem_id, 0)


ORIG = [("smoke", None), ("panel_originals", None)]
PV = ["panel-requests"]
TO_H200 = dict(roles=(H200, RTX), prefer=(H200,))
TO_RTX = dict(roles=(H200, RTX), prefer=(RTX,))
# Qwen's calibration and recent rewrite checks: an a100 node holds Qwen and no other giant, so they
# are its only steps; while an rtx or a100 node can run them, grn030 keeps to GLM and DeepSeek
# (~46 h of Qwen off it). The pool's stay rtx's: deferred, and never measured on a100.
TO_QWEN = dict(roles=(H200, RTX, A100), prefer=(RTX, A100))


def rec_chunk(c: int) -> list[dict]:
    """Recent chunk c's checks, then its accept (after the previous one: two accepts at once would
    write the same derived files). Odd chunks end with GLM and even ones start with it (and the
    first starts with Qwen, which calibration ends with), so on one node the giant loaded last in a
    chunk serves the first step of the next (until version 4's chunk 5, which puts GLM first). DeepSeek's
    checks stay split by part_of: with a second node alive each takes its part, alone a node runs
    them back to back on one load (chunk 4 has a third part, h2, that either node may take)."""
    glm = gpu(f"pv-rec{c}-glm", "panel-glm", [("panel_variants", 1)], PV, roles=(H200, RTXRAY), prefer=(H200, RTXRAY),
              chunk=c)
    # rtxray may run DeepSeek's recent checks too (19 Oct, after the rtx node was preempted), only while
    # no live h200 or rtx node can: it prefers none of them
    dsh = gpu(f"pv-rec{c}-deepseek-h", "panel-deepseek", [("panel_variants", 1)], PV, roles=(H200, RTX, RTXRAY),
              prefer=(H200,), part="h", chunk=c)
    dsr = gpu(f"pv-rec{c}-deepseek-r", "panel-deepseek", [("panel_variants", 1)], PV, roles=(H200, RTX, RTXRAY),
              prefer=(RTX,), part="r", chunk=c)
    qwen = gpu(f"pv-rec{c}-qwen", "panel-qwen", [("panel_variants", 1)], PV, **TO_QWEN, chunk=c)
    steps = [qwen, dsr, dsh, glm] if c % 2 else [glm, dsh, dsr, qwen]
    if c == H2_CHUNK:      # right after part h on h200 (one load), right after part r on rtx (ORDER)
        steps.insert(steps.index(dsh) + 1, gpu(f"pv-rec{c}-deepseek-h2", "panel-deepseek", [("panel_variants", 1)],
                                               PV, roles=(H200, RTX, RTXRAY), prefer=(H200, RTX), part="h2", chunk=c))
    if c == 5:             # GLM has no other host: grn030's last hours go to it first (version 4);
        steps = [qwen, glm, dsr, dsh]   # DeepSeek's two parts after it share one load, as before
    prev = {1: "accept-cal", H2_CHUNK + 1: REACCEPT}.get(c, f"accept-rec{c - 1}")
    deps = [prev] + [s["name"] for s in steps if not (c == H2_CHUNK and s["part"] == "h2")]
    accepts = [cpu(f"accept-rec{c}", accept_and_request(1, chunk=c), deps=deps, roles=(H200, RTX, RTXRAY))]
    if c == H2_CHUNK:      # accept-rec4 ran without h2 (21 Oct); its re-accept judges h2's problem too (23 Oct)
        accepts.append(cpu(REACCEPT, accept_and_request(1, chunk=c), deps=[f"accept-rec{c}", f"pv-rec{c}-deepseek-h2"],
                           roles=(H200, RTX, RTXRAY)))
    return steps + accepts


# In order of preference on h200. DeepSeek's calibration checks stay whole and go to h200 (~12 h
# there, ~38 h on rtx: the calibration labels wait on them).
STEPS = [
    gpu("orig-qwen", "panel-qwen", ORIG),
    gpu("orig-deepseek", "panel-deepseek", ORIG),
    gpu("generation", "generator", [("smoke", None), ("generation", None)]),
    gpu("orig-glm", "panel-glm", ORIG),
    cpu("panel-requests", panel_requests, deps=["orig-qwen", "orig-deepseek", "generation", "orig-glm"], roles=(H200,)),
    gpu("pv-cal-glm", "panel-glm", [("panel_variants", 0)], PV),
    gpu("pv-cal-deepseek", "panel-deepseek", [("panel_variants", 0)], PV, **TO_H200),
    gpu("pv-cal-qwen", "panel-qwen", [("panel_variants", 0)], PV, **TO_QWEN),
    cpu("accept-cal", accept_and_request(0), deps=["pv-cal-glm", "pv-cal-deepseek", "pv-cal-qwen"]),
    *[s for c in range(1, REC_CHUNKS + 1) for s in rec_chunk(c)],
    gpu("pv-pool-glm", "panel-glm", [("panel_variants", 2)], PV),
    gpu("pv-pool-deepseek", "panel-deepseek", [("panel_variants", 2)], PV, **TO_RTX),
    gpu("pv-pool-qwen", "panel-qwen", [("panel_variants", 2)], PV, **TO_RTX),
    cpu("accept-final", accept_and_request(None, final=True),
        deps=[f"accept-rec{REC_CHUNKS}", "pv-pool-glm", "pv-pool-deepseek", "pv-pool-qwen"]),
]
# Each role's order of preference, calibration before recent before pool, each recent chunk's
# accept as soon as it is ready, wherever, since a node looks for its next step only between steps.
# rtx alternates Qwen and its part of DeepSeek from chunk to chunk, as h200 does; a step of another role (DeepSeek's
# calibration and part h on rtx, Qwen's and part r on h200) is its own only while no live node of
# that role can run it. a100 runs Qwen alone, calibration then the chunks in order, so each chunk's
# Qwen checks are in before its accept can run; with rtx alive too, the two share them by lease.
ORDER = {H200: [s["name"] for s in STEPS],
         RTX: ["pv-cal-qwen", "pv-cal-deepseek", "accept-cal",
               *[n for c in range(1, REC_CHUNKS + 1)
                 for n in ((f"pv-rec{c}-qwen", f"pv-rec{c}-deepseek-r") if c % 2 else
                           (f"pv-rec{c}-deepseek-r",) + ((f"pv-rec{c}-deepseek-h2",) if c == H2_CHUNK else ())
                           + (f"pv-rec{c}-qwen",)) + (f"pv-rec{c}-deepseek-h", f"accept-rec{c}")
                 + ((REACCEPT,) if c == H2_CHUNK else ())],
               "pv-pool-qwen", "pv-pool-deepseek", "accept-final"],
         A100: ["pv-cal-qwen", *[f"pv-rec{c}-qwen" for c in range(1, REC_CHUNKS + 1)]],
         RTXRAY: [n for c in range(1, REC_CHUNKS + 1)
                  for n in ((f"pv-rec{c}-deepseek-r", f"pv-rec{c}-deepseek-h", f"pv-rec{c}-glm") if c % 2 else
                            (f"pv-rec{c}-glm", f"pv-rec{c}-deepseek-r")
                            + ((f"pv-rec{c}-deepseek-h2",) if c == H2_CHUNK else ()) + (f"pv-rec{c}-deepseek-h",))
                  + (f"accept-rec{c}",) + ((REACCEPT,) if c == H2_CHUNK else ())]}
assert all(s["name"] in ORDER[r] for s in STEPS for r in s["roles"])
assert all(r in s["roles"] for r, names in ORDER.items() for s in STEPS if s["name"] in names)  # and no other
FILES = {"smoke": "smoke.jsonl", "panel_originals": "panel_originals.jsonl", "generation": "generation.jsonl",
         "panel_variants": "panel_variants.jsonl"}
# Pool deferred (team decision, 11 Oct). With the three-model panel the pool split's rewrite checks
# alone need ~50 days of giant time and grn030 ends on 19 Oct, so every step runs calibration and
# recent only: Instruction 3 §4 "Partial completion" (take calibration and recent through all four
# steps before pool). The pool steps stay listed and are skipped; a later run drops MAX_SPLIT to 2.
MAX_SPLIT = 1
DEFERRED = {"pv-pool-glm", "pv-pool-deepseek", "pv-pool-qwen"}
# User decision, 19 Oct 22:50 (relayed by the GPU watching orchestration session): "Please complete chunk 4.
# No need to do 5,6. Then end the experiments". Recent chunks 5 and 6 are deferred like the pool, records
# already made kept as they are (pv-rec5-glm 171 of 1,116; pv-rec5/6-qwen complete); accept-final too,
# whose deps would otherwise all be settled and which would accept over unfinished splits.
DEFERRED |= {n for c in (5, 6) for n in (f"pv-rec{c}-glm", f"pv-rec{c}-deepseek-r", f"pv-rec{c}-deepseek-h",
                                         f"pv-rec{c}-qwen", f"accept-rec{c}")} | {"accept-final"}
# User decision, 21 Oct ~00:42 (runner session): "Close chunk 4 now". pv-rec4-deepseek-h2's last 59
# requests, all hmmt-nov-2025:27's, had run on no host since the 16-stage rtxray set lost grn075 on 20 Oct
# 02:57. The decision was put to the user as "no DeepSeek host before ~27 Oct", which was wrong: the held
# cards (7 x RTX PRO 6000 + 16 x 4000) could again make that 16-stage layout. Told so at ~01:40, the user
# kept the decision ("Keep it closed, push now"; observations.md, 21 Oct). So the step is deferred and
# that problem's rewrites go to no accept unchecked: panel_confirms takes each panel model's modal answer
# over the samples present, and five of its 16 rewrites have one DeepSeek sample of 4. Every accept view
# leaves the problem's panel records out (they stay in the part files), so none of its rewrites counts
# as verified or confirmed, and survival counts only fully checked rewrites. accept-final reads every
# record without a view: it is deferred, and would have to drop UNCHECKED too.
DEFERRED |= {"pv-rec4-deepseek-h2"}
UNCHECKED = frozenset({"hmmt-nov-2025:27"})
# 23 Oct ~16:10 (runner session): the user asked to "run on all gpus using /gpu_use" and, asked what to
# run, gave no preference. The runner re-opened the work deferred on 19 and 21 Oct: chunk 4's last
# DeepSeek checks (pv-rec4-deepseek-h2, then accept-rec4b, which judges hmmt-nov-2025:27 with them) and
# recent chunks 5-6. The pool and accept-final stay deferred: they come after chunk 6, whose GLM and
# DeepSeek checks cannot end before 1 Nov on the cards held (no H200 node since 19 Oct).
DEFERRED -= {"pv-rec4-deepseek-h2"} | {n for c in (5, 6) for n in (
    f"pv-rec{c}-glm", f"pv-rec{c}-deepseek-r", f"pv-rec{c}-deepseek-h", f"pv-rec{c}-qwen", f"accept-rec{c}")}


def unchecked() -> frozenset[str]:
    """The problems every accept view leaves out: UNCHECKED until pv-rec4-deepseek-h2 has finished, then
    none, since that problem's rewrites are then checked by all three panel models."""
    return frozenset() if done("pv-rec4-deepseek-h2") else UNCHECKED


def requests_for(model_key: str, parts, part: str | None = None,
                 chunk: int | None = None) -> list[tuple[str, list[dict]]]:
    out = []
    # part_of says "h2" whatever the chunk, so an H2 problem outside H2_CHUNK would sit in no step
    assert part != "h2" or all(chunk_of(p) == H2_CHUNK for p in H2_PROBLEMS), "an H2_PROBLEMS id is not in H2_CHUNK"
    for phase, split in parts:
        rows = [r for r in runner.read_jsonl(DATA / "requests" / FILES[phase])
                if r["model_key"] == model_key and int(r["priority"]) <= MAX_SPLIT
                and (split is None or int(r["priority"]) == split)
                and (part is None or part_of(r["problem_id"]) == part)
                and (chunk is None or chunk_of(r["problem_id"]) == chunk)]
        out.append((phase, rows))
    return out


def run_concurrently(server: runner.Server, batches: list[tuple[str, list[dict]]], name: str, tick=None) -> None:
    from concurrent.futures import ThreadPoolExecutor, wait
    with ThreadPoolExecutor(len(batches)) as pool:
        futures = {phase: pool.submit(runner.run_requests, server, rows, phase, NAME, label=f"{name}/{phase}")
                   for phase, rows in batches}
        try:
            # meanwhile the main thread minds the step: `tick` stops the server of a step another
            # node now holds, or of an engine that hangs, which ends these runs
            while tick and wait(futures.values(), timeout=BEAT_S).not_done:
                tick()
            for phase, fut in futures.items():
                log(f"{name}/{phase}: {fut.result()}")
        except BaseException:
            server.stop()       # a SIGTERM here: the pool can only shut down once its runs have ended
            raise


# ---------------------------------------------------------------------------------------------
# this node: role, cards, placements
# ---------------------------------------------------------------------------------------------

def node_role() -> str | None:
    """h200, rtx or a100 from the cards' name (AIMO_GIANTS_ROLE overrides); None only for cards of
    other models. A failed or empty nvidia-smi, or a mix of roles, raises: guessing could put a giant
    on the wrong hardware or leave a node idle without a word. In Ray mode the name is that of the
    head job's own one or two cards."""
    if os.environ.get("AIMO_GIANTS_ROLE"):
        if os.environ["AIMO_GIANTS_ROLE"] not in (H200, RTX, A100, RTXRAY):
            raise RuntimeError(f"AIMO_GIANTS_ROLE={os.environ['AIMO_GIANTS_ROLE']!r} is none of "
                               f"{H200}, {RTX}, {A100}, {RTXRAY}")
        return os.environ["AIMO_GIANTS_ROLE"]
    out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True, text=True)
    names = [line.strip() for line in out.stdout.splitlines() if line.strip()]
    if out.returncode or not names:
        raise RuntimeError(f"nvidia-smi gave no card names (rc={out.returncode}): {out.stderr.strip()[:300]}")
    roles = {next((r for key, r in GPU_ROLES.items() if re.search(rf"\b{re.escape(key)}\b", name)), None)
             for name in names}
    if len(roles) > 1:
        raise RuntimeError(f"cards of more than one kind on this node: {sorted(set(names))}")
    return roles.pop()


def node_gpus() -> tuple[list[int], list[int]]:
    """(healthy, faulty) card indices of this allocation; faulty ones come from bad_gpus.json,
    since a card with a cooling fault reads healthy again once it has cooled while idle."""
    out = subprocess.run(["nvidia-smi", "--query-gpu=index", "--format=csv,noheader"], capture_output=True, text=True)
    cards = [int(x) for x in out.stdout.split()]
    bad_file = FLEET / "bad_gpus.json"
    bad = {int(k) for k in json.loads(bad_file.read_text()).get(HOST, {})} if bad_file.exists() else set()
    return [c for c in cards if c not in bad], [c for c in cards if c in bad]


def ray_address() -> str | None:
    """AIMO_RAY_ADDRESS (host:port of a running Ray cluster), or None."""
    return os.environ.get("AIMO_RAY_ADDRESS") or None


def ray_mode(role: str) -> bool:
    """An a100 node whose Qwen runs over a Ray cluster. notch366's eight A100s are seven Slurm jobs,
    and each job's device cgroup hides the others' cards, so no one process sees eight; a Ray node in
    each job pools them. This node's own one or two cards are then Ray workers' like every other
    job's: nothing here counts them, waits for them or gives them to a fleet worker. rtxray is
    always in Ray mode (main refuses it without AIMO_RAY_ADDRESS)."""
    return role in (A100, RTXRAY) and ray_address() is not None


# A Ray pipeline's nodes JIT-compile the same kernels at once; into one cache directory on the shared
# scratch (runner.Server's) they failed in kernel warmup with "OSError [Errno 116] Stale file handle"
# (the orchestrating session's GLM test over two granite jobs, 18 Oct 13:13). A path on each node's
# own /tmp works. vLLM's Ray executor fills a worker's environment from the driver's only where the
# Ray node has not set a variable; the Ray nodes (aimo_logs/ray_rtx_node.sh, ray_node.sh) set these
# caches to the same paths, so the driver and every worker agree either way.
RAY_LOCAL_CACHE = f"/tmp/aimo_cache_{os.getuid() if hasattr(os, 'getuid') else 0}"


def ray_env() -> dict:
    """The env of a Ray-mode server: the cluster, and node-local compile caches."""
    return {"RAY_ADDRESS": ray_address(), "VLLM_CACHE_ROOT": f"{RAY_LOCAL_CACHE}/vllm",
            "TRITON_CACHE_DIR": f"{RAY_LOCAL_CACHE}/triton", "TORCHINDUCTOR_CACHE_DIR": f"{RAY_LOCAL_CACHE}/inductor"}


def ray_preflight() -> None:
    """Before any lease: the Ray cluster holds exactly AIMO_RAY_PP cards (a placement group that asks
    for more waits 1800 s per placement and then marks the giant unrunnable on this role), and the
    log shows the pipeline's stage order. vLLM 0.30 puts the cards of the driver's Ray node first,
    then the other nodes' sorted by Ray node id (ray_utils' bundle sort), not by address or slot:
    a layer partition for a mix of card sizes must follow this order."""
    import ray
    ray.init(address=ray_address(), logging_level="ERROR", log_to_driver=False)
    try:
        here = ray.get_runtime_context().get_node_id()
        nodes = sorted((n for n in ray.nodes() if n["Alive"] and n["Resources"].get("GPU")),
                       key=lambda n: (n["NodeID"] != here, n["NodeID"]))
    finally:
        ray.shutdown()
    total = sum(int(n["Resources"]["GPU"]) for n in nodes)
    log("giants: Ray cluster in pipeline stage order: "
        + ", ".join(f"{n['NodeManagerAddress']} ({int(n['Resources']['GPU'])} cards{', this node' if n['NodeID'] == here else ''})"
                    for n in nodes))
    if total != ray_pp():
        raise RuntimeError(f"the Ray cluster at {ray_address()} has {total} cards, AIMO_RAY_PP says {ray_pp()}")


def ray_pp() -> int:
    """AIMO_RAY_PP: the pipeline's stages over the Ray cluster, one per card."""
    raw = os.environ.get("AIMO_RAY_PP", "").strip()
    if not raw.isdigit() or int(raw) < 1:
        raise RuntimeError(f"Ray mode (AIMO_RAY_ADDRESS={ray_address()!r}) needs AIMO_RAY_PP, the number of "
                           f"pipeline stages, as a positive integer, not {raw!r}")
    return int(raw)


def local_gpus(role: str) -> tuple[list[int], list[int]]:
    """node_gpus(), except in Ray mode, where this node's giant has no cards of its own."""
    return ([], []) if ray_mode(role) else node_gpus()


def card_vram() -> dict[int, int]:
    """GiB per card, as node.sh gives its workers: a fleet worker sizes its server by it."""
    out = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.total", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True)
    rows = [line.split(",") for line in out.stdout.splitlines() if line.strip()]
    return {int(i): int(float(mib)) // 1024 for i, mib in rows}


def placements(model_key: str, role: str = H200) -> list[dict]:
    """GPUs, tensor and pipeline sizes for a giant on this node, best first.

    grn030's H200s are power-capped at 200 W (SM clock 345 MHz under load, TimeWarp/gpu.md), so a
    giant's speed scales with how many cards compute for it and how large a batch its KV cache
    holds; and a tensor-parallel group runs at its slowest card, GPU 2 here. So every giant that
    fits is pipelined over the healthy cards; only Kimi-K2 (1.03 TB) needs all 8 in one TP group.
    An rtx or a100 node has its own (rtx_placements, a100_placements); [] means the giant does not
    run there.
    """
    if role == RTX:
        return rtx_placements(model_key)
    if role == A100:
        return a100_placements(model_key)
    if role == RTXRAY:
        return rtxray_placements(model_key)
    good, bad = node_gpus()
    every = dict(gpus=sorted(good + bad), tp=len(good + bad), pp=1)
    if model_key == "generator" or not bad:
        return [every]
    # under the cap the cards are busy but far from their FLOP ceiling at small micro-batches, and a
    # pipelined giant spreads max_num_seqs over its in-flight micro-batches: so many more sequences
    # (the 7-card KV cache holds ~10M tokens); the sampler's warmup at that batch needs headroom
    # outside the KV cache, which 0.92 did not leave (NCCL "unhandled cuda error" in warmup)
    first = dict(gpus=good, tp=1, pp=len(good), seqs=1536, mem=0.88)
    if model_key == "panel-qwen":
        return [first, dict(gpus=good[:4], tp=4, pp=1), every]
    # DeepSeek-R1 and GLM-5.1 put ~97 GB of weights on a card per stage; at 0.88 with 8,192-token
    # prefill chunks (17.5 GiB activation peak) panel-deepseek kept 0.7M tokens of KV and ran 47 of
    # 2,300 queued sequences (11 Oct). 0.95 and 4,096-token chunks leave several times that cache,
    # and 512 sequences is about what it holds. If that does not start, an 8-stage pipeline over
    # every card (the hot GPU 2 included) spreads the weights thinner before the old settings.
    # With that, the long tail of orig-deepseek still filled 1.84M tokens with ~50 sequences (each
    # decodes ~2.6 tok/s at the power cap, so throughput is the running count). vLLM's CUDA-graph
    # estimate holds back 12.6 GiB per card for graphs that took 4.7 GiB: dropping the estimate
    # gives the cache ~8 GiB more per stage. GLM-5.1 over all 8 cards (12 Oct) got 3.2M tokens of
    # cache but ran 0.7 tok/s per sequence: GPU 2 sits at 345 MHz and 97 C (thermal and power
    # throttle) while the others run up to 1,965 MHz, and a pipeline goes at its slowest stage.
    # Over the 7 healthy cards GLM still keeps ~2.8M tokens, so every giant now leaves GPU 2 out.
    roomy = dict(gpus=good, tp=1, pp=len(good), seqs=512, mem=0.95, extra=["--max-num-batched-tokens", "4096"],
                 env={"VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS": "0"})
    roomy_all = dict(roomy, gpus=sorted(good + bad), pp=len(good + bad))
    if model_key == "panel-glm":
        # GLM-5.1's sparse-attention indexer allocates outside the KV cache, more as contexts grow:
        # at 0.95 it ran out of memory on stage 5 after 3.5 h (3.2 GiB wanted, 0.7 free) and again
        # in its first prefill burst (12 Oct 18:40, 18:48). So 3 points more headroom and half the
        # prefill chunk; and no 8-stage pipeline over GPU 2, where GLM ran 0.7 tok/s per sequence and hung.
        glm = dict(roomy, mem=0.92, extra=["--max-num-batched-tokens", "2048"])
        # vLLM splits GLM's 78 layers 11,11,11,11,11,12,11, and the stage with 12 sets the KV cache
        # for all (1,130,880 tokens). The first stage holds the 3 dense layers and the last the LM
        # head, so they have room for more layers: 13,11,11,11,11,11,10 leaves every MoE-only stage
        # 11 and ~1.94M tokens at the same 0.92 (9.24 GiB per MoE layer, from the 12 Oct per-stage
        # load sizes). Where the computation runs only: the numbers are the same.
        split = dict(glm, env={**glm["env"], "VLLM_PP_LAYER_PARTITION": "13,11,11,11,11,11,10"})
        return ([split] if len(good) == 7 else []) + [glm, first, every]
    return [roomy, roomy_all, first, every]


# GLM-5.1 with an fp8 KV cache for its rewrite checks (user decision, 13 Oct: test, then switch;
# kv_check.py). Its originals keep the bf16 cache they started with. Per token and layer the cache
# holds 1,152 B of MLA latent in bf16 and 656 (fp8_ds_mla) or 576 B in fp8, plus the indexer's 132 B
# either way: 1.45-1.6x the tokens at 0.90. Two points below the bf16 placement's mem leave the
# sparse-attention indexer, which allocates outside the cache (the 0.95 OOM of 12 Oct), more room;
# 0.86 would have cost more cache than fp8 saves (review of 13 Oct). GLM passed (13 Oct 09:49: 2.8M
# tokens, 2.5x its 12 Oct cache) and ran about twice as fast; DeepSeek-R1, the slowest giant after
# that, got the same test-then-switch (user decision, 13 Oct 14:30). Its dense MLA moves to FlashMLA,
# 576 B per token and layer in fp8 against 1,152 in bf16, and it has no indexer: one point below its
# bf16 mem. A reference holds for the placements it was measured on: the capacity test is h200's. On rtx
# (19 Oct, after the user's "complete with the existing resources asap"; DeepSeek is then the longest
# pole) DeepSeek's TRITON_MLA decode buffer, not its cache, caps the batch: ~0.25 GiB per sequence
# (rtx_placements). At 32 sequences it uses ~66% of its 734,848-token bf16 cache (grn074, 18 Oct); an
# fp8 cache leaves room for 40 sequences (~0.98M tokens), ~1.25x the batch. It runs after the numerics
# half of the check only, and a failure ends fp8 on rtx alone (its own marker), never on h200. GLM on
# rtxray is fp8 by hardware (rtxray_placements).
KV_FP8_MODELS = {"panel-glm": 0.02, "panel-deepseek": 0.01}     # model -> mem given up beside the cache
_KV_DROPPED: set[tuple[str, str]] = set()   # (model, role): fp8 over in this process even without a marker


def kv_failed_marker(model_key: str, role: str = H200) -> Path:
    """h200's marker keeps its name (it predates other roles' fp8); another role's names the role."""
    return STATE / (f"{model_key}.kv-fp8-failed" if role == H200 else f"{model_key}.kv-fp8-failed-{role}")


def kv_dropped(model_key: str, role: str = H200) -> bool:
    return (model_key, role) in _KV_DROPPED or kv_failed_marker(model_key, role).exists()


def fp8_falls_back(role: str, model_key: str) -> bool:
    """Whether an fp8 failure on this role ends fp8 there and leaves a bf16 placement to use: h200, rtx,
    and DeepSeek on rtxray. GLM on rtxray has no bf16 (its failure is Node.load's Unrunnable)."""
    return role in (H200, RTX) or (role == RTXRAY and model_key == "panel-deepseek")


def kv_for(step: dict, role: str) -> str:
    """The KV cache a step's server should have: fp8 for the KV_FP8_MODELS' rewrite checks on h200,
    until it has failed for that model there; DeepSeek's on rtx, until it has failed on rtx (its own
    marker); on rtxray always fp8 for GLM (its placements carry it). One role's failure marker is
    about that role's placements only."""
    rewrite = step["model_key"] in KV_FP8_MODELS and all(phase == "panel_variants" for phase, _ in step["parts"])
    if role == RTXRAY:      # GLM always fp8; DeepSeek until it has failed on rtxray
        if rewrite and step["model_key"] == "panel-glm":
            return "fp8"
        return "fp8" if rewrite and step["model_key"] == "panel-deepseek" and not kv_dropped("panel-deepseek", RTXRAY) \
            else "auto"
    if role == RTX:         # DeepSeek only (rtx_placements): until it fails on rtx
        return "fp8" if rewrite and step["model_key"] == "panel-deepseek" and not kv_dropped("panel-deepseek", RTX) \
            else "auto"
    if role == H200 and rewrite and not kv_dropped(step["model_key"]):
        return "fp8"
    return "auto"


def kv_failed(model_key: str, why: str, role: str = H200, persist: bool = True) -> None:
    """fp8 is over for this giant on this role: every later start there uses its bf16 placements.
    persist False: in this process only (a Ray set's failed start or death may be a lost member job or
    a placement timeout rather than fp8; only a failed check is fp8's for certain)."""
    log(f"{model_key}: fp8 KV cache dropped on {role}{'' if persist else ' (this process only)'}: {why}")
    _KV_DROPPED.add((model_key, role))
    if not persist:
        return
    try:
        kv_failed_marker(model_key, role).write_text(f"{now_iso()} {NAME}: {why}\n")
    except OSError as exc:      # without it the next start tries fp8 again, and fails again
        log(f"writing {kv_failed_marker(model_key, role).name} failed: {exc!r}")


def kv_fp8_placement(model_key: str, role: str, index: int = 0) -> dict:
    """The bf16 placement the reference was measured on (`index`), with an fp8 cache."""
    base = placements(model_key, role)
    pl = base[min(index, len(base) - 1)]
    return dict(pl, mem=round((pl.get("mem") or 0.92) - KV_FP8_MODELS[model_key], 2), kv="fp8",
                extra=[*pl.get("extra", []), "--kv-cache-dtype", "fp8"])


def rtx_placements(model_key: str) -> list[dict]:
    """grn074: 8 x 96 GB on PCIe at full power. A pipeline passes activations on once per stage
    where tensor parallelism all-reduces twice per layer, which PCIe makes slow, so Qwen3.5-397B is
    pipelined over all 8. At 0.95 with vLLM's CUDA-graph estimate off it loaded (45-51 GiB of
    weights a stage) and then ran out of memory in kernel warmup (FlashInfer's GDN prefill wanted
    2 GiB, 1.7 GiB were free; 12 Oct), so it keeps the estimate and more headroom, then less again.
    DeepSeek-R1's heaviest pipeline stage (84-87 GiB) cannot fit a card, so it runs tensor-parallel
    only, which splits it evenly; decode context parallelism shards MLA's KV cache, which every
    tensor-parallel rank would otherwise hold whole. Its TRITON_MLA decode reserves max_num_seqs x
    heads x KV splits x 513 fp32 for logits: 32 GiB at 128 sequences ran out of memory, ~8 GiB at 32
    fits, with 780,672 tokens of KV cache and ~270 tok/s at 32 running (measured 12 Oct). With an fp8
    cache (kv_for; checked by Node.load) the first placement runs 40 sequences: ~2 GiB more buffer,
    ~0.98M tokens of cache where 32 used ~0.49M on average (18 Oct). GLM-5.1 and Kimi-K2 have none.
    NCCL's peer-to-peer copies are off: on grn072 (23 Oct; 8 x RTX PRO 6000 Max-Q over PCIe, two
    sockets) DeepSeek died at its first batch three times with them on (an illegal memory access in
    deepgemm_moe_permute, a CUBLAS internal error), and with NCCL_P2P_DISABLE=1 alone the same
    command answered 32 of 32 test prompts (aimo_logs/ds_grn072_test.sh). The Ray nodes run without
    them already (ray_rtx_node.sh)."""
    good, _ = node_gpus()
    nop2p = {"NCCL_P2P_DISABLE": "1"}
    if model_key == "panel-qwen":
        return [dict(gpus=good, tp=1, pp=len(good), seqs=512, mem=0.90, env=nop2p,
                     extra=["--max-num-batched-tokens", "4096"]),
                dict(gpus=good, tp=1, pp=len(good), seqs=256, mem=0.85, env=nop2p,
                     extra=["--max-num-batched-tokens", "2048"])]
    if model_key == "panel-deepseek":
        bf16 = dict(gpus=good, tp=len(good), pp=1, seqs=32, mem=0.94, env=nop2p,
                    extra=["--decode-context-parallel-size", str(len(good)), "--max-num-batched-tokens", "2048"])
        fp8 = dict(bf16, seqs=40, kv="fp8", extra=[*bf16["extra"], "--kv-cache-dtype", "fp8"])
        return ([] if kv_dropped(model_key, RTX) else [fp8]) + [bf16]
    return []


def a100_placements(model_key: str) -> list[dict]:
    """notch366: 8 x A100 80GB on PCIe without NVLink, so Qwen3.5-397B is pipelined, one stage per
    card, as on rtx; no other giant fits 640 GB. sm80 has no FP8 arithmetic: vLLM 0.30 serves the
    checkpoint's FP8 weights through Marlin (8-bit weights, bf16 activations), for the experts and
    the block-scaled linears alike, and runs the gated-delta-net prefill in Triton, not FlashInfer.
    Nothing has been measured on these cards: rtx's first settings, then less memory and smaller
    prefill chunks, and outside Ray mode a tensor-parallel pair per stage last.

    Ray mode: the stages are the Ray cluster's cards, AIMO_RAY_PP of them and none of this node's
    (gpus=[]: the server's CUDA_VISIBLE_DEVICES is left as it is), and RAY_ADDRESS points vLLM's Ray
    executor at the cluster."""
    if model_key != "panel-qwen":
        return []
    if ray_address():
        ray = ["--distributed-executor-backend", "ray"]
        first = dict(gpus=[], tp=1, pp=ray_pp(), seqs=512, mem=0.90, extra=["--max-num-batched-tokens", "4096", *ray],
                     env=ray_env())
        return [first, dict(first, mem=0.85, extra=["--max-num-batched-tokens", "2048", *ray])]
    good, _ = node_gpus()
    first = dict(gpus=good, tp=1, pp=len(good), seqs=512, mem=0.90, extra=["--max-num-batched-tokens", "4096"])
    small = dict(first, mem=0.85, extra=["--max-num-batched-tokens", "2048"])
    pairs = len(good) // 2
    return [first, small] + ([dict(small, gpus=good[:2 * pairs], tp=2, pp=pairs)] if pairs else [])


GLM_LAYERS = 78     # num_hidden_layers of the pinned GLM-5.1-FP8 config (grn030's split: 13+5x11+10)
DEEPSEEK_LAYERS = 61    # DeepSeek-R1-0528: 3 dense + 58 MoE


def ray_split(var: str, layers: int, name: str) -> str:
    """A VLLM_PP_LAYER_PARTITION from env `var`: AIMO_RAY_PP stages of at least one layer summing to
    `layers`, or "" (unset: vLLM's even split)."""
    split = os.environ.get(var, "").strip()
    if split:
        parts = split.split(",")
        if len(parts) != ray_pp() or not all(x.strip().isdigit() and int(x) >= 1 for x in parts) \
                or sum(map(int, parts)) != layers:
            raise RuntimeError(f"{var}={split!r} is not AIMO_RAY_PP={ray_pp()} stages of at least one layer "
                               f"summing to {name}'s {layers}")
    return split


def rtxray_placements(model_key: str) -> list[dict]:
    """GLM-5.1-FP8 (701.7 GiB loaded) pipelined over a Ray cluster of sm120 cards, one stage per card,
    AIMO_RAY_PP of them: at least ~10 RTX PRO 6000. On sm120 vLLM serves its sparse MLA with
    FLASHINFER_MLA_SPARSE_SM120, whose cache is fp8 (fp8_ds_mla) even when asked for "auto"; so the
    placement asks for fp8 outright, the records say so, and Node.load checks the log-likelihood
    against grn030's bf16 reference before any request (there is no bf16 cache here to measure
    against). A truncated GLM on one and on two such cards matched sm90 within that check's tolerance
    (32/32, the orchestrating session's tests, 18 Oct). The flags otherwise follow grn030's GLM
    placement (2048-token prefill chunks for the sparse indexer, vLLM's CUDA-graph estimate off).
    AIMO_RAY_LAYER_PARTITION, if set, is VLLM_PP_LAYER_PARTITION: for a mix of card sizes, in the
    order of the pipeline's stages, which ray_preflight logs (not the order of the jobs or slots).
    Keep 24 GB cards off the last stage: kv_check's prompt_logprobs builds ~3 GB of logits there.
    Memory, as measured on 18 Oct (grn030; the orchestrating session's two-job test T4): a GLM MoE
    layer is 9.29 GiB; beside weights and cache a stage needs ~3.0 GiB on an RTX PRO 6000 (95.6 GiB)
    and ~1.75 GiB on an RTX PRO 4000 (23.9 GiB). The only set that holds GLM is 8 x 4000 + 8 x 6000,
    split 4,2,2,2,1,1,1,1 | 8 x 8 (a 9-layer stage leaves a 6000 almost no cache below ~0.95): at 0.92 the
    2-layer 4000 stages bind the cache at ~1.1M tokens. GLM's sparse indexer allocates outside the
    cache (on grn030 it ran out of memory with 0.7 GiB free, 12 Oct, at 4,096-token prefill chunks),
    and a 4000 has only ~1.9 GiB outside 0.92, so prefill chunks here are 1,024 tokens: the
    indexer's scratch scales with them. The second placement gives that margin a little more."""
    ray = ["--distributed-executor-backend", "ray"]
    import shlex
    more = shlex.split(os.environ.get("AIMO_RAY_EXTRA", ""))
    if model_key == "panel-deepseek":
        return rtxray_deepseek(ray, more)
    if model_key != "panel-glm":
        return []
    env = {**ray_env(), "VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS": "0"}
    split = ray_split("AIMO_RAY_LAYER_PARTITION", GLM_LAYERS, "GLM-5.1")
    if split:
        env["VLLM_PP_LAYER_PARTITION"] = split
    # AIMO_RAY_KV_BLOCKS caps the cache (vLLM's --num-gpu-blocks-override): an 18-stage set whose cache
    # came to 3,968,640 tokens (~3.1 GB per layer) died in warmup with an illegal memory access on 19 Oct
    # 10:19; a per-layer cache above 2 GiB may overflow a 32-bit offset in an sm120 kernel (unconfirmed)
    blocks = os.environ.get("AIMO_RAY_KV_BLOCKS", "").strip()
    if blocks and not blocks.isdigit():
        raise RuntimeError(f"AIMO_RAY_KV_BLOCKS={blocks!r} is not a block count")
    cap = ["--num-gpu-blocks-override", blocks] if blocks else []
    # AIMO_RAY_EXTRA (read above): more vLLM flags, shell-quoted, for a set that needs one. The 18-stage
    # set (19 Oct) died in FlashInfer's sparse-MLA decode autotune warmup on its last stage, three times:
    # '--kernel-config {"enable_flashinfer_autotune": false}' skipped that warmup (it then died later)
    first = dict(gpus=[], tp=1, pp=ray_pp(), seqs=512, mem=0.92, kv="fp8", env=env,
                 extra=["--max-num-batched-tokens", "1024", "--kv-cache-dtype", "fp8", *cap, *more, *ray])
    return [first, dict(first, mem=0.91)]


def rtxray_deepseek(ray: list[str], more: list[str]) -> list[dict]:
    """DeepSeek-R1 pipelined over a Ray cluster of sm120 cards, only when AIMO_RAY_LAYER_PARTITION_DEEPSEEK
    gives its split (no even split of 61 layers fits a mix of 24 and 96 GB cards). The orchestrating
    session's two-job test (19 Oct 15:27-15:43: truncated R1, pp2 over an RTX PRO 4000 and an RTX PRO 6000,
    tp1, TRITON_MLA, CUDA graphs on, node-local caches) matched a one-card run (NLL 32/32) at mem 0.94,
    32 sequences, 2,048-token prefill chunks and vLLM's CUDA-graph estimate on, as rtx_placements; ~11.1
    GiB per MoE layer, ~6.5 GiB beside weights and cache on a 6000, ~4.8 on a 4000. A long pipeline needs
    many sequences in flight, so the first placement runs 64 with an fp8 cache (checked by Node.load
    against the h200 bf16 reference; TRITON_MLA's decode buffer grows with the batch), then bf16 at the
    tested 32."""
    split = ray_split("AIMO_RAY_LAYER_PARTITION_DEEPSEEK", DEEPSEEK_LAYERS, "DeepSeek-R1")
    if not split:
        return []
    env = {**ray_env(), "VLLM_PP_LAYER_PARTITION": split}
    bf16 = dict(gpus=[], tp=1, pp=ray_pp(), seqs=32, mem=0.94, env=env,
                extra=["--max-num-batched-tokens", "2048", *more, *ray])
    fp8 = dict(bf16, seqs=64, kv="fp8", extra=["--max-num-batched-tokens", "2048", "--kv-cache-dtype", "fp8", *more, *ray])
    return ([] if kv_dropped("panel-deepseek", RTXRAY) else [fp8]) + [bf16]


class Spares:
    """Fleet workers (evaluated cells) on the cards no giant of this node will use (grn030's GPU 2;
    none on rtx or a100, nor in Ray mode, where this node's cards are the Ray workers') and, once the
    programme is over, on every card it counts (none in Ray mode). Never on a card a giant may need:
    a worker stopped mid-unit has its in-flight requests drawn again, and only the short draws had
    finished (fleet.py, "helping")."""

    def __init__(self, vram: dict[int, int]):
        self.procs, self.wanted, self.lock, self.vram, self.alloc = {}, set(), threading.Lock(), vram, set()
        threading.Thread(target=self._supervise, daemon=True).start()

    def _supervise(self) -> None:
        """A worker exits by design when the code changes; start it again while its card is spare."""
        while True:
            time.sleep(60)
            with self.lock:
                for c in sorted(self.wanted):
                    if c in self.procs and self.procs[c].poll() is not None:
                        log(f"spare worker on GPU {c} exited rc={self.procs.pop(c).returncode}; restarting")
                    if c not in self.procs:         # exited, or its start failed
                        self._spawn(c)

    def start(self, cards: list[int], alloc: bool = False) -> None:
        """`alloc`: may run whole-allocation jobs (fleet.JOBS), which only a node without giants can
        give its cards to; a worker already running keeps its old setting until it restarts."""
        with self.lock:
            for c in cards:
                self.wanted.add(c)
                if alloc:
                    self.alloc.add(c)
                if c not in self.procs:
                    self._spawn(c)

    def _spawn(self, c: int) -> None:
        log_path = FLEET / "logs" / f"{HOST}-{JOB}-g{c}.worker.log"
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(c))
        if c not in self.alloc:
            env["AIMO_NO_ALLOC_JOBS"] = "1"
        try:
            self.procs[c] = subprocess.Popen([sys.executable, str(Path(__file__).with_name("fleet.py")), "worker",
                                              "--slot", f"g{c}", "--vram", str(self.vram.get(c, 140))], env=env,
                                             start_new_session=True, stdout=open(log_path, "a"), stderr=subprocess.STDOUT)
        except OSError as exc:      # the supervisor tries again in a minute
            log(f"spare worker on GPU {c} did not start: {exc!r}")
            return
        log(f"spare worker on GPU {c}: pid {self.procs[c].pid}")

    def retire(self) -> None:
        """Supervise no more and wait for each worker to end by itself, as node.sh does at all_done:
        a worker looks at all_done only between units, so none is stopped mid-unit."""
        with self.lock:
            self.wanted.clear()
            procs = list(self.procs.values())
        for p in procs:
            p.wait()

    def stop(self, keep: list[int] = ()) -> None:
        with self.lock:
            self.wanted &= set(keep)
            leaving = [(c, self.procs.pop(c)) for c in sorted(self.procs) if c not in keep]
        for c, p in leaving:            # all at once: a giant's start waits for the slowest, not the sum
            if p.poll() is None:
                held = self._held(c)
                if held:
                    # its in-flight requests are drawn again elsewhere (only a fallback placement over
                    # the bad card, a crash or a SIGTERM gets here): one for data/fleet/observations.md
                    log(f"stopping the spare worker on GPU {c} mid-unit: {', '.join(held)}")
                p.send_signal(signal.SIGTERM)       # the worker stops its server and releases its lease
        for c, p in leaving:
            try:
                p.wait(timeout=180)
            except Exception:
                os.killpg(p.pid, signal.SIGKILL)
            log(f"spare worker on GPU {c} stopped")

    @staticmethod
    def _held(c: int) -> list[str]:
        """The units, and helper slots, that the worker on card c holds."""
        worker = f"{HOST}-{JOB}-g{c}"
        try:
            dirs = list((FLEET / "leases").glob("[!.]*")) + list(fleet.HELP.glob("[!.]*/h*"))
            return [str(d.relative_to(FLEET)) for d in dirs if fleet.holder(d) == worker]
        except OSError:
            return []


# vLLM preempts the newest sequence when the KV cache is full and re-admits it as soon as it fits
# again, where it is the newest once more: at a full cache the same sequences were recomputed over
# and over (panel-qwen, 10 Oct: 17,182 preemptions for 278 completions; recompute chunks stretched
# 0.1 s decode steps to 0.4-0.75 s). Holding 10% of the blocks back at admission breaks the loop: a
# preempted sequence waits until finished ones make room. Set here, not in runner.PLACEMENT, because
# editing runner.py restarts every fleet worker. The torch-profiler hook that found this goes:
# stopping a trace hung the pipelined engine (11 Oct 01:01).
GIANT_FLAGS = ["--watermark", "0.1"]


_BASE: dict[str, tuple[list[str], dict]] = {}


def giant_flags(hf_id: str, more: list[str] = (), env: dict | None = None) -> None:
    """runner.PLACEMENT's flags and env for this giant, plus GIANT_FLAGS and the placement's own."""
    if hf_id not in _BASE:
        extra = list(runner.PLACEMENT[hf_id].get("extra", []))
        if "--profiler-config" in extra:
            i = extra.index("--profiler-config")
            del extra[i:i + 2]
        _BASE[hf_id] = (extra + GIANT_FLAGS, dict(runner.PLACEMENT[hf_id].get("env", {})))
    extra, base_env = _BASE[hf_id]
    runner.PLACEMENT[hf_id] = dict(runner.PLACEMENT[hf_id], extra=extra + list(more), env={**base_env, **(env or {})})


class LogWatch:
    """The lines a server log gains from now on, scanned for FATAL."""

    def __init__(self, path: Path):
        self.path = path
        try:
            self.base = path.stat().st_size
        except FileNotFoundError:
            self.base = 0
        self.offset = self.base

    def fatal(self) -> str | None:
        try:
            with open(self.path, "rb") as fh:
                size = os.fstat(fh.fileno()).st_size
                if size < self.offset:              # rewritten: read it again from the top
                    self.base = self.offset = 0
                start = max(self.base, self.offset - 200)   # a match across two reads, never an older run's
                fh.seek(start)
                chunk = fh.read(size - start)
        except FileNotFoundError:
            return None
        self.offset = start + len(chunk)
        hit = FATAL.search(chunk)
        return hit.group(0).decode() if hit else None


def engine_progress(server: runner.Server) -> dict | None:
    """vLLM's generated-token counter (None if it has none) and queue (running + waiting) from
    /metrics; None when the server does not answer."""
    import urllib.request
    try:
        with urllib.request.urlopen(server.url + "/metrics", timeout=20) as resp:
            text = resp.read().decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return None
    out = {"gen": None, "busy": 0.0}
    for line in text.splitlines():
        name = line.split("{", 1)[0].split(" ", 1)[0]
        try:
            if name == "vllm:generation_tokens_total":
                out["gen"] = (out["gen"] or 0.0) + float(line.rsplit(" ", 1)[1])
            elif name in ("vllm:num_requests_running", "vllm:num_requests_waiting"):
                out["busy"] += float(line.rsplit(" ", 1)[1])
        except ValueError:
            continue
    return out


def cards_used_mib() -> dict[int, float] | None:
    out = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True)
    try:
        return {int(i): float(m) for i, m in (line.split(",") for line in out.stdout.splitlines() if line.strip())} \
            if out.returncode == 0 else None
    except ValueError:
        return None


def wait_cards_free(gpus: list[int]) -> bool:
    """Until the cards a giant is about to take hold no memory, for at most CARDS_FREE_S: a process
    left on one (a server still exiting, a stray worker) fails the start, and on rtx or a100 a failed
    start makes the model unrunnable there for good. False if they were still in use."""
    end = time.time() + CARDS_FREE_S
    while True:
        used = cards_used_mib()
        if used is None:
            return True         # nvidia-smi gives no reading: nothing to wait for
        busy = {c: used.get(c, 0.0) for c in gpus if used.get(c, 0.0) > FREE_MIB}
        if not busy:
            return True
        if time.time() >= end:
            log(f"cards still in use after {CARDS_FREE_S}s (MiB {busy}); starting anyway")
            return False
        time.sleep(CARDS_POLL_S)


def start_server(model_key: str, spares: Spares, role: str = H200, mind=lambda: None, skip: int = 0,
                 kv: str = "auto", kv_index: int = 0) -> runner.Server:
    """The giant's server under the first of its placements that starts. If none does: on h200 the
    programme stops, as it always has; on rtx or a100 the model is Unrunnable there and the h200 node
    gets its steps. A start whose log shows a FATAL line has failed, whether or not the process exits.
    In Ray mode the cards are the Ray cluster's: none here to free, wait for or leave to spares.
    `mind`, called once a minute of a long start, raises Abandon when the step is no longer this
    node's to run. `skip` placements are passed over: their server died mid-step on this node.
    `kv` "fp8" on h200 tries kv_fp8_placement (on placement `kv_index`) first; on rtx, the fp8
    placement rtx_placements lists first (kept only when fp8 is asked for); if it does not start on
    free cards, fp8 is over on that role (kv_failed).
    The started server carries its placement's index as `placement` (None for h200's fp8 one), its
    cache as `kv`, and where its log began as `log_offset`."""
    m = MODELS[model_key]
    marker = Path(runner.HF_HOME) / "done" / DOWNLOAD_KEY[model_key]
    while not marker.exists():
        mind()
        log(f"waiting for the {model_key} download")
        time.sleep(60)
    mt = runner.max_tokens_for(model_key)
    ray = ray_mode(role)
    good, bad = local_gpus(role)
    cards = sorted(good + bad)
    log_path = FLEET / "logs" / f"{NAME}-{model_key}.server.log"
    base = placements(model_key, role)
    options = [(i, pl) for i, pl in enumerate(base) if i >= min(skip, len(base) - 1)]
    if kv == "fp8" and base and role == H200:
        options.insert(0, (None, kv_fp8_placement(model_key, role, kv_index)))
    if role != H200 and fp8_falls_back(role, model_key) and kv != "fp8":   # an fp8 placement only when asked for,
        options = [(i, pl) for i, pl in options if pl.get("kv") != "fp8"]     # and so checked (Node.load)
    for n, (i, pl) in enumerate(options):
        mind()
        if not ray:
            spares.stop(keep=[c for c in cards if c not in pl["gpus"]])
        free = ray or wait_cards_free(pl["gpus"])
        giant_flags(m["hf_id"], pl.get("extra", []), pl.get("env"))
        watch = LogWatch(log_path)

        def check() -> None:            # wait_ready's heartbeat swallows OSError only: these propagate
            mind()
            hit = watch.fatal()
            if hit:
                raise runner.ServerDied(f"'{hit}' in {log_path.name}; the server may hang rather than exit")
        # gpus=None in Ray mode: runner.Server then leaves CUDA_VISIBLE_DEVICES as this process has it,
        # and Ray gives each pipeline stage its card; "" would hide every card from the engine
        server = runner.Server(m["hf_id"], m["revision"], runner.server_len(m["hf_id"], mt), pl["tp"], log_path,
                               max_num_seqs=pl.get("seqs", 512), pp=pl["pp"],
                               gpus=None if ray else ",".join(map(str, pl["gpus"])), mem=pl.get("mem"))
        try:
            server.wait_ready(heartbeat=check)
            # a hot card is no use in a pipeline but fine for a one-card fleet worker
            if not ray:
                spares.start([c for c in bad if c not in pl["gpus"]])
            server.placement, server.kv, server.log_offset = i, pl.get("kv", "auto"), watch.base
            return server
        except runner.ServerDied as exc:
            log(f"{model_key} server failed to start with {pl}: {exc}")
            server.stop()
            # h200's tested fp8 placement (index None), or rtx's fp8 first placement (rtxray has no other)
            if i is None or (role != H200 and pl.get("kv") == "fp8" and fp8_falls_back(role, model_key)):
                if free:
                    kv_failed(model_key, f"the server did not start: {exc}", H200 if i is None else role,
                              persist=not ray)
                else:           # a process left on the cards (12 Oct 18:51): fp8 is not to blame
                    log(f"{model_key}: fp8 start failed on cards still in use; tried again at the next start")
            mind()
            # only h200 has no other node to leave the model to; rtx and a100 mark it Unrunnable
            if n == len(options) - 1 and role == H200:
                raise
        except BaseException:           # a step abandoned, a SIGTERM: no server left behind
            server.stop()
            raise
    raise Unrunnable(f"no placement of {model_key} starts on {role} ({len(options)} tried)")


# ---------------------------------------------------------------------------------------------
# steps across nodes: done markers, leases, liveness
# ---------------------------------------------------------------------------------------------
# data/fleet/giants/
#   <step>.done                    finished (also written by the giants.py from before leases)
#   <step>.lease/{owner,token,hb}  held while a node runs the step; stale after LEASE_STALE_S
#   node-<role>-<host>.alive       touched every BEAT_S by a running giants.py
#   <model_key>.unrunnable-<role>  no placement of that giant started on that role's hardware
# fleet/failed/giants__<step>      a CPU step that failed: no node runs it until a person removes it

def done(name: str) -> bool:
    """Only a marker that is not there is not done; a read NFS fails to answer raises (the poll
    looks again a minute later) rather than run a finished step a second time."""
    try:
        (STATE / f"{name}.done").stat()
        return True
    except FileNotFoundError:
        return False


def settled(name: str) -> bool:
    return name in DEFERRED or done(name)


def programme_done() -> bool:
    return all(settled(s["name"]) for s in STEPS)


def failed_marker(name: str) -> Path:
    return FLEET / "failed" / f"giants__{name}"


def unrunnable_marker(model_key: str, role: str) -> Path:
    return STATE / f"{model_key}.unrunnable-{role}"


def mark_done(name: str, t0: float) -> None:
    (STATE / f"{name}.done").write_text(f"{now_iso()} {time.time() - t0:.0f}s {NAME}\n")


def lease_dir(name: str) -> Path:
    return STATE / f"{name}.lease"


def lease_age(d: Path) -> float | None:
    """Seconds since a lease's last heartbeat (its creation, before the first), None if there is no
    lease. A read NFS fails to answer counts as fresh: a holder must not look dead over one."""
    try:
        try:
            return time.time() - (d / "hb").stat().st_mtime
        except FileNotFoundError:
            return time.time() - d.stat().st_mtime
    except FileNotFoundError:
        return None
    except OSError:
        return 0.0


def dead_here(token: str | None) -> bool:
    """A lease token of an earlier giants.py on this very host whose process is gone. Such a lease
    is dead now, not in LEASE_STALE_S: a relaunch of this node (stop_node_programme.py kills
    giants.py outright) takes its own step back at once."""
    try:
        _, host, pid, _ = (token or "").split("|")
        pid = int(pid)
    except ValueError:
        return False
    if host != HOST or pid == os.getpid():
        return False
    try:
        return b"giants.py" not in Path(f"/proc/{pid}/cmdline").read_bytes()
    except FileNotFoundError:
        return True
    except OSError:
        return False


def left_by_dead_process(d: Path) -> bool:
    try:
        return dead_here((d / "token").read_text().strip())
    except OSError:
        return False


def lease_holder(name: str) -> str | None:
    """The live holder of a step's lease, or None if it is free or stale."""
    d = lease_dir(name)
    age = lease_age(d)
    if age is None or age > LEASE_STALE_S or left_by_dead_process(d):
        return None
    try:
        return (d / "owner").read_text().strip() or "?"
    except OSError:
        return "?"


def stale_at(dir_fd: int) -> bool:
    """Whether the lease directory open as `dir_fd` is dead, judged inside that one directory
    whatever its name points to by now. An unanswered read counts as alive."""
    try:
        try:
            mtime = os.stat("hb", dir_fd=dir_fd).st_mtime
        except FileNotFoundError:
            mtime = os.fstat(dir_fd).st_mtime
        if time.time() - mtime > LEASE_STALE_S:
            return True
        with os.fdopen(os.open("token", os.O_RDONLY, dir_fd=dir_fd)) as fh:
            return dead_here(fh.read().strip())
    except OSError:
        return False


def lease_token(name: str) -> str | None:
    """The token of a step's lease now, None if there is none; an NFS failure raises."""
    try:
        return (lease_dir(name) / "token").read_text().strip()
    except FileNotFoundError:
        return None


def take_lease(name: str) -> str | None:
    """Claim a step: the claim's token, or None if another node holds it. As fleet.claim_dir does, a
    stale lease is moved aside atomically and the claim races on mkdir.

    The aside name is the stale directory's own (its inode), not the claimer's. Several nodes that
    judge one stale lease at once all move it to the same name, so only the first move succeeds:
    with a name per claimer, a node whose look came before another's takeover moved that node's
    fresh lease aside and claimed too (two winners, in a simulated many-node race). If what was
    moved is fresh after all (its holder was only slow), it is put back."""
    d = lease_dir(name)
    try:
        fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
    except FileNotFoundError:
        fd = None
    except OSError:
        return None
    if fd is not None:
        try:
            ino, stale = os.fstat(fd).st_ino, stale_at(fd)
        finally:
            os.close(fd)
        if not stale:
            return None
        aside = STATE / f".stale-{d.name}-{ino}"
        try:
            d.rename(aside)     # fails once another claim has moved this same lease there
        except OSError:
            return None
        age = lease_age(aside)
        if age is not None and age <= LEASE_STALE_S and not left_by_dead_process(aside):
            try:
                aside.rename(d)
            except OSError:
                pass        # a newer claim holds it; the moved one's owner finds its token gone
            return None
        try:
            was = (aside / "owner").read_text().strip()
        except OSError:
            was = "?"
        log(f"lease {name}: taking it over from {was}, silent for {age or 0:.0f}s or gone")
    try:
        d.mkdir()
    except OSError:         # FileExistsError: another node claimed it first
        return None
    token = f"{NAME}|{HOST}|{os.getpid()}|{time.time():.6f}"
    try:
        (d / "owner").write_text(NAME)
        (d / "token").write_text(token)
        (d / "hb").touch()
    except OSError:
        return None         # moved away under this claim: whoever moved it holds the step
    return token


def holds(name: str, token: str) -> bool:
    """Still this claim's lease, by a fresh read; an unanswered read counts as yes (the beat thread,
    which reads it every minute, has not seen it pass)."""
    try:
        return lease_token(name) == token
    except OSError:
        return True


def release_lease(name: str, token: str) -> None:
    """Remove a step's lease while it is still this claim's: moved aside in one step, then removed."""
    d = lease_dir(name)
    aside = STATE / f".released-{d.name}-{HOST}-{os.getpid()}-{time.time():.0f}"
    try:
        if (d / "token").read_text().strip() != token:
            return
        d.rename(aside)
    except OSError:
        return
    shutil.rmtree(aside, ignore_errors=True)


def live_roles() -> set[str]:
    """Roles with a giants node alive now."""
    out = set()
    for f in STATE.glob("node-*.alive"):
        try:
            if time.time() - f.stat().st_mtime < ALIVE_STALE_S:
                out.add(f.name.split("-")[1])
        except OSError:
            continue
    return out


def versioned_out() -> dict[str, int]:
    """Live nodes on another step list than this one's, host -> its STEPS_VERSION (an empty alive
    file: 1). A node without a role runs no step and does not count; nor does a file not read."""
    out = {}
    try:
        files = list(STATE.glob("node-*.alive"))
    except OSError:
        return out
    for f in files:
        role, _, host = f.name[len("node-"):-len(".alive")].partition("-")
        if role == "none":
            continue
        try:
            if time.time() - f.stat().st_mtime >= ALIVE_STALE_S:
                continue
            text = f.read_text().strip()
        except OSError:
            continue
        version = int(text) if text.isdigit() else 1
        if version != STEPS_VERSION:
            out[host] = version
    return out


def versioned(s: dict) -> bool:
    """A step named differently in another step list: the recent checks (version 2 named
    DeepSeek's apart, version 3 every recent check by chunk)."""
    return s["name"].startswith("pv-rec")


def legacy_giants() -> str | None:
    """A host whose giants log is fresh but that never wrote an alive file: a giants.py from before
    leases (grn030's, until the restart that follows panel-requests), which runs every step in order
    and looks at no lease. No step starts here while it runs, or both would run the same one."""
    for path in (FLEET / "logs").glob("*-giants.log"):
        host = path.name.split("-")[0]
        try:
            fresh = time.time() - path.stat().st_mtime < LEGACY_S
        except OSError:
            continue
        if fresh and host != HOST and not any(STATE.glob(f"node-*-{host}.alive")):
            return host
    return None


def runnable(s: dict, role: str) -> bool:
    name = s["name"]
    return (role in s["roles"] and name not in DEFERRED and not done(name) and not failed_marker(name).exists()
            and all(settled(d) for d in s["deps"])
            and not (s["model_key"] and unrunnable_marker(s["model_key"], role).exists())
            and not (role == RTXRAY and s["model_key"] == "panel-deepseek"
                     and not os.environ.get("AIMO_RAY_LAYER_PARTITION_DEEPSEEK", "").strip())
            and lease_holder(name) is None
            and not (versioned(s) and versioned_out()))


def mine(s: dict, role: str, live: set[str]) -> bool:
    """A step this role prefers, or one no live node of a preferring role can run (none alive, or
    the model will not start there). A busy node of the preferring role keeps its steps: the work
    is split so that each node has its own, and a step taken over by the slower node for want of
    anything else to do could leave the faster one idle at the end."""
    # rtxray runs DeepSeek only while no live h200 or rtx node can, whichever of them the step prefers
    prefer = (H200, RTX) if role == RTXRAY and s["model_key"] == "panel-deepseek" else s["prefer"]
    return role in prefer or not any(r in live and not unrunnable_marker(s["model_key"], r).exists()
                                     for r in prefer)


def pick(role: str) -> dict | None:
    """The next of this node's own runnable steps, in the role's order."""
    live = live_roles() | {role}
    return min((s for s in STEPS if runnable(s, role) and mine(s, role, live)),
               key=lambda s: ORDER[role].index(s["name"]), default=None)


def waiting_on(role: str) -> str:
    """Why nothing runs here: each open step this role may run, and what holds it."""
    out, live, other = [], live_roles() | {role}, versioned_out()
    for s in STEPS:
        name = s["name"]
        if role not in s["roles"] or settled(name):
            continue
        holder = lease_holder(name)
        deps = [d for d in s["deps"] if not settled(d)]
        why = ("failed, see fleet/failed" if failed_marker(name).exists() else f"run by {holder}" if holder
               else "will not start here" if s["model_key"] and unrunnable_marker(s["model_key"], role).exists()
               else f"needs {', '.join(deps)}" if deps
               else "left to the preferred node" if not mine(s, role, live)
               else f"waits for {', '.join(f'{h} (steps version {v})' for h, v in other.items())} to run steps "
                    f"version {STEPS_VERSION}" if versioned(s) and other else "ready")
        out.append(f"{name} ({why})")
    return "; ".join(out)


def finish() -> bool:
    """giants_done, written once, by whichever node sees the programme end first."""
    fleet.FLAGS.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(fleet.FLAGS / "giants_done", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w") as fh:
        fh.write(now_iso())
    return True


class Beat:
    """This node's pulse, from a thread, so that a long server start or CPU step never misses one:
    it keeps node-<role>-<host>.alive fresh, holding STEPS_VERSION, and the heartbeat of the step
    lease the node holds while that lease is still its own. A lease found to be another's
    LOST_AFTER beats in a row makes the step `lost`, and the main thread stops it (Node.mind)."""

    def __init__(self, role: str):
        self.alive = STATE / f"node-{role}-{HOST}.alive"
        self.lock, self.stopping, self.thread = threading.Lock(), threading.Event(), None
        self.held, self.misses, self.lost = None, 0, False
        self._alive()           # before anything is logged: see legacy_giants
        self.ensure()

    def _alive(self) -> None:
        """Fresh, and holding this node's step-list version; written whole (a reader never sees it
        empty, which would read as version 1), so only when it is not already right."""
        try:
            if self.alive.read_text().strip() == str(STEPS_VERSION):
                self.alive.touch()
                return
        except FileNotFoundError:
            pass
        tmp = self.alive.with_name(f".{self.alive.name}.{os.getpid()}")
        tmp.write_text(f"{STEPS_VERSION}\n")
        tmp.replace(self.alive)

    def ensure(self) -> None:
        """Start the thread, or start it again if it died: a dead heartbeat lets the lease go stale
        under a step that is still running, and another node would run it too."""
        if self.thread is not None and self.thread.is_alive():
            return
        if self.thread is not None:
            log("the heartbeat thread had died; started again")
        self.thread = threading.Thread(target=self._run, daemon=True, name="giants-beat")
        self.thread.start()

    def hold(self, name: str, token: str) -> None:
        with self.lock:
            self.held, self.misses, self.lost = (name, token), 0, False

    def drop(self) -> None:
        with self.lock:
            self.held = None

    def stop(self) -> None:
        self.stopping.set()

    def _run(self) -> None:
        while not self.stopping.is_set():
            for fn in (self._lease, self._alive):
                try:
                    fn()
                except Exception as exc:  # noqa: BLE001  (a missed beat is retried in a minute)
                    log(f"heartbeat: {fn.__name__} failed: {exc!r}")
            self.stopping.wait(BEAT_S)

    def _lease(self) -> None:
        with self.lock:
            held = self.held
        if held is None:
            return
        name, token = held
        try:
            now = lease_token(name)
        except OSError:
            return              # NFS did not answer: no evidence either way
        with self.lock:
            if self.held != held:
                return          # released meanwhile
            if now == token:
                self.misses = 0
                (lease_dir(name) / "hb").touch()
                return
            self.misses += 1
            if self.misses >= LOST_AFTER and not self.lost:
                self.lost = True
                log(f"LEASE LOST: {name} is now {lease_holder(name) or 'nobody'}'s; this node stops the step")


class Node:
    """One node's side of the programme: its role, its loaded giant (kept across consecutive steps
    of one model, and while the node waits), its spare fleet workers and its heartbeat."""

    def __init__(self, role: str, beat: Beat):
        good, bad = local_gpus(role)    # in Ray mode none: no spare worker, now or after the programme
        self.role, self.beat, self.cards, self.bad = role, beat, sorted(good + bad), bad
        self.spares, self.server, self.server_key = Spares(card_vram()), None, None
        self.watch, self.gen, self.moved, self.step = None, None, None, None
        self.skip: dict[str, int] = {}  # model_key -> placements whose server died mid-step here
        self.remeasured: set[str] = set()   # models whose kv_reference was measured again in this process
        self.kv_details: dict = {}          # the last kv_check's details
        self.spares.start(bad)

    def stop_server(self) -> None:
        if self.server:
            self.server.stop()
        self.server, self.server_key = None, None

    def load(self, model_key: str, kv: str = "auto") -> None:
        self.stop_server()
        if self.role == RTXRAY and model_key == "panel-glm":
            # its placements are fp8 already and no bf16 server runs here: the numerics half of
            # kv_check against grn030's bf16 reference. Log-likelihoods that differ leave GLM to h200
            # (Unrunnable); a check that could not score (the server died, a request failed: memory)
            # tries the next placement first
            while True:
                self.server = start_server(model_key, self.spares, self.role, self.mind, self.skip.get(model_key, 0))
                self.server_key = model_key
                if self.server.kv != "fp8" or self.kv_passes(model_key, capacity=False):
                    break
                # a record scored and out of tolerance (kv_check also says "differs" when one only errored)
                numerics = any(r.get("ok") is False for r in self.kv_details.get("records", []))
                index = getattr(self.server, "placement", 0) or 0
                self.stop_server()
                if numerics or index + 1 >= len(placements(model_key, self.role)):
                    raise Unrunnable(f"{model_key}'s fp8 cache on {self.role} fails kv_check: "
                                     f"{self.kv_details.get('why')}")
                self.skip[model_key] = index + 1
            self.watch = LogWatch(self.server.log_path)
            self.gen = self.moved = None
            return
        if self.role in (RTX, RTXRAY) and kv == "fp8":     # rtx's DeepSeek, rtxray's DeepSeek
            # rtx_placements puts the fp8 placement first while it has not failed there; the numerics
            # half of kv_check against the bf16 reference (h200's), and on failure (its marker now
            # written) the bf16 placement, the only one left
            self.server = start_server(model_key, self.spares, self.role, self.mind, self.skip.get(model_key, 0), "fp8")
            self.server_key = model_key
            if self.server.kv == "fp8" and not self.kv_passes(model_key, capacity=False):
                self.stop_server()
                self.server = start_server(model_key, self.spares, self.role, self.mind, self.skip.get(model_key, 0))
                self.server_key = model_key
            self.watch = LogWatch(self.server.log_path)
            self.gen = self.moved = None
            return
        kv_index = self.kv_reference(model_key) if kv == "fp8" else 0
        self.server = start_server(model_key, self.spares, self.role, self.mind, self.skip.get(model_key, 0), kv,
                                   kv_index)
        self.server_key = model_key
        if self.server.kv == "fp8" and not self.kv_passes(model_key):
            self.stop_server()
            self.server = start_server(model_key, self.spares, self.role, self.mind, self.skip.get(model_key, 0))
            self.server_key = model_key
        self.watch = LogWatch(self.server.log_path)     # from here on: what the running server logs
        self.gen = self.moved = None

    def kv_reference(self, model_key: str) -> int:
        """kv_check's bf16 reference, once, from a bf16 server with nothing else queued (the server
        that ran the originals schedules first come, first served, so a reference sent to it would
        have waited behind a day of queued answers, 13 Oct); with it, the cache size of that bf16
        placement, which the fp8 one must beat. The index of that placement, for the fp8 start."""
        import kv_check
        try:
            stored = json.loads(kv_check.ref_path(model_key).read_text())
            if stored.get("kv_tokens") is None or stored.get("placement") is None:
                raise ValueError("a reference without its bf16 cache size or placement (made by hand)")
            index = int(stored["placement"])
            # a later placement only because an earlier one did not start then (cards in use): once
            # per process, measure again where this node starts now, or fp8 would sit on a placement
            # whose cache is smaller than the layer split's in bf16 (review, 13 Oct)
            if index <= self.skip.get(model_key, 0) or model_key in self.remeasured:
                return index
            self.remeasured.add(model_key)
        except Exception:  # noqa: BLE001  (none yet, unreadable, or not a reference: measure it again)
            pass
        log(f"{model_key}: measuring the bf16 reference for the fp8 KV check")
        self.server = start_server(model_key, self.spares, self.role, self.mind, self.skip.get(model_key, 0))
        index = self.server.placement or 0
        try:
            kv_check.ref(self.server.url, model_key, kv_check.kv_tokens(self.server.log_path, self.server.log_offset),
                         index)
        except Exception as exc:  # noqa: BLE001  (no reference: the fp8 check fails, bf16 it is)
            log(f"{model_key}: the bf16 reference failed: {exc!r}")
        finally:
            self.stop_server()
        return index

    def kv_passes(self, model_key: str, capacity: bool = True) -> bool:
        """kv_check on the fp8 server just started, before it serves a request; a failure ends fp8
        on h200 or rtx (each its own marker). capacity False: the log-likelihood test only (rtx's
        DeepSeek and rtxray's GLM: no bf16 cache of that placement to compare)."""
        import kv_check
        log(f"{model_key}: checking the fp8 KV cache against the bf16 reference")
        try:
            ok, details = kv_check.check(self.server.url, model_key, self.server.log_path, self.server.log_offset,
                                         min_gain=kv_check.MIN_GAIN if capacity else None)
        except Exception as exc:  # noqa: BLE001  (a check that cannot run is a check that fails)
            ok, details = False, {"why": f"the check failed to run: {exc!r}"[:500]}
        log(f"{model_key}: fp8 KV check {'passed' if ok else 'FAILED'}: {json.dumps(details)}")
        self.kv_details = details
        if not ok and fp8_falls_back(self.role, model_key):     # rtxray's GLM: Node.load decides (no bf16)
            kv_failed(model_key, details.get("why", "check failed"), self.role)
        return ok

    def mind(self) -> None:
        """Raise Abandon if the running step is no longer this node's to run: its lease passed to
        another node, or (DeepSeek's recent checks) a live node runs another step list."""
        self.beat.ensure()
        if self.beat.lost:
            raise LeaseLost("the step's lease is another node's now")
        other = versioned_out() if self.step and versioned(self.step) else {}
        if other:
            raise VersionClash(f"{', '.join(f'{h} runs steps version {v}' for h, v in other.items())}, "
                               f"this node version {STEPS_VERSION}")

    def close(self) -> None:
        self.spares.stop()
        self.stop_server()

    def join_fleet(self) -> None:
        """The programme is over: a fleet worker on every card, supervised here until the run's
        all_done, as node.sh would. node.sh starts its own worker on every card only after giants.py
        has exited, so the worker already on a spare card is neither stopped mid-unit nor doubled
        (two workers of one slot name would write the same part file); at all_done every worker
        ends by itself, and node.sh's then find nothing to do."""
        self.stop_server()
        self.spares.start(self.cards, alloc=True)
        while True:
            try:
                if (fleet.FLAGS / "all_done").exists():
                    break
            except OSError as exc:
                log(f"reading all_done failed: {exc!r}")
            time.sleep(POLL_S)
        self.spares.retire()

    def tick(self) -> None:
        """Each minute of a running step, in the main thread."""
        try:
            self.beat.ensure()
            if not (self.server and self.server.alive()):
                return
            try:
                self.mind()
                why = self.hung()
            except Abandon as exc:
                why = str(exc)
            if why:
                log(f"stopping the server: {why}")
                self.server.stop()      # the runs end with ServerDied: abandoned (run_gpu), or a retry
        except Exception as exc:  # noqa: BLE001  (must not raise inside run_concurrently)
            log(f"tick failed: {exc!r}")

    def hung(self) -> str | None:
        """Why the running server will not finish its requests, if it will not: a FATAL line in
        its log, or no generated token for STUCK_S while requests are queued (or /metrics does not
        answer). A server without the counter is never judged stuck."""
        hit = self.watch.fatal() if self.watch else None
        if hit:
            return f"'{hit}' in its log"
        now, p = time.time(), engine_progress(self.server)
        if p is not None and (p["gen"] is None or p["gen"] != self.gen or p["busy"] == 0):
            self.gen, self.moved = p["gen"], now
        elif self.moved is None:
            self.moved = now
        if now - self.moved > STUCK_S:
            return f"no token generated for {(now - self.moved) / 60:.0f} min with requests queued"
        return None

    def run(self, step: dict, token: str) -> None:
        name = step["name"]
        log(f"=== step {name}")
        t0, self.step = time.time(), step
        try:
            if step["kind"] == "cpu":
                step["fn"]()
            else:
                self.run_gpu(step)
        except Abandon as exc:
            log(f"step {name} left unfinished: {exc}")
            return
        except Unrunnable as exc:
            # the lease goes first: a node that saw the marker while the lease still held would
            # start this model's next split before this one
            self.beat.drop()
            release_lease(name, token)
            try:
                unrunnable_marker(step["model_key"], self.role).write_text(f"{now_iso()} {NAME}: {exc}\n")
            except OSError as werr:     # without it this node tries the model again next time
                log(f"writing {step['model_key']}'s unrunnable marker failed: {werr!r}")
            log(f"{exc}: its steps are left to another role")
            return
        except Exception as exc:
            if step["kind"] == "cpu":
                # the other node would only run into the same error: a person looks at it first
                failed_marker(name).parent.mkdir(parents=True, exist_ok=True)
                failed_marker(name).write_text(f"{now_iso()} {NAME}: {exc!r}\n")
            raise
        finally:
            self.step = None
        if holds(name, token):
            mark_done(name, t0)
        else:
            log(f"step {name} finished, but its lease is {lease_holder(name)}'s now, which marks it done")

    def dead_after_run(self, batches, model_key: str) -> str | None:
        """Why the step's errored requests are the server's fault, if they are. When vLLM's engine
        dies, the API server answers every in-flight request with HTTP 500 and exits a moment
        later, so those errors are recorded while the process still looks alive; the retry pass
        then fails too, and the step would be marked done with its requests unanswered (GLM, 12 Oct
        18:40 and 18:48: 388 originals and 1,836 calibration checks). A request that errors on a
        healthy server is a result, recorded and left as it is."""
        left = sum(len({r["request_id"] for r in rows} - runner.done_ids(phase, model_key)) for phase, rows in batches)
        if not left:
            return None
        import urllib.request
        for _ in range(6):
            if not self.server.alive():
                return f"{left} requests without a completion and the server has exited"
            try:
                with urllib.request.urlopen(self.server.url + "/health", timeout=20) as resp:
                    if resp.status == 200:
                        log(f"{left} requests errored on a healthy server: recorded as errors")
                        return None
            except Exception:  # noqa: BLE001  (an engine that died answers /health with 503)
                pass
            time.sleep(10)
        return f"{left} requests without a completion and the server's /health fails"

    def run_gpu(self, step: dict) -> None:
        name, model_key = step["name"], step["model_key"]
        batches = requests_for(model_key, step["parts"], step["part"], step["chunk"])
        # an fp8 death on h200 or rtx costs bf16 none of its 3 tries (rtxray has no bf16 to fall back to)
        for attempt in range(3 + (fp8_falls_back(self.role, model_key) and kv_for(step, self.role) == "fp8")):
            self.mind()
            left = sum(len({r["request_id"] for r in rows} - runner.done_ids(phase, model_key)) for phase, rows in batches)
            if not left:        # finished by an earlier holder or attempt: no giant to load for nothing
                log(f"{name}: every request already has a record")
                return
            want = kv_for(step, self.role)
            if self.server_key != model_key or self.server is None or not self.server.alive() \
                    or getattr(self.server, "kv", "auto") != want:
                self.load(model_key, want)
            sent = batches
            if model_key in KV_FP8_MODELS:
                # each record says which KV cache made it, for the response's precision account
                sent = [(phase, [dict(r, kv_cache_dtype=self.server.kv) for r in rows]) for phase, rows in batches]
            try:
                # every phase of a step at once (e.g. the 4 smoke requests alongside the
                # originals), so the node never idles on a short phase's long tail
                self.gen = self.moved = None
                run_concurrently(self.server, sent, name, tick=self.tick)
                dead = self.dead_after_run(batches, model_key)
                if not dead:
                    return
                raise runner.ServerDied(dead)
            except runner.ServerDied as exc:
                self.mind()     # stopped by tick for a lost lease or another step list: no retry
                log(f"SERVER DIED in {name} (attempt {attempt + 1}): {exc}")
                if self.server is not None and getattr(self.server, "kv", "auto") == "fp8" \
                        and fp8_falls_back(self.role, model_key):
                    # its larger batch outgrew the memory left beside the cache: back to bf16, at the
                    # placement that held before
                    kv_failed(model_key, f"the server died mid-step in {name}: {exc}", self.role,
                              persist=not ray_mode(self.role))
                elif self.server is not None and model_key == "panel-glm":
                    # the next start begins one placement on: this one's memory did not hold. GLM
                    # only: DeepSeek's next placement is the 8-stage one over the throttled GPU 2
                    self.skip[model_key] = max(self.skip.get(model_key, 0),
                                               (getattr(self.server, "placement", 0) or 0) + 1)
                self.stop_server()
        if self.role != H200:   # the h200 node can still run it; crashing would idle this node too
            raise Unrunnable(f"{model_key}'s server kept dying on {self.role} ({name})")
        raise SystemExit(f"{name}: server keeps dying")


def clean_views() -> None:
    """Accept views left by a giants.py of this host that died mid-accept (another node's may be
    in use)."""
    for d in STATE.glob(f".accept-view-*-{HOST}-*"):
        pid = d.name.rsplit("-", 1)[-1]
        if pid.isdigit() and int(pid) != os.getpid() and not Path(f"/proc/{pid}").exists():
            shutil.rmtree(d, ignore_errors=True)


BEAT: Beat | None = None        # this process's, for the accept step's wait


def main() -> None:
    global BEAT
    # node.sh's cleanup and Slurm stop giants.py with SIGTERM: run the finally blocks, which stop
    # the servers and workers and release the lease, so the other node need not wait it out
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    STATE.mkdir(parents=True, exist_ok=True)
    try:
        role = node_role()
        if role == RTXRAY and not ray_address():
            raise RuntimeError("the rtxray role runs only over a Ray cluster: AIMO_RAY_ADDRESS is not set")
        if ray_mode(role):
            # a Ray mode set up wrong stops here, before any lease: a server that cannot start would
            # mark panel-qwen unrunnable on a100 for good, and a person would have to lift it
            ray_pp()
            import importlib.util
            if importlib.util.find_spec("ray") is None:
                raise RuntimeError("Ray mode, but this Python cannot import ray, so neither can the vLLM "
                                   "server it starts (PYTHONPATH must name the Ray install)")
            if role == RTXRAY:
                placements("panel-glm", role)   # the layer partitions' checks, before a lease
                placements("panel-deepseek", role)
            ray_preflight()
    except Exception:
        # what this giants.py logs before it stops must not pass for a giants.py from before leases
        (STATE / f"node-none-{HOST}.alive").touch()
        raise
    if role not in ORDER:
        (STATE / f"node-none-{HOST}.alive").touch()
        log(f"giants: no role for this node's GPUs ({role}); it runs only fleet workers")
        return
    BEAT = beat = Beat(role)
    clean_views()
    log(f"giants: {NAME} as {role}; steps it may run, in order: {', '.join(ORDER[role])}")
    if ray_mode(role):
        log(f"giants: Ray mode: the giant is a {ray_pp()}-stage pipeline over the Ray cluster at {ray_address()}; "
            "no card of this node is counted or given to a fleet worker")
    node, waiting = Node(role, beat), None
    try:
        while True:
            beat.ensure()
            try:
                if programme_done():
                    break
                legacy = legacy_giants()
                step = None if legacy else pick(role)
                why = None if step else f"a giants.py from before leases runs on {legacy}" if legacy else waiting_on(role)
            except OSError as exc:      # a minute's poll for days: one unanswered NFS read must not end it
                log(f"reading the programme's state failed: {exc!r}")
                time.sleep(POLL_S)
                continue
            if step is None:
                # the giant stays loaded (no fleet worker may take its cards) and may serve the next step
                if why != waiting:
                    log(f"nothing to run here: {why}")
                    waiting = why
                time.sleep(POLL_S)
                continue
            waiting = None
            name = step["name"]
            token = take_lease(name)
            if token is None:
                time.sleep(CLAIM_RETRY_S)
                continue
            beat.hold(name, token)
            unsure = False
            try:
                try:
                    finished = done(name)   # finished elsewhere between the look and the claim?
                except OSError as exc:      # unknown: neither run it again nor take it as done
                    log(f"reading {name}.done failed: {exc!r}; looking again later")
                    finished = unsure = True
                if not finished:
                    node.run(step, token)
            finally:
                beat.drop()
                release_lease(name, token)
            if unsure:
                time.sleep(POLL_S)
        finish()
        log("giants programme finished; this node's cards now join the evaluated-cell fleet")
        node.join_fleet()
    finally:
        node.close()
        beat.stop()


if __name__ == "__main__":
    main()
