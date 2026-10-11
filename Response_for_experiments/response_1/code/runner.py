"""The Instruction-1 §6 runner: request file in, one record per completion out.

Contract, point by point:
  1. input        a request file (data/requests/<name>.jsonl), read as is
  2. priority     requests are sent in file order (calibration -> recent -> pool); vLLM schedules
                  first-come-first-served, so the earliest lines finish first
  3. prompt       token ids from the pinned checkpoint's own tokenizer and chat template,
                  apply_chat_template(messages, add_generation_prompt=True, tokenize=True,
                  return_dict=False, **template); the ids go to the engine, never the string
  4. sampling     one completion per request, the MODELS parameters of scripts/pipeline.py, the
                  request's seed, max_tokens from response_1/max_tokens.json (or the smoke gate)
  5. output       every request field except `messages`, plus text (special tokens kept),
                  finish_reason, prompt_tokens, completion_tokens, error, engine, seconds, utc;
                  flushed per record; resume skips request_ids already done without error;
                  errored requests are retried once at the end
  6. nothing else no stripping, parsing, filtering or re-sampling

The engine is a local `vllm serve` (OpenAI completions endpoint, token-id prompts). Several
workers run on one node and several nodes share the work, so each worker appends to its own part
file, data/fleet/parts/<phase>/<model_key>/<worker>.jsonl, plus a tiny id sidecar used for resume
and scheduling. `fleet.py merge` concatenates the parts into the contract's
data/records/<phase>/<model_key>.jsonl; pipeline.py keeps the last error-free record per
request_id, so a duplicate can never count twice.

Standalone use (one node, all its GPUs, every model_key in the file one after another):
    python runner.py data/requests/smoke.jsonl [--model-key K] [--phase-dir smoke-ceiling --max-tokens N]
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import importlib.metadata
import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from pipeline import MODELS  # noqa: E402  (the script wins over any prose table)

DATA = ROOT / "data"
FLEET = Path(os.environ.get("AIMO_FLEET_DIR", DATA / "fleet"))   # tests point this elsewhere
HF_HOME = os.environ.get("AIMO_HF_HOME", "/scratch/general/vast/u1592009/aimo_hf")
# Tokenizers come from the same pinned cache as the engine, offline; the login profile's HF_HOME
# (srun steps run `bash -l`) points somewhere else.
os.environ.update(HF_HOME=HF_HOME, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
MAX_TOKENS_FILE = ROOT / "Response_for_experiments" / "response_1" / "max_tokens.json"
VLLM_BIN = os.environ.get("AIMO_VLLM_BIN", str(Path(sys.executable).parent / "vllm"))
ENGINE = f"vllm=={importlib.metadata.version('vllm')}"

# Engine placement per checkpoint (the instructions leave all of this to the runner). Giants are
# tensor-parallel over the whole 8xH200 node; everything evaluated fits one card. `max_pos` caps
# max_model_len at the checkpoint's context; `big` marks a model that needs a >= 80 GB card.
PLACEMENT = {
    "Qwen/Qwen3.5-4B": dict(tp=1, max_pos=262144, extra=["--language-model-only"]),
    "Skywork/Skywork-OR1-Math-7B": dict(tp=1, max_pos=131072),
    "allenai/Olmo-3-7B-Think": dict(tp=1, max_pos=65536),
    "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": dict(tp=1, max_pos=131072),
    "openai/gpt-oss-120b": dict(tp=1, max_pos=131072, big=True),
    "Qwen/Qwen3.5-397B-A17B-FP8": dict(tp=8, max_pos=262144, gcc13=True,
                                       extra=["--language-model-only", "--profiler-config",
                                              '{"profiler": "torch", "torch_profiler_dir": "/scratch/general/vast/u1592009/aimo_logs/profiles"}']),
    "deepseek-ai/DeepSeek-R1-0528": dict(tp=8, max_pos=163840, gcc13=True),
    "zai-org/GLM-5.1-FP8": dict(tp=8, max_pos=202752, gcc13=True),
    "moonshotai/Kimi-K2-Instruct-0905": dict(tp=8, max_pos=262144, mem=0.95, gcc13=True),
}
GCC13 = "/uufs/chpc.utah.edu/sys/spack/v10/linux-rocky8-nehalem/gcc-8.5.0/gcc-13.4.0-r5tlvf4ek2zw3zuofly3smlbfhggisrh"
MOE_CONFIGS = "/scratch/general/vast/u1592009/aimo_envs/moe_configs"
PROMPT_MARGIN = 8192   # room for the prompt on top of max_tokens; prompts here are < 4k tokens


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def log(*parts) -> None:
    print(f"[{dt.datetime.now().strftime('%m-%d %H:%M:%S')}]", *parts, flush=True)


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


# ---------------------------------------------------------------------------------------------
# max_tokens: response_1/max_tokens.json once written; before that the per-cell smoke gate
# ---------------------------------------------------------------------------------------------

def max_tokens_for(model_key: str) -> int:
    if MAX_TOKENS_FILE.exists():
        return int(json.loads(MAX_TOKENS_FILE.read_text())[model_key])
    gate = FLEET / "gate" / f"{model_key}.json"
    if gate.exists():
        state = json.loads(gate.read_text())
        if state.get("max_tokens"):
            return int(state["max_tokens"])
    return int(MODELS[model_key]["max_tokens"])


def sampling_body(model_key: str, seed: int, max_tokens: int) -> dict:
    m = MODELS[model_key]
    return {"max_tokens": max_tokens, "temperature": m["temperature"], "top_p": m["top_p"],
            "top_k": m.get("top_k") or -1, "min_p": 0.0, "presence_penalty": m.get("presence_penalty", 0.0),
            "frequency_penalty": 0.0, "repetition_penalty": 1.0, "seed": seed, "n": 1,
            "skip_special_tokens": False, "return_token_ids": True}


# ---------------------------------------------------------------------------------------------
# prompts
# ---------------------------------------------------------------------------------------------

_TOKENIZERS: dict[str, object] = {}


def tokenizer(model_key: str):
    """The checkpoint's own tokenizer, loaded through the team's round-trip guard.

    Under transformers 5, AutoTokenizer turns DeepSeek's byte-level tokenizer into a legacy
    LlamaTokenizer that loses every space and newline (small track, Finding 14), and vLLM's
    detokenizer inherits it. tokenizer_check loads tokenizer.json as a PreTrainedTokenizerFast
    first and refuses anything that does not round-trip.
    """
    m = MODELS[model_key]
    if m["hf_id"] not in _TOKENIZERS:
        sys.path.insert(0, str(ROOT / "vendor" / "small_track" / "datagen"))
        from tokenizer_check import load_checked_tokenizer
        tok, info = load_checked_tokenizer(m["hf_id"], revision=m["revision"], trust_remote_code=True)
        log(f"tokenizer {m['hf_id']}: {info}")
        _TOKENIZERS[m["hf_id"]] = tok
    return _TOKENIZERS[m["hf_id"]]


def completion_text(model_key: str, token_ids: list[int], finish_reason: str, stop_reason) -> str:
    """vLLM's `completion.text` with skip_special_tokens=False, decoded by the checked tokenizer:
    the token that stopped generation (EOS or a stop token id) is not part of the text."""
    if finish_reason == "stop" and (stop_reason is None or isinstance(stop_reason, int)) and token_ids:
        token_ids = token_ids[:-1]
    return tokenizer(model_key).decode(token_ids, skip_special_tokens=False)


def prompt_ids(model_key: str, messages: list[dict]) -> list[int]:
    ids = tokenizer(model_key).apply_chat_template(messages, add_generation_prompt=True, tokenize=True,
                                                   return_dict=False, **MODELS[model_key].get("template", {}))
    if hasattr(ids, "tolist"):
        ids = ids.tolist()
    assert isinstance(ids, list) and all(isinstance(i, int) for i in ids), type(ids)
    return ids


# ---------------------------------------------------------------------------------------------
# records: one part file + one id sidecar per (phase dir, model_key, worker)
# ---------------------------------------------------------------------------------------------

def ids_dir(phase_dir: str, model_key: str) -> Path:
    return FLEET / "ids" / phase_dir / model_key


def done_ids(phase_dir: str, model_key: str) -> set[str]:
    """request_ids with an error-free record, from every worker's sidecar."""
    done = set()
    for path in ids_dir(phase_dir, model_key).glob("*.tsv"):
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                parts = line.rstrip("\n").split("\t")
                if len(parts) >= 2 and parts[1] == "1":
                    done.add(parts[0])
    return done


