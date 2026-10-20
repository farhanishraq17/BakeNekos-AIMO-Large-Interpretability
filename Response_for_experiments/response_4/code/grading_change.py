"""How many of Step A's variant requests the grading change of 14 Oct added (Instruction 4, Step A).

M3 Amendment 2 (commit aab7dac) made pipeline.extract_answer also read gpt-oss's equation boxes; before
it, extract_answer was the small track's grader, which pipeline.py still imports as small_track_answer.
A request exists for every keyed (problem, model) pair solved at least once in base, so the change can
only add requests through pairs that become solved under it (or drop pairs that it un-solves). This
grades the base records both ways with pipeline.grade itself, swapping only the extract function, and
counts the final data/requests/variant_phase.jsonl's requests on the pairs whose eligibility differs.

    python grading_change.py        (CPU; the repository's .venv)
"""
from __future__ import annotations

import json
import sys
sys.dont_write_bytecode = True   # before importing chunks/pipeline: a module's own flag comes too late
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import pipeline as P  # noqa: E402

BASE = [str(ROOT / "data" / "records" / "base" / "*.jsonl")]


def eligible(extract) -> set[tuple[str, str]]:
    saved = P.extract_answer
    P.extract_answer = extract
    try:
        base = P.grade(P.load_records(BASE))
    finally:
        P.extract_answer = saved
    keyed = set(base.loc[base.gold.notna(), "problem_id"])
    solved = base.groupby(["problem_id", "model_key"]).correct.sum()
    return {pair for pair, n in solved.items() if n >= 1 and pair[0] in keyed}


def main() -> None:
    new, old = eligible(P.extract_answer), eligible(P.small_track_answer)
    added, dropped = new - old, old - new
    reqs = Counter()
    with open(P.REQUESTS / "variant_phase.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            reqs[(r["problem_id"], r["model_key"])] += 1
    print(f"eligible pairs (keyed, solved at least once): new grader {len(new)}, old grader {len(old)}")
    print(f"pairs eligible only under the new grader: {len(added)}; only under the old: {len(dropped)}")
    print(f"requests in variant_phase.jsonl on pairs the change added: {sum(reqs[p] for p in added)}")
    # what Step A would have written on the pairs the change made ineligible: as cmd_variant_requests
    import pandas as pd
    variants = pd.read_parquet(P.DERIVED / "variants.parquet")
    selected = variants[variants.selected].groupby("problem_id").size()
    print(f"requests the change removed (pairs eligible only under the old grader): "
          f"{sum(int(selected.get(pid, 0)) * P.VARIANT_K for pid, _ in dropped)}")
    for pid, mk in sorted(added):
        print(f"  added pair {pid} {mk}: {reqs[(pid, mk)]} requests")


if __name__ == "__main__":
    main()
