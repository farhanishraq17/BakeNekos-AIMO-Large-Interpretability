#!/usr/bin/env bash
# Download the ten Instruction-1 §5 checkpoints at their pinned revisions into one shared
# Hugging Face cache. The evaluated models go first (every GPU node needs them for the smoke
# test); the four giants follow one at a time, smallest first, so the 8xH200 node can start on
# the first giant while the next one is still arriving. A marker in $HF_HOME/done/ says a repo is
# complete; the runners wait on it.
set -uo pipefail
export HF_HOME=/scratch/general/vast/u1592009/aimo_hf   # forced: the login profile exports its own HF_HOME
export HF_XET_HIGH_PERFORMANCE=1
export HF_HUB_DISABLE_PROGRESS_BARS=1
HF=${HF:-/scratch/general/nfs1/u1592009/miniconda3/envs/viscurate/bin/hf}
mkdir -p "$HF_HOME/done"

get() {  # key repo revision [extra args]
  local key=$1 repo=$2 rev=$3; shift 3
  [[ -e $HF_HOME/done/$key ]] && { echo "$(date -Is) have $key"; return 0; }
  local t0=$(date +%s) try
  for try in 1 2 3 4 5; do
    echo "$(date -Is) start $key $repo@$rev (try $try)"
    if "$HF" download "$repo" --revision "$rev" --max-workers 16 "$@" >/dev/null; then
      local dir=$HF_HOME/hub/models--${repo//\//--}/snapshots/$rev
      printf '%s\t%s\t%s\t%s\t%ss\n' "$key" "$repo" "$rev" "$(du -sL --block-size=1G "$dir" | cut -f1)G" \
        "$(( $(date +%s) - t0 ))" | tee "$HF_HOME/done/$key"
      return 0
    fi
    sleep 30
  done
  echo "$(date -Is) FAILED $key" >&2; return 1
}

# evaluated models, in parallel (~120 GB)
get qwen35-4b      Qwen/Qwen3.5-4B                      851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a &
get skywork-7b     Skywork/Skywork-OR1-Math-7B          fcef970f1d10682f13c182b280146a194ed57d1e &
get olmo3-7b-think allenai/Olmo-3-7B-Think              d97e442d7cc678210054dbcc9b440894d62c89a4 &
get dsr1-qwen3-8b  deepseek-ai/DeepSeek-R1-0528-Qwen3-8B 6e8885a6ff5c1dc5201574c8fd700323f23c25fa &
get gptoss-120b    openai/gpt-oss-120b                  b5c939de8f754692c1647ca79fbf85e8c1e70f8a \
    --exclude "original/*" --exclude "metal/*" &
wait

# giants, one at a time, smallest first
get panel-qwen     Qwen/Qwen3.5-397B-A17B-FP8           ea5b4f81096f3901c91dea97f81324302495781d
get panel-deepseek deepseek-ai/DeepSeek-R1-0528         4236a6af538feda4548eca9ab308586007567f52
get panel-glm      zai-org/GLM-5.1-FP8                  f396cf805182f4ca10fa675e1a99815b3ca384db
get generator      moonshotai/Kimi-K2-Instruct-0905     ac6c49f04883bd0a0598b790693a72061c676629
echo "$(date -Is) all downloads finished"
ls -l "$HF_HOME/done"