class RecordWriter:
    def __init__(self, phase_dir: str, model_key: str, worker: str):
        part = FLEET / "parts" / phase_dir / model_key / f"{worker}.jsonl"
        side = ids_dir(phase_dir, model_key) / f"{worker}.tsv"
        part.parent.mkdir(parents=True, exist_ok=True)
        side.parent.mkdir(parents=True, exist_ok=True)
        self.part, self.side, self.worker = open(part, "a", encoding="utf-8"), open(side, "a", encoding="utf-8"), worker

    def write(self, record: dict, max_tokens: int) -> None:
        # text last, so the id/error prefix of a line stays cheap to scan
        text = record.pop("text")
        record["text"] = text
        self.part.write(json.dumps(record, ensure_ascii=False) + "\n")
        self.part.flush()
        os.fsync(self.part.fileno())
        ok = "1" if record["error"] is None else "0"
        self.side.write(f"{record['request_id']}\t{ok}\t{max_tokens}\t{self.worker}\t{record['utc']}\n")
        self.side.flush()

    def close(self) -> None:
        self.part.close()
        self.side.close()


# ---------------------------------------------------------------------------------------------
# the engine
# ---------------------------------------------------------------------------------------------

def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class ServerDied(RuntimeError):
    pass


class Server:
    """One `vllm serve` process for one checkpoint on the GPUs in CUDA_VISIBLE_DEVICES."""

    def __init__(self, hf_id: str, revision: str, max_model_len: int, tp: int, log_path: Path,
                 max_num_seqs: int = 256, pp: int = 1, gpus: str | None = None, mem: float | None = None):
        p = PLACEMENT[hf_id]
        self.hf_id, self.revision, self.max_model_len, self.tp = hf_id, revision, max_model_len, tp
        self.port, self.max_num_seqs = free_port(), max_num_seqs
        cmd = [VLLM_BIN, "serve", hf_id, "--revision", revision, "--tokenizer-revision", revision,
               "--host", "127.0.0.1", "--port", str(self.port), "--served-model-name", hf_id,
               "--max-model-len", str(max_model_len), "--tensor-parallel-size", str(tp),
               *(["--pipeline-parallel-size", str(pp)] if pp > 1 else []),
               "--gpu-memory-utilization", str(mem or p.get("mem", 0.92)), "--max-num-seqs", str(max_num_seqs),
               "--seed", "0", "--trust-remote-code",
               "--disable-uvicorn-access-log", *p.get("extra", [])]
        env = dict(os.environ, HF_HOME=HF_HOME, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                   VLLM_CACHE_ROOT="/scratch/general/vast/u1592009/aimo_cache/vllm",
                   TRITON_CACHE_DIR="/scratch/general/vast/u1592009/aimo_cache/triton",
                   TORCHINDUCTOR_CACHE_DIR="/scratch/general/vast/u1592009/aimo_cache/inductor",
                   VLLM_NO_USAGE_STATS="1", NCCL_NET_PLUGIN="none",
                   # the FlashInfer sampler JIT-compiles on first use and has failed on these nodes;
                   # vLLM's own sampler draws from the same distribution
                   VLLM_USE_FLASHINFER_SAMPLER="0")
        # FlashInfer (gpt-oss attention on Blackwell) JIT-compiles with nvcc; its kernel cache stays
        # node-local because file locks on the shared scratch do not reach across nodes
        env.update(p.get("env", {}))
        if gpus is not None:
            env["CUDA_VISIBLE_DEVICES"] = gpus
        if tp > 1:
            # torch's symmetric-memory (NVLS multimem) all-reduce took ~1.9 ms per call on the
            # 8xH200 node, 82% of every decode step (torch profile, 10 Oct); vLLM's custom
            # all-reduce does the same sum in tens of microseconds
            env["VLLM_ALLREDUCE_USE_SYMM_MEM"] = "0"
        for cuda in ("/usr/local/cuda-13.3", "/usr/local/cuda-13"):
            if Path(cuda, "bin", "nvcc").exists():
                env["CUDA_HOME"], env["PATH"] = cuda, f"{cuda}/bin:{env.get('PATH', '')}"
                break
        env["FLASHINFER_WORKSPACE_BASE"] = os.environ.get("TMPDIR", "/tmp") + f"/aimo_flashinfer_{os.getuid()}"
        if p.get("gcc13"):
            # DeepGEMM (FP8 block GEMMs on Hopper; GLM-5.1's sparse-attention indexer requires it)
            # JIT-compiles with nvcc 13.3, whose libcu++ needs C++17 that the system gcc 8.5 lacks
            env["PATH"] = f"{GCC13}/bin:{env['PATH']}"
            env["LD_LIBRARY_PATH"] = f"{GCC13}/lib64:{env.get('LD_LIBRARY_PATH', '')}"
            # vLLM ships no tuned fused-MoE tiling for some (experts, shard, H200) shapes and falls
            # back to a default that ran Qwen3.5-397B ~10x too slow; H100 tilings fit (same SMs)
            env["VLLM_TUNED_CONFIG_FOLDER"] = MOE_CONFIGS
        log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_path = log_path
        self.log_file = open(log_path, "a")
        self.log_file.write(f"\n=== {now_iso()} {' '.join(cmd)}\n")
        self.log_file.flush()
        log(f"start server {hf_id} tp={tp} pp={pp} len={max_model_len} port={self.port} "
            f"gpus={env.get('CUDA_VISIBLE_DEVICES')} log={log_path}")
        self.proc = subprocess.Popen(cmd, stdout=self.log_file, stderr=subprocess.STDOUT, env=env,
                                     start_new_session=True)
        self.url = f"http://127.0.0.1:{self.port}"

    def alive(self) -> bool:
        return self.proc.poll() is None

    def wait_ready(self, timeout: float = 5400) -> None:
        import urllib.request
        t0 = time.time()
        while time.time() - t0 < timeout:
            if not self.alive():
                raise ServerDied(f"server exited rc={self.proc.returncode}; see {self.log_path}")
            try:
                with urllib.request.urlopen(self.url + "/health", timeout=5) as r:
                    if r.status == 200:
                        log(f"server ready {self.hf_id} in {time.time() - t0:.0f}s")
                        return
            except Exception:
                pass
            time.sleep(5)
        self.stop()
        raise ServerDied(f"server not ready after {timeout}s; see {self.log_path}")

    def stop(self) -> None:
        if self.alive():
            log(f"stop server {self.hf_id}")
            os.killpg(self.proc.pid, signal.SIGTERM)
            try:
                self.proc.wait(timeout=120)
            except subprocess.TimeoutExpired:
                os.killpg(self.proc.pid, signal.SIGKILL)
                self.proc.wait()
        self.log_file.close()


