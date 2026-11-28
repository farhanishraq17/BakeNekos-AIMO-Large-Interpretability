#!/usr/bin/env bash
# node.sh for an allocation of small cards: one fleet worker per GROUP cards (default 2), each serving
# over its whole group (group_worker.py), restarted if it dies, until the programme's all_done flag.
# A leftover card joins the last group (three cards: pipeline-parallel); a one-card allocation gets
# one ordinary worker. For 24 GB cards, where DeepSeek-R1-0528-Qwen3-8B's 98k-token limit does not
# fit one card (15 Oct). Run inside the allocation's srun step, like node.sh, whose claims and
# cleanup this copies; worker slots are p<i>, so names never collide with node.sh's g<i>.
# Claims sit at node.sh's paths (what other sessions read) and are rewritten every minute, so a
# node.sh that dies late in the same job cannot leave the cards unclaimed (it did, 15 Oct 03:2x).
set -uo pipefail
CODE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$CODE/../../.." && pwd)
ENV=${AIMO_ENV:-/scratch/general/vast/u1592009/aimo_envs/vllm030}
GROUP=${GROUP:-2}
export PATH=$ENV/bin:$PATH AIMO_VLLM_BIN=$ENV/bin/vllm CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONUNBUFFERED=1
HOST=$(hostname -s); JOB=${SLURM_JOB_ID:-nojob}; CLUSTER=${SLURM_CLUSTER_NAME:-granite}
LOGS=$ROOT/data/fleet/logs; mkdir -p "$LOGS"

IFS=',' read -r -a TOKENS <<< "${CUDA_VISIBLE_DEVICES:-$(nvidia-smi --query-gpu=index --format=csv,noheader | paste -sd,)}"
GROUPS_=()
for (( i = 0; i < ${#TOKENS[@]}; i += GROUP )); do
  GROUPS_+=("$(IFS=,; echo "${TOKENS[*]:i:GROUP}")")
done
n=${#GROUPS_[@]}
if (( n > 1 )) && (( $(tr ',' '\n' <<< "${GROUPS_[n-1]}" | wc -l) < GROUP )); then
  GROUPS_[n-2]+=",${GROUPS_[n-1]}"; unset "GROUPS_[n-1]"
fi
echo "[group-node] $HOST job $JOB: ${#TOKENS[@]} GPU(s) ${TOKENS[*]} -> groups ${GROUPS_[*]}"

CLAIMS=()
SINCE=$(date -Is)
declare -A UUID=()
claim() {  # card index; (re)writes both claim files, keeping the first claim time
  local uuid=${UUID[$1]:-}
  [[ -n $uuid ]] || { uuid=$(nvidia-smi --query-gpu=uuid --format=csv,noheader -i "$1" | tr -d ' '); UUID[$1]=$uuid; }
  local body="{\"claimed\": \"$SINCE\", \"cluster\": \"$CLUSTER\", \"job\": \"$JOB\", \"node\": \"$HOST\", \"gpu_index\": \"$1\", \"selected_gpu_uuids\": [\"$uuid\"], \"owner\": \"claude session AIMO-Interpretability (fleet group worker)\", \"run\": \"$ROOT/data/fleet\", \"task\": \"aimo:evaluated-cells\", \"heartbeat\": \"$(date -Is)\"}"
  local c1=/scratch/general/nfs1/u1592009/TimeWarp/adapter_project/out/gpu_claims/aimo_${CLUSTER}_${JOB}_${HOST}_${uuid:4:8}
  local c2=/scratch/general/nfs1/u1592009/AlmostAgents/runs/claims/${JOB}_${HOST}_${uuid:4:8}
  echo "$body" > "$c1.tmp" 2>/dev/null && mv -f "$c1.tmp" "$c1" && CLAIMS+=("$c1")
  mkdir -p "$c2" 2>/dev/null && echo "$body" > "$c2/owner.json.tmp" && mv -f "$c2/owner.json.tmp" "$c2/owner.json" && CLAIMS+=("$c2")
}

declare -A PIDS=()
cleanup() {
  # claims first: Slurm may SIGKILL the step during the 20 s below, and a stale claim misleads too
  rm -rf "${CLAIMS[@]}"
  for p in "${PIDS[@]}"; do kill -TERM -- "-$p" 2>/dev/null; done
  sleep 20
  for p in "${PIDS[@]}"; do kill -KILL -- "-$p" 2>/dev/null; done
  echo "[group-node] $HOST job $JOB: released ${#CLAIMS[@]} claims"
}
trap cleanup EXIT
trap 'exit 143' INT TERM

start() {  # group index
  local i=$1 devs=${GROUPS_[$1]} first vram
  first=${devs%%,*}
  vram=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits -i "$first" | awk '{printf "%d", $1/1024}')
  CUDA_VISIBLE_DEVICES=$devs setsid "$ENV/bin/python" "$CODE/group_worker.py" worker --slot "p$i" --vram "$vram" \
    >> "$LOGS/$HOST-$JOB-p$i.worker.log" 2>&1 &
  PIDS[$i]=$!
  echo "[group-node] slot p$i -> GPUs $devs (${vram} GiB each), pid ${PIDS[$i]}"
}

for t in "${TOKENS[@]}"; do claim "$t"; done
for i in "${!GROUPS_[@]}"; do start "$i"; done
while :; do
  sleep 60 & wait $!          # a TERM is handled at once, not after the sleep
  CLAIMS=(); for t in "${TOKENS[@]}"; do claim "$t"; done
  [[ -e $ROOT/data/fleet/flags/all_done ]] && { wait; exit 0; }
  for i in "${!GROUPS_[@]}"; do
    if ! kill -0 "${PIDS[$i]}" 2>/dev/null; then
      wait "${PIDS[$i]}"; echo "[group-node] $(date +%H:%M) slot p$i exited rc=$? -- restarting"
      sleep 30; start "$i"
    fi
  done
done
