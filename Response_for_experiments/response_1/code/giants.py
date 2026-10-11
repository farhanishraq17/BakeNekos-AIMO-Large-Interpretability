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


def requests_for(model_key: str, parts) -> list[tuple[str, list[dict]]]:
    out = []
    for phase, split in parts:
        rows = [r for r in runner.read_jsonl(DATA / "requests" / FILES[phase])
                if r["model_key"] == model_key and (split is None or int(r["priority"]) == split)]
        out.append((phase, rows))
    return out


def start_server(model_key: str) -> runner.Server:
    m = MODELS[model_key]
    marker = Path(runner.HF_HOME) / "done" / DOWNLOAD_KEY[model_key]
    while not marker.exists():
        log(f"waiting for the {model_key} download")
        time.sleep(60)
    mt = runner.max_tokens_for(model_key)
    attempts = [dict(max_num_seqs=256), dict(max_num_seqs=64, eager=True)]
    for i, a in enumerate(attempts):
        if a.get("eager"):
            runner.PLACEMENT[m["hf_id"]]["extra"] = runner.PLACEMENT[m["hf_id"]].get("extra", []) + ["--enforce-eager"]
        server = runner.Server(m["hf_id"], m["revision"], runner.server_len(m["hf_id"], mt), 8,
                               FLEET / "logs" / f"{NAME}-{model_key}.server.log", max_num_seqs=a["max_num_seqs"])
        try:
            server.wait_ready()
            return server
        except runner.ServerDied as exc:
            log(f"{model_key} server failed to start ({a}): {exc}")
            server.stop()
            if i == len(attempts) - 1:
                raise


def main() -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    server, server_key = None, None
    try:
        for step in STEPS:
            name = step[1]
            if (STATE / f"{name}.done").exists():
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
                    server, server_key = start_server(model_key), model_key
                for phase, rows in requests_for(model_key, parts):
                    for attempt in range(3):
                        try:
                            res = runner.run_requests(server, rows, phase, NAME, label=f"{name}/{phase}")
                            log(f"{name}/{phase}: {res}")
                            break
                        except runner.ServerDied as exc:
                            log(f"SERVER DIED in {name}/{phase} (attempt {attempt + 1}): {exc}")
                            server.stop()
                            server = start_server(model_key)
                    else:
                        raise SystemExit(f"{name}: server keeps dying")
            (STATE / f"{name}.done").write_text(f"{now_iso()} {time.time() - t0:.0f}s\n")
    finally:
        if server:
            server.stop()
    (fleet.FLAGS / "giants_done").write_text(now_iso())
    log("giants programme finished; this node now joins the evaluated-cell fleet")


if __name__ == "__main__":
    main()
