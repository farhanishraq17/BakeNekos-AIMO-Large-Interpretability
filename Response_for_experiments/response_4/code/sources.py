"""Where every calibration variant record that Step C labelled came from (read-only, CPU, the repository's .venv).

    .venv/bin/python Response_for_experiments/response_4/code/sources.py

Why it exists: Instruction 4's calibration records did not come from one run of variant_phase.jsonl.
They entered data/records/variants three ways: (1) the typo variants started early (deviation
approved 12 Oct 19:36, early_typos.py, extended by --add-keyed on 13 Oct); (2) records of the
speculative phase `variants_spec` (user decision 13 Oct 21:40, spec_variants.py), copied into the
real phase by fleet.promote_spec once accept-cal had written the final file; (3) the real phase run
after accept-cal on what was still missing. They were also made on many GPU types, some by group
workers (one vLLM server over 2-3 cards). The response must say, per cell, which records came from
which route, on what hardware, at which max_tokens and engine, and when; this prints it.

What it reads (nothing is written):
- data/requests/variant_phase.jsonl: the calibration requests (priority 0).
- data/fleet/parts/variants/<model_key>/<worker>.jsonl: the record parts. collect.py merges them in
  sorted part-name order into data/records/variants/<model_key>.jsonl, and pipeline.load_records keeps
  per request_id the last error-free line, else the last line; the kept record here follows the same
  order and rule (common.kept). The part name is the worker that wrote the line (runner.RecordWriter).
- data/fleet/ids/<phase>/<model_key>/<worker>.tsv: the id sidecars. runner.RecordWriter.write writes
  request_id, ok (1 = error-free), max_tokens, worker, record utc.
- data/fleet/spec/promoted.tsv (no header): fleet.promote_spec writes request_id, model_key, the
  source part file name in parts/variants_spec/<model_key>/, the source record's utc, and the
  promotion time. A promoted record sits in parts/variants/<mk>/<promoter>-promoted.jsonl; the
  promoter (the worker that took the lock) only copied it: its producer is the source part's worker.
- data/fleet/parts/variants_spec/: the source lines of promoted records (checked byte for byte).
- data/fleet/early_typos/variant_phase_typos_early.jsonl and variant_phase_typos_keyed.jsonl: the
  early typo files (12 Oct, and the 13 Oct --add-keyed superset).
- data/fleet/logs/grn030-2063860-giants.log: when accept-cal's variant-requests ran (the boundary).
- data/fleet/logs/<worker>.server.log ("=== <utc> ... vllm serve ..." lines): the engine command in
  force when a record's request was sent (record utc minus its seconds): tensor/pipeline parallel
  size, max-num-seqs, max-model-len, revision. <worker>.worker.log: vram per worker start, unit lines.
- Response_for_experiments/response_4/graded_variant_phase.parquet: what Step C graded, to show the
  kept record found here is the one it graded.

Printed output names hosts, Slurm job ids, workers and repository-relative paths only. Times are MDT
(UTC-6) unless marked UTC.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Response_for_experiments" / "response_2" / "code"))
sys.path.insert(0, str(ROOT / "scripts"))
import common as C  # noqa: E402  (Response 2's helpers: kept rule, meta, md_table, times, host map)
from pipeline import MODELS  # noqa: E402  (hf_id and revision per cell; the script wins over prose)

DATA = ROOT / "data"
FLEET = DATA / "fleet"
REQUESTS = DATA / "requests" / "variant_phase.jsonl"
EARLY = FLEET / "early_typos"
PROMOTED = FLEET / "spec" / "promoted.tsv"
LOGS = FLEET / "logs"
GIANTS_LOG = LOGS / "grn030-2063860-giants.log"
GRADED = ROOT / "Response_for_experiments" / "response_4" / "graded_variant_phase.parquet"
MAX_TOKENS_FILE = ROOT / "Response_for_experiments" / "response_1" / "max_tokens.json"
CELLS = C.CELLS
SOURCES = ["early typos (12 Oct file)", "early typos (13 Oct --add-keyed)", "promoted from variants_spec",
           "real phase after accept-cal"]
SHORT = {SOURCES[0]: "early-12", SOURCES[1]: "early-keyed", SOURCES[2]: "promoted", SOURCES[3]: "after-accept"}

# Host -> GPU. Response 2's map (sinfo GRES of 13 Oct) extended with the hosts of the variant phase,
# from `sinfo -M granite,notchpeak -N -o "%N %G"` read 15 Oct 2026: grn083/grn085/grn086 rtxpr4000bl,
# notch328 3090, notch366 a100_80gb_pcie, notch369/370 a100 (PCIe 80 GB), notch371 a100 (gpu_watch.sh
# logged "A100-SXM4-80GB"), notch501 h100nvl, grn013 rtx6000 (gpu_watch.sh: "RTX 6000 Ada Generation"),
# grn022 rtx4500 (gpu_watch.sh: "RTX 4500 Ada Generation"), grn076 l40s. grn073/grn074 GRES rtxpr6000bl;
# nvidia-smi on them named the card "RTX PRO 6000 Blackwell Max-Q Workstation Edition" (data/audit/
# device.txt, grn073; logs/features__gptoss-120b.log, grn074). check_vram() prints each producing
# worker's logged card memory beside its map entry.
GPU_OF_HOST = dict(C.GPU_OF_HOST)
GPU_OF_HOST.update({
    "grn073": "RTX PRO 6000 Blackwell Max-Q", "grn074": "RTX PRO 6000 Blackwell Max-Q",
    "grn075": "RTX PRO 6000 Blackwell Max-Q",
    "grn082": "RTX PRO 4000 Blackwell", "grn083": "RTX PRO 4000 Blackwell", "grn085": "RTX PRO 4000 Blackwell",
    "grn086": "RTX PRO 4000 Blackwell", "notch328": "GeForce RTX 3090",
    "notch366": "A100 80GB PCIe", "notch369": "A100 80GB PCIe", "notch370": "A100 80GB PCIe",
    "notch371": "A100-SXM4-80GB", "notch501": "H100 NVL", "notch447": "RTX 6000 Ada", "grn013": "RTX 6000 Ada",
    "grn022": "RTX 4500 Ada", "grn076": "L40S",
})
GROUP_WORKER = re.compile(r"-p\d+$")         # group_node.sh's slots p<i>; node.sh's are g<i>
RID = re.compile(rb'^\{"request_id": "([^"]+)"')
SERVE = re.compile(r"^=== (\S+) .*?vllm serve (\S+) (.*)$")
LOGTIME = re.compile(r"^\[(\d\d-\d\d \d\d:\d\d:\d\d)\] ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def t_mdt(t: datetime | None) -> str:
    return "-" if t is None else C.mdt(t, "%d Oct %H:%M:%S")


def gpu(worker: str) -> str:
    return GPU_OF_HOST.get(C.host_of(worker), "?")


def read_requests() -> dict[str, dict]:
    """The calibration requests of the final variant_phase.jsonl, messages included."""
    out = {}
    with open(REQUESTS, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if int(r["priority"]) == 0:
                out[r["request_id"]] = r
    return out


def read_jsonl(path: Path) -> dict[str, dict]:
    with open(path, encoding="utf-8") as f:
        return {r["request_id"]: r for r in map(json.loads, f)}


def scan(phase: str, mk: str, wanted: set[str]) -> list[dict]:
    """Every whole line of a cell's part files whose request_id is wanted, in merge order (sorted part
    names, file order), text dropped, tagged with its worker and the sha256 of the raw line."""
    out = []
    for part in sorted((FLEET / "parts" / phase / mk).glob("*.jsonl")):
        with open(part, "rb") as fh:
            for raw in fh:
                m = RID.match(raw)
                if not m or not raw.endswith(b"\n") or m.group(1).decode() not in wanted:
                    continue            # a line still being written is not merged either
                d = C.meta(raw.decode("utf-8"))
                d["_worker"], d["_sha"] = part.stem, hashlib.sha256(raw).hexdigest()
                out.append(d)
    return out


def sidecars(phase: str, mk: str) -> dict[tuple[str, str], list[tuple]]:
    """(request_id, utc) -> [(ok, max_tokens, worker column, sidecar file stem)] for one cell."""
    out = defaultdict(list)
    for path in sorted((FLEET / "ids" / phase / mk).glob("*.tsv")):
        with open(path, encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) == 5:
                    out[(p[0], p[4])].append((p[1], int(p[2]), p[3], path.stem))
    return out


def promoted_rows() -> dict[str, tuple]:
    out = {}
    with open(PROMOTED, encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            assert len(p) == 5, line
            assert p[0] not in out, f"promoted twice: {p[0]}"
            out[p[0]] = (p[1], p[2], p[3], p[4])
    return out


def accept_cal_window() -> tuple[datetime, datetime, str]:
    """From the giants log: when accept-cal's variant-requests started, and the next step's start (by
    then the final variant_phase.jsonl was written), both as naive UTC, plus its printed line."""
    lines = GIANTS_LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    i = max(k for k, line in enumerate(lines) if line.endswith("=== step accept-cal"))
    start = end = None
    printed = ""
    for line in lines[i + 1:]:
        m = LOGTIME.match(line)
        if "cpu: variant-requests" in line and m:
            start = C.utc_of_local(m.group(1))
        elif "variant-phase requests" in line and start:
            printed = line.strip()
        elif "=== step" in line and m:
            end = C.utc_of_local(m.group(1))
            break
    return start, end, printed


def servers(worker: str) -> list[dict]:
    """Every engine command a worker's server log records, in order."""
    path = LOGS / f"{worker}.server.log"
    out = []
    if not path.exists():
        return out
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = SERVE.match(line) if line.startswith("=== ") else None
            if not m:
                continue
            args = m.group(3)

            def opt(name: str, default: str = "-") -> str:
                mm = re.search(rf"--{name} (\S+)", args)
                return mm.group(1) if mm else default
            out.append(dict(start=C.utc(m.group(1)), hf_id=m.group(2), revision=opt("revision"),
                            max_model_len=opt("max-model-len"), tp=opt("tensor-parallel-size", "1"),
                            pp=opt("pipeline-parallel-size", "1"), max_num_seqs=opt("max-num-seqs")))
    return out


