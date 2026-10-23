"""Spread the evaluated cells' requests over every GPU we hold, and keep the gates honest.

Every request file of the evaluated cells (smoke, base, variant phase) is cut into *units*:
(phase, model_key, split, bucket), where the bucket is a hash of the problem id, so a unit's
membership never moves when pipeline.py regenerates a file with more requests. One worker runs
per GPU on every allocation; each claims the best unit it can serve with an atomic mkdir lease
(flock does not work across nodes on this NFS mount), runs it with runner.py, and marks it done.

Order: calibration before recent before pool, and inside a split smoke -> base -> variants, which
is the priority every instruction asks for. A worker keeps its loaded checkpoint while that
checkpoint still has work in the best tier (a gpt-oss server serves all three efforts); a free
worker joins the checkpoint with the most open requests per running server; gpt-oss goes only to
cards of >= 80 GB.

A worker with nothing to claim helps a running unit from the end of its list on its own card
(see "helping" below), so a phase's last units no longer run for a day on one card each.

Gate G-M0 (Instruction 1 §8) runs per cell the moment its smoke unit finishes: truncated > 0.05
queues the ceiling re-run (data/records/smoke-ceiling/) and adopts the ceiling whatever it gives;
answered < 0.95 without truncation blocks the cell; otherwise the default max_tokens stands. A
cell's base and variant units open only after its gate has decided.

    fleet.py worker --slot g0 --vram 96      one GPU (CUDA_VISIBLE_DEVICES), until the programme ends
    fleet.py status                          what is done, running and waiting
    fleet.py merge [--phase P]               parts -> data/records/<phase>/<model_key>.jsonl
    fleet.py gate <model_key>                re-evaluate one cell's gate
    fleet.py max-tokens                      write response_1/max_tokens.json once all 7 gates decided
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import socket
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner  # noqa: E402
from runner import FLEET, DATA, MODELS, ROOT, log, now_iso  # noqa: E402

EVALUATED = [k for k, m in MODELS.items() if m["role"] == "evaluated"]
# Instruction 4's variant phase run ahead of the panel, on every rewrite that passed the mechanical
# checks (user decision, 13 Oct 21:40; spec_variants.py builds the file outside data/requests). It
# ranks below every real unit, never runs a request already in the real file, and its records reach
# data/records/variants only through promote_spec: once per version of variant_phase.jsonl, before
# any real variants unit may be claimed, a record whose speculative request equals the real one
# (messages included) is copied over. A rewrite the panel rejects never leaves the phase.
SPEC_DIR = FLEET / "spec"
REQUEST_FILE = {"smoke": "smoke.jsonl", "smoke-ceiling": "smoke.jsonl", "base": "base.jsonl",
                "variants": "variant_phase.jsonl", "variants_spec": str(SPEC_DIR / "variant_spec.jsonl")}
# buckets per split (calibration, recent, pool): units of a few hundred requests
BUCKETS = {"smoke": (1, 1, 1), "smoke-ceiling": (1, 1, 1), "base": (1, 4, 12), "variants": (4, 16, 48),
           "variants_spec": (8, 32, 48)}
PHASE_RANK = {"smoke": 0, "smoke-ceiling": 0, "base": 1, "variants": 2, "variants_spec": 3, "job": 8}
SPLITS = ("cal", "rec", "pool")
DOWNLOAD_KEY = {k: ("gptoss-120b" if k.startswith("gptoss") else k) for k in EVALUATED}
STALE_LEASE_S = 20 * 60
IDLE_STOP_S = 10 * 60
FLAGS = FLEET / "flags"


def bucket_of(problem_id: str, n: int) -> int:
    return int(hashlib.sha1(problem_id.encode()).hexdigest(), 16) % n


def unit_id(phase: str, model_key: str, split: int, bucket: int) -> str:
    return f"{phase}__{model_key}__{SPLITS[split]}__b{bucket:02d}"


# ---------------------------------------------------------------------------------------------
# plan
# ---------------------------------------------------------------------------------------------

_FILES: dict[str, tuple[float, list[dict]]] = {}


def requests_of(phase: str) -> list[dict]:
    path = DATA / "requests" / REQUEST_FILE[phase]
    if not path.exists():
        return []
    mtime = path.stat().st_mtime
    if path.name not in _FILES or _FILES[path.name][0] != mtime:
        for _ in range(5):  # pipeline.py may be rewriting it right now
            try:
                rows = [r for r in runner.read_jsonl(path) if r["model_key"] in EVALUATED]
                break
            except (json.JSONDecodeError, KeyError):
                time.sleep(10)
        else:
            return _FILES.get(path.name, (0, []))[1]
        _FILES[path.name] = (mtime, rows)
    return _FILES[path.name][1]


_REAL: list = [None, frozenset()]     # the real variant file's version, and its request ids


def real_variant_ids() -> frozenset:
    rows = requests_of("variants")
    version = _FILES.get(Path(REQUEST_FILE["variants"]).name, (None,))[0]
    if version is None or _REAL[0] != version:
        _REAL[0], _REAL[1] = version, frozenset(r["request_id"] for r in rows)
    return _REAL[1]


def units() -> dict[str, dict]:
    out = {}
    real = real_variant_ids()
    for phase in REQUEST_FILE:
        for r in requests_of(phase):
            if phase == "variants_spec" and r["request_id"] in real:
                continue                    # the real phase has it now (promote_spec, or a run there)
            split = int(r["priority"])
            uid = unit_id(phase, r["model_key"], split, bucket_of(r["problem_id"], BUCKETS[phase][split]))
            u = out.setdefault(uid, dict(id=uid, phase=phase, model_key=r["model_key"], split=split,
                                         hf_id=MODELS[r["model_key"]]["hf_id"], reqs=[]))
            u["reqs"].append(r)
    for u in out.values():
        u["big"] = runner.PLACEMENT[u["hf_id"]].get("big", False)
        u["key"] = (u["split"], PHASE_RANK[u["phase"]], EVALUATED.index(u["model_key"]), u["id"])
        u["n"], u["kind"] = len(u["reqs"]), "requests"
    for j in JOBS:
        out[j["id"]] = dict(j, kind="job", n=1, reqs=[], big=False, hf_id=None, phase="job",
                            model_key=j.get("model_key", "-"), split=1, key=(1, 8, 0, j["id"]))
    return out


# Instructions 5 and 6 (comp_job.sh). They come after the calibration and recent splits of the
# labelling phases and before pool. `scope` slot: one card; alloc: a whole allocation, whose other
# workers drain first (gpt-oss in the competition runtime dequantizes to ~240 GB bf16; the audit
# needs a one-card allocation, as at evaluation).
JOBS = [dict(id=f"features__{k}", model_key=k, args=["features", k], scope="slot", min_vram=40)
        for k in ("qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b")] + [
    dict(id="features__gptoss-120b", model_key="gptoss-120b", args=["features", "gptoss-120b"], scope="alloc",
         min_ngpu=3, min_total_vram=300),
    dict(id="audit", args=["audit"], scope="alloc", exact_ngpu=1, min_vram=80),
]


def gate_state(model_key: str) -> dict:
    path = FLEET / "gate" / f"{model_key}.json"
    return json.loads(path.read_text()) if path.exists() else {"status": "none"}


def done_marker(uid: str) -> int:
    path = FLEET / "done" / uid
    return int(path.read_text().split()[0]) if path.exists() else -1


def lease_dir(uid: str) -> Path:
    return FLEET / "leases" / uid


def lease_owner(uid: str) -> str | None:
    """The live holder of a unit, or None if free or stale."""
    return holder(lease_dir(uid))


def holder(d: Path) -> str | None:
    """The live holder of a lease directory (a unit's, or a helper slot's), or None if free or stale."""
    try:
        hb = (d / "hb").stat().st_mtime
    except FileNotFoundError:
        try:
            hb = d.stat().st_mtime
        except FileNotFoundError:
            return None
    if time.time() - hb > STALE_LEASE_S:
        return None
    try:
        return (d / "owner").read_text().strip() or "?"
    except FileNotFoundError:
        return "?"


def downloaded(model_key: str) -> bool:
    return (Path(runner.HF_HOME) / "done" / DOWNLOAD_KEY[model_key]).exists()


def open_for(u: dict) -> bool:
    if u["kind"] == "job":
        return True
    gate = gate_state(u["model_key"])["status"]
    if u["phase"] == "smoke":
        return downloaded(u["model_key"])
    if u["phase"] == "smoke-ceiling":
        return gate == "ceiling-pending"
    return gate in ("pass", "ceiling")


# The pool split's variant units are not run (user decision, 13 Oct 16:40). With the pool's rewrites
# deferred (giants.py MAX_SPLIT), a pool pair has the typos family only, and pipeline.py labels a pair
# only from 3 families (MIN_FAMILIES): its typo requests can never become a label. Units running then
# finish; none is claimed or helped after. The request file is unchanged.
# 23 Oct (runner session): the user asked to "run on all gpus" with no preference on what. The pool's
# 8,579 typo requests without a record run again, on the cards no giant can use; ordered below every
# calibration and recent unit, so the variant phase of chunks 5-6 still goes first.
SKIPPED: set[tuple[str, int]] = set()


def skipped(u: dict) -> bool:
    return (u["phase"], u["split"]) in SKIPPED


def claimable(all_units: dict) -> list[dict]:
    promoted = promoted_current()       # no real variants unit before promote_spec has seen its file
    return [u for u in all_units.values()
            if done_marker(u["id"]) < u["n"] and open_for(u) and not skipped(u) and lease_owner(u["id"]) is None
            and (promoted or u["phase"] != "variants") and not (FLEET / "failed" / u["id"]).exists()]


def spec_stamp() -> str | None:
    """The real variant file's version while there are speculative records to promote into it."""
    real, spec = DATA / "requests" / REQUEST_FILE["variants"], Path(REQUEST_FILE["variants_spec"])
    if not real.exists() or not spec.exists():
        return None
    st = real.stat()
    return f"{st.st_mtime_ns} {st.st_size}"


