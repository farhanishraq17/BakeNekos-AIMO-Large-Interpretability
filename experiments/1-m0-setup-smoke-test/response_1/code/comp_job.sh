#!/usr/bin/env bash
# Instructions 5 and 6 in the evaluation container's conditions, without Docker: these GPU nodes
# have no NVIDIA container runtime, so the image is replicated as a venv with
# Dockerfile.competition's exact pins (torch 2.12.1+cu132, transformers 5.13.0, ...), and the
# container's isolation as an unprivileged user+mount+network namespace: no network, the
# Hugging Face cache bind-mounted read-only, HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1.
# The GPUs are the ones in CUDA_VISIBLE_DEVICES (the audit runs on a one-card allocation).
#
#   comp_job.sh features <model-key>     Instruction 5: smoke (--limit 3), then the full run
#   comp_job.sh audit                    Instruction 6: run1, run2, then M11a through run_local.py
set -uo pipefail
CODE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$CODE/../../.." && pwd)
PY=${AIMO_COMP_PY:-/scratch/general/vast/u1592009/aimo_envs/competition/bin/python}
HFC=${AIMO_HF_HOME:-/scratch/general/vast/u1592009/aimo_hf}
GS=${AIMO_GETTING_STARTED:-/scratch/general/vast/u1592009/getting-started}
export HF_HOME=$HFC HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false PYTHONUNBUFFERED=1

offline() {  # run "$@" with no network and a read-only model cache
  # bash -c 'script' $0 $1 ...: $0 = cache, $1 = repository, the command from $2 on
  unshare -rmn bash -c 'mount --bind "$0" "$0" && mount -o remount,bind,ro "$0" && cd "$1" && shift && exec "$@"' \
    "$HFC" "$ROOT" "$@"
}
export -f offline; export HFC ROOT PY

case ${1:?features|audit} in
features)
  key=${2:?model key}
  echo "[comp] $(date -Is) features $key on GPUs $CUDA_VISIBLE_DEVICES"
  if [[ $key == gptoss-120b ]]; then
    # The image has no `kernels` package, so gpt-oss dequantizes to ~218 GiB of bf16 over several
    # cards. The first attempt (11 Oct 19:30, grn075) died with a CUDA illegal memory access while
    # transformers' 4 loader threads copied weights to 4 cards at once; loading on the main thread
    # gives the same weights, dtype and placement. P2P and driver go on record for the response.
    export HF_DEACTIVATE_ASYNC_LOAD=1
    # Both attempts still died, at the first layer off cuda:0: torch 2.12.1's ldexp has no device
    # guard (patches/ldexp_guard/sitecustomize.py). Deviation approved 12 Oct: the guard wraps ldexp
    # for this run only; the audit and every other model run the pinned image untouched.
    export PYTHONPATH=$CODE/patches/ldexp_guard${PYTHONPATH:+:$PYTHONPATH}
    echo "[comp] deviation: torch.ldexp device guard via $CODE/patches/ldexp_guard/sitecustomize.py"
    nvidia-smi --query-gpu=index,name,driver_version,pci.bus_id --format=csv,noheader
    nvidia-smi topo -m
    "$PY" -c "import torch; n = torch.cuda.device_count(); print('p2p', [[int(torch.cuda.can_device_access_peer(i, j)) if i != j else 1 for j in range(n)] for i in range(n)])"
  fi
  offline "$PY" jobs/forward.py features --model-key "$key" --offline --limit 3 --out-dir data/features-smoke || exit $?
  offline "$PY" jobs/forward.py features --model-key "$key" --offline --out-dir data/features
  ;;
audit)
  out=$ROOT/data/audit; mkdir -p "$out"
  offline "$PY" -c "import torch; print(torch.cuda.device_count(), torch.cuda.get_device_name(0))" | tee "$out/device.txt"
  offline "$PY" -c "import urllib.request as u; u.urlopen('https://huggingface.co', timeout=5)" >/dev/null 2>&1 \
    && echo "network: ON (unexpected)" | tee -a "$out/device.txt" || echo "network: off" | tee -a "$out/device.txt"
  for run in run1 run2; do
    echo "[comp] $(date -Is) audit $run"
    # gpt-oss dequantizes to ~240 GB bf16 here (the image has no `kernels` package); on one 96 GB
    # card it either spills to CPU, where k=4 sampling would take days, or is OOM-killed, and
    # forward.py writes its report only at the end. So the full command gets 3 hours; if it does
    # not finish, the run is split so no model's timings are lost, and the split is recorded.
    if timeout 3h bash -c 'offline "$PY" jobs/forward.py audit --offline --out "data/audit/$0.json"' "$run" \
        > "$out/$run.console.log" 2>&1; then
      echo "full" > "$out/$run.mode"
    else
      echo "full command failed rc=$? -- split run" | tee "$out/$run.mode"
      offline "$PY" jobs/forward.py audit --offline --models qwen35-4b,skywork-7b,olmo3-7b-think,dsr1-qwen3-8b \
        --out "data/audit/${run}_small.json" >> "$out/$run.console.log" 2>&1
      timeout 2h bash -c 'offline "$PY" jobs/forward.py audit --offline --models gptoss-120b --skip-sampling --out "data/audit/$0_gptoss_nosampling.json"' "$run" \
        >> "$out/$run.console.log" 2>&1; echo "gptoss --skip-sampling rc=$?" >> "$out/$run.mode"
    fi
  done
  echo "[comp] $(date -Is) M11a through run_local.py"
  ( cd "$GS" && unshare -rmn bash -c 'mount --bind "$0" "$0" && mount -o remount,bind,ro "$0" && exec "$@"' "$HFC" \
      /usr/bin/time -v "$PY" scripts/run_local.py "$ROOT/dist/solution-m11a-constant-gptoss-main.zip" \
      --input-dir data/val-sample/input --reference-dir data/val-sample/reference ) > "$out/run_local.log" 2>&1
  echo "run_local rc=$?" >> "$out/run_local.log"
  ;;
esac
