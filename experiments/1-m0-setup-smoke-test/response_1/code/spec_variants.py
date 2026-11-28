"""Instruction 4's variant phase on the rewrites before the panel confirms them (user decision, 13 Oct).

The panel (Instruction 3, one power-capped 8xH200 node) is the programme's only bottleneck, and the
fleet's evaluated-cell GPUs sit idle until each split's accept writes the variant requests. Those
requests are a pure function of things already fixed: the base records (complete), keys.json (Step B,
on complete panel records), and each rewrite's text. Only *which* rewrites they cover waits on the
panel: the first KEEP_PER_FAMILY confirmed of the CANDIDATES per (problem, family). So this builds,
with pipeline.py's own request(), the requests variant-requests would write for EVERY rewrite that
passed the mechanical checks, for every eligible pair of calibration and recent, into a file of its
own (data/fleet/spec/variant_spec.jsonl). The fleet runs it as the phase `variants_spec`, below every
real unit, into records of its own. After each accept, fleet.py promotes the records whose request is
in the real file with every field equal (promote_spec); the rest (rewrites the panel rejects, the
fifth candidate) never reach data/records/variants or a label. The requests' `phase` field stays
"variants", so a promoted record is the record the real phase would have written.

    spec_variants.py            build (base complete, data/derived/keys.json and candidates.parquet present)
    spec_variants.py --verify   every promoted record against the final variant_phase.jsonl
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import pipeline as P  # noqa: E402

SPEC = ROOT / "data" / "fleet" / "spec"
MAX_SPLIT = 1           # calibration and recent; the pool's rewrites are not checked (giants.py MAX_SPLIT)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build() -> None:
    if not (P.DERIVED / "keys.json").exists():
        raise SystemExit("data/derived/keys.json is missing: Step B has not run")
    import pandas as pd
    problems = {p["problem_id"]: p for p in P.read_jsonl(P.INPUTS / "problems.jsonl")}
    # cmd_variant_requests' own eligibility: solved at least once in base, and keyed
    base = P.grade(P.load_records([str(ROOT / "data" / "records" / "base" / "*.jsonl")]))
    eligible = base.groupby(["problem_id", "model_key"]).correct.sum()
    keyed = set(base.loc[base.gold.notna(), "problem_id"])
    cand = pd.read_parquet(P.DERIVED / "candidates.parquet")
    ok = cand[(cand.check == "ok") & cand.family.isin(P.LLM_FAMILIES)
              & cand.problem_id.map(lambda pid: int(problems[pid]["priority"]) <= MAX_SPLIT)]
    ok = ok.sort_values(["problem_id", "family", "candidate"]).groupby("problem_id")
    rows = []
    for (pid, model), correct in eligible.items():
        if correct >= 1 and pid in keyed and pid in ok.groups:
            for v in ok.get_group(pid).itertuples():
                rows += [P.request("variants", model, problems[pid], v.variant_id, v.family, s, v.text + P.SUFFIX)
                         for s in range(P.VARIANT_K)]
    rows = sorted(rows, key=lambda r: (r["priority"], r["problem_id"], r["item_id"], r["model_key"], r["sample"]))
    path = P.write_jsonl(SPEC / "variant_spec.jsonl", rows)
    counts: dict = {}
    for r in rows:
        counts[f"{r['model_key']}|{r['priority']}"] = counts.get(f"{r['model_key']}|{r['priority']}", 0) + 1
    summary = dict(requests=len(rows), sha256=sha256(path), keys_sha256=sha256(P.DERIVED / "keys.json"),
                   candidates_sha256=sha256(P.DERIVED / "candidates.parquet"), per_cell_split=counts)
    (SPEC / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def verify() -> None:
    """Every promoted record: its speculative request equals the final file's request of the same id,
    messages included, and the record carries that request's fields."""
    final = {r["request_id"]: r for r in P.read_jsonl(P.REQUESTS / "variant_phase.jsonl")}
    spec = {r["request_id"]: r for r in P.read_jsonl(SPEC / "variant_spec.jsonl")}
    n = bad = 0
    for part in sorted((ROOT / "data" / "fleet" / "parts" / "variants").glob("*/*promoted*.jsonl")):
        for line in open(part, encoding="utf-8"):
            rec = json.loads(line)
            req = final.get(rec["request_id"])
            n += 1
            if req is None or spec.get(rec["request_id"]) != req \
                    or any(rec.get(k) != v for k, v in req.items() if k != "messages"):
                bad += 1
                print("  differs:", rec["request_id"])
    print(f"promoted records {n}; not matching the final requests {bad}")
    if bad:
        raise SystemExit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    (verify if ap.parse_args().verify else build)()