def promoted_current() -> bool:
    want = spec_stamp()
    if want is None:
        return True
    try:
        return (SPEC_DIR / "promoted.stamp").read_text().strip() == want
    except FileNotFoundError:
        return False


SPEC_RID = re.compile(r'^\{"request_id": "([^"]+)"')


def promote_spec(name: str, hb=lambda: None) -> int:
    """Copy into the real phase every finished speculative record whose request is in the real file
    now and has no record there yet, provided the speculative request equals the real one (messages
    included) and the record carries its fields. Logged in spec/promoted.tsv."""
    real = {r["request_id"]: r for r in requests_of("variants")}
    spec = {r["request_id"]: r for r in requests_of("variants_spec")}
    total = 0
    for mk in EVALUATED:
        hb()
        done_real, done_spec = runner.done_ids("variants", mk), runner.done_ids("variants_spec", mk)
        want = {rid for rid in done_spec if rid in real and rid not in done_real and spec.get(rid) == real[rid]}
        if not want:
            continue
        found = {}
        for part in sorted((FLEET / "parts" / "variants_spec" / mk).glob("*.jsonl")):
            with open(part, encoding="utf-8") as fh:
                for line in fh:
                    m = SPEC_RID.match(line)
                    if not m or m.group(1) not in want:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:       # a line still being written
                        continue
                    if rec.get("error") is None and all(rec.get(k) == v for k, v in real[m.group(1)].items()
                                                        if k != "messages"):
                        found[m.group(1)] = (rec, part.name)        # the last error-free one, as load_records
        if not found:
            continue
        writer = runner.RecordWriter("variants", mk, f"{name}-promoted")
        try:
            for rid in sorted(found):
                writer.write(dict(found[rid][0]), runner.max_tokens_for(mk))
        finally:
            writer.close()
        with open(SPEC_DIR / "promoted.tsv", "a", encoding="utf-8") as fh:
            fh.writelines(f"{rid}\t{mk}\t{src}\t{rec['utc']}\t{now_iso()}\n" for rid, (rec, src) in sorted(found.items()))
        total += len(found)
    return total


def ensure_promoted(name: str) -> None:
    """promote_spec once per version of the real variant file, by whichever worker takes the lock."""
    want = spec_stamp()
    if want is None or promoted_current():
        return
    lock = SPEC_DIR / "promote.lock"
    token = claim_dir(lock, name)
    if not token:
        return                                  # another worker promotes; real units wait for its stamp
    try:
        if spec_stamp() == want and not promoted_current():
            n = promote_spec(name, hb=lambda: (lock / "hb").touch())
            (SPEC_DIR / "promoted.stamp").write_text(want + "\n")
            log(f"worker {name}: promoted {n} speculative variant records into the real phase")
    finally:
        release_slot(lock, token)


def running_by_hf() -> dict[str, int]:
    counts = {}
    leases = FLEET / "leases"
    if leases.exists():
        for d in leases.iterdir():
            parts = d.name.split("__")
            if len(parts) == 4 and parts[1] in MODELS and lease_owner(d.name):   # request units only
                hf = MODELS[parts[1]]["hf_id"]
                counts[hf] = counts.get(hf, 0) + 1
    return counts


def fits(u: dict, vram: float, alloc_ngpu: int) -> bool:
    if u["kind"] == "requests":
        return not u["big"] or vram >= 80
    if u["scope"] == "slot":
        return vram >= u.get("min_vram", 0)
    return (alloc_ngpu >= u.get("min_ngpu", 1) and alloc_ngpu * vram >= u.get("min_total_vram", 0)
            and vram >= u.get("min_vram", 0) and alloc_ngpu == u.get("exact_ngpu", alloc_ngpu))


