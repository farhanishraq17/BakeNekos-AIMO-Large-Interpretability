#!/usr/bin/env bash
# DeepSeek-R1-0528 variant of serve.sh (flags as giants' rtx DeepSeek server, grn074 18 Oct). Original header:
# vLLM's OpenAI server for GLM-5.1-FP8 (or a truncated copy of it) with the flags giants.py gives
# panel-glm's rewrite checks on grn030 (kv_fp8_placement over the 7-card split placement), as the
# server log records them (data/fleet/logs/grn030-2063860-giants-panel-glm.server.log, starts of
# 13 Oct 09:44 and 16 Oct 12:14 UTC):
#   vllm serve zai-org/GLM-5.1-FP8 --revision f396cf80.. --tokenizer-revision f396cf80.. --host 127.0.0.1
#   --port P --served-model-name zai-org/GLM-5.1-FP8 --max-model-len 73728 --tensor-parallel-size 1
#   --pipeline-parallel-size 7 --gpu-memory-utilization 0.9 --max-num-seqs 512 --seed 0 --trust-remote-code
#   --disable-uvicorn-access-log --watermark 0.1 --max-num-batched-tokens 2048 --kv-cache-dtype fp8
# with env VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS=0 and VLLM_PP_LAYER_PARTITION=13,11,11,11,11,11,10
# (giants.placements "split"), plus runner.Server's env and the gcc13 / CUDA_HOME / MoE-tiling env.
# dtype and tokenizer mode are vLLM's defaults there (bfloat16, auto): no flag. 73728 = runner.server_len
# (max_tokens 65536 from max_tokens.json + PROMPT_MARGIN 8192).
#
# Parameters (environment):
#   CUDA_VISIBLE_DEVICES  cards of this srun step to use (required unless RAY_ADDRESS)
#   PORT                  required
#   TP=1 PP=1             tensor / pipeline sizes
#   KV=fp8                fp8 | auto (bf16 on Hopper; on sm120 vLLM serves even auto as fp8_ds_mla)
#   CKPT                  zai-org/GLM-5.1-FP8 (pinned revision) or a local directory (truncated copy)
#   MEM=0.9 SEQS=512 MAX_LEN=73728 BATCHED=2048
#   LAYER_PARTITION       -> VLLM_PP_LAYER_PARTITION (unset: vLLM's even split)
#   RAY_ADDRESS           ip:port of a running Ray cluster -> --distributed-executor-backend ray
#   IFACE=eth0.1510       NCCL/Gloo interface in Ray mode (granite has no IPoIB)
#   HOST=127.0.0.1  LOG (default $WORK/logs/serve-<host>-<job>-<port>-<time>.log)  EXTRA (more vllm flags)
#   CACHE=$WORK/cache  (VLLM_CACHE_ROOT, which also holds DeepGEMM's JIT cache, + Triton/Inductor)
# Caches go under $CACHE (default $WORK/cache), not production's aimo_cache, so nothing this test JIT-compiles for
# sm120 can reach a production server (a deviation in env only; the flags are the ones above).
set -uo pipefail
ENV=${AIMO_ENVS:?set AIMO_ENVS}/vllm030
WORK=${AIMO_TESTWORK:?set AIMO_TESTWORK}
HF_ID=deepseek-ai/DeepSeek-R1-0528
REV=4236a6af538feda4548eca9ab308586007567f52
: "${PORT:?PORT}"
TP=${TP:-1}; PP=${PP:-1}; KV=${KV:-fp8}; CKPT=${CKPT:-$HF_ID}
MEM=${MEM:-0.94}; SEQS=${SEQS:-32}; MAX_LEN=${MAX_LEN:-73728}; BATCHED=${BATCHED:-2048}
HOST=${HOST:-127.0.0.1}; IFACE=${IFACE:-eth0.1510}; EXTRA=${EXTRA:-}
CACHE=${CACHE:-$WORK/cache}
mkdir -p "$WORK/logs" "$CACHE"
LOG=${LOG:-$WORK/logs/serve-$(hostname -s)-${SLURM_JOB_ID:-nojob}-$PORT-$(date +%m%d%H%M%S).log}   # one new file per start

