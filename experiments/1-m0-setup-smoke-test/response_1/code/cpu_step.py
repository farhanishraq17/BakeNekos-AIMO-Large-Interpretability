"""Run one of giants.py's CPU steps (an accept) on its own, under the step's lease, and mark it done.

A CPU step normally runs inside a giants node between its GPU steps. From 20 Oct 03:00 no giants node
was alive, and accept-rec4 became runnable only by the user's decision of 21 Oct ~00:42
(giants.DEFERRED, UNCHECKED; see giants.py for the premise it was put on). This runs the step's own function, the one a node would
run, so the accept, its view and variant-requests are giants.py's. It refuses while a giants node is
alive, a dependency is unsettled, the step is done, or another holds its lease.

  python cpu_step.py accept-rec4 [--dry-run]

--dry-run prints the accept view's record counts per panel model (and what UNCHECKED leaves out)
without running pipeline.py or writing a marker.
"""

from __future__ import annotations

import argparse
import collections
import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import giants  # noqa: E402
from runner import DATA, log  # noqa: E402


def live_nodes() -> list[str]:
    return [p.name for p in giants.STATE.glob("node-*.alive")
            if time.time() - p.stat().st_mtime < giants.ALIVE_STALE_S]


def dry_run(chunk: int) -> None:
    view = giants.panel_records_through(1, chunk)
    try:
        kept = collections.Counter()
        for path in sorted(view.glob("*.jsonl")):
            for line in open(path, encoding="utf-8"):
                if line.strip():
                    r = json.loads(line)
                    kept[(path.stem, int(r["priority"]), giants.chunk_of(r["problem_id"]))] += 1
        for k, n in sorted(kept.items()):
            print("view", *k, n)
    finally:
        shutil.rmtree(view, ignore_errors=True)
    left = collections.Counter()
    for path in sorted((DATA / "records" / "panel_variants").glob("*.jsonl")):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r["problem_id"] in giants.unchecked():
                    left[(path.stem, r["problem_id"], r.get("error") is None)] += 1
    for k, n in sorted(left.items()):
        print("left out (model, problem, error-free)", *k, n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    step = next(s for s in giants.STEPS if s["name"] == args.step)
    assert step["kind"] == "cpu", f"{args.step} is a GPU step"
    unsettled = [d for d in step["deps"] if not giants.settled(d)]
    assert not unsettled, f"dependencies not settled: {unsettled}"
    assert not giants.settled(args.step), f"{args.step} is done or deferred already"
    if args.dry_run:
        giants.fleet.merge("panel_variants")
        dry_run(int(args.step.removeprefix("accept-rec")))
        return
    alive = live_nodes()
    assert not alive, f"giants nodes alive, leave the step to them: {alive}"
    token = giants.take_lease(args.step)
    assert token, f"{args.step}'s lease is held by {giants.lease_holder(args.step)}"
    t0 = time.time()
    log(f"=== step {args.step} (cpu_step.py, lease {token})")
    try:
        step["fn"]()
    except Exception as exc:
        giants.failed_marker(args.step).parent.mkdir(parents=True, exist_ok=True)
        giants.failed_marker(args.step).write_text(f"{giants.now_iso()} {giants.NAME}: {exc!r}\n")
        raise
    if giants.holds(args.step, token):
        giants.mark_done(args.step, t0)
        log(f"{args.step} done in {time.time() - t0:.0f}s")
    else:
        log(f"{args.step} finished, but its lease is {giants.lease_holder(args.step)}'s now")
    giants.release_lease(args.step, token)


if __name__ == "__main__":
    main()