def choose(cands: list[dict], vram: float, loaded: str | None, alloc_ngpu: int = 1) -> dict | None:
    ok = [u for u in cands if fits(u, vram, alloc_ngpu)]
    if any(u["kind"] == "job" and u["scope"] == "alloc" for u in ok):   # a whole-allocation job first in its tier
        ok = [u for u in ok if not (u["kind"] == "job" and u["scope"] == "slot")]
    if not ok:
        return None
    tier = min(u["key"][:2] for u in ok)
    best = [u for u in ok if u["key"][:2] == tier]
    same = [u for u in best if u["hf_id"] == loaded]
    if same:
        return min(same, key=lambda u: u["key"])
    # Join the checkpoint with the most open requests per running server, so the slots spread in
    # proportion to the work (the gpt-oss server carries three cells).
    running, work = running_by_hf(), {}
    for u in best:
        work[u["hf_id"]] = work.get(u["hf_id"], 0) + u["n"]
    hf = max(work, key=lambda h: work[h] / (running.get(h, 0) + 1))
    return min((u for u in best if u["hf_id"] == hf), key=lambda u: u["key"])


def claim(uid: str, owner: str) -> str | None:
    return claim_dir(lease_dir(uid), owner)


def claim_dir(d: Path, owner: str) -> str | None:
    """Claim a lease directory: the claim's own token, or None. The token tells this claim from a
    later one by the same worker, which a request claim must not mistake for its own."""
    d.parent.mkdir(parents=True, exist_ok=True)
    if d.exists() and holder(d) is None:                 # stale: move it aside atomically, then race on mkdir
        try:
            d.rename(d.parent / f".stale-{d.name}-{int(time.time())}")
        except OSError:
            return None
    try:
        d.mkdir()
    except FileExistsError:
        return None
    token = f"{d.name}|{owner}|{os.getpid()}|{time.time():.6f}"
    (d / "owner").write_text(owner)
    (d / "token").write_text(token)
    (d / "hb").touch()
    return token


def release(uid: str, token: str | None = None) -> None:
    """Remove a lease; with a token, only while it is still that claim (not a later owner's)."""
    if token is not None:
        try:
            if (lease_dir(uid) / "token").read_text().strip() != token:
                return
        except OSError:
            return
    shutil.rmtree(lease_dir(uid), ignore_errors=True)


# ---------------------------------------------------------------------------------------------
# gate G-M0
# ---------------------------------------------------------------------------------------------

def _health(phase_dir: str, model_key: str) -> dict:
    import pipeline
    graded = pipeline.grade(pipeline.load_records([str(FLEET / "parts" / phase_dir / model_key / "*.jsonl")]))
    return dict(completions=int(len(graded)), errors=int(graded.error.notna().sum()),
                answered=float(graded.answered.mean()), truncated=float(graded.truncated.mean()),
                keyed=int(graded.correct.notna().sum()),
                accuracy=float(graded.correct.dropna().astype(float).mean()) if graded.correct.notna().any() else None,
                mean_completion_tokens=float(graded.completion_tokens.mean()))


def gate(model_key: str) -> dict:
    path = FLEET / "gate" / f"{model_key}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    state = gate_state(model_key)
    m = MODELS[model_key]
    if state["status"] in ("none", "smoke-incomplete"):
        h = _health("smoke", model_key)
        state = {"status": None, "smoke": h, "default_max_tokens": m["max_tokens"], "ceiling": m["ceiling"],
                 "decided_utc": now_iso()}
        if h["completions"] < 72:
            state["status"] = "smoke-incomplete"
        elif h["truncated"] > 0.05:
            state["status"], state["max_tokens"] = "ceiling-pending", m["ceiling"]
        elif h["answered"] < 0.95:
            state["status"] = "blocked"      # a format problem: the runner needs fixing (Instruction 1 §8)
        else:
            state["status"], state["max_tokens"] = "pass", m["max_tokens"]
    elif state["status"] == "ceiling-pending":
        h = _health("smoke-ceiling", model_key)
        if h["completions"] >= 72:
            state |= {"status": "ceiling", "max_tokens": m["ceiling"], "smoke_ceiling": h, "decided_utc": now_iso()}
    path.write_text(json.dumps(state, indent=1))
    log(f"gate {model_key}: {state['status']} max_tokens={state.get('max_tokens')}")
    return state


def heal_gates() -> None:
    """A gate left undecided by a worker that died after its smoke unit: decide it now."""
    for k in EVALUATED:
        status = gate_state(k)["status"]
        smoke_done = done_marker(unit_id("smoke", k, 0, 0)) >= 72
        ceiling_done = done_marker(unit_id("smoke-ceiling", k, 0, 0)) >= 72
        if (status in ("none", "smoke-incomplete") and smoke_done) or (status == "ceiling-pending" and ceiling_done):
            gate(k)
    write_max_tokens()


def write_max_tokens() -> bool:
    states = {k: gate_state(k) for k in EVALUATED}
    if not all(s["status"] in ("pass", "ceiling") for s in states.values()):
        return False
    out = {k: (int(states[k]["max_tokens"]) if k in states else int(m["max_tokens"])) for k, m in MODELS.items()}
    runner.MAX_TOKENS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not runner.MAX_TOKENS_FILE.exists():
        runner.MAX_TOKENS_FILE.write_text(json.dumps(out, indent=1) + "\n")
        log(f"wrote {runner.MAX_TOKENS_FILE}")
    return True


# ---------------------------------------------------------------------------------------------
# merge and the CPU steps that follow a phase
# ---------------------------------------------------------------------------------------------

def merge(phase: str | None = None) -> None:
    parts = FLEET / "parts"
    for phase_dir in sorted(parts.iterdir()) if parts.exists() else []:
        if phase and phase_dir.name != phase:
            continue
        for mk_dir in sorted(phase_dir.iterdir()):
            out = DATA / "records" / phase_dir.name / f"{mk_dir.name}.jsonl"
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = out.with_suffix(f".jsonl.tmp-{socket.gethostname()}-{os.getpid()}")
            with open(tmp, "wb") as dst:
                for part in sorted(mk_dir.glob("*.jsonl")):
                    data = part.read_bytes()      # another node may be appending: whole lines only
                    dst.write(data[: data.rfind(b"\n") + 1])
            tmp.replace(out)


def phase_split_done(phase: str, split: int | None = None) -> bool:
    us = [u for u in units().values() if u["phase"] == phase and (split is None or u["split"] == split)]
    return bool(us) and all(done_marker(u["id"]) >= u["n"] for u in us)


def cpu(*args: str) -> None:
    """A pipeline.py step, in the CPU environment it was written for."""
    import subprocess
    cmd = [str(ROOT / ".venv" / "bin" / "python"), str(ROOT / "scripts" / "pipeline.py"), *args]
    log("cpu:", " ".join(args))
    subprocess.run(cmd, check=True, cwd=ROOT)