_SERVERS: dict[str, list[dict]] = {}


def server_for(worker: str, hf_id: str, sent: datetime) -> dict | None:
    """The last server of this checkpoint the worker started before the request was sent."""
    if worker not in _SERVERS:
        _SERVERS[worker] = servers(worker)
    cands = [s for s in _SERVERS[worker] if s["hf_id"] == hf_id and s["start"] <= sent]
    return cands[-1] if cands else None


def worker_starts(worker: str) -> list[tuple[str, str]]:
    """(MDT time, vram GB) of each start of a worker process ('worker <name>: vram=... GB' lines)."""
    path = LOGS / f"{worker}.worker.log"
    out = []
    if path.exists():
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r"^\[(\d\d-\d\d \d\d:\d\d:\d\d)\] worker \S+: vram=([0-9.]+) GB", line)
                if m:
                    out.append((m.group(1), m.group(2)))
    return out


def unit_lines(worker: str, unit: str, after: datetime) -> list[str]:
    """A worker log's 'sending' and 'done' lines of one unit after a time (naive UTC)."""
    path = LOGS / f"{worker}.worker.log"
    out = []
    if path.exists():
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = LOGTIME.match(line)
                if m and unit in line and ("sending" in line or line[m.end():].startswith("done ")) \
                        and C.utc_of_local(m.group(1)) >= after:
                    out.append(line.strip())
    return out


