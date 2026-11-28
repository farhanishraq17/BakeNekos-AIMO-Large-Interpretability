"""Run the one-card Instruction 5/6 jobs on a card the labelling fleet does not use, then exit.

grn030's GPU 2 is too slow for labelling units (a slow worker would sit on a calibration unit for
hours) but fine for the feature extraction of the four small models, whose values do not depend
on speed. Uses the fleet's own leases and done markers, so no other worker repeats a job.

    CUDA_VISIBLE_DEVICES=2 python run_jobs_on.py --name grn030-2063860-g2
"""

import argparse
import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet  # noqa: E402
from runner import FLEET, log, now_iso  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
args = ap.parse_args()
while True:
    jobs = [u for u in fleet.claimable(fleet.units()) if u["kind"] == "job" and u["scope"] == "slot"]
    if not jobs:
        log("no one-card jobs left")
        break
    u = min(jobs, key=lambda j: j["id"])
    if not fleet.claim(u["id"], args.name):
        continue
    try:
        rc = fleet.run_job(u, os.environ["CUDA_VISIBLE_DEVICES"], args.name, lambda: (fleet.lease_dir(u["id"]) / "hb").touch())
        if rc == 0:
            (FLEET / "done").mkdir(parents=True, exist_ok=True)
            (FLEET / "done" / u["id"]).write_text(f"1 {now_iso()} {args.name} {json.dumps({'rc': rc})}\n")
            log(f"done {u['id']}")
        else:
            (FLEET / "failed").mkdir(parents=True, exist_ok=True)
            (FLEET / "failed" / u["id"]).write_text(f"rc={rc} {now_iso()} {args.name}\n")
            log(f"JOB FAILED {u['id']} rc={rc}")
    finally:
        fleet.release(u["id"])