def server_len(hf_id: str, max_tokens: int) -> int:
    return min(PLACEMENT[hf_id]["max_pos"], max_tokens + PROMPT_MARGIN)


# ---------------------------------------------------------------------------------------------
# the client
# ---------------------------------------------------------------------------------------------

async def _complete(session, server: Server, req: dict, ids: list[int], max_tokens: int) -> dict:
    import aiohttp
    body = {"model": server.hf_id, "prompt": ids, **sampling_body(req["model_key"], int(req["seed"]), max_tokens)}
    t0 = time.time()
    record = {k: v for k, v in req.items() if k != "messages"}
    try:
        async with session.post(server.url + "/v1/completions", json=body) as resp:
            payload = await resp.text()
            if resp.status != 200:
                raise RuntimeError(f"HTTP {resp.status}: {payload[:2000]}")
            data = json.loads(payload)
        choice = data["choices"][0]
        if choice["finish_reason"] not in ("stop", "length"):
            # vLLM answers in-flight requests with finish_reason "abort" (HTTP 200) when its engine
            # stops: no completion happened, so this must never be recorded as one
            if not server.alive():
                raise ServerDied(f"server stopped during {req['request_id']} (finish_reason={choice['finish_reason']})")
            raise RuntimeError(f"engine finish_reason={choice['finish_reason']!r}, not a completion")
        text = completion_text(req["model_key"], choice["token_ids"], choice["finish_reason"], choice.get("stop_reason"))
        record |= {"finish_reason": choice["finish_reason"], "prompt_tokens": len(ids),
                   "completion_tokens": int(data["usage"]["completion_tokens"]), "error": None,
                   "engine": ENGINE, "seconds": round(time.time() - t0, 3), "utc": now_iso(),
                   "text": text}
        if os.environ.get("AIMO_COMPARE_TEXT"):  # test runs only: our decode against vLLM's
            record["vllm_text_matches"] = text == choice["text"]
    except (aiohttp.ClientConnectionError, asyncio.TimeoutError) as exc:
        if not server.alive():
            raise ServerDied(f"server died during {req['request_id']}: {exc!r}") from exc
        record |= {"finish_reason": None, "prompt_tokens": len(ids), "completion_tokens": None,
                   "error": repr(exc), "engine": ENGINE, "seconds": round(time.time() - t0, 3),
                   "utc": now_iso(), "text": None}
    except Exception as exc:  # noqa: BLE001  (the contract records any request failure)
        if not server.alive():
            raise ServerDied(f"server died during {req['request_id']}: {exc!r}") from exc
        record |= {"finish_reason": None, "prompt_tokens": len(ids), "completion_tokens": None,
                   "error": repr(exc)[:4000], "engine": ENGINE, "seconds": round(time.time() - t0, 3),
                   "utc": now_iso(), "text": None}
    return record