def main() -> None:
    cal = read_requests()
    max_tokens = json.loads(MAX_TOKENS_FILE.read_text())
    a_start, a_end, a_line = accept_cal_window()
    early12 = read_jsonl(EARLY / "variant_phase_typos_early.jsonl")
    keyed = read_jsonl(EARLY / "variant_phase_typos_keyed.jsonl")
    prom = promoted_rows()
    import pandas as pd
    graded = pd.read_parquet(GRADED).set_index("request_id")

    print("# Sources of the calibration variant records (Instruction 4, partial response)\n")
    print(f"- `data/requests/variant_phase.jsonl` sha256 `{sha256(REQUESTS)}`; calibration requests (priority 0): "
          f"{len(cal)}")
    print(f"- accept-cal (giants log `data/fleet/logs/{GIANTS_LOG.name}`): variant-requests started "
          f"{t_mdt(a_start)}, next step at {t_mdt(a_end)}; it printed: \"{a_line}\"")
    print(f"- early typo files: `data/fleet/early_typos/variant_phase_typos_early.jsonl` {len(early12)} requests "
          f"(sha256 `{sha256(EARLY / 'variant_phase_typos_early.jsonl')}`), "
          f"`variant_phase_typos_keyed.jsonl` {len(keyed)} (sha256 `{sha256(EARLY / 'variant_phase_typos_keyed.jsonl')}`)"
          f"; keyed holds every 12 Oct request: {set(early12) <= set(keyed)}")
    pt = sorted(v[3] for v in prom.values())
    print(f"- `data/fleet/spec/promoted.tsv`: {len(prom)} rows, 5 tab-separated columns, no header; promotion "
          f"times {t_mdt(C.utc(pt[0]))} to {t_mdt(C.utc(pt[-1]))}; calibration rows {sum(1 for r in prom if r in cal)}")
    print(f"- `Response_for_experiments/response_4/graded_variant_phase.parquet` sha256 `{sha256(GRADED)}`")
    print("- Kept record per request: pipeline.load_records' rule (last error-free line, else last line) over "
          "the part files in collect.py's merge order (sorted part names).\n")

    rows = []                       # one per calibration request: everything the tables need
    dup = {}
    for mk in CELLS:
        want = {rid for rid, r in cal.items() if r["model_key"] == mk}
        lines = scan("variants", mk, want)
        kept = C.kept(lines)
        per_rid = Counter(d["request_id"] for d in lines)
        dup[mk] = dict(lines=len(lines), error_lines=sum(1 for d in lines if d.get("error")),
                       multi=sum(1 for n in per_rid.values() if n > 1))
        side_real = sidecars("variants", mk)
        side_spec = sidecars("variants_spec", mk)
        prom_here = {rid for rid, d in kept.items() if d["_worker"].endswith("-promoted")}
        spec_lines = defaultdict(list)
        for d in scan("variants_spec", mk, prom_here):
            spec_lines[d["request_id"]].append(d)
        hf = MODELS[mk]["hf_id"]
        for rid in sorted(want):
            req = cal[rid]
            d = kept.get(rid)
            row = dict(cell=mk, rid=rid, family=req["family"], problem_id=req["problem_id"], record=d is not None)
            if d is None or d.get("error"):
                row.update(source="missing", ok=False)
                rows.append(row)
                continue
            t = C.utc(d["utc"])
            sent = t - timedelta(seconds=float(d["seconds"]))
            row.update(utc=t, sent=sent, engine=d.get("engine"), finish=d.get("finish_reason"),
                       completion_tokens=d.get("completion_tokens"), part=d["_worker"], checks=[])
            g = graded.loc[rid] if rid in graded.index else None
            row["graded_match"] = g is not None and all(
                (g[k] == d.get(k)) or (k == "seconds" and abs(float(g[k]) - float(d[k])) < 1e-9)
                for k in ("utc", "seconds", "completion_tokens", "prompt_tokens", "finish_reason", "engine",
                          "seed", "sample"))
            side_own = side_real.get((rid, d["utc"]), [])
            row["side_ok"] = any(s[2] == d["_worker"] == s[3] and s[0] == "1" for s in side_own)
            if d["_worker"].endswith("-promoted"):
                p = prom.get(rid)
                row["source"] = SOURCES[2]
                row["promoter"] = d["_worker"][: -len("-promoted")]
                row["promoted_side_max_tokens"] = side_own[0][1] if side_own else None
                if p is None:
                    row["producer"] = "?"
                    row["checks"].append("not in promoted.tsv")
                else:
                    src = p[1][: -len(".jsonl")]
                    row["producer"] = src
                    row["promoted_at"] = C.utc(p[3])
                    if p[0] != mk or p[2] != d["utc"]:
                        row["checks"].append("promoted.tsv cell/utc differs")
                    ok_spec = [s for s in spec_lines.get(rid, []) if not s.get("error")]
                    row["spec_error_free_lines"] = len(ok_spec)
                    last = ok_spec[-1] if ok_spec else None          # promote_spec keeps the last, as load_records
                    row["byte_identical"] = last is not None and last["_worker"] == src and last["_sha"] == d["_sha"]
                    ss = [s for s in side_spec.get((rid, d["utc"]), []) if s[3] == src]
                    row["max_tokens"] = ss[0][1] if ss else None
                    row["producer_side_ok"] = bool(ss) and ss[0][2] == src and ss[0][0] == "1"
            else:
                row["producer"] = d["_worker"]
                row["max_tokens"] = side_own[0][1] if side_own else None
                row["producer_side_ok"] = row["side_ok"]
                if sent < a_start:
                    row["source"] = SOURCES[0] if rid in early12 else SOURCES[1] if rid in keyed else "early, not in an early file"
                    early_req = early12.get(rid) or keyed.get(rid)
                    row["early_request_identical"] = early_req == req
                else:
                    row["source"] = SOURCES[3]
            row["host"] = C.host_of(row["producer"])
            row["gpu"] = GPU_OF_HOST.get(row["host"], "?")
            row["group"] = bool(GROUP_WORKER.search(row["producer"]))
            srv = server_for(row["producer"], hf, sent)
            row["server"] = srv
            row["ok"] = True
            rows.append(row)

    by_cell = defaultdict(list)
    for r in rows:
        by_cell[r["cell"]].append(r)
    present = [r for r in rows if r["source"] != "missing"]

    # ------------------------------------------------------------------ checks
    print("## Checks\n")
    tab = []
    for mk in CELLS:
        rs = by_cell[mk]
        ok = [r for r in rs if r["source"] != "missing"]
        tab.append([mk, len(rs), len(ok), len(rs) - len(ok), dup[mk]["lines"], dup[mk]["error_lines"], dup[mk]["multi"],
                    sum(r["graded_match"] for r in ok), sum(r["side_ok"] for r in ok),
                    sum(r.get("producer_side_ok", False) for r in ok)])
    print(C.md_table(["model_key", "calibration requests", "kept error-free records", "missing", "part lines",
                      "error lines", "requests with >1 line", "kept = Step C's graded row",
                      "sidecar row (worker = part, ok = 1)", "producer's sidecar row found"], tab))
    pr = [r for r in present if r["source"] == SOURCES[2]]
    er = [r for r in present if r["source"] in SOURCES[:2]]
    ar = [r for r in present if r["source"] == SOURCES[3]]
    print(f"\n- Promoted records: {len(pr)}; in promoted.tsv with the same cell and utc: "
          f"{sum(1 for r in pr if not r['checks'])}; byte-identical to their source line in parts/variants_spec "
          f"(the last error-free line of that request there, promote_spec's rule): {sum(r['byte_identical'] for r in pr)}; "
          f"requests with more than one error-free speculative line: {sum(1 for r in pr if r['spec_error_free_lines'] > 1)}; "
          f"families: {dict(Counter(r['family'] for r in pr))}.")
    print(f"- Early typo records (request sent before accept-cal's variant-requests at {t_mdt(a_start)}): {len(er)}; "
          f"families: {dict(Counter(r['family'] for r in er))}; request identical (messages included) in the final file: "
          f"{sum(r['early_request_identical'] for r in er)}; latest send {t_mdt(max(r['sent'] for r in er))}, "
          f"latest record {t_mdt(max(r['utc'] for r in er))}.")
    if ar:
        print(f"- Records sent after accept-cal: {len(ar)}; earliest send {t_mdt(min(r['sent'] for r in ar))}; "
              f"families: {dict(Counter(r['family'] for r in ar))}.")
    print(f"- Records not in any category: {sum(1 for r in present if r['source'] not in SOURCES)}.")

    # ------------------------------------------------------------------ by source
    print("\n## 1. Records by source, per cell\n")
    tab = []
    for mk in CELLS:
        c = Counter(r["source"] for r in by_cell[mk])
        tab.append([mk, len(by_cell[mk])] + [c.get(s, 0) for s in SOURCES] + [c.get("missing", 0)])
    tot = [sum(row[i] for row in tab) for i in range(1, len(tab[0]))]
    tab.append(["**total**"] + tot)
    print(C.md_table(["model_key", "requests"] + SOURCES + ["missing"], tab))

    print("\nRecords of the real phase after accept-cal, with the unit and the worker log's lines for it:\n")
    groups = defaultdict(list)
    for r in ar:
        groups[(r["cell"], r["producer"])].append(r)
    for (mk, prod), rs in sorted(groups.items()):
        units = sorted({f"variants__{mk}__cal__b{C.bucket_of(r['problem_id'], 4):02d}" for r in rs})
        print(f"- {mk}: {len(rs)} records by `{prod}` ({gpu(prod)}), families {dict(Counter(r['family'] for r in rs))}, "
              f"items {sorted({r['rid'].rsplit('|', 1)[0].split('|', 2)[2] for r in rs})}; sent "
              f"{t_mdt(min(r['sent'] for r in rs))} to {t_mdt(max(r['sent'] for r in rs))}, records "
              f"{t_mdt(min(r['utc'] for r in rs))} to {t_mdt(max(r['utc'] for r in rs))}; unit(s) {units}")
        for u in units:
            for line in unit_lines(prod, u, a_start):
                print(f"    `{line}`")

    # ------------------------------------------------------------------ GPU type
    print("\n## 2. Records by the producer's GPU type, per cell\n")
    print("Producer: the worker named by the part file, or for a promoted record by its source part in "
          "parts/variants_spec (promoted.tsv column 3).\n")
    types = sorted({r["gpu"] for r in present}, key=lambda g: -sum(1 for r in present if r["gpu"] == g))
    tab = []
    for mk in CELLS:
        c = Counter(r["gpu"] for r in by_cell[mk] if r["source"] != "missing")
        tab.append([mk] + [c.get(g, 0) for g in types])
    tab.append(["**total**"] + [sum(1 for r in present if r["gpu"] == g) for g in types])
    print(C.md_table(["model_key"] + types, tab))

    print("\nBy GPU type and source (all cells):\n")
    tab = []
    for g in types:
        c = Counter(r["source"] for r in present if r["gpu"] == g)
        tab.append([g] + [c.get(s, 0) for s in SOURCES])
    print(C.md_table(["GPU"] + [SHORT[s] for s in SOURCES], tab))

    print("\nProducers per cell (worker = host-job-slot; source abbreviations as above; record times MDT):\n")
    tab = []
    for mk in CELLS:
        sel = defaultdict(list)
        for r in by_cell[mk]:
            if r["source"] != "missing":
                sel[(r["producer"], r["source"])].append(r)
        for (prod, src), rs in sorted(sel.items(), key=lambda kv: (SOURCES.index(kv[0][1]), -len(kv[1]), kv[0][0])):
            tab.append([mk, SHORT[src], f"`{prod}`", gpu(prod), len(rs), t_mdt(min(r["utc"] for r in rs)),
                        t_mdt(max(r["utc"] for r in rs))])
    print(C.md_table(["model_key", "source", "producer", "GPU", "records", "first record", "last record"], tab,
                     right={4}))

    # ------------------------------------------------------------------ group workers and engine commands
    print("\n## 3. Group workers and the engine command each record was served by\n")
    tab = []
    for mk in CELLS:
        rs = [r for r in by_cell[mk] if r["source"] != "missing"]
        g = [r for r in rs if r["group"]]
        tab.append([mk, len(g), ", ".join(f"`{w}` {n}" for w, n in sorted(Counter(r["producer"] for r in g).items())) or "-"])
    print(C.md_table(["model_key", "records made by group workers (-p<i>)", "workers"], tab, right={1}))
    promoters = Counter(r["promoter"] for r in pr)
    print(f"\n- The promotion was written by {', '.join(f'`{w}` ({gpu(w)}, {n} records)' for w, n in promoters.items())}: "
          "a copy of finished speculative lines, no generation; the producers are counted above.")

    print("\nEngine command in force when each kept record's request was sent (the producer's last `vllm serve` of "
          "the cell's checkpoint before the send time, from its server log):\n")
    tab = []
    for mk in CELLS:
        rs = [r for r in by_cell[mk] if r["source"] != "missing"]
        c = Counter((s["tp"], s["pp"], s["max_num_seqs"], s["max_model_len"],
                     "pinned" if s["revision"] == MODELS[mk]["revision"] else s["revision"]) if s else ("?",) * 5
                    for s in (r["server"] for r in rs))
        for k, n in sorted(c.items()):
            tab.append([mk, *k, n])
    print(C.md_table(["model_key", "tensor-parallel", "pipeline-parallel", "max-num-seqs", "max-model-len",
                      "revision", "records"], tab, right={6}))

    print("\nEvery group worker in the logs (group_node.sh, from 15 Oct 03:20): process starts (worker log 'vram=' "
          "lines) and the engine commands of its server log. None made a kept calibration record (table above); "
          "listed for the hardware note on the speculative and later real phases.\n")
    tab = []
    group_workers = sorted({p.name[: -len(".server.log")] for p in LOGS.glob("*-p*.server.log")
                            if GROUP_WORKER.search(p.name[: -len(".server.log")])})
    edit = datetime.fromtimestamp((ROOT / "Response_for_experiments" / "response_1" / "code" / "group_worker.py")
                                  .stat().st_mtime, timezone.utc).replace(tzinfo=None)
    for w in group_workers:
        starts = ", ".join(f"{t_mdt(C.utc_of_local(s[0]))} ({s[1]} GB)" for s in worker_starts(w)) or "-"
        for s in servers(w):
            tab.append([f"`{w}`", gpu(w), starts, t_mdt(s["start"]), s["hf_id"].split("/")[-1], s["tp"], s["pp"],
                        s["max_num_seqs"]])
            starts = '"'
    print(C.md_table(["group worker", "GPU", "process start(s) (vram)", "server start", "checkpoint", "tp", "pp",
                      "max-num-seqs"], tab, right={5, 6, 7}))
    print(f"\n- `response_1/code/group_worker.py` last modified {t_mdt(edit)} (file mtime). A worker process imports it "
          "once at its start, so a server it starts later uses the code of the process start.")
    # A group worker's speculative calibration line could only reach a label through promotion; show
    # every such line and whether its request is in the final file at all.
    spec_cal_all = Counter()
    spec_cal_group = []
    for mk in CELLS:
        for part in sorted((FLEET / "parts" / "variants_spec" / mk).glob("*.jsonl")):
            with open(part, "rb") as fh:
                for raw in fh:
                    m = re.search(rb'"priority": (\d)', raw[:2000])
                    if m and m.group(1) == b"0":
                        spec_cal_all[mk] += 1
                        if GROUP_WORKER.search(part.stem):
                            d = C.meta(raw.decode("utf-8"))
                            spec_cal_group.append((mk, part.stem, d["request_id"], d["utc"], d.get("error")))
    print(f"- Lines of calibration requests (priority 0) in parts/variants_spec, all workers: {dict(spec_cal_all)}; "
          f"by group workers: {len(spec_cal_group)}, of which in the final variant_phase.jsonl: "
          f"{sum(1 for g in spec_cal_group if g[2] in cal)}.")
    for mk, w, rid, t, err in spec_cal_group[:20]:
        print(f"    `{w}`: `{rid}` record {t_mdt(C.utc(t))}, error {err}, in the final file: {rid in cal}")

    # ------------------------------------------------------------------ max_tokens
    print("\n## 4. max_tokens per cell\n")
    print("From the producer's sidecar row of each kept record (column 3: the max_tokens the runner sent), compared "
          "with `Response_for_experiments/response_1/max_tokens.json`; for promoted records also the promotion's own "
          "sidecar row. Length-finished records should stop at max_tokens.\n")
    tab = []
    for mk in CELLS:
        rs = [r for r in by_cell[mk] if r["source"] != "missing"]
        seen = Counter(r["max_tokens"] for r in rs)
        prom_seen = Counter(r["promoted_side_max_tokens"] for r in rs if r["source"] == SOURCES[2])
        length = [r for r in rs if r["finish"] == "length"]
        tab.append([mk, max_tokens[mk], ", ".join(f"{k}: {n}" for k, n in sorted(seen.items(), key=str)),
                    ", ".join(f"{k}: {n}" for k, n in sorted(prom_seen.items(), key=str)) or "-",
                    all(k == max_tokens[mk] for k in seen) and all(k == max_tokens[mk] for k in prom_seen),
                    len(length), ", ".join(str(k) for k in sorted({r["completion_tokens"] for r in length})) or "-",
                    max(r["completion_tokens"] for r in rs)])
    print(C.md_table(["model_key", "max_tokens.json", "producer sidecar: value: records", "promotion sidecar",
                      "all equal", "finish_reason length", "their completion_tokens", "max completion_tokens"], tab,
                     right={1, 5, 7}))

    # ------------------------------------------------------------------ engine
    print("\n## 5. The records' engine field\n")
    tab = []
    for mk in CELLS:
        rs = [r for r in by_cell[mk] if r["source"] != "missing"]
        for src in SOURCES:
            c = Counter(r["engine"] for r in rs if r["source"] == src)
            if c:
                tab.append([mk, SHORT[src], ", ".join(f"{k}: {n}" for k, n in sorted(c.items(), key=str))])
    print(C.md_table(["model_key", "source", "engine: records"], tab, right=set()))

    # ------------------------------------------------------------------ times
    print("\n## 6. First and last record utc per cell and source (MDT; a promoted record keeps its speculative utc)\n")
    tab = []
    for mk in CELLS:
        rs = [r for r in by_cell[mk] if r["source"] != "missing"]
        for src in SOURCES + ["all"]:
            sel = rs if src == "all" else [r for r in rs if r["source"] == src]
            if sel:
                tab.append([mk, "**all**" if src == "all" else SHORT[src], len(sel), t_mdt(min(r["utc"] for r in sel)),
                            t_mdt(max(r["utc"] for r in sel))])
    print(C.md_table(["model_key", "source", "records", "first record", "last record"], tab, right={2}))
    pa = [r["promoted_at"] for r in pr if r.get("promoted_at")]
    if pa:
        print(f"\nPromotion time of the promoted records (promoted.tsv column 5): {t_mdt(min(pa))} to {t_mdt(max(pa))}.")

    # ------------------------------------------------------------------ vram check
    print("\n## 7. Card memory each producing worker logged at its start (check of the host -> GPU map)\n")
    vram = defaultdict(set)
    workers = defaultdict(set)
    for r in present:
        workers[r["host"]].add(r["producer"])
    for h, ws in workers.items():
        for w in ws:
            for _, v in worker_starts(w):
                vram[h].add(v)
    tab = [[h, GPU_OF_HOST.get(h, "?"), len(workers[h]), ", ".join(sorted(vram[h])) or "-"] for h in sorted(workers)]
    print(C.md_table(["host", "GPU (map)", "producing workers", "vram logged (GB)"], tab, right={2}))


if __name__ == "__main__":
    main()