def after_unit(u: dict) -> None:
    if u["phase"] in ("smoke", "smoke-ceiling"):
        gate(u["model_key"])
        write_max_tokens()
    # The last variant-requests pass of the giants node may have run before base was complete;
    # whoever finishes base re-runs it once, so no eligible pair is missed.
    if u["phase"] == "base" and (FLAGS / "accept_final").exists() and not (FLAGS / "variants_final").exists() \
            and phase_split_done("base"):
        try:
            (FLAGS / "variants_final.lock").mkdir()
        except FileExistsError:
            return
        merge("base")
        cpu("variant-requests", "--base-records", "data/records/base/*.jsonl")
        (FLAGS / "variants_final").write_text(now_iso())


# ---------------------------------------------------------------------------------------------
# helping: a card with nothing to claim runs part of a unit another worker owns
# ---------------------------------------------------------------------------------------------
# A unit runs on one card, so a phase's last units ran 10-30 h each while the other cards idled.
# A worker with nothing claimable helps a leased unit: it sends the unit's remaining requests from
# the end of the list (the owner sends from the front) on its own server, with the owner's
# payloads, seeds, sampling and max_tokens, into its own part file and sidecar.
#
# Every request is claimed before it is sent, by the owner and helpers alike, and only its claimer
# sends it. Two copies of a request diverge on two engines even with one seed, so keeping whichever
# finished first would keep the shorter draw and bias truncation and accuracy. A claim passes on
# only when its claimer is dead (lease or slot released or stale) or gave the request up; the new
# claim is the next generation, and a claimer keeps a result only if nobody claimed after it, so
# which copy survives never depends on how it came out.
#
#   help/<uid>/taken/<key>.<gen>  a symlink to the claimer's token (FREE: given up); <key> hashes
#                                 the request_id and the highest <gen> holds the claim
#   help/<uid>/h<k>/              helper slot k < MAX_HELPERS, a lease of its own (owner, hb, token)
#   leases/<uid>/token            the owner's token; leases/<uid>/help, each minute: its engine's
#                                 running count, the window helpers leave it
#
# The owner claims only what its engine runs plus a short queue, so the rest stays free for
# helpers. Owners started before this code claim nothing and never skip, so helping them would only
# make duplicates: they write no `help` and are not helped.

HELP = FLEET / "help"
FREE = "free"
MAX_HELPERS = 3
HELP_MIN = 24               # free requests a unit must have left to be worth a helper
HELP_MARGIN = 8             # requests a helper leaves the owner beyond its engine's running window
OWNER_QUEUE = 16            # requests an owner keeps waiting in its engine beyond what it runs
HELP_PACE_S = 15            # a helper adds at most one request per this many seconds,
HELP_KV_MAX = 0.8           # only while its engine has no queue and at most this much KV in use,
HELP_MAX_INFLIGHT = 64      # and holds at most this many,
HELP_BLIND_INFLIGHT = 16    # or this many when its engine's /metrics cannot be read
HELP_YIELD_S = 120          # how often a helper looks for a claimable unit, which always comes first
OWNERLESS_S = 120           # how long a helper waits for an ownerless unit to be claimed again
HELP_STUCK_S = 30 * 60      # a helper whose engine generates nothing this long stops its heartbeat


def _key(rid: str) -> str:
    """A file name for a request_id, which holds '|' and dataset ids."""
    return hashlib.sha1(rid.encode()).hexdigest()[:20]


def max_tokens_of(u: dict):
    """The max_tokens rule of a unit's records, the same for its owner and its helpers."""
    return (lambda _k: MODELS[_k]["ceiling"]) if u["phase"] == "smoke-ceiling" else runner.max_tokens_for


_TOKENS: dict[Path, str] = {}


def holder_token(d: Path) -> tuple[str, str | None]:
    """("live", token), ("dead", None) on positive evidence only (no directory, no heartbeat for
    STALE_LEASE_S), or ("unknown", the token last read there) when NFS fails to answer: a claimer
    must not look dead, and lose its claims, over one failed read. A claim's token never changes."""
    try:
        try:
            hb = (d / "hb").stat().st_mtime
        except FileNotFoundError:
            hb = d.stat().st_mtime
    except FileNotFoundError:
        return "dead", None
    except OSError:
        return "unknown", _TOKENS.get(d)
    if time.time() - hb > STALE_LEASE_S:
        return "dead", None
    try:
        token = (d / "token").read_text().strip()
    except FileNotFoundError:
        return "live", None                     # being created, or an owner older than tokens
    except OSError:
        return "unknown", _TOKENS.get(d)
    _TOKENS[d] = token
    return "live", token


def live_tokens(uid: str) -> set[str]:
    """The tokens of the unit's live owner and helpers; a claim under any other token is dead."""
    out = set()
    for d in [lease_dir(uid)] + [HELP / uid / f"h{k}" for k in range(MAX_HELPERS)]:
        state, token = holder_token(d)
        if token and state != "dead":
            out.add(token)
    return out


def owner_window(uid: str) -> int | None:
    """The running window published by the unit's current owner, or None if it cannot be helped:
    a window left by an earlier owner of the lease does not count."""
    try:
        info = json.loads((lease_dir(uid) / "help").read_text())
        state, token = holder_token(lease_dir(uid))
        return int(info["running"]) if state == "live" and token and info.get("token") == token else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


class Claims:
    """One unit's request claims. A claim is created with symlink(), atomic on NFS and carrying its
    claimer's token; generations are created in order, so only one worker can make each."""

    def __init__(self, uid: str):
        self.dir, self.top, self.seen = HELP / uid / "taken", {}, set()

    def _note(self, key: str, gen: int, token: str) -> None:
        if gen > self.top.get(key, (-1, None))[0]:
            self.top[key] = (gen, token)

    def refresh(self) -> None:
        try:
            names = os.listdir(self.dir)
        except FileNotFoundError:
            return
        for name in names:
            if name in self.seen:
                continue
            key, _, gen = name.rpartition(".")
            try:
                token, gen = os.readlink(self.dir / name), int(gen)
            except (OSError, ValueError):
                continue
            self.seen.add(name)                 # a claim never changes: one readlink each
            self._note(key, gen, token)

    def mine(self, key: str, token: str) -> bool:
        return self.top.get(key, (-1, None))[1] == token

    def free(self, key: str, live: set[str]) -> bool:
        token = self.top.get(key, (-1, None))[1]
        return token is None or token == FREE or token not in live

    def take(self, key: str, token: str, live: set[str]) -> bool:
        gen, held = self.top.get(key, (-1, None))
        if held == token:
            return True
        if held is not None and held != FREE and held in live:
            return False
        name = f"{key}.{gen + 1}"
        try:
            os.symlink(token, self.dir / name)
        except FileExistsError:                 # someone else made it, or NFS retried our own create
            try:
                other = os.readlink(self.dir / name)
            except OSError:
                return False
            self.seen.add(name)
            self._note(key, gen + 1, other)
            return other == token
        except OSError:
            return False
        self.seen.add(name)
        self._note(key, gen + 1, token)
        return True

    def holds(self, key: str, token: str) -> bool:
        """Still this claimer's: nobody has made the next generation (looked up now, not cached)."""
        gen, held = self.top.get(key, (-1, None))
        return held == token and not os.path.lexists(self.dir / f"{key}.{gen + 1}")

    def release(self, key: str, token: str) -> None:
        if self.holds(key, token):
            gen = self.top[key][0] + 1
            try:
                os.symlink(FREE, self.dir / f"{key}.{gen}")
                self._note(key, gen, FREE)
            except OSError:
                pass