async def _run(server: Server, reqs: list[dict], ids: dict, writer, max_tokens_of, concurrency: int,
               label: str, heartbeat=None) -> list[dict]:
    import aiohttp
    errored, sem = [], asyncio.Semaphore(concurrency)
    stats = dict(done=0, tokens=0, t0=time.time())

    async def one(session, req):
        async with sem:  # FIFO wake-up keeps the file's priority order
            mt = max_tokens_of(req["model_key"])
            rec = await _complete(session, server, req, ids[req["request_id"]], mt)
        writer.write(rec, mt)
        stats["done"] += 1
        stats["tokens"] += rec["completion_tokens"] or 0
        if rec["error"] is not None:
            errored.append(req)

    async def progress():
        while True:
            await asyncio.sleep(60)
            el = time.time() - stats["t0"]
            log(f"{label}: {stats['done']}/{len(reqs)} done, {stats['tokens'] / max(el, 1):.0f} tok/s, "
                f"{len(errored)} errors")
            if heartbeat:
                heartbeat()

    timeout = aiohttp.ClientTimeout(total=None, sock_connect=60, sock_read=None)
    connector = aiohttp.TCPConnector(limit=0)
    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        ticker = asyncio.create_task(progress())
        tasks = [asyncio.create_task(one(session, r)) for r in reqs]
        try:
            for fut in asyncio.as_completed(tasks):
                await fut
        except BaseException:
            for t in tasks:
                t.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            raise
        finally:
            ticker.cancel()
    return errored


