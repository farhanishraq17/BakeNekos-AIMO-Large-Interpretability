#!/usr/bin/env bash
# Wait for a GPU event worth acting on, print it, and exit, so whoever started this wakes up:
#   IDLE  an allocation has cards with no resident process in IDLE_CHECKS straight snapshots, and
#         either no AIMO dispatcher task runs on it or it is the giants' node
#   FORBIDDEN  a job of ours runs on, or asks for, a node in data/fleet/node_exclude.txt (grn023's
#         A800s are left for lab mates, user 13 Oct 16:26); checked at start and every poll
#   OUT   grn030 (or another KEEP_JOBS allocation) is gone. Any other allocation that leaves while
#         holding fleet units only gets a line in data/fleet/observations.md: its units go back to
#         the fleet by themselves once their leases go stale, and the responses need the line (the
#         requests in flight there are drawn again)
#   NEW   (opt-in) a new allocation whose GPU name matches NEW_EVENT_RE, e.g. 'A100.*80|H100|H200' while
#         the runner waits for big cards to rebuild a multi-job Ray pipeline (notch366, 16 Oct)
#   BIGBAR (opt-in, BIG_BAR=N) N or more big cards (BIG_RE) sit on one cluster in jobs with at least
#         BIG_MIN_LEFT seconds left, outside KEEP_JOBS / dispatch_exclude.txt and not under a preemptible
#         class QOS: enough for the runner to rebuild a multi-job Ray pipeline (Qwen). Or ONE job holds
#         BIG_ONEJOB_N cards matching BIG_ONEJOB_RE (8 RTX PRO 6000 on one node: a DeepSeek "rtx" node;
#         split over two nodes it ran at a third of the speed, 16 Oct). A set already reported is passed
#         back in BIG_BAR_ACK (job ids, comma-separated, any number of sets) so it does not wake twice
# Other new allocations are logged but do not end the wait.
# Reads the same cache ./gpu_top.sh draws (TimeWarp/.gpu_state.tsv, kept fresh by the gpu-watchers
# collector; refreshed here through gpu_top.sh --once when older than 3 min). A card counts as busy
# when a CUDA context is resident, so a vLLM server loading or between requests is not idle.
# Idle that is expected can be silenced per job in data/fleet/watch_ignore.tsv:
#   <jobid> <TAB> <until, epoch seconds> <TAB> <reason>
#
#   gpu_watch.sh            POLL=120 IDLE_CHECKS=5
set -uo pipefail
TW=/scratch/general/nfs1/u1592009/TimeWarp
CACHE=$TW/.gpu_state.tsv
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
IGNORE=$ROOT/data/fleet/watch_ignore.tsv
NODE_EXCLUDE=$ROOT/data/fleet/node_exclude.txt
POLL=${POLL:-120}
IDLE_CHECKS=${IDLE_CHECKS:-5}
GIANTS_JOB=${GIANTS_JOB:-2063860}   # grn030: idle there is always news
KEEP_JOBS=${KEEP_JOBS:-"2063860 2153134"}   # grn030, grn074: losing them is always news
NEW_EVENT_RE=${NEW_EVENT_RE:-}   # empty: no new allocation ends the wait
BIG_BAR=${BIG_BAR:-0}
BIG_RE=${BIG_RE:-'^(A100 80GB PCIe|A100-SXM4-80GB|H100.*|H200( NVL)?)$'}
BIG_ONEJOB_RE=${BIG_ONEJOB_RE:-'^RTX PRO 6000'}
BIG_ONEJOB_N=${BIG_ONEJOB_N:-8}
BIG_MIN_LEFT=${BIG_MIN_LEFT:-21600}
# granite's student QOS is preempted by the class QOS: grn073's head of the second Ray Qwen node went
# that way 85 min after it started (15 Oct 19:05)
BIG_SKIP_QOS_RE=${BIG_SKIP_QOS_RE:-'^(soc|coe)-gpu-students-grn$'}
BIG_BAR_ACK=${BIG_BAR_ACK:-}