def claimed_keys(uid: str) -> set[str]:
    """Keys with any claim, from names alone: cheap, and counting dead claims as taken errs safe."""
    try:
        return {name.rpartition(".")[0] for name in os.listdir(HELP / uid / "taken")}
    except FileNotFoundError:
        return set()


def help_score(u: dict, name: str, joined: bool = False) -> float | None:
    """Work left per card on a leased unit, or None if it is not worth (another) helper; `joined`:
    the asking worker already holds one of its slots."""
    uid = u["id"]
    window = owner_window(uid)
    if window is None or lease_owner(uid) in (None, name) or done_marker(uid) >= u["n"]:
        return None
    done, claimed = runner.done_view(u["phase"], u["model_key"], runner.REFRESH_S), claimed_keys(uid)
    free = sum(1 for r in u["reqs"] if r["request_id"] not in done and _key(r["request_id"]) not in claimed)
    helpers = sum(holder(HELP / uid / f"h{k}") is not None for k in range(MAX_HELPERS))
    if free < HELP_MIN or free <= window + HELP_MARGIN or helpers >= MAX_HELPERS + joined:
        return None
    mean = gate_state(u["model_key"]).get("smoke", {}).get("mean_completion_tokens") or 1.0
    return free * mean / (1 + helpers - joined)


def pick_help(all_units: dict, vram: float, ngpu: int, usable, name: str,
              loaded: str | None) -> tuple[dict, Path, str] | None:
    """A helper slot claimed on the leased unit with the most work left per card, among those this
    card fits; the loaded checkpoint first, so a card does not swap servers between helps."""
    leases, scored = FLEET / "leases", []
    for uid in os.listdir(leases) if leases.exists() else []:
        u = all_units.get(uid)
        if not u or u["kind"] != "requests" or skipped(u) or not usable(u) or not fits(u, vram, ngpu):
            continue
        score = help_score(u, name)
        if score is not None:
            scored.append((u["hf_id"] == loaded, score, uid))
    for _, _, uid in sorted(scored, reverse=True):
        for k in range(MAX_HELPERS):
            slot = HELP / uid / f"h{k}"
            token = claim_dir(slot, name)
            if token:
                return all_units[uid], slot, token
    return None


def release_slot(slot: Path, token: str) -> None:
    """Free a helper slot, unless another helper has taken it over as stale."""
    try:
        if (slot / "token").read_text().strip() != token:
            return
    except OSError:
        return
    shutil.rmtree(slot, ignore_errors=True)


def cleanup_help(uid: str) -> None:
    """A done unit's claims and slots: moved aside in one step, then removed."""
    aside = HELP / f".done-{uid}-{os.getpid()}-{int(time.time())}"
    try:
        (HELP / uid).rename(aside)
    except OSError:
        return
    shutil.rmtree(aside, ignore_errors=True)


class OwnerShare:
    """The owner's side of a shared unit (runner._run calls it): claim in file order, only what the
    engine runs plus OWNER_QUEUE, wait on what a live helper holds, and publish the window."""
    retry = True

    def __init__(self, u: dict, name: str, token: str):
        self.u, self.uid, self.name, self.token = u, u["id"], name, token
        self.keys = {r["request_id"]: _key(r["request_id"]) for r in u["reqs"]}
        self.claims = Claims(self.uid)
        self.done, self.live, self.inflight, self.turn, self.skipped = set(), set(), set(), None, 0

    def begin(self) -> None:
        self.turn = None                        # a lock belongs to one event loop, and a retry is another
        try:
            self.claims.dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:                  # every claim then fails and waits: the unit stalls, the worker lives
            log(f"share {self.uid}: no claims directory: {exc!r}")
        self.refresh(None, publish=False)

    def refresh(self, load: dict | None, publish: bool = True) -> None:
        try:
            # Claims before records: a helper records a request before its claim can die, so a dead
            # claim on a request not seen recorded here was never finished.
            live = live_tokens(self.uid)
            self.claims.refresh()
            self.live = live
            self.done = runner.done_view(self.u["phase"], self.u["model_key"])
            if publish and holder_token(lease_dir(self.uid)) == ("live", self.token):   # still its lease
                # what the engine runs; without a reading, all this worker holds, which keeps helpers off
                running = int(load["running"]) if load else len(self.inflight)
                (lease_dir(self.uid) / "help").write_text(json.dumps(
                    {"running": running, "inflight": len(self.inflight), "token": self.token, "utc": now_iso()}) + "\n")
        except Exception as exc:  # noqa: BLE001  (a stale view only delays a claim)
            log(f"share {self.uid}: refresh failed: {exc!r}")

    def taken_over(self, rid: str, before: str | None) -> bool:
        """After taking a claim another worker held: is the request recorded after all? Looked up
        afresh, so a record that landed just before the claim died is not drawn again."""
        if before in (None, self.token):
            return False
        self.done = runner.done_view(self.u["phase"], self.u["model_key"])
        return rid in self.done

    async def slow(self) -> None:
        pass

    async def room(self, engine) -> bool:
        load = await engine()
        # Without a reading the semaphore alone paces it, as before: everything claimed up front.
        return load is None or len(self.inflight) < load["running"] + OWNER_QUEUE

    async def verdict(self, rid: str, engine) -> str:
        if self.turn is None:
            self.turn = asyncio.Lock()
        key = self.keys[rid]
        async with self.turn:                   # claims in file order
            while True:
                if rid in self.done:
                    return "skip"
                mine = self.claims.mine(key, self.token)
                if not mine and not self.claims.free(key, self.live):
                    return "wait"               # a live helper holds it
                if await self.room(engine):
                    break
                await asyncio.sleep(runner.LOAD_S)
            if mine:
                return "run"
            before = self.claims.top.get(key, (-1, None))[1]
            if not self.claims.take(key, self.token, self.live):
                return "wait"
            return "skip" if self.taken_over(rid, before) else "run"

    def started(self, rid: str) -> None:
        self.inflight.add(rid)

    def finished(self, rid: str, ok: bool) -> None:
        self.inflight.discard(rid)              # a failure stays claimed: the owner's retry sends it again

    def keep(self, rid: str) -> bool:
        return self.claims.holds(self.keys[rid], self.token)

    def abort(self, rid: str) -> bool:
        return not self.claims.mine(self.keys[rid], self.token)