def run_requests(server: Server, reqs: list[dict], phase_dir: str, worker: str, max_tokens_of=max_tokens_for,
                 concurrency: int | None = None, label: str = "", heartbeat=None) -> dict:
    """Send every not-yet-done request; retry the errored ones once; return counts."""
    if not reqs:
        return dict(sent=0, errors=0)
    done = {mk: done_ids(phase_dir, mk) for mk in {r["model_key"] for r in reqs}}
    todo = [r for r in reqs if r["request_id"] not in done[r["model_key"]]]
    if not todo:
        return dict(sent=0, errors=0)
    # every prompt up front: a template failure stops the unit instead of failing each request
    ids = {r["request_id"]: prompt_ids(r["model_key"], r["messages"]) for r in todo}
    longest = max(len(v) for v in ids.values())
    need = max(max_tokens_of(r["model_key"]) for r in todo) + longest
    if need > server.max_model_len:
        raise ValueError(f"prompt {longest} + max_tokens exceeds server max_model_len {server.max_model_len}")
    concurrency = concurrency or int(server.max_num_seqs * 1.5)
    writers = {}

    class Fan:  # one writer per model_key (the gpt-oss server serves three cells)
        def write(self, rec, mt):
            mk = rec["model_key"]
            if mk not in writers:
                writers[mk] = RecordWriter(phase_dir, mk, worker)
            writers[mk].write(rec, mt)

    log(f"{label}: sending {len(todo)} requests (longest prompt {longest} tokens)")
    try:
        errored = asyncio.run(_run(server, todo, ids, Fan(), max_tokens_of, concurrency, label, heartbeat))
        retried = 0
        if errored:
            log(f"{label}: retrying {len(errored)} errored requests once")
            retried = len(errored)
            errored = asyncio.run(_run(server, errored, ids, Fan(), max_tokens_of, concurrency, label + " retry",
                                       heartbeat))
    finally:
        for w in writers.values():
            w.close()
    return dict(sent=len(todo), retried=retried, errors=len(errored))


# ---------------------------------------------------------------------------------------------
# standalone CLI
# ---------------------------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("requests")
    ap.add_argument("--model-key", action="append", help="only these model_keys (default: all in the file)")
    ap.add_argument("--phase-dir", help="records directory under data/records (default: the request's phase)")
    ap.add_argument("--max-tokens", type=int, help="override max_tokens (the smoke gate's ceiling re-run only)")
    ap.add_argument("--worker", default=f"{socket.gethostname().split('.')[0]}-cli")
    args = ap.parse_args()
    reqs = read_jsonl(Path(args.requests))
    keys = args.model_key or list(dict.fromkeys(r["model_key"] for r in reqs))
    for mk in keys:
        rs = [r for r in reqs if r["model_key"] == mk]
        m = MODELS[mk]
        phase_dir = args.phase_dir or rs[0]["phase"]
        mt_of = (lambda _k: args.max_tokens) if args.max_tokens else max_tokens_for
        server = Server(m["hf_id"], m["revision"], server_len(m["hf_id"], mt_of(mk)), PLACEMENT[m["hf_id"]]["tp"],
                        FLEET / "logs" / f"{args.worker}-{mk}.log")
        try:
            server.wait_ready()
            log(mk, run_requests(server, rs, phase_dir, args.worker, mt_of, label=f"{phase_dir}/{mk}"))
        finally:
            server.stop()


if __name__ == "__main__":
    main()
