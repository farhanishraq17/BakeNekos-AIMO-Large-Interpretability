"""The 8xH200 node's programme: generator, panel, and the CPU steps between them (Instruction 3),
then the evaluated cells (Instructions 2 and 4) once the giants are done.

The four giants (0.4-1 TB each) only fit this node, one at a time, tensor-parallel over all 8
cards, so this node is the critical path. The order keeps a loaded model busy across adjacent
steps and gets the calibration problems through every step first, as Instructions 3 and 4 ask:

  originals  panel-qwen, panel-deepseek  (each with its 4 smoke requests)
  generation generator                   (with its 4 smoke requests)
  originals  panel-glm
  CPU        panel-requests              keys.json, candidates.parquet, panel_variants.jsonl
  rewrites   calibration: glm, deepseek, qwen     -> accept + variant-requests (Instruction 4 starts)
  rewrites   recent:      qwen, deepseek, glm     -> accept + variant-requests
  rewrites   pool:        glm, deepseek, qwen     -> accept + variant-requests (final)
  then this node runs fleet workers on the evaluated cells like every other node.

Every step is resumable (the runner skips finished request_ids) and marks itself done in
data/fleet/giants/, so a restart picks up where it stopped.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet  # noqa: E402
import runner  # noqa: E402
from runner import DATA, FLEET, MODELS, log, now_iso  # noqa: E402

STATE = FLEET / "giants"
DOWNLOAD_KEY = {"panel-qwen": "panel-qwen", "panel-deepseek": "panel-deepseek", "panel-glm": "panel-glm",
                "generator": "generator"}
NAME = f"{os.uname().nodename.split('.')[0]}-{os.environ.get('SLURM_JOB_ID', 'nojob')}-giants"


def gpu(step: str, model_key: str, parts: list[tuple[str, int | None]]) -> tuple:
    return ("gpu", step, model_key, parts)


def cpu(step: str, fn) -> tuple:
    return ("cpu", step, fn)


def accept_and_request(split: int | None, final: bool = False):
    def run():
        fleet.merge("panel_variants")
        fleet.cpu("accept", "--panel-records", "data/records/panel_variants/*.jsonl")
        if final:
            (fleet.FLAGS).mkdir(parents=True, exist_ok=True)
            (fleet.FLAGS / "accept_final").write_text(now_iso())
        else:
            while not all(fleet.phase_split_done("base", s) for s in range(split + 1)):
                log(f"waiting for base phase through split {split} before variant-requests")
                time.sleep(300)
        fleet.merge("base")
        fleet.cpu("variant-requests", "--base-records", "data/records/base/*.jsonl")
        if final and fleet.phase_split_done("base"):
            (fleet.FLAGS / "variants_final").write_text(now_iso())
    return run


def panel_requests():
    fleet.merge("panel_originals")
    fleet.merge("generation")
    fleet.cpu("panel-requests", "--generation-records", "data/records/generation/*.jsonl",
              "--panel-records", "data/records/panel_originals/*.jsonl")


ORIG = [("smoke", None), ("panel_originals", None)]
STEPS = [
    gpu("orig-qwen", "panel-qwen", ORIG),
    gpu("orig-deepseek", "panel-deepseek", ORIG),
    gpu("generation", "generator", [("smoke", None), ("generation", None)]),
    gpu("orig-glm", "panel-glm", ORIG),
    cpu("panel-requests", panel_requests),
    gpu("pv-cal-glm", "panel-glm", [("panel_variants", 0)]),
    gpu("pv-cal-deepseek", "panel-deepseek", [("panel_variants", 0)]),
    gpu("pv-cal-qwen", "panel-qwen", [("panel_variants", 0)]),
    cpu("accept-cal", accept_and_request(0)),
    gpu("pv-rec-qwen", "panel-qwen", [("panel_variants", 1)]),
    gpu("pv-rec-deepseek", "panel-deepseek", [("panel_variants", 1)]),
    gpu("pv-rec-glm", "panel-glm", [("panel_variants", 1)]),
    cpu("accept-rec", accept_and_request(1)),
    gpu("pv-pool-glm", "panel-glm", [("panel_variants", 2)]),
    gpu("pv-pool-deepseek", "panel-deepseek", [("panel_variants", 2)]),
    gpu("pv-pool-qwen", "panel-qwen", [("panel_variants", 2)]),
    cpu("accept-final", accept_and_request(None, final=True)),
]
FILES = {"smoke": "smoke.jsonl", "panel_originals": "panel_originals.jsonl", "generation": "generation.jsonl",
         "panel_variants": "panel_variants.jsonl"}
# Pool deferred (team decision, 11 Oct). With the three-model panel the pool split's rewrite checks
# alone need ~50 days of giant time and grn030 ends on 19 Oct, so every step runs calibration and
# recent only: Instruction 3 §4 "Partial completion" (take calibration and recent through all four
# steps before pool). The pool steps stay listed and are skipped; a later run drops MAX_SPLIT to 2.
MAX_SPLIT = 1
DEFERRED = {"pv-pool-glm", "pv-pool-deepseek", "pv-pool-qwen"}


def requests_for(model_key: str, parts) -> list[tuple[str, list[dict]]]:
    out = []
    for phase, split in parts:
        rows = [r for r in runner.read_jsonl(DATA / "requests" / FILES[phase])
                if r["model_key"] == model_key and int(r["priority"]) <= MAX_SPLIT
                and (split is None or int(r["priority"]) == split)]
        out.append((phase, rows))
    return out


def run_concurrently(server: runner.Server, batches: list[tuple[str, list[dict]]], name: str) -> None:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(len(batches)) as pool:
        futures = {phase: pool.submit(runner.run_requests, server, rows, phase, NAME, label=f"{name}/{phase}")
                   for phase, rows in batches}
        for phase, fut in futures.items():
            log(f"{name}/{phase}: {fut.result()}")


def node_gpus() -> tuple[list[int], list[int]]:
    """(healthy, faulty) card indices of this allocation; faulty ones come from bad_gpus.json,
    since a card with a cooling fault reads healthy again once it has cooled while idle."""
    import json
    import subprocess
    out = subprocess.run(["nvidia-smi", "--query-gpu=index", "--format=csv,noheader"], capture_output=True, text=True)
    cards = [int(x) for x in out.stdout.split()]
    bad_file = FLEET / "bad_gpus.json"
    host = os.uname().nodename.split(".")[0]
    bad = {int(k) for k in json.loads(bad_file.read_text()).get(host, {})} if bad_file.exists() else set()
    return [c for c in cards if c not in bad], [c for c in cards if c in bad]


def placements(model_key: str) -> list[dict]:
    """GPUs, tensor and pipeline sizes for a giant on this node, best first.

    grn030's H200s are power-capped at 200 W (SM clock 345 MHz under load, TimeWarp/gpu.md), so a
    giant's speed scales with how many cards compute for it and how large a batch its KV cache
    holds; and a tensor-parallel group runs at its slowest card, GPU 2 here. So every giant that
    fits is pipelined over the healthy cards; only Kimi-K2 (1.03 TB) needs all 8 in one TP group.
    """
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
    return [roomy, roomy_all, first, every]


class Spares:
    """Fleet workers (evaluated cells) on the healthy cards a giant does not use."""

    def __init__(self):
        import threading
        self.procs, self.wanted, self.lock = {}, set(), threading.Lock()
        threading.Thread(target=self._supervise, daemon=True).start()

    def _supervise(self) -> None:
        """A worker exits by design when the code changes; start it again while its card is spare."""
        while True:
            time.sleep(60)
            with self.lock:
                for c in sorted(self.wanted):
                    if c in self.procs and self.procs[c].poll() is not None:
                        log(f"spare worker on GPU {c} exited rc={self.procs.pop(c).returncode}; restarting")
                        self._spawn(c)

    def start(self, cards: list[int]) -> None:
        with self.lock:
            for c in cards:
                self.wanted.add(c)
                if c not in self.procs:
                    self._spawn(c)

    def _spawn(self, c: int) -> None:
        import subprocess
        log_path = FLEET / "logs" / f"{os.uname().nodename.split('.')[0]}-{os.environ.get('SLURM_JOB_ID', 'nojob')}-g{c}.worker.log"
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(c), AIMO_NO_ALLOC_JOBS="1")
        self.procs[c] = subprocess.Popen([sys.executable, str(Path(__file__).with_name("fleet.py")), "worker",
                                          "--slot", f"g{c}", "--vram", "140"], env=env, start_new_session=True,
                                         stdout=open(log_path, "a"), stderr=subprocess.STDOUT)
        log(f"spare worker on GPU {c}: pid {self.procs[c].pid}")

    def stop(self, keep: list[int] = ()) -> None:
        import signal
        with self.lock:
            self.wanted &= set(keep)
            leaving = [c for c in self.procs if c not in keep]
        for c in leaving:
            p = self.procs.pop(c)
            if p.poll() is None:
                p.send_signal(signal.SIGTERM)       # the worker stops its server and releases its lease
                try:
                    p.wait(timeout=180)
                except Exception:
                    os.killpg(p.pid, signal.SIGKILL)
            log(f"spare worker on GPU {c} stopped")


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


def start_server(model_key: str, spares: Spares) -> runner.Server:
    m = MODELS[model_key]
    marker = Path(runner.HF_HOME) / "done" / DOWNLOAD_KEY[model_key]
    while not marker.exists():
        log(f"waiting for the {model_key} download")
        time.sleep(60)
    mt = runner.max_tokens_for(model_key)
    good, bad = node_gpus()
    cards = sorted(good + bad)      # a hot card is no use in a pipeline but fine for a one-card fleet worker
    options = placements(model_key)
    for i, pl in enumerate(options):
        spares.stop(keep=[c for c in cards if c not in pl["gpus"]])
        giant_flags(m["hf_id"], pl.get("extra", []), pl.get("env"))
        server = runner.Server(m["hf_id"], m["revision"], runner.server_len(m["hf_id"], mt), pl["tp"],
                               FLEET / "logs" / f"{NAME}-{model_key}.server.log", max_num_seqs=pl.get("seqs", 512),
                               pp=pl["pp"], gpus=",".join(map(str, pl["gpus"])), mem=pl.get("mem"))
        try:
            server.wait_ready()
            spares.start([c for c in cards if c not in pl["gpus"]])
            return server
        except runner.ServerDied as exc:
            log(f"{model_key} server failed to start with {pl}: {exc}")
            server.stop()
            if i == len(options) - 1:
                raise


def main() -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    server, server_key, spares = None, None, Spares()
    try:
        for step in STEPS:
            name = step[1]
            if (STATE / f"{name}.done").exists() or name in DEFERRED:
                continue
            log(f"=== step {name}")
            t0 = time.time()
            if step[0] == "cpu":
                step[2]()
            else:
                _, _, model_key, parts = step
                if server_key != model_key or server is None or not server.alive():
                    if server:
                        server.stop()
                    server, server_key = start_server(model_key, spares), model_key
                batches = requests_for(model_key, parts)
                for attempt in range(3):
                    try:
                        # every phase of a step at once (e.g. the 4 smoke requests alongside the
                        # originals), so the node never idles on a short phase's long tail
                        run_concurrently(server, batches, name)
                        break
                    except runner.ServerDied as exc:
                        log(f"SERVER DIED in {name} (attempt {attempt + 1}): {exc}")
                        server.stop()
                        server = start_server(model_key, spares)
                else:
                    raise SystemExit(f"{name}: server keeps dying")
            (STATE / f"{name}.done").write_text(f"{now_iso()} {time.time() - t0:.0f}s\n")
    finally:
        spares.stop()
        if server:
            server.stop()
    (fleet.FLAGS / "giants_done").write_text(now_iso())
    log("giants programme finished; this node now joins the evaluated-cell fleet")


if __name__ == "__main__":
    main()
