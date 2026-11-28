#!/usr/bin/env bash
# Wait for a GPU event worth acting on, print it, and exit, so whoever started this wakes up:
#   IDLE  an allocation has cards with no resident process in IDLE_CHECKS straight snapshots, and
#         either no AIMO dispatcher task runs on it or it is the giants' node
#   FORBIDDEN  a job of ours runs on, or asks for, a node in data/fleet/node_exclude.txt (grn023's
#         A800s are left for lab mates, user 13 Oct 16:26); checked at start and every poll
#   UP    a KEEP_JOBS allocation starts (a holder queued for a giant, 18 Oct: whoever launches the
#         giant there needs to know)
#   OUT   grn030 (or another KEEP_JOBS allocation) is gone, or any allocation that held a giants step
#         lease is. Any other allocation that leaves while holding fleet units only gets a line in
#         data/fleet/observations.md: its units go back to the fleet by themselves once their leases
#         go stale, and the responses need the line (the requests in flight there are drawn again).
#         A lease or helper slot counts as the lost job's only if its heartbeat is no older than the
#         job's current start (see owned), and each claim is logged once, however many watchers run
#   NEW   (opt-in) a new allocation whose GPU name matches NEW_EVENT_RE, e.g. 'A100.*80|H100|H200' while
#         the runner waits for big cards to rebuild a multi-job Ray pipeline (notch366, 16 Oct)
#   BIGBAR (opt-in, BIG_BAR=N) N or more big cards (BIG_RE) sit on one cluster in jobs with at least
#         BIG_MIN_LEFT seconds left, outside KEEP_JOBS / dispatch_exclude.txt and not under a preemptible
#         class QOS: enough for the runner to rebuild a multi-job Ray pipeline (Qwen). Or ONE job holds
#         BIG_ONEJOB_N cards matching BIG_ONEJOB_RE (8 RTX PRO 6000 on one node: a DeepSeek "rtx" node;
#         split over two nodes it ran at a third of the speed, 16 Oct). Jobs already reported are passed
#         back in BIG_BAR_ACK (job ids, comma-separated, any number of sets); a cluster wakes only when
#         its cards in jobs NOT in BIG_BAR_ACK reach BIG_BAR on their own, so short holders joining a
#         reported set do not wake it again (17 Oct: 7 -> 9 -> 11 cards within 2 h), while a new set
#         that replaces a reported one does
# Other new allocations are logged but do not end the wait. KEEP_JOBS is the env list plus the ids in
# data/fleet/keep_jobs.txt (one per line, first field; re-read every poll, so a session that places a
# giant adds its job there instead of restarting the watcher).
# Reads the same cache ./gpu_top.sh draws (TimeWarp/.gpu_state.tsv, kept fresh by the gpu-watchers
# collector; refreshed here through gpu_top.sh --once when older than 3 min). A card counts as busy
# when a CUDA context is resident, so a vLLM server loading or between requests is not idle.
# Idle that is expected can be silenced per job in data/fleet/watch_ignore.tsv:
#   <jobid> <TAB> <until, epoch seconds> <TAB> <reason>
#
#   gpu_watch.sh            POLL=120 IDLE_CHECKS=5
set -uo pipefail
TW=/scratch/general/nfs1/u1592009/TimeWarp
CACHE=${GPU_STATE:-$TW/.gpu_state.tsv}   # GPU_STATE: a test cache (test_gpu_watch.sh)
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
IGNORE=$ROOT/data/fleet/watch_ignore.tsv
NODE_EXCLUDE=$ROOT/data/fleet/node_exclude.txt
OBS=$ROOT/data/fleet/observations.md
REPORTED=$ROOT/data/fleet/watch_reported.tsv   # claims already logged: epoch, job, claim key
LOCKF=$ROOT/data/fleet/.observations.lock
POLL=${POLL:-120}
IDLE_CHECKS=${IDLE_CHECKS:-5}
GIANTS_JOB=${GIANTS_JOB:-2063860}   # grn030: idle there is always news
KEEP_JOBS=${KEEP_JOBS:-"2063860 2153134"}   # grn030, grn074: losing them is always news
KEEP_FILE=$ROOT/data/fleet/keep_jobs.txt
LEASE_STALE_S=${LEASE_STALE_S:-1200}       # fleet.STALE_LEASE_S
GIANTS_STALE_S=${GIANTS_STALE_S:-1800}     # giants.LEASE_STALE_S
DETECT_SLACK_S=${DETECT_SLACK_S:-900}      # how late after its last sighting a loss may still be noticed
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
bigbar() {     # "cluster cards fresh-cards ids" for each cluster whose cards outside BIG_BAR_ACK reach BIG_BAR
  local snap=$1 skip qos j node n busy name left cl new
  skip=" $keep $(grep -o '^[0-9]*' "$ROOT/data/fleet/dispatch_exclude.txt" 2>/dev/null | paste -sd' ') "
  qos=$(squeue -h -M granite,notchpeak -u "$USER" -t R -o '%i %q' 2>/dev/null)
  declare -A cards=() fresh=() ids=()
  while IFS=$'\t' read -r j node n busy name left; do
    [[ $skip == *" $j "* ]] && continue
    (( $(secs "$left") >= BIG_MIN_LEFT )) || continue
    new=1; [[ ",$BIG_BAR_ACK," == *",$j,"* ]] && new=0
    # a whole-node RTX PRO 6000 job is reported on its own, whatever its QOS: the runner judges the risk
    if [[ $name =~ $BIG_ONEJOB_RE ]] && (( n >= BIG_ONEJOB_N )); then
      (( new )) && echo "${node}-onejob $n $n $j"; continue; fi
    [[ $name =~ $BIG_RE ]] || continue
    [[ $(awk -v j="$j" '$1==j {print $2}' <<< "$qos") =~ $BIG_SKIP_QOS_RE ]] && continue
    cl=granite; [[ $node == notch* ]] && cl=notchpeak
    cards[$cl]=$(( ${cards[$cl]:-0} + n )); ids[$cl]+="${ids[$cl]:+,}$j"
    (( new )) && fresh[$cl]=$(( ${fresh[$cl]:-0} + n ))
  done <<< "$snap"
  for cl in "${!cards[@]}"; do
    (( ${fresh[$cl]:-0} >= BIG_BAR )) && echo "$cl ${cards[$cl]} ${fresh[$cl]} ${ids[$cl]}"
  done
}
keep_list() {  # " id id ... ": KEEP_JOBS and data/fleet/keep_jobs.txt
  echo " $KEEP_JOBS $(grep -o '^[0-9][0-9]*' "$KEEP_FILE" 2>/dev/null | paste -sd' ') "
}
ignored() {    # jobid -> 0 if idle on it is silenced now
  [[ -s $IGNORE ]] && awk -F'\t' -v j="$1" -v t="$(date +%s)" '$1==j && $2+0>t {f=1} END {exit !f}' "$IGNORE"
}
starts() {     # running job -> epoch of its current start: "jobid epoch" lines
  # TimeWarp requeues a holder under the SAME job id, and a requeued run starts afresh: its start
  # tells this run's claims (heartbeat at or after it) from an earlier run's dead ones
  squeue -h -M granite,notchpeak -u "$USER" -t R -o '%i %S' 2>/dev/null | while read -r j s; do
    [[ $j =~ ^[0-9]+$ && $s =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T ]] && echo "$j $(date -d "$s" +%s 2>/dev/null || echo 0)"
  done
}
owned() {      # jobid since until floor owner-files... -> the lease or helper-slot dirs that run held
  # Not a name match alone: the skipped pool units keep their dead leases for good, and requeued jobs
  # were blamed for leases dead since 13 Oct (notch474 15864180 on 16 Oct 10:12 and 17 Oct 18:11).
  # Not "live now" either (fleet.holder's rule): a loss noticed late, through a stalled collector or
  # a squeue outage, would lose its line. A claim is the run's if its heartbeat (hb's mtime, else the
  # dir's, as fleet.holder reads it) falls in the run (since <= hb < until) and the claim was live by
  # its own stale rule, give or take DETECT_SLACK_S, when the run was last seen (hb >= floor): a lease
  # that died hours before its job ended (pv-rec6-qwen on notch366, 16 Oct) is not the job's loss
  local j=$1 since=$2 until=$3 floor=$4 f d t; shift 4
  for f in "$@"; do
    [[ -e $f ]] && grep -q -- "-$j-" "$f" 2>/dev/null || continue
    d=${f%/owner}
    t=$(stat -c %Y "$d/hb" 2>/dev/null || stat -c %Y "$d" 2>/dev/null || echo 0)
    (( t >= since && t < until && t >= floor )) && echo "$d"
  done
}
claim_key() {  # lease or slot dir -> what identifies that claim: its token (fleet.claim_dir), else owner + time
  local d=$1 k
  k=$(head -c 300 "$d/token" 2>/dev/null | tr -d '\t\n')
  [[ -n $k ]] || k="$d|$(cat "$d/owner" 2>/dev/null)|$(stat -c %Y "$d/owner" 2>/dev/null)"
  printf '%s' "$k"
}
log_claims() { # jobid where held-dirs helped-dirs -> one observations.md line for claims not yet logged
  local j=$1 where=$2 d k held="" helped="" keys=""
  for d in $3; do k=$(claim_key "$d")
    grep -qxF -- "$k" <(cut -f3 "$REPORTED" 2>/dev/null) && continue
    held+="${held:+ }$(basename "$d")"; keys+="$(date +%s)"$'\t'"$j"$'\t'"$k"$'\n'; done
  for d in $4; do k=$(claim_key "$d")
    grep -qxF -- "$k" <(cut -f3 "$REPORTED" 2>/dev/null) && continue
    helped+="${helped:+ }$(basename "$(dirname "$d")")"; keys+="$(date +%s)"$'\t'"$j"$'\t'"$k"$'\n'; done
  helped=$(tr ' ' '\n' <<< "$helped" | sort -u | paste -sd' ')
  if [[ -z $held && -z $helped ]]; then
    echo "$(date '+%m-%d %H:%M') OUT job $j ($where) is gone; its claims were logged already (another watcher)"
    return 0
  fi
  echo "- $(date '+%Y-%m-%d %H:%M') $where (job $j) gone while holding ${held:-no unit}${helped:+ and helping $helped}; in-flight requests re-drawn after the leases and helper slots go stale (logged by gpu_watch.sh). Record in the response of that phase." >> "$OBS"
  printf '%s' "$keys" >> "$REPORTED"
  echo "$(date '+%m-%d %H:%M') OUT job $j ($where) is gone; it held: ${held:-no unit}${helped:+; helped: $helped} (logged to observations.md)"
  return 0
}
log_loss() {   # every watcher running sees the same loss in the same cache, and two at once (the
  # runner's and the GPU watching session's, 13-18 Oct) wrote each loss twice: check-and-append under
  # a lock, keyed on the claims rather than the text (the GPU name reads UNREACHABLE in some samples).
  # If the lock file cannot be opened, log anyway: a second copy is better than no line. (`||`, not
  # `if !`: bash 4.4 does not negate the status of a compound command whose redirection failed)
  ( flock -w 30 9; log_claims "$@" ) 9>>"$LOCKF" || log_claims "$@"
}
lost_run() {   # jobid since until ref how -> the event or observations.md line for a run that ended
  local j=$1 since=$2 until=$3 ref=$4 how=$5 heldd helpd steps held helped
  heldd=$(owned "$j" "$since" "$until" $(( ref - LEASE_STALE_S - DETECT_SLACK_S )) "$ROOT"/data/fleet/leases/*/owner)
  # a helper's in-flight requests are drawn again too once its slot goes stale (the 24 GB pair
  # workers mostly help, 15 Oct), so a job that only helped needs the line as much
  helpd=$(owned "$j" "$since" "$until" $(( ref - LEASE_STALE_S - DETECT_SLACK_S )) "$ROOT"/data/fleet/help/*/h*/owner)
  # a giants step lease (giants/<step>.lease) means a giant node went down: the runner's to handle
  steps=$(owned "$j" "$since" "$until" $(( ref - GIANTS_STALE_S - DETECT_SLACK_S )) "$ROOT"/data/fleet/giants/*.lease/owner |
    xargs -r -n1 basename | sed 's/\.lease$//' | paste -sd' ')
  held=$(xargs -r -n1 basename <<< "$heldd" | paste -sd' ')
  helped=$(xargs -r -n1 dirname <<< "$helpd" | xargs -r -n1 basename | sort -u | paste -sd' ')
  # the units of a giants or kept job need their line as much as anyone's
  [[ -n $held || -n $helped ]] && log_loss "$j" "${where[$j]:-?}" "$heldd" "$helpd"
  if [[ $keep == *" $j "* || -n $steps ]]; then
    events+="OUT   job $j (${where[$j]:-?}) $how${steps:+; it held giants step: $steps}${held:+; it held: $held}${helped:+; it helped: $helped}"$'\n'
  elif [[ -z $held && -z $helped ]]; then
    echo "$(date '+%m-%d %H:%M') OUT job $j $how (held no unit)"
  fi
}

declare -A known=() streak=() where=() start=() lastseen=() nstart=()
while read -r j s; do nstart[$j]=$s; done < <(starts)
while IFS=$'\t' read -r j node n _ name _; do
  [[ -n $j ]] || continue
  known[$j]=1; where[$j]="$node, ${n}x $name"; lastseen[$j]=$(date +%s)
  [[ -n ${nstart[$j]:-} ]] && start[$j]=${nstart[$j]}
done < <(snapshot)
echo "$(date '+%m-%d %H:%M') watching ${#known[@]} allocations"
bad=$(forbidden)
[[ -n $bad ]] && { echo "$(date '+%m-%d %H:%M') GPU events:"; printf 'FORBIDDEN  on a node left for others (node_exclude.txt): %s\n' "$bad"; exit 0; }
while :; do
  sleep "$POLL"
  snap=$(snapshot)
  # no rows: an unreadable cache, or every allocation gone. The squeue check below keeps a job Slurm
  # still runs, so an empty cache is let through when it can be read
  [[ -n $snap || -r $CACHE ]] || continue
  declare -A now=() ours=() restarted=()
  nstart=(); while read -r j s; do nstart[$j]=$s; done < <(starts)
  tnow=$(date +%s); keep=$(keep_list)
  # a card idle under a running fleet worker only means no claimable work, which the fleet itself
  # reports; idle is news when no AIMO worker runs there, or on the giants' node
  while read -r j; do [[ -n $j ]] && ours[$j]=1; done < <(placed)
  events=""
  if (( BIG_BAR > 0 )); then
    while read -r cl nc nf set; do
      [[ -n $cl ]] || continue
      events+="BIGBAR $cl: $nc big cards ($nf not reported before) with >= $(( BIG_MIN_LEFT / 3600 )) h left in jobs $set"$'\n'
    done < <(bigbar "$snap")
  fi
  bad=$(forbidden)
  [[ -n $bad ]] && events+=$(printf 'FORBIDDEN  on a node left for others (node_exclude.txt): %s\n' "$bad")$'\n'
  while IFS=$'\t' read -r j node n busy name left; do
    [[ -n $j ]] || continue
    now[$j]=1; lastseen[$j]=$tnow
    # a sample taken while srun into a dying job fails names its cards UNREACHABLE: keep the last real name
    [[ $name == UNREACHABLE && -n ${where[$j]:-} ]] || where[$j]="$node, ${n}x $name"
    # the start of the run this cache row shows (squeue runs ahead of the cache, so only for rows
    # present); a new start under a known id is a run that was requeued and restarted between samples
    if [[ -n ${nstart[$j]:-} ]]; then
      [[ -n ${known[$j]:-} && -n ${start[$j]:-} && ${start[$j]} != "${nstart[$j]}" ]] && restarted[$j]=${start[$j]}
      start[$j]=${nstart[$j]}
    fi
    # a new allocation is only logged: the catch-all dispatcher takes it, and if nothing does,
    # it shows up as IDLE a few minutes later
    if [[ -z ${known[$j]:-} ]]; then
      echo "$(date '+%m-%d %H:%M') NEW job $j $node ${n}x $name, $left left"
      [[ $keep == *" $j "* ]] && events+="UP    job $j $node: ${n}x $name, $left left (in KEEP_JOBS)"$'\n'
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
    # a job the cache dropped but Slurm still runs is not lost (an empty or glitched cache); if it
    # was requeued and is running again, its new start shows when its row comes back
    if squeue -h -M granite,notchpeak -j "$j" -t R -o '%i' 2>/dev/null | grep -qx "$j"; then now[$j]=1; continue; fi
    # a lost allocation matters if it held fleet units (their leases are orphaned until stale) or is
    # one of the long-lived nodes; an idle one recycled by the GPU watcher is only logged
    lost_run "$j" "${start[$j]:-0}" $(( tnow + 86400 )) "${lastseen[$j]:-$tnow}" "is gone"
    unset "start[$j]" "lastseen[$j]"
  done
  for j in "${!restarted[@]}"; do
    lost_run "$j" "${restarted[$j]}" "${start[$j]}" "${start[$j]}" "was requeued and restarted between two samples"
  done
  if [[ -n $events ]]; then
    echo "$(date '+%m-%d %H:%M') GPU events:"
    printf '%s' "$events"
    echo "--- allocations now (job node gpus busy name left):"
    printf '%s\n' "$snap"
    exit 0
  fi
  known=(); for j in "${!now[@]}"; do known[$j]=1; done
  unset now ours restarted
done
