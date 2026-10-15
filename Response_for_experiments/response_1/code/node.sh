#!/usr/bin/env bash
# One allocation, every GPU in it: one fleet.py worker per card, restarted if it dies, until the
# programme's all_done flag appears. Launched by the use-gpu dispatcher (which exports N and
# NODE) inside the allocation's srun step; Slurm constrains the step to the job's own cards, so
# CUDA_VISIBLE_DEVICES already names exactly the devices this node may use.
set -uo pipefail
CODE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$CODE/../../.." && pwd)
ENV=${AIMO_ENV:-/scratch/general/vast/u1592009/aimo_envs/vllm030}
export PATH=$ENV/bin:$PATH AIMO_VLLM_BIN=$ENV/bin/vllm CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONUNBUFFERED=1
HOST=$(hostname -s); JOB=${SLURM_JOB_ID:-nojob}; CLUSTER=${SLURM_CLUSTER_NAME:-granite}
LOGS=$ROOT/data/fleet/logs; mkdir -p "$LOGS"

IFS=',' read -r -a TOKENS <<< "${CUDA_VISIBLE_DEVICES:-$(nvidia-smi --query-gpu=index --format=csv,noheader | paste -sd,)}"
echo "[node] $HOST job $JOB: ${#TOKENS[@]} GPU(s) ${TOKENS[*]}"

# Cards of 20-31 GB run the fleet on card pairs instead (group_node.sh): the fleet's last open model,
# DeepSeek-R1-0528-Qwen3-8B at 98k tokens, cannot start on one such card, and 23 of them idled under
# node.sh on 15 Oct. One card alone, larger cards and the giants' node keep the path below.
if [[ ${1:-} != giants ]] && (( ${#TOKENS[@]} >= 2 )); then
  minv=$(for t in "${TOKENS[@]}"; do nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits -i "$t" 2>/dev/null; done |
         awk '$1 ~ /^[0-9]+$/ {if (!n++ || $1 < m) m = $1} END {printf "%d", n ? m / 1024 : 0}')
  if (( minv >= 19 && minv < 32 )); then        # 20 GB cards report 19.99 GiB
    echo "[node] $HOST job $JOB: ${minv} GiB cards -> group_node.sh (card pairs)"
    exec bash "$CODE/group_node.sh"
  fi
fi

# Claims, in both conventions this user's other sessions read, removed on exit.
CLAIMS=()
claim() {
  local uuid; uuid=$(nvidia-smi --query-gpu=uuid --format=csv,noheader -i "$1" | tr -d ' ')
  local body="{\"claimed\": \"$(date -Is)\", \"cluster\": \"$CLUSTER\", \"job\": \"$JOB\", \"node\": \"$HOST\", \"gpu_index\": \"$1\", \"selected_gpu_uuids\": [\"$uuid\"], \"owner\": \"claude session AIMO-Interpretability (fleet worker)\", \"run\": \"$ROOT/data/fleet\", \"task\": \"aimo:evaluated-cells\", \"heartbeat\": \"$(date -Is)\"}"
  local c1=/scratch/general/nfs1/u1592009/TimeWarp/adapter_project/out/gpu_claims/aimo_${CLUSTER}_${JOB}_${HOST}_${uuid:4:8}
  local c2=/scratch/general/nfs1/u1592009/AlmostAgents/runs/claims/${JOB}_${HOST}_${uuid:4:8}
  echo "$body" > "$c1" 2>/dev/null && CLAIMS+=("$c1")
  mkdir -p "$c2" 2>/dev/null && echo "$body" > "$c2/owner.json" && CLAIMS+=("$c2")
}

declare -A PIDS=()
cleanup() {
  for p in "${PIDS[@]}"; do kill -TERM -- "-$p" 2>/dev/null; done
  sleep 20
  for p in "${PIDS[@]}"; do kill -KILL -- "-$p" 2>/dev/null; done
  rm -rf "${CLAIMS[@]}"
  echo "[node] $HOST job $JOB: released ${#CLAIMS[@]} claims"
}
trap cleanup EXIT
trap 'exit 143' INT TERM

start() {  # slot index
  local i=$1 tok=${TOKENS[$1]} vram
  vram=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits -i "$tok" | awk '{printf "%d", $1/1024}')
  CUDA_VISIBLE_DEVICES=$tok setsid "$ENV/bin/python" "$CODE/fleet.py" worker --slot "g$i" --vram "$vram" \
    >> "$LOGS/$HOST-$JOB-g$i.worker.log" 2>&1 &
  PIDS[$i]=$!
  echo "[node] slot g$i -> GPU $tok (${vram} GiB), pid ${PIDS[$i]}"
}

for i in "${!TOKENS[@]}"; do claim "${TOKENS[$i]}"; done
if [[ ${1:-} == giants ]]; then
  # the 8xH200 node: generator and panel first (giants.py), the evaluated cells after
  setsid "$ENV/bin/python" "$CODE/giants.py" >> "$LOGS/$HOST-$JOB-giants.log" 2>&1 &
  PIDS[giants]=$!
  wait "${PIDS[giants]}"; rc=$?
  unset 'PIDS[giants]'
  (( rc == 0 )) || { echo "[node] giants.py failed rc=$rc, see $LOGS/$HOST-$JOB-giants.log"; exit "$rc"; }
fi
for i in "${!TOKENS[@]}"; do start "$i"; done
while :; do
  sleep 60
  [[ -e $ROOT/data/fleet/flags/all_done ]] && { wait; exit 0; }
  for i in "${!TOKENS[@]}"; do
    if ! kill -0 "${PIDS[$i]}" 2>/dev/null; then
      wait "${PIDS[$i]}"; echo "[node] $(date +%H:%M) slot g$i exited rc=$? -- restarting"
      sleep 30; start "$i"
    fi
  done
done
