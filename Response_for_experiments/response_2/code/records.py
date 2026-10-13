"""Response 2's numbers from the base records and their id sidecars (read-only).

    .venv/bin/python Response_for_experiments/response_2/code/records.py

Prints, in order:
- completeness, errors and engine (§1, §3 checks 1-2);
- max_tokens per cell from the sidecars (§2);
- truncation compared with Response 1's smoke values (§3 check 3);
- the 10 Oct 18:06-18:07 error records (§5.2) and duplicate checks (§5.3);
- throughput (§4) and records per GPU type (§2, §4);
- split timing (§5.4);
- the card memory each worker logged (the check behind the host -> GPU map).

The kept record per request is pipeline.load_records' rule.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CELLS, GPU_OF_HOST, GPU_TYPES, IDS, LOGS, PARTS, RESPONSE_1, host_of, kept, md_table,  # noqa: E402
                    mdt, read_parts, requests, utc)


def smoke_truncation() -> dict[str, str]:
    """Each cell's smoke truncation at its final max_tokens: the ceiling re-run where one was adopted."""
    out = {}
    for name, tag in (("smoke_summary.csv", ""), ("smoke_ceiling_summary.csv", " (ceiling run)")):
        with open(RESPONSE_1 / name, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                out[row["model_key"]] = f"{float(row['truncated']):.3f}{tag}"
    return out


def main() -> None:
    reqs = requests()
    expected = defaultdict(set)
    split_of = {}
    for r in reqs:
        expected[r["model_key"]].add(r["request_id"])
        split_of[r["request_id"]] = int(r["priority"])
    max_tokens = json.loads((RESPONSE_1 / "max_tokens.json").read_text())
    smoke = smoke_truncation()
    data = {}
    for cell in CELLS:
        lines = read_parts(cell)
        k = kept(lines)
        side = []
        for p in sorted((IDS / cell).glob("*.tsv")):
            side += [line.rstrip("\n").split("\t") for line in open(p, encoding="utf-8") if line.strip()]
        data[cell] = dict(lines=lines, kept=k, side=side, parts=len(list((PARTS / cell).glob("*.jsonl"))))

    print("## Completeness, errors, engine (§1, §3 checks 1-2)\n")
    rows = []
    for cell in CELLS:
        d = data[cell]
        lines, k = d["lines"], d["kept"]
        by_id = defaultdict(list)
        for m in lines:
            by_id[m["request_id"]].append(m)
        only_err = sum(1 for ms in by_id.values() if all(m.get("error") for m in ms))
        two_ok = sum(1 for ms in by_id.values() if sum(1 for m in ms if not m.get("error")) > 1)
        splits = Counter(split_of[r] for r, m in k.items() if not m.get("error"))
        rows.append([cell, d["parts"], len(lines), len(d["side"]), len(k), len(expected[cell] - set(k)),
                     len(set(k) - expected[cell]), sum(1 for m in lines if m.get("error")),
                     sum(1 for m in k.values() if m.get("error")), only_err, two_ok,
                     f"{splits[0]} / {splits[1]} / {splits[2]}",
                     ", ".join(f"{e} ×{n}" for e, n in Counter(m.get("engine") for m in lines).items())])
    print(md_table(["model_key", "part files", "record lines", "sidecar lines", "requests", "missing", "extra",
                    "error lines", "kept with error", "ids with only errors", "ids with 2+ error-free",
                    "kept cal / rec / pool", "engine (all lines)"], rows, right=set(range(1, 12))))
    print(f"\nall cells: {sum(r[1] for r in rows)} part files, {sum(r[2] for r in rows):,} record lines")

    print("\n## max_tokens per cell, from the sidecars (§2)\n")
    rows = []
    for cell in CELLS:
        mt = Counter(s[2] for s in data[cell]["side"])
        rows.append([cell, max_tokens[cell], ", ".join(f"{v}: {n:,}" for v, n in mt.items()),
                     "yes" if set(mt) == {str(max_tokens[cell])} else "NO"])
    print(md_table(["model_key", "max_tokens.json", "sidecar values: lines", "all equal"], rows, right={1}))

    print("\n## Truncation compared with the smoke test (§3 check 3)\n")
    rows = []
    for cell in CELLS:
        k = data[cell]["kept"]
        n = sum(1 for m in k.values() if m.get("finish_reason") == "length")
        rows.append([cell, max_tokens[cell], f"{n / len(k):.3f} ({n})", smoke[cell]])
    print(md_table(["model_key", "max_tokens", "base truncated", "smoke truncated"], rows))

    print("\n## Error records (§5.2)\n")
    for cell in CELLS:
        lines = data[cell]["lines"]
        errs = [m for m in lines if m.get("error")]
        if not errs:
            continue
        ab = [m for m in errs if m.get("finish_reason") == "abort"]
        other = [m for m in errs if m.get("finish_reason") != "abort"]
        kinds = Counter(re.split(r"[(:]", str(m["error"]))[0] for m in other)
        when = Counter((m["_worker"], mdt(utc(m["utc"]), "%d Oct %H:%M")) for m in errs)
        ok_ids = {m["request_id"] for m in lines if not m.get("error")}
        print(f"{cell}: {len(errs)} error lines")
        print(f"  aborted (finish_reason abort): {len(ab)} lines, {len({m['request_id'] for m in ab})} distinct requests, "
              f"{sum(1 for m in ab if (m.get('completion_tokens') or 0) > 0)} with completion_tokens > 0, "
              f"{sum(m.get('completion_tokens') or 0 for m in ab):,} tokens")
        print(f"  other errors: {len(other)} lines over {len({m['request_id'] for m in other})} distinct requests; kinds {dict(kinds)}")
        print(f"  written by worker, minute (MDT): {dict(when)}")
        print(f"  every errored request has an error-free record: {all(m['request_id'] in ok_ids for m in errs)}")
        first_kept = min(utc(m["utc"]) for m in data[cell]["kept"].values())
        print(f"  first kept record of the cell: {mdt(first_kept, '%d Oct %H:%M:%S')}")

    print("\n## Throughput (§4)\n")
    rows, total, first_all, last_all = [], 0, None, None
    for cell in CELLS:
        lines, k = data[cell]["lines"], data[cell]["kept"]
        t = [utc(m["utc"]) for m in lines]
        tok_k = sum(m.get("completion_tokens") or 0 for m in k.values())
        tok_all = sum(m.get("completion_tokens") or 0 for m in lines)
        total += tok_k
        first_all = min(t) if first_all is None else min(first_all, min(t))
        last_all = max(t) if last_all is None else max(last_all, max(t))
        rows.append([cell, f"{tok_k:,}", f"{tok_all - tok_k:,}", mdt(min(t)), mdt(max(t)),
                     f"{(max(t) - min(t)).total_seconds() / 3600:.1f}"])
    print(md_table(["model_key", "generated tokens (kept records)", "tokens in discarded error records",
                    "first record", "last record", "wall-clock hours"], rows, right={1, 2, 5}))
    print(f"\nkept tokens, all cells: {total:,}; phase {mdt(first_all, '%d Oct %H:%M:%S')} to "
          f"{mdt(last_all, '%d Oct %H:%M:%S')} = {(last_all - first_all).total_seconds() / 3600:.1f} h")

    print("\n## Kept records per GPU type (§2, §4)\n")
    rows, workers_all, tot = [], set(), Counter()
    for cell in CELLS:
        k = data[cell]["kept"]
        g = Counter(GPU_OF_HOST.get(host_of(m["_worker"]), "?") for m in k.values())
        w = {m["_worker"] for m in k.values()}
        workers_all |= w
        tot += g
        rows.append([cell, len(w)] + [f"{g[t]:,}" if g[t] else "—" for t in GPU_TYPES] + [g.get("?", 0)])
    rows.append(["all", len(workers_all)] + [f"{tot[t]:,}" for t in GPU_TYPES] + [tot.get("?", 0)])
    print(md_table(["model_key", "worker ids"] + GPU_TYPES + ["unmapped"], rows))
    print("\nhosts with kept records: " + ", ".join(sorted({host_of(w) for w in workers_all})))

    print("\n## Split timing (§5.4)\n")
    span = defaultdict(lambda: [None, None])
    for cell in CELLS:
        for m in data[cell]["lines"]:
            if m.get("error"):
                continue
            s = span[(cell, split_of[m["request_id"]])]
            t = utc(m["utc"])
            s[0] = t if s[0] is None else min(s[0], t)
            s[1] = t if s[1] is None else max(s[1], t)
    rows = [[c, ("cal", "rec", "pool")[s], mdt(v[0], "%d Oct %H:%M:%S"), mdt(v[1], "%d Oct %H:%M:%S")]
            for (c, s), v in sorted(span.items(), key=lambda kv: (CELLS.index(kv[0][0]), kv[0][1]))]
    print(md_table(["model_key", "split", "first error-free record", "last error-free record"], rows, right=set()))
    first_pool = min(v[0] for (c, s), v in span.items() if s == 2)
    print(f"\nfirst pool record: {mdt(first_pool, '%d Oct %H:%M:%S')}; last cal/rec record outside dsr1-qwen3-8b: "
          f"{mdt(max(v[1] for (c, s), v in span.items() if s < 2 and c != 'dsr1-qwen3-8b'), '%d Oct %H:%M:%S')}")

    print("\n## Card memory each worker logged at start (check of the host -> GPU map)\n")
    vram = defaultdict(set)
    for log in sorted(LOGS.glob("*.worker.log")):
        with open(log, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.search(r"vram=([0-9.]+) GB", line)
                if m:
                    vram[host_of(log.name)].add(m.group(1))
                    break
    print(md_table(["host", "GPU (common.GPU_OF_HOST)", "vram logged (GB)"],
                   [[h, GPU_OF_HOST.get(h, "?"), ", ".join(sorted(v))] for h, v in sorted(vram.items())], right=set()))


if __name__ == "__main__":
    main()