class HelperShare:
    """A helper's side of a shared unit (runner._run calls it): claims from the end, one at a time
    as its engine makes room, until what is left free is the owner's window. When it stops, what it
    has sent runs on to its record; only the unit's done marker, the loss of its slot or the end of
    the programme abort it."""
    retry = False                               # a request that failed here goes back to the owner

    def __init__(self, u: dict, slot: Path, name: str, token: str, should_yield):
        self.u, self.uid, self.slot, self.name, self.token = u, u["id"], slot, name, token
        self.should_yield = should_yield
        self.keys = {r["request_id"]: _key(r["request_id"]) for r in u["reqs"]}
        self.claims = Claims(self.uid)
        self.claims.dir.mkdir(parents=True, exist_ok=True)
        self.done, self.live, self.inflight = set(), set(), {}     # inflight: request_id -> sent at
        self.window, self.stopped, self.quit, self.turn = None, None, False, None
        self.ownerless, self.yielded, self.sent_t, self.sent, self.skipped = None, False, 0.0, 0, 0
        self.gen, self.moved, self.stuck = None, time.time(), False    # the engine's progress counter

    def begin(self) -> None:
        self.turn = None
        self.refresh(None)

    def stop(self, why: str, abort: bool = False) -> None:
        if not self.stopped or (abort and not self.quit):
            log(f"help {self.uid}: {'abort all' if abort else 'no more requests'}: {why}")
        self.stopped = self.stopped or why
        self.quit = self.quit or abort

    def progressing(self, load: dict | None) -> bool:
        """False once the engine has generated nothing for HELP_STUCK_S while holding requests, or its
        /metrics, readable before, has stopped answering that long. Judged on the engine as a whole,
        never on how long one request runs, which would favour short draws."""
        now = time.time()
        if load is not None and "gen" in load:
            if load["gen"] != self.gen:
                self.gen, self.moved = load["gen"], now
        elif self.gen is None:                  # no counter to judge by: never stuck
            self.moved = now
        if not self.inflight:
            self.moved = now
        return now - self.moved < HELP_STUCK_S

    def refresh(self, load: dict | None) -> None:
        try:
            state, token = holder_token(self.slot)
            if state == "dead" or (state == "live" and token != self.token):
                # released, stale or taken over: its claims belong to others now
                self.stop("its helper slot is gone", abort=True)
                return
            if state == "unknown":              # NFS did not answer: look again next minute
                return
            if self.progressing(load):
                (self.slot / "hb").touch()
            elif not self.stuck:
                # the slot goes stale and the owner takes the requests over; this engine is hung
                self.stuck = True
                log(f"help {self.uid}: the engine has not progressed for {HELP_STUCK_S // 60} min; heartbeat stopped")
            live = live_tokens(self.uid)
            self.claims.refresh()
            self.live = live
            self.done = runner.done_view(self.u["phase"], self.u["model_key"])
            window = owner_window(self.uid)
            self.window = self.window if window is None else window
            if done_marker(self.uid) >= self.u["n"]:
                self.stop("the unit is done", abort=True)
            elif lease_owner(self.uid) is None:
                # an owner gone mid-unit: its claims die and the next owner takes them; this helper's
                # requests are the unit's whoever owns it, so they run on
                self.ownerless = self.ownerless or time.time()
            else:
                self.ownerless = None
        except Exception as exc:  # noqa: BLE001  (helping is optional: stop it, never the worker)
            self.stop(f"refresh failed: {exc!r}")

    async def slow(self) -> None:
        """The yield check reads every unit's state: in a thread, so heartbeats and aborts never wait."""
        if self.quit:
            return
        try:
            why = await asyncio.to_thread(self.should_yield, self.uid)
        except Exception as exc:  # noqa: BLE001
            log(f"help {self.uid}: yield check failed: {exc!r}")
            return
        if why:
            self.yielded = True
            self.stop(*why)

    async def room(self, engine) -> bool:
        """vLLM admits every prompt that fits its free KV, so a helper that sent its whole share at
        once would hold requests it cannot start for hours. One at a time, only while the engine has
        no queue and KV to spare, keeps what it holds to what it runs."""
        if len(self.inflight) >= HELP_MAX_INFLIGHT or time.time() - self.sent_t < HELP_PACE_S:
            return False
        load = await engine()
        if load is None:
            return len(self.inflight) < HELP_BLIND_INFLIGHT
        return load["waiting"] == 0 and load["kv"] <= HELP_KV_MAX

    async def verdict(self, rid: str, engine) -> str:
        if self.turn is None:
            self.turn = asyncio.Lock()
        key = self.keys[rid]
        async with self.turn:                   # from the end, one at a time
            while not self.stopped:
                if rid in self.done or not self.claims.free(key, self.live):
                    return "skip"
                if self.ownerless and time.time() - self.ownerless > OWNERLESS_S:
                    self.stop("the unit has had no live owner for a while")
                    break
                free = sum(1 for r, k in self.keys.items() if r not in self.done and self.claims.free(k, self.live))
                if self.window is None or free <= self.window + HELP_MARGIN:
                    self.stop(f"{free} requests left free and the owner's engine runs {self.window}")
                    break
                if self.ownerless or not await self.room(engine):
                    await asyncio.sleep(runner.LOAD_S)
                    continue
                if self.stopped:                # it may have stopped while the engine was asked
                    break
                before = self.claims.top.get(key, (-1, None))[1]
                if not self.claims.take(key, self.token, self.live):
                    return "skip"
                if before not in (None, self.token):    # taken over: recorded just before its claim died?
                    self.done = runner.done_view(self.u["phase"], self.u["model_key"])
                    if rid in self.done:
                        return "skip"
                self.sent_t = time.time()
                return "run"
            return "skip"

    def started(self, rid: str) -> None:
        self.inflight[rid] = time.time()
        self.sent += 1

    def finished(self, rid: str, ok: bool) -> None:
        self.inflight.pop(rid, None)
        if not ok:                              # failed or aborted here: given back, for the owner's retry
            self.claims.release(self.keys[rid], self.token)

    def keep(self, rid: str) -> bool:
        return self.claims.holds(self.keys[rid], self.token)

    def abort(self, rid: str) -> bool:
        return self.quit or not self.claims.mine(self.keys[rid], self.token)


# ---------------------------------------------------------------------------------------------
# worker
# ---------------------------------------------------------------------------------------------

CODE_FILES = [Path(__file__), Path(runner.__file__), Path(__file__).with_name("comp_job.sh")]


