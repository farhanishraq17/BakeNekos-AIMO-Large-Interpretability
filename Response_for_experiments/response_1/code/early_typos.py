"""Instruction 4's typo variants ahead of Instruction 3's accept (deviation approved 12 Oct 2026).

Typo rewrites need no panel: accept() adds every row of data/inputs/typos.jsonl as confirmed. For a
problem with an official answer, eligibility (solved at least once in base, keyed) is fixed now
that base is complete, so pipeline.py's variant-requests gives the same typo requests today as it
will after accept. This runs that same code (cmd_variant_requests) on a variants table holding only
the typo rows, selected by accept's own rule, with no consensus keys: the 20 problems keyed only by
the panel wait for the real Step A. It writes data/requests/variant_phase.jsonl, which the fleet
picks up; the real Step A re-creates the file with every eligible pair, and the runner skips the
requests already done. A copy and its sha256 stay in data/fleet/early_typos/ so the response can
show every early request is in the final file (`--verify`).

    early_typos.py              build (run fleet.py merge --phase base first)
    early_typos.py --add-keyed  once Step B has written keys.json: the panel-keyed problems' typos too
    early_typos.py --verify     after the real Step A: every early request, byte for byte, in the final file
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import pipeline as P  # noqa: E402

OUT = ROOT / "data" / "fleet" / "early_typos"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build() -> None:
    final = P.REQUESTS / "variant_phase.jsonl"
    if final.exists():
        raise SystemExit(f"{final} exists already: the real Step A has run, nothing to start early")
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="derived-", dir=OUT))
    typo_variants(tmp)
    # gold_answers() reads DERIVED/keys.json, absent here: official answers only. graded_base.parquet
    # lands here too, not in data/derived (Step A writes the response's copy with the final keys).
    P.DERIVED = tmp
    P.cmd_variant_requests(argparse.Namespace(base_records=[str(ROOT / "data" / "records" / "base" / "*.jsonl")]))
    shutil.copy2(final, OUT / "variant_phase_typos_early.jsonl")
    rows = P.read_jsonl(final)
    assert {r["family"] for r in rows} == {"typos"}, "a non-typo row in the early file"
    counts: dict = {}
    for r in rows:
        counts[(r["model_key"], r["priority"])] = counts.get((r["model_key"], r["priority"]), 0) + 1
    summary = dict(requests=len(rows), sha256=sha256(final),
                   per_cell_split={f"{m}|{s}": n for (m, s), n in sorted(counts.items())})
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def typo_variants(where: Path) -> None:
    """accept()'s typo rows and its selection rule; the (problem, family) groups of typos hold typos only."""
    import pandas as pd
    typo = pd.DataFrame(P.read_jsonl(P.INPUTS / "typos.jsonl")).assign(check="ok", verified=False, confirmed=True)
    variants = typo.sort_values(["problem_id", "family", "candidate"])
    variants["selected"] = variants.confirmed & (
        variants.groupby(["problem_id", "family"]).confirmed.cumsum() <= P.KEEP_PER_FAMILY)
    variants.to_parquet(where / "variants.parquet", index=False)


def add_keyed() -> None:
    """Step B's keys.json is in: the same typo-only build, graded with the consensus keys as Step A
    will grade, so the typos of the problems the panel keyed start too (13 Oct). Built aside; it
    replaces the live file only if it holds every current request byte for byte, so the fleet keeps
    what it has done and --verify after Step A still covers every early request."""
    keys, final = P.DERIVED / "keys.json", P.REQUESTS / "variant_phase.jsonl"
    if not keys.exists():
        raise SystemExit(f"{keys} is missing: Step B has not run")
    if (P.DERIVED / "variants.parquet").exists():
        raise SystemExit("data/derived/variants.parquet exists: the real Step A has run, nothing to start early")
    tmp = Path(tempfile.mkdtemp(prefix="keyed-", dir=OUT))
    shutil.copy2(keys, tmp / "keys.json")
    typo_variants(tmp)
    derived, requests, manifest = P.DERIVED, P.REQUESTS, P.write_manifest
    P.DERIVED, P.REQUESTS, P.write_manifest = tmp, tmp, lambda: None     # the live manifest after the swap
    try:
        P.cmd_variant_requests(argparse.Namespace(base_records=[str(ROOT / "data" / "records" / "base" / "*.jsonl")]))
    finally:
        P.DERIVED, P.REQUESTS, P.write_manifest = derived, requests, manifest
    new_rows = P.read_jsonl(tmp / "variant_phase.jsonl")
    assert {r["family"] for r in new_rows} == {"typos"}, "a non-typo row in the keyed file"
    new = {r["request_id"]: r for r in new_rows}
    old = {r["request_id"]: r for r in P.read_jsonl(final)}
    missing = [rid for rid in old if rid not in new]
    differ = [rid for rid in old if rid in new and old[rid] != new[rid]]
    added = [rid for rid in new if rid not in old]
    print(f"current {len(old)}; keyed {len(new)}: {len(added)} added, {len(missing)} missing, {len(differ)} different")
    if missing or differ:
        raise SystemExit("the keyed file does not hold the current one: left as it is")
    shutil.copy2(tmp / "variant_phase.jsonl", OUT / "variant_phase_typos_keyed.jsonl")
    swap = final.with_name(f".{final.name}.keyed-tmp")
    shutil.copy2(tmp / "variant_phase.jsonl", swap)
    swap.replace(final)
    P.write_manifest()
    keyed_pids = set(json.loads(keys.read_text()))
    counts: dict = {}
    for rid in added:
        r = new[rid]
        counts[(r["model_key"], r["priority"])] = counts.get((r["model_key"], r["priority"]), 0) + 1
    summary = dict(requests=len(new), added=len(added), sha256=sha256(final),
                   added_from_panel_keyed=sum(1 for rid in added if new[rid]["problem_id"] in keyed_pids),
                   added_per_cell_split={f"{m}|{s}": n for (m, s), n in sorted(counts.items())})
    (OUT / "summary_keyed.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def verify() -> None:
    early = {r["request_id"]: r for r in P.read_jsonl(OUT / "variant_phase_typos_early.jsonl")}
    if (OUT / "variant_phase_typos_keyed.jsonl").exists():
        early.update({r["request_id"]: r for r in P.read_jsonl(OUT / "variant_phase_typos_keyed.jsonl")})
    final = {r["request_id"]: r for r in P.read_jsonl(P.REQUESTS / "variant_phase.jsonl")}
    missing = [rid for rid in early if rid not in final]
    differ = [rid for rid in early if rid in final and early[rid] != final[rid]]
    print(f"early {len(early)}; missing from the final file {len(missing)}; different there {len(differ)}")
    for rid in (missing + differ)[:20]:
        print("  ", rid)
    if missing or differ:
        raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--add-keyed", action="store_true")
    args = ap.parse_args()
    (verify if args.verify else add_keyed if args.add_keyed else build)()