# node.sh / ray_node.sh
export PATH=$ENV/bin:$PATH CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONUNBUFFERED=1
export HF_HOME=${AIMO_HF:?set AIMO_HF} HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
# runner.Server
export VLLM_CACHE_ROOT=$CACHE/vllm TRITON_CACHE_DIR=$CACHE/triton TORCHINDUCTOR_CACHE_DIR=$CACHE/inductor
export VLLM_NO_USAGE_STATS=1 NCCL_NET_PLUGIN=none VLLM_USE_FLASHINFER_SAMPLER=0
for cuda in /usr/local/cuda-13.3 /usr/local/cuda-13; do
  [[ -x $cuda/bin/nvcc ]] && { export CUDA_HOME=$cuda PATH=$cuda/bin:$PATH; break; }
done
GCC13=/uufs/chpc.utah.edu/sys/spack/v10/linux-rocky8-nehalem/gcc-8.5.0/gcc-13.4.0-r5tlvf4ek2zw3zuofly3smlbfhggisrh
export PATH=$GCC13/bin:$PATH LD_LIBRARY_PATH=$GCC13/lib64:${LD_LIBRARY_PATH:-}
export VLLM_TUNED_CONFIG_FOLDER=${AIMO_ENVS:?set AIMO_ENVS}/moe_configs
# giants.placements (roomy): vLLM's CUDA-graph memory estimate off
: # DeepSeek on rtx keeps vLLM's CUDA-graph memory estimate (giants rtx_placements)
(( TP > 1 )) && export VLLM_ALLREDUCE_USE_SYMM_MEM=0
[[ -n ${LAYER_PARTITION:-} ]] && export VLLM_PP_LAYER_PARTITION=$LAYER_PARTITION

RAYARGS=()
if [[ -n ${RAY_ADDRESS:-} ]]; then
  # ray_giants_rtx.sh / ds_ray_test.sh: Ray workers inherit their Ray node's env (ray_glm_node.sh sets the
  # same); the driver needs the overlay, the interface, its own IP, and a TMPDIR that exists on every node
  export RAY_ADDRESS PYTHONPATH=${AIMO_ENVS:?set AIMO_ENVS}/ray_overlay${PYTHONPATH:+:$PYTHONPATH}
  export RAY_USAGE_STATS_ENABLED=0 TMPDIR=/tmp
  export NCCL_SOCKET_IFNAME=$IFACE GLOO_SOCKET_IFNAME=$IFACE NCCL_IB_DISABLE=1
  export VLLM_HOST_IP=$(ip -4 -o addr show "$IFACE" | awk '{print $4}' | cut -d/ -f1)
  RAYARGS=(--distributed-executor-backend ray)
else
  : "${CUDA_VISIBLE_DEVICES:?CUDA_VISIBLE_DEVICES}"
fi
export FLASHINFER_WORKSPACE_BASE=${TMPDIR:-/tmp}/aimo_flashinfer_$(id -u)

REVARGS=()
[[ $CKPT == "$HF_ID" ]] && REVARGS=(--revision "$REV" --tokenizer-revision "$REV")
KVARGS=()
[[ $KV != auto ]] && KVARGS=(--kv-cache-dtype "$KV")
PPARGS=()
(( PP > 1 )) && PPARGS=(--pipeline-parallel-size "$PP")

CMD=("$ENV/bin/vllm" serve "$CKPT" "${REVARGS[@]}" --host "$HOST" --port "$PORT" --served-model-name "$HF_ID"
     --max-model-len "$MAX_LEN" --tensor-parallel-size "$TP" "${PPARGS[@]}" --gpu-memory-utilization "$MEM"
     --max-num-seqs "$SEQS" --seed 0 --trust-remote-code --disable-uvicorn-access-log --watermark 0.1
     --max-num-batched-tokens "$BATCHED" "${KVARGS[@]}" "${RAYARGS[@]}")
# shellcheck disable=SC2206
[[ -n $EXTRA ]] && CMD+=($EXTRA)
{
  echo "=== $(date -u +%FT%T+00:00) host=$(hostname -s) job=${SLURM_JOB_ID:-} pid=$$ CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-} RAY_ADDRESS=${RAY_ADDRESS:-} VLLM_PP_LAYER_PARTITION=${VLLM_PP_LAYER_PARTITION:-}"
  echo "=== ${CMD[*]}"
} >> "$LOG"
echo "[serve.sh] pid $$ log $LOG"
exec "${CMD[@]}" >> "$LOG" 2>&1
