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
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[3]
RUNNER_CODE = ROOT / "Response_for_experiments" / "response_1" / "code"

# The recent chunks accepted when this response was updated: chunk 1 (accept-rec1 on grn030,
# 17 Oct 00:58:53-00:59:44 in data/fleet/logs/grn030-2063860-giants.log).
ACCEPTED_CHUNKS = (1,)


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
REC_ACCEPTED = "recent chunk " + ", ".join(str(c) for c in ACCEPTED_CHUNKS)
_rest = [c for c in range(1, REC_CHUNKS + 1) if c not in ACCEPTED_CHUNKS]
REC_REST = f"recent chunks {_rest[0]}-{_rest[-1]}" if _rest else "recent, other chunks"
POOL = "pool"
GROUPS = (CAL, REC_ACCEPTED, REC_REST, POOL)
LABELLED_GROUPS = (CAL, REC_ACCEPTED)      # the groups whose LLM-family requests exist


def group_of(priority: int, problem_id: str) -> str:
    """priority 0 / 1 / 2 is calibration / recent / pool (pipeline.PRIORITY)."""
    p = int(priority)
    if p == 0:
        return CAL
    if p == 2:
        return POOL
    return REC_ACCEPTED if chunk_of(problem_id) in ACCEPTED_CHUNKS else REC_REST