def code_stamp() -> tuple:
    return tuple(p.stat().st_mtime for p in CODE_FILES)


def alloc_gpus() -> int:
    """Cards in this allocation (the srun step's cgroup shows exactly the job's cards)."""
    import subprocess
    out = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout
    return sum(1 for line in out.splitlines() if line.startswith("GPU "))


def run_job(u: dict, gpus: str, name: str, heartbeat) -> int:
    """Instruction 5/6 work in the competition runtime (comp_job.sh), heartbeat kept alive."""
    import subprocess
    log_path = FLEET / "logs" / f"{u['id']}.log"
    log(f"job {u['id']} on GPUs {gpus}, log {log_path}")
    with open(log_path, "a") as fh:
        fh.write(f"\n=== {now_iso()} {name} gpus={gpus}\n")
        fh.flush()
        proc = subprocess.Popen(["bash", str(Path(__file__).with_name("comp_job.sh")), *u["args"]], stdout=fh,
                                stderr=subprocess.STDOUT, env=dict(os.environ, CUDA_VISIBLE_DEVICES=gpus),
                                start_new_session=True)
        try:
            while proc.poll() is None:
                heartbeat()
                time.sleep(60)
        except BaseException:
            import signal as sg
            os.killpg(proc.pid, sg.SIGTERM)
            raise
    return proc.returncode


def worker(slot: str, vram: float) -> None:
    import signal

    def on_term(*_):
        raise SystemExit(143)       # run the finally blocks: stop the vLLM server, release the lease
    signal.signal(signal.SIGTERM, on_term)

    host = socket.gethostname().split(".")[0]
    job = os.environ.get("SLURM_JOB_ID", "nojob")
    name = f"{host}-{job}-{slot}"
    ngpu = alloc_gpus()
    drain = FLEET / "drain" / f"{host}-{job}"
    drain.parent.mkdir(parents=True, exist_ok=True)
    stamp = code_stamp()
    no_alloc = bool(os.environ.get("AIMO_NO_ALLOC_JOBS"))   # spare cards beside a running giant
    log(f"worker {name}: vram={vram} GB, gpus={os.environ.get('CUDA_VISIBLE_DEVICES')}, allocation cards={ngpu}")
    server, idle_since, failures, looked = None, time.time(), {}, [0.0]

    def usable(u: dict) -> bool:
        return (failures.get(u["hf_id"] or u["id"], 0) < 3
                and not (no_alloc and u["kind"] == "job" and u["scope"] == "alloc"))

    def pick() -> dict | None:
        return choose([u for u in claimable(units()) if usable(u)], vram, server.hf_id if server else None, ngpu)

    def serve(u: dict, hb) -> None:
        """Keep this card's server, or start the one unit u needs."""
        nonlocal server
        need = max(max_tokens_of(u)(r["model_key"]) for r in u["reqs"])
        if server and (server.hf_id != u["hf_id"] or server.max_model_len < need + 4096 or not server.alive()):
            server.stop()
            server = None
        if server is None:
            m = MODELS[u["model_key"]]
            # a gpt-oss server serves all three efforts: size it for the largest max_tokens of any
            mt = max([need] + [runner.max_tokens_for(k) for k in EVALUATED if MODELS[k]["hf_id"] == u["hf_id"]])
            server = runner.Server(u["hf_id"], m["revision"], runner.server_len(u["hf_id"], mt), 1,
                                   FLEET / "logs" / f"{name}.server.log", max_num_seqs=256 if vram >= 80 else 128)
            server.wait_ready(heartbeat=hb)

    def must_yield(helped: str) -> tuple[str, bool] | None:
        """Why a helper should take no more requests, and whether to abort those it runs (in a
        thread). Only the end of the programme aborts: a request aborted and sent again would keep
        whichever draw happened to finish before the abort, so the others run to their record."""
        if (FLAGS / "all_done").exists():
            return "the programme is done", True
        if drain.exists():
            return "its allocation drains for a whole-allocation job", False
        if code_stamp() != stamp:
            return "the code changed", False
        if time.time() - looked[0] >= HELP_YIELD_S:
            looked[0] = time.time()
            if pick() is not None:              # the loop claims it once this help has ended
                return "a claimable unit is waiting", False
        return None

    def help_out() -> bool:
        """Run part of a unit another worker owns; True if it sent requests or ended to take a unit."""
        nonlocal server
        try:
            found = pick_help(units(), vram, ngpu, usable, name, server.hf_id if server and server.alive() else None)
        except Exception as exc:  # noqa: BLE001  (helping is optional; it must never stop the worker)
            log(f"worker {name}: looking for a unit to help failed: {exc!r}")
            return False
        if found is None:
            return False
        hu, hslot, htoken = found
        share = None
        try:
            serve(hu, lambda: (hslot / "hb").touch())
            if help_score(hu, name, joined=True) is None:   # after a long server start it may need none
                log(f"worker {name}: {hu['id']} needs no help any more")
                return False
            share = HelperShare(hu, hslot, name, htoken, must_yield)
            log(f"worker {name}: helping {hu['id']} (owner {lease_owner(hu['id'])}, slot {hslot.name})")
            res = runner.run_requests(server, hu["reqs"][::-1], hu["phase"], name, max_tokens_of(hu),
                                      concurrency=HELP_MAX_INFLIGHT, label=f"help {hu['id']}", share=share)
            log(f"helped {hu['id']}: ran {share.sent}, {res}")
        except runner.ServerDied as exc:
            failures[hu["hf_id"]] = failures.get(hu["hf_id"], 0) + 1
            log(f"SERVER DIED helping {hu['id']} ({failures[hu['hf_id']]}x): {exc}")
            if server:
                server.stop()
            server = None
            time.sleep(30)
        except Exception as exc:  # noqa: BLE001  (helping is optional; it must never stop the worker)
            log(f"HELP FAILED {hu['id']}: {exc!r}")
        finally:
            release_slot(hslot, htoken)
        # straight back to the loop after real work, or to claim, drain or restart
        return bool(share and (share.sent or share.quit or share.yielded))

    try:
        while not (FLAGS / "all_done").exists():
            if code_stamp() != stamp:
                log(f"worker {name}: code changed, exiting for a restart")
                return
            if drain.exists():                      # a sibling runs a whole-allocation job
                leader_slot, leader_unit = (drain.read_text().split() + ["", ""])[:2]
                if leader_slot != slot:
                    if lease_owner(leader_unit) is None and time.time() - drain.stat().st_mtime > STALE_LEASE_S:
                        drain.unlink(missing_ok=True)   # the leader died
                        continue
                    if server:
                        server.stop()
                        server = None
                    ack = drain.with_name(f"{drain.name}.{slot}.ack")
                    ack.touch()
                    while drain.exists():
                        time.sleep(30)
                    ack.unlink(missing_ok=True)
                    continue
            try:
                heal_gates()
            except Exception as exc:  # noqa: BLE001  (a part line another node is writing; the next pass decides)
                log(f"worker {name}: gates not healed: {exc!r}")
            try:
                ensure_promoted(name)
            except Exception as exc:  # noqa: BLE001  (real variants units wait until a promotion succeeds)
                log(f"worker {name}: speculative records not promoted: {exc!r}")
            u = pick()
            if u is None and help_out():            # nothing to claim: help a running unit instead
                idle_since = time.time()
                continue
            token = claim(u["id"], name) if u is not None else None
            if u is None or not token:
                if server and time.time() - idle_since > IDLE_STOP_S:
                    server.stop()
                    server = None
                time.sleep(120 if u is None else 5)
                continue
            hb = lambda: (lease_dir(u["id"]) / "hb").touch()  # noqa: E731
            try:
                if u["kind"] == "job":
                    if server:
                        server.stop()
                        server = None
                    gpus = os.environ.get("CUDA_VISIBLE_DEVICES", "0")
                    if u["scope"] == "alloc" and ngpu > 1:
                        drain.write_text(f"{slot} {u['id']} {now_iso()}\n")
                        while len(list(drain.parent.glob(f"{drain.name}.*.ack"))) < ngpu - 1:
                            hb()
                            time.sleep(30)
                        gpus = ",".join(str(i) for i in range(ngpu))
                    try:
                        rc = run_job(u, gpus, name, hb)
                    finally:
                        if u["scope"] == "alloc":
                            drain.unlink(missing_ok=True)
                    if rc != 0:                       # a failed job waits for a person: no other worker retries it
                        (FLEET / "failed").mkdir(parents=True, exist_ok=True)
                        (FLEET / "failed" / u["id"]).write_text(f"rc={rc} {now_iso()} {name}\n")
                        log(f"JOB FAILED {u['id']} rc={rc}")
                        continue
                    res = {"rc": rc}
                else:
                    serve(u, hb)
                    res = runner.run_requests(server, u["reqs"], u["phase"], name, max_tokens_of(u), label=u["id"],
                                              heartbeat=hb, share=OwnerShare(u, name, token))
                    tries = FLEET / "attempts" / u["id"]
                    tries.parent.mkdir(parents=True, exist_ok=True)
                    n_try = (int(tries.read_text()) if tries.exists() else 0) + 1
                    tries.write_text(str(n_try))
                    # Done means every request_id has an error-free record, whoever wrote it, by a fresh
                    # full read: a request a helper recorded after this worker gave up on it costs no attempt.
                    done = runner.done_ids(u["phase"], u["model_key"])
                    missing = sum(r["request_id"] not in done for r in u["reqs"])
                    if missing:
                        res["missing"] = missing
                    if missing and n_try < 3:          # open again, later
                        log(f"unit {u['id']} has {missing} requests without a record after attempt {n_try}; left open")
                        continue
                (FLEET / "done").mkdir(parents=True, exist_ok=True)
                (FLEET / "done" / u["id"]).write_text(f"{u['n']} {now_iso()} {name} {json.dumps(res)}\n")
                log(f"done {u['id']}: {res}")
                idle_since = time.time()
                if u["kind"] == "requests":
                    cleanup_help(u["id"])
                try:
                    after_unit(u)
                except Exception as exc:  # noqa: BLE001  (a part line mid-write elsewhere; heal_gates decides later)
                    log(f"after {u['id']} failed: {exc!r}")
            except runner.ServerDied as exc:
                failures[u["hf_id"]] = failures.get(u["hf_id"], 0) + 1
                log(f"SERVER DIED on {u['id']} ({failures[u['hf_id']]}x): {exc}")
                if server:
                    server.stop()
                server = None
                time.sleep(30)
            finally:
                release(u["id"], token)
    finally:
        if server:
            server.stop()
    log(f"worker {name}: stopped")


