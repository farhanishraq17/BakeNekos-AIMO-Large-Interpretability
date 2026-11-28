"""Which accepted group a variant request or label row belongs to: calibration, a recent chunk, or pool.

Why it exists. Instruction 3 checks and accepts the recent rewrites chunk by chunk (user decision of
13 Oct; giants.py REC_CHUNKS), and each accept-rec<c> step re-runs Step A, which adds that chunk's
LLM-family variant requests. A recent pair can carry a label only once its chunk is accepted, so the
response reports each accepted chunk on its own. The chunk is the runner's own definition, imported
read-only from Response_for_experiments/response_1/code/giants.py (chunk_of: the recent problems in
sha1(problem_id) order, cut into REC_CHUNKS equal shares), so this can never drift from what the
giants programme accepted.

giants.py imports runner.py, which reads vllm's installed version at import (its ENGINE constant).
The CPU .venv has no vllm, so while importing, and only then, that one lookup is answered with a
placeholder. Nothing is written: sys.dont_write_bytecode keeps the runner's code directory as it is.
"""
from __future__ import annotations

import importlib.metadata
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[3]
RUNNER_CODE = ROOT / "Response_for_experiments" / "response_1" / "code"

# The recent chunks accepted when this response was updated (accept-rec<c> on grn030, in
# data/fleet/logs/grn030-2063860-giants.log): chunk 1 17 Oct 00:58:53-00:59:44, chunk 2 17 Oct
# 20:49:55-20:50:38, chunk 3 18 Oct 18:54:48-18:55:42. Chunk 4 21 Oct 00:45:58-00:47:02 on granite2
# (ACCEPT_LOGS), without hmmt-nov-2025:27 (giants.UNCHECKED, user decision of 21 Oct ~00:42). Chunks 5
# and 6 are deferred (user decision of 19 Oct 22:50): this is the last accept.
ACCEPTED_CHUNKS = (1, 2, 3, 4)

LOGS = ROOT / "data" / "fleet" / "logs"
# The giants log that holds each accept's run. accept-rec4 ran with no giants node alive, through
# response_1/code/cpu_step.py, whose output was copied unchanged to the log name a giants node on
# granite2 would have had; its step line carries a "(cpu_step.py, lease ...)" suffix (STEP_LINE).
ACCEPT_LOGS = {"accept-rec4": LOGS / "granite2-nojob-giants.log"}
GRN030_LOG = LOGS / "grn030-2063860-giants.log"
STEP_LINE = re.compile(r"=== step (\S+)(?: \(.*\))?$")


def accept_log(step: str) -> Path:
    return ACCEPT_LOGS.get(step, GRN030_LOG)


def step_of(text: str) -> str | None:
    """The step a giants log line starts ("=== step <name>", with or without cpu_step.py's suffix)."""
    m = STEP_LINE.search(text)
    return m.group(1) if m else None


def _import_giants():
    real = importlib.metadata.version

    def version(name: str) -> str:
        try:
            return real(name)
        except importlib.metadata.PackageNotFoundError:
            if name == "vllm":
                return "absent-on-this-CPU-venv"
            raise

    sys.path.insert(0, str(RUNNER_CODE))
    importlib.metadata.version = version
    try:
        import giants  # noqa: PLC0415
    finally:
        importlib.metadata.version = real
    return giants


GIANTS = _import_giants()
REC_CHUNKS: int = GIANTS.REC_CHUNKS
chunk_of = GIANTS.chunk_of

CAL = "calibration"
REC = {c: f"recent chunk {c}" for c in ACCEPTED_CHUNKS}     # each accepted chunk is a group of its own
_rest = [c for c in range(1, REC_CHUNKS + 1) if c not in ACCEPTED_CHUNKS]
REC_REST = f"recent chunks {_rest[0]}-{_rest[-1]}" if _rest else "recent, other chunks"
POOL = "pool"
GROUPS = (CAL, *REC.values(), REC_REST, POOL)
LABELLED_GROUPS = (CAL, *REC.values())     # the groups whose LLM-family requests exist
# The accept steps whose Step A rewrote data/requests/variant_phase.jsonl, in order (giants.py STEPS)
ACCEPTS = ("accept-cal", *(f"accept-rec{c}" for c in ACCEPTED_CHUNKS))


def group_of(priority: int, problem_id: str) -> str:
    """priority 0 / 1 / 2 is calibration / recent / pool (pipeline.PRIORITY)."""
    p = int(priority)
    if p == 0:
        return CAL
    if p == 2:
        return POOL
    return REC.get(chunk_of(problem_id), REC_REST)
