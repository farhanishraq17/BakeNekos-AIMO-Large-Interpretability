#!/usr/bin/env bash
# One Ray node inside one Slurm job, for the GLM off-Hopper pipeline test: aimo_logs/ray_node.sh
# line for line (own --temp-dir /tmp/aimo_ray_<job>, its own port block, --num-cpus 16,
# NCCL_HOSTID per job, P2P/SHM off, NCCL/Gloo pinned to the interface), with three changes:
#   - IFACE defaults to eth0.1510 (granite has no IPoIB);
#   - the head's GCS port is the block's first port B (ray_node.sh: 6380) and the Ray-client port
#     B+7 (default 10001), so this cluster shares no port with a ray_node.sh cluster on the host;
#   - the env vLLM's Ray executor does not copy from the driver (it copies VLLM_*, NCCL_*, HF_*)
#     is set here as serve.sh sets it: Triton cache, TMPDIR=/tmp, FlashInfer workspace.
# Usage: ray_glm_node.sh head|worker <slot> [head_address]
#   slot 3 -> ports 26000-27999: below the ephemeral range (32768-60999 on granite) and, on 18 Oct
#   03:30, used by no listener on grn067 or grn077 (ss -ltn, see ports_check.txt).
set -uo pipefail
ROLE=$1; SLOT=$2; HEAD=${3:-}
ENV=${AIMO_ENVS:?set AIMO_ENVS}/vllm030
WORK=${AIMO_TESTWORK:?set AIMO_TESTWORK}
CACHE=${CACHE:-$WORK/cache}
export PYTHONPATH=${AIMO_ENVS:?set AIMO_ENVS}/ray_overlay${PYTHONPATH:+:$PYTHONPATH}
export PATH=$ENV/bin:$PATH RAY_USAGE_STATS_ENABLED=0 CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONUNBUFFERED=1
export HF_HOME=${AIMO_HF:?set AIMO_HF} HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
GCC13=/uufs/chpc.utah.edu/sys/spack/v10/linux-rocky8-nehalem/gcc-8.5.0/gcc-13.4.0-r5tlvf4ek2zw3zuofly3smlbfhggisrh
for cuda in /usr/local/cuda-13.3 /usr/local/cuda-13; do
  [[ -x $cuda/bin/nvcc ]] && { export CUDA_HOME=$cuda PATH=$cuda/bin:$PATH; break; }
done
export PATH=$GCC13/bin:$PATH LD_LIBRARY_PATH=$GCC13/lib64:${LD_LIBRARY_PATH:-}
export VLLM_TUNED_CONFIG_FOLDER=${AIMO_ENVS:?set AIMO_ENVS}/moe_configs
export TMPDIR=/tmp TRITON_CACHE_DIR=$CACHE/triton TORCHINDUCTOR_CACHE_DIR=$CACHE/inductor
export FLASHINFER_WORKSPACE_BASE=/tmp/aimo_flashinfer_$(id -u) NCCL_NET_PLUGIN=none
export NCCL_HOSTID=aimo-$SLURM_JOB_ID NCCL_P2P_DISABLE=1 NCCL_SHM_DISABLE=1 NCCL_DEBUG=${NCCL_DEBUG:-WARN}
IFACE=${IFACE:-eth0.1510}
if [[ $IFACE != ib0 ]]; then export NCCL_SOCKET_IFNAME=$IFACE GLOO_SOCKET_IFNAME=$IFACE NCCL_IB_DISABLE=1; fi
IP=$(ip -4 -o addr show "$IFACE" | awk '{print $4}' | cut -d/ -f1)
B=$((20000 + SLOT * 2000))    # this node's port block
COMMON=(--node-ip-address "$IP" --temp-dir "/tmp/aimo_ray_$SLURM_JOB_ID/ray" --num-gpus "$(echo "$CUDA_VISIBLE_DEVICES" | tr ',' '\n' | grep -c .)"
        --node-manager-port $((B + 1)) --object-manager-port $((B + 2)) --runtime-env-agent-port $((B + 3))
        --dashboard-agent-grpc-port $((B + 4)) --dashboard-agent-listen-port $((B + 5)) --metrics-export-port $((B + 6))
        --min-worker-port $((B + 10)) --max-worker-port $((B + 1999)) --num-cpus 16 --block)
echo "[ray_glm_node] $(date +%H:%M:%S) $ROLE slot $SLOT job $SLURM_JOB_ID host $(hostname -s) ip $IP gpus=$CUDA_VISIBLE_DEVICES pid $$"
if [[ $ROLE == head ]]; then
  exec python -m ray.scripts.scripts start --head --port "$B" --ray-client-server-port $((B + 7)) --include-dashboard=false "${COMMON[@]}"
else
  exec python -m ray.scripts.scripts start --address "$HEAD" "${COMMON[@]}"
fi