# ---------------------------------------------------------------------------------------------
# status
# ---------------------------------------------------------------------------------------------

def status() -> None:
    us = units()
    rows = {}
    for u in us.values():
        k = (u["phase"], u["model_key"], SPLITS[u["split"]])
        r = rows.setdefault(k, dict(units=0, done=0, running=0, reqs=0, recorded=0))
        r["units"] += 1
        r["reqs"] += u["n"]
        r["done"] += done_marker(u["id"]) >= u["n"]
        r["running"] += lease_owner(u["id"]) is not None
    recorded = {}
    for (phase, mk, _), r in rows.items():
        if (phase, mk) not in recorded:
            recorded[(phase, mk)] = runner.done_ids(phase, mk)
    for (phase, mk, split), r in rows.items():
        ids = {q["request_id"] for u in us.values() if (u["phase"], u["model_key"], SPLITS[u["split"]]) == (phase, mk, split)
               for q in u["reqs"]}
        r["recorded"] = len(ids & recorded[(phase, mk)])
    print(f"{'phase':14} {'model_key':20} {'split':5} {'units':>5} {'done':>5} {'run':>4} {'requests':>9} {'ok':>9}")
    for (phase, mk, split), r in sorted(rows.items(), key=lambda kv: (PHASE_RANK[kv[0][0]], kv[0][0], SPLITS.index(kv[0][2]), kv[0][1])):
        print(f"{phase:14} {mk:20} {split:5} {r['units']:5} {r['done']:5} {r['running']:4} {r['reqs']:9} {r['recorded']:9}")
    print()
    for k in EVALUATED:
        s = gate_state(k)
        h = s.get("smoke", {})
        print(f"gate {k:20} {s['status']:16} max_tokens={s.get('max_tokens')} answered={h.get('answered')} "
              f"truncated={h.get('truncated')}")
    leases = FLEET / "leases"
    if leases.exists():
        print()
        for d in sorted(leases.iterdir()):
            if not d.name.startswith(".") and lease_owner(d.name):
                helpers = [h for k in range(MAX_HELPERS) if (h := holder(HELP / d.name / f"h{k}"))]
                print(f"lease {d.name:44} {lease_owner(d.name)}"
                      + (f"  helped by {', '.join(helpers)}" if helpers else ""))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worker")
    w.add_argument("--slot", required=True)
    w.add_argument("--vram", type=float, required=True)
    sub.add_parser("status")
    m = sub.add_parser("merge")
    m.add_argument("--phase")
    g = sub.add_parser("gate")
    g.add_argument("model_key")
    sub.add_parser("max-tokens")
    args = ap.parse_args()
    if args.cmd == "worker":
        worker(args.slot, args.vram)
    elif args.cmd == "status":
        status()
    elif args.cmd == "merge":
        merge(args.phase)
    elif args.cmd == "gate":
        print(json.dumps(gate(args.model_key), indent=1))
    elif args.cmd == "max-tokens":
        print(write_max_tokens())


if __name__ == "__main__":
    main()