snapshot() {   # jobid node ngpu busy gpuname timeleft, one line per allocation
  local age=$(( $(date +%s) - $(stat -c %Y "$CACHE" 2>/dev/null || echo 0) ))
  (( age > 180 )) && (cd "$TW" && ./gpu_top.sh --once >/dev/null 2>&1)
  awk -F'\t' 'NF>=13 && $13 != "" {print $13, $2, $3+0, $6+0, $5, $4}' OFS='\t' "$CACHE"
}
placed() {     # jobs running a task of an AIMO dispatcher (placed/ entry without a status/ rc)
  for d in "$ROOT"/data/fleet/dispatch*/; do
    for f in "$d"placed/T*; do [[ -e $f ]] || continue
      id=$(basename "$f"); [[ -e ${d}status/$id.rc ]] || cut -f2 "$f"; done; done | sort -u
}
forbidden() {  # our jobs (any state) placed on or requesting an excluded node: "jobid name node reqnodes state"
  local nx; nx=$(grep -o '^[a-z0-9]*' "$NODE_EXCLUDE" 2>/dev/null | grep . | paste -sd'|'); [[ -n $nx ]] || return 0
  squeue -h -M granite,notchpeak -u "$USER" -t PD,R,CF -o '%i|%j|%N|%n|%T' 2>/dev/null |
    awk -F'|' -v x="(^|,)(${nx})(,|$)" 'NF>=5 && ($3 ~ x || $4 ~ x) {print $1, $2, $3, $4, $5}'
}
secs() {       # Slurm time left (d-hh:mm:ss, hh:mm:ss, mm:ss) -> seconds
  # the cache shows INVALID (or UNLIMITED, or nothing) for some rows: count those as no time left
  [[ $1 =~ ^([0-9]+-)?[0-9]+(:[0-9]+){0,2}$ ]] || { echo 0; return; }
  local t=$1 d=0 h=0 m=0 s=0 x
  [[ $t == *-* ]] && { d=${t%%-*}; t=${t#*-}; }
  IFS=: read -ra x <<< "$t"
  case ${#x[@]} in 3) h=${x[0]}; m=${x[1]}; s=${x[2]};; 2) m=${x[0]}; s=${x[1]};; *) s=${x[0]:-0};; esac
  echo $(( 10#$d * 86400 + 10#$h * 3600 + 10#$m * 60 + 10#${s:-0} ))
}
bigbar() {     # "cluster cards ids" for each cluster whose free big cards reach BIG_BAR
  local snap=$1 skip qos j node n busy name left cl
  skip=" $KEEP_JOBS $(grep -o '^[0-9]*' "$ROOT/data/fleet/dispatch_exclude.txt" 2>/dev/null | paste -sd' ') "
  qos=$(squeue -h -M granite,notchpeak -u "$USER" -t R -o '%i %q' 2>/dev/null)
  declare -A cards=() ids=()
  while IFS=$'\t' read -r j node n busy name left; do
    [[ $skip == *" $j "* ]] && continue
    (( $(secs "$left") >= BIG_MIN_LEFT )) || continue
    # a whole-node RTX PRO 6000 job is reported on its own, whatever its QOS: the runner judges the risk
    if [[ $name =~ $BIG_ONEJOB_RE ]] && (( n >= BIG_ONEJOB_N )); then echo "${node}-onejob $n $j"; continue; fi
    [[ $name =~ $BIG_RE ]] || continue
    [[ $(awk -v j="$j" '$1==j {print $2}' <<< "$qos") =~ $BIG_SKIP_QOS_RE ]] && continue
    cl=granite; [[ $node == notch* ]] && cl=notchpeak
    cards[$cl]=$(( ${cards[$cl]:-0} + n )); ids[$cl]+="${ids[$cl]:+,}$j"
  done <<< "$snap"
  for cl in "${!cards[@]}"; do
    (( cards[$cl] >= BIG_BAR )) && echo "$cl ${cards[$cl]} ${ids[$cl]}"
  done
}
ignored() {    # jobid -> 0 if idle on it is silenced now
  [[ -s $IGNORE ]] && awk -F'\t' -v j="$1" -v t="$(date +%s)" '$1==j && $2+0>t {f=1} END {exit !f}' "$IGNORE"
}

declare -A known=() streak=() where=()
while IFS=$'\t' read -r j node n _ name _; do known[$j]=1; where[$j]="$node, ${n}x $name"; done < <(snapshot)
echo "$(date '+%m-%d %H:%M') watching ${#known[@]} allocations"
bad=$(forbidden)
[[ -n $bad ]] && { echo "$(date '+%m-%d %H:%M') GPU events:"; printf 'FORBIDDEN  on a node left for others (node_exclude.txt): %s\n' "$bad"; exit 0; }
while :; do
  sleep "$POLL"
  snap=$(snapshot)
  [[ -n $snap ]] || continue                 # unreadable cache: try again next time
  declare -A now=() ours=()
  # a card idle under a running fleet worker only means no claimable work, which the fleet itself
  # reports; idle is news when no AIMO worker runs there, or on the giants' node
  while read -r j; do [[ -n $j ]] && ours[$j]=1; done < <(placed)
  events=""
  if (( BIG_BAR > 0 )); then
    while read -r cl nc set; do
      [[ -n $cl ]] || continue
      # news only if the set holds a job not yet reported (BIG_BAR_ACK may list several sets)
      fresh=0; for x in ${set//,/ }; do [[ ",$BIG_BAR_ACK," == *",$x,"* ]] || fresh=1; done
      (( fresh )) || continue
      events+="BIGBAR $cl: $nc big cards with >= $(( BIG_MIN_LEFT / 3600 )) h left in jobs $set"$'\n'
    done < <(bigbar "$snap")
  fi
  bad=$(forbidden)
  [[ -n $bad ]] && events+=$(printf 'FORBIDDEN  on a node left for others (node_exclude.txt): %s\n' "$bad")$'\n'
  while IFS=$'\t' read -r j node n busy name left; do
    now[$j]=1; where[$j]="$node, ${n}x $name"
    # a new allocation is only logged: the catch-all dispatcher takes it, and if nothing does,
    # it shows up as IDLE a few minutes later
    if [[ -z ${known[$j]:-} ]]; then
      echo "$(date '+%m-%d %H:%M') NEW job $j $node ${n}x $name, $left left"
      [[ -n $NEW_EVENT_RE && $name =~ $NEW_EVENT_RE ]] && events+="NEW   job $j $node: ${n}x $name, $left left"$'\n'
    fi
    # the giants' node keeps one card (the throttled GPU 2) for a fleet worker that is often idle
    # for lack of work; only more idle cards than that mean a giant is down
    slack=0; [[ $j == "$GIANTS_JOB" ]] && slack=1
    if (( busy < n - slack )) && ! ignored "$j" && { [[ -z ${ours[$j]:-} ]] || [[ $j == "$GIANTS_JOB" ]]; }; then
      streak[$j]=$(( ${streak[$j]:-0} + 1 ))
      (( streak[$j] == IDLE_CHECKS )) && events+="IDLE  job $j $node: $(( n - busy )) of $n x $name idle for $(( IDLE_CHECKS * POLL / 60 )) min, $left left"$'\n'
    else
      streak[$j]=0
    fi
  done <<< "$snap"
  for j in "${!known[@]}"; do
    [[ -n ${now[$j]:-} ]] && continue
    # a lost allocation matters if it held fleet units (their leases are orphaned until stale) or is
    # one of the long-lived nodes; an idle one recycled by the GPU watcher is only logged
    held=$(grep -l -- "-$j-" "$ROOT"/data/fleet/leases/*/owner 2>/dev/null | xargs -r -n1 dirname | xargs -r -n1 basename | paste -sd' ')
    # a helper's in-flight requests are drawn again too once its slot goes stale (the 24 GB pair
    # workers mostly help, 15 Oct), so a job that only helped needs the line as much
    helped=$(grep -l -- "-$j-" "$ROOT"/data/fleet/help/*/h*/owner 2>/dev/null | xargs -r -n1 dirname | xargs -r -n1 dirname | xargs -r -n1 basename | sort -u | paste -sd' ')
    if [[ " $KEEP_JOBS " == *" $j "* ]]; then
      events+="OUT   job $j is gone${held:+; it held: $held}${helped:+; it helped: $helped}"$'\n'
    elif [[ -n $held || -n $helped ]]; then
      echo "- $(date '+%Y-%m-%d %H:%M') ${where[$j]:-?} (job $j) gone while holding ${held:-no unit}${helped:+ and helping $helped}; in-flight requests re-drawn after the leases and helper slots go stale (logged by gpu_watch.sh). Record in the response of that phase." >> "$ROOT/data/fleet/observations.md"
      echo "$(date '+%m-%d %H:%M') OUT job $j (${where[$j]:-?}) is gone; it held: ${held:-no unit}${helped:+; helped: $helped} (logged to observations.md)"
    else
      echo "$(date '+%m-%d %H:%M') OUT job $j is gone (held no unit)"
    fi
  done
  if [[ -n $events ]]; then
    echo "$(date '+%m-%d %H:%M') GPU events:"
    printf '%s' "$events"
    echo "--- allocations now (job node gpus busy name left):"
    printf '%s\n' "$snap"
    exit 0
  fi
  known=(); for j in "${!now[@]}"; do known[$j]=1; done
  unset now ours
done
