"""Shared paths and readers for Response 2's analysis scripts (read-only, CPU, the repository's .venv).

Every script here reads what the base run left on the runner's machine and prints the tables
response_2.md quotes:
- data/fleet/parts/base/<model_key>/<worker>.jsonl: the per-worker record parts. A worker id is
  host-job-gpu, and file order is write order.
- data/fleet/ids/base/<model_key>/<worker>.tsv: the id sidecars (request_id, ok, max_tokens,
  worker, utc).
- data/fleet/logs/<worker>.worker.log and .server.log: the worker and vLLM logs, timestamped in
  MDT.
- data/requests/base.jsonl.

Nothing is written. Printed output names hosts, jobs and repository-relative paths only.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
FLEET = DATA / "fleet"
PARTS = FLEET / "parts" / "base"
IDS = FLEET / "ids" / "base"
LOGS = FLEET / "logs"
REQUESTS = DATA / "requests" / "base.jsonl"
RESPONSE_1 = ROOT / "Response_for_experiments" / "response_1"

CELLS = ["qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b",
         "gptoss-120b-low", "gptoss-120b-medium", "gptoss-120b-high"]
SPLITS = ("cal", "rec", "pool")
BUCKETS = (1, 4, 12)          # fleet.py's base buckets per split
MDT = timedelta(hours=6)      # the logs' local time is UTC-6 in October 2026

# Host -> GPU. The type comes from Slurm's GRES, read with `sinfo -N -o "%N %G"` on 13 Oct 2026
# (granite and notchpeak). Each worker's first log line ("vram=... GB") confirms the card memory,
# and gpu_memory() below prints it. notch329 has both A40 and Titan V GRES; its workers logged
# 44 GB, so A40. notch447's GRES is "rtx6000" at 47 GB, which is the Ada generation (the
# Quadro RTX 6000 has 24 GB); the card name itself was not logged.
GPU_OF_HOST = {
    "grn073": "RTX PRO 6000 Blackwell", "grn074": "RTX PRO 6000 Blackwell", "grn075": "RTX PRO 6000 Blackwell",
    "grn030": "H200", "grn009": "L40S", "grn010": "L40S", "grn082": "RTX PRO 4000 Blackwell",
    "notch370": "A100 80GB", "notch371": "A100 80GB", "notch447": "RTX 6000 Ada",
    "notch368": "RTX A6000", "notch428": "RTX A6000", "notch414": "RTX A5500",
    "notch329": "A40", "notch426": "A40", "notch472": "A40", "notch474": "A40",
    # no base records; listed so the log tables name them (GRES a800, h200nvl, h200nvl)
    "grn023": "A800 40GB", "grn067": "H200 NVL", "grn080": "H200 NVL",
}
GPU_TYPES = ["RTX PRO 6000 Blackwell", "H200", "A100 80GB", "L40S", "RTX 6000 Ada", "RTX A6000", "A40", "RTX A5500"]


def host_of(worker: str) -> str:
    return worker.split("-")[0]


def bucket_of(problem_id: str, n: int) -> int:          # fleet.py's
    return int(hashlib.sha1(problem_id.encode()).hexdigest(), 16) % n


def utc(s: str) -> datetime:
    """A record's utc field as a naive UTC datetime."""
    return datetime.fromisoformat(s).replace(tzinfo=None)


def utc_of_local(mmdd_hms: str) -> datetime:
    """A log timestamp 'MM-DD HH:MM:SS' (MDT) as naive UTC."""
    return datetime.strptime("2026-" + mmdd_hms, "%Y-%m-%d %H:%M:%S") + MDT


def mdt(t: datetime, fmt: str = "%d Oct %H:%M") -> str:
    return (t - MDT).strftime(fmt)


def meta(line: str) -> dict:
    """Every field of a record line but its text. The runner writes text last, so cut there."""
    cut = line.find(', "text": ')
    if cut > 0:
        try:
            return json.loads(line[:cut] + "}")
        except json.JSONDecodeError:
            pass
    row = json.loads(line)
    row.pop("text", None)
    return row


def read_parts(cell: str) -> list[dict]:
    """All record lines of a cell (text dropped), in sorted part order, each tagged with its worker."""
    out = []
    for path in sorted((PARTS / cell).glob("*.jsonl")):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    m = meta(line)
                    m["_worker"] = path.stem
                    out.append(m)
    return out


def kept(lines: list[dict]) -> dict[str, dict]:
    """pipeline.load_records' rule: per request_id the last error-free line, else the last line."""
    out = {}
    for m in lines:
        if m["request_id"] not in out or not m.get("error"):
            out[m["request_id"]] = m
    return out


def requests() -> list[dict]:
    with open(REQUESTS, encoding="utf-8") as f:
        return [{k: v for k, v in json.loads(line).items() if k != "messages"} for line in f]


def unit_of(r: dict) -> str:
    s = int(r["priority"])
    return f"base__{r['model_key']}__{SPLITS[s]}__b{bucket_of(r['problem_id'], BUCKETS[s]):02d}"


def unit_requests() -> dict[str, list[str]]:
    """Unit -> its request ids in base.jsonl order (the order the runner sends them)."""
    out = defaultdict(list)
    for r in requests():
        out[unit_of(r)].append(r["request_id"])
    return out


def md_table(header: list[str], rows: list[list], right: set[int] | None = None) -> str:
    right = right if right is not None else set(range(1, len(header)))
    lines = ["| " + " | ".join(header) + " |",
             "| " + " | ".join("---:" if i in right else "---" for i in range(len(header))) + " |"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)
