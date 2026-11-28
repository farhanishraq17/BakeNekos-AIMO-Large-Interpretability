#!/usr/bin/env bash
# CPU test of gpu_watch.sh: watchers on a fake GPU cache, a fake fleet and a stub squeue (start times,
# which jobs still run). Must print: gpu_watch: ok
# Losses (two watchers at once, each claim logged once):
#   111 live lease                          -> one line
#   222 lease dead for days (pool)          -> no line (older than the job's start)
#   333 live helper slot                    -> one line, as helping
#   444 new claim, an identical line 25 min old (a requeued run lost before) -> logged again
#   555 lease of the run before a requeue (hb 5 min ago, the job restarted 2 min ago) -> no line
#   666 loss noticed late (hb 25 min old, job started 1 h ago) -> one line
#   777 dropped from the cache while Slurm still runs it -> no loss
#   1111 giants lease dead 3 h before its job ends -> no event, no line
#   888 giants step lease and a unit       -> OUT event (both watchers exit) and the unit's line
# Then: a run requeued and restarted between two samples (new start, same id) is logged for its own
# claims only; a line is still written when the lock file cannot be opened; a KEEP_JOBS job (env or
# data/fleet/keep_jobs.txt) starting is an UP event and its loss an OUT event, also when the cache
# empties; BIGBAR wakes for a new set, not for jobs joining an acknowledged one, and does wake when
# a new set replaces an acknowledged one.
#   test_gpu_watch.sh [path/to/gpu_watch.sh]     (default: the one next to this file)
set -uo pipefail
SRC=${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/gpu_watch.sh}
T=$(mktemp -d "${TMPDIR:-/tmp}/gpu_watch_test.XXXXXX")
# the watchers' `sleep` children keep their output files open on NFS after a kill: wait, then retry
trap 'kill $(jobs -p) 2>/dev/null; wait 2>/dev/null; for i in 1 2 3 4 5; do rm -rf "$T" 2>/dev/null && break; sleep 1; done' EXIT
mkdir -p "$T/Response_for_experiments/response_1/code" "$T/data/fleet/leases" "$T/data/fleet/help" "$T/data/fleet/giants" "$T/bin"
cp "$SRC" "$T/Response_for_experiments/response_1/code/gpu_watch.sh"
W=$T/Response_for_experiments/response_1/code/gpu_watch.sh
F=$T/data/fleet OBS=$T/data/fleet/observations.md CACHE=$T/gpu_state.tsv STARTS=$T/starts.txt RUNNING=$T/running.txt
# stub squeue: start times for '%i %S'; '-j J -t R' prints J if it is listed in running.txt; else nothing
cat > "$T/bin/squeue" <<'EOF'
#!/usr/bin/env bash
[[ "$*" == *'%i %S'* ]] && cat "$STUB_STARTS" 2>/dev/null
a="$*"; if [[ $a == *' -j '* ]]; then j=${a##* -j }; j=${j%% *}; grep -qx "$j" "$STUB_RUNNING" 2>/dev/null && echo "$j"; fi
exit 0
EOF
chmod +x "$T/bin/squeue"; : > "$RUNNING"
export PATH="$T/bin:$PATH" STUB_STARTS=$STARTS STUB_RUNNING=$RUNNING GPU_STATE=$CACHE
fail() { echo "gpu_watch: FAIL: $*"; echo "--- observations.md"; cat "$OBS" 2>/dev/null; for o in "$T"/w*.out; do echo "--- $o"; cat "$o"; done; exit 1; }
ago() { date -d "@$(( $(date +%s) - $1 ))" '+%Y-%m-%dT%H:%M:%S'; }

cache() { : > "$CACHE.tmp"; local r j node n name   # "jobid|node|ngpu|gpuname" -> rows (all cards busy, 2 days left)
  for r in "$@"; do IFS='|' read -r j node n name <<< "$r"
    printf 'notchpeak\t%s\t%s\t2-00:00:00\t%s\t%s\t0 \t-\t45\t0\t46080\t448\t%s\n' "$node" "$n" "$name" "$n" "$j" >> "$CACHE.tmp"
  done; mv "$CACHE.tmp" "$CACHE"; }
a40() { local r=(); for j in "$@"; do r+=("$j|node$j|1|A40"); done; cache "${r[@]}"; }
lease() { # dir owner hb-age-seconds token
  mkdir -p "$1"; echo "$2" > "$1/owner"; echo "$4" > "$1/token"; touch -d "@$(( $(date +%s) - $3 ))" "$1/hb"; }
start() { sed -i "/^$1 /d" "$STARTS" 2>/dev/null; echo "$1 $(ago "$2")" >> "$STARTS"; }
watch() { # out-file, env... : one watcher in the background, at most 120 s; returns once it has read the cache
  local o=$1; shift
  env "$@" POLL=1 IDLE_CHECKS=100000 GIANTS_JOB=none timeout 120 bash "$W" > "$o" 2>&1 &
  for i in $(seq 60); do grep -q 'watching' "$o" 2>/dev/null && return 0; sleep 0.5; done; fail "watcher $o did not start"; }
until_in() { for i in $(seq 60); do grep -q -- "$2" "$1" 2>/dev/null && return 0; sleep 0.5; done; return 1; }
running() { [[ -n $(jobs -rp) ]]; }
waitexit() { for i in $(seq 60); do running || return 0; sleep 0.5; done; return 1; }
n() { grep -c -- "$1" "$OBS"; }

# --- losses, two watchers -----------------------------------------------------------------------
lease "$F/leases/variants__m__cal__b01" node111-111-g0 30 "variants__m__cal__b01|node111-111-g0|1|1.0"
lease "$F/leases/variants__m__pool__b34" node222-222-g0 $(( 2 * 86400 )) "variants__m__pool__b34|node222-222-g0|1|2.0"
lease "$F/help/variants__m__rec__b05/h0" node333-333-p0 60 "variants__m__rec__b05|node333-333-p0|1|3.0"
lease "$F/leases/variants__m__rec__b09" node444-444-g0 10 "variants__m__rec__b09|node444-444-g0|2|4.0"
lease "$F/leases/variants__m__rec__b11" node555-555-g0 300 "variants__m__rec__b11|node555-555-g0|1|5.0"
lease "$F/leases/variants__m__rec__b12" node666-666-g0 1500 "variants__m__rec__b12|node666-666-g0|1|6.0"
lease "$F/leases/variants__m__rec__b13" node777-777-g0 30 "variants__m__rec__b13|node777-777-g0|1|7.0"
lease "$F/giants/pv-rec6-qwen.lease" node1111-1111-giants $(( 3 * 3600 )) "node1111-1111-giants|n|1|8.0"
lease "$F/giants/pv-rec4-glm.lease" node888-888-giants 20 "node888-888-giants|node888|1|9.0"
lease "$F/leases/variants__m__rec__b14" node888-888-g7 40 "variants__m__rec__b14|node888-888-g7|1|10.0"
for j in 111 222 333 444 666 777 888 999; do start $j 3600; done; start 555 120; start 1111 $(( 5 * 3600 ))
old="node444, 1x A40 (job 444) gone while holding variants__m__rec__b09; in-flight requests re-drawn after the leases and helper slots go stale (logged by gpu_watch.sh). Record in the response of that phase."
echo "- $(date -d '-25 minutes' '+%Y-%m-%d %H:%M') $old" > "$OBS"
printf '%s\t444\t%s\n' "$(date +%s)" "variants__m__rec__b09|node444-444-g0|1|0.5" > "$F/watch_reported.tsv"   # the earlier run's claim

a40 111 222 333 444 555 666 777 888 999 1111
watch "$T/w1.out" KEEP_JOBS=999 BIG_BAR=0
watch "$T/w2.out" KEEP_JOBS=999 BIG_BAR=0
echo 777 >> "$RUNNING"
a40 888 999
until_in "$T/w1.out" 'OUT job 1111' && until_in "$T/w2.out" 'OUT job 1111' || fail "the watchers did not report the losses"
until_in "$T/w1.out" 'OUT job 666' && until_in "$T/w2.out" 'OUT job 666' || fail "the watchers did not report job 666"
(( $(n '(job 111) gone while holding variants__m__cal__b01;') == 1 )) || fail "job 111 should be logged once"
(( $(n '(job 222)') == 0 )) || fail "job 222 held only a lease dead for days and should not be logged"
(( $(n '(job 333) gone while holding no unit and helping variants__m__rec__b05;') == 1 )) || fail "job 333 should be logged once as helping"
(( $(n '(job 444)') == 2 )) || fail "job 444: a new claim must be logged although an identical line is 25 min old"
(( $(n '(job 555)') == 0 )) || fail "job 555: a lease of the run before its requeue must not be blamed"
(( $(n '(job 666) gone while holding variants__m__rec__b12;') == 1 )) || fail "job 666: a loss noticed late must still be logged"
grep -q 'job 777' "$T/w1.out" && fail "job 777 still runs in Slurm and must not be reported"
grep -q 'OUT job 222 is gone (held no unit)' "$T/w1.out" || fail "watcher 1 should report 222 as holding no unit"
grep -q 'OUT job 1111 is gone (held no unit)' "$T/w1.out" || fail "job 1111: a giants lease dead 3 h before the job ended is not its loss"
running || fail "the watchers exited before the giants loss"
: > "$RUNNING"; a40 999
waitexit || fail "watchers did not exit on the giants lease loss"
for w in 1 2; do grep -q '^OUT   job 888 (node888, 1x A40) is gone; it held giants step: pv-rec4-glm; it held: variants__m__rec__b14' "$T/w$w.out" || fail "watcher $w: no OUT event for the giants node 888"; done
(( $(n '(job 888) gone while holding variants__m__rec__b14;') == 1 )) || fail "job 888's unit should be logged once"

# --- a run requeued and restarted between two samples -------------------------------------------
lease "$F/leases/variants__m__rec__b20" node1010-1010-g0 200 "variants__m__rec__b20|node1010-1010-g0|1|11.0"   # old run's
lease "$F/leases/variants__m__rec__b21" node1010-1010-g1 20 "variants__m__rec__b21|node1010-1010-g1|1|12.0"    # new run's
start 1010 7200; a40 999 1010
watch "$T/w7.out" KEEP_JOBS=999 BIG_BAR=0
start 1010 100     # same id, a new run started 100 s ago
until_in "$T/w7.out" 'OUT job 1010' || fail "the restart of job 1010 was not noticed"
(( $(n '(job 1010) gone while holding variants__m__rec__b20;') == 1 )) || fail "job 1010: the old run's claim should be logged once"
(( $(n 'variants__m__rec__b21') == 0 )) || fail "job 1010: the new run's claim is not lost"
kill $(jobs -p) 2>/dev/null; wait 2>/dev/null

# --- the lock file cannot be opened: the line is written anyway -----------------------------------
rm -f "$F/.observations.lock"; mkdir "$F/.observations.lock"   # a directory
lease "$F/leases/variants__m__rec__b30" node1212-1212-g0 30 "variants__m__rec__b30|node1212-1212-g0|1|13.0"
start 1212 3600; a40 999 1212
watch "$T/w8.out" KEEP_JOBS=999 BIG_BAR=0
a40 999
until_in "$T/w8.out" 'OUT job 1212' || fail "job 1212's loss was not reported"
(( $(n '(job 1212) gone while holding variants__m__rec__b30;') == 1 )) || fail "job 1212: no line when the lock file cannot be opened"
kill $(jobs -p) 2>/dev/null; wait 2>/dev/null; rmdir "$F/.observations.lock"

# --- KEEP_JOBS: the env list and data/fleet/keep_jobs.txt ---------------------------------------
printf '1313\ta giants holder (test)\n' > "$F/keep_jobs.txt"
a40 999
watch "$T/w3.out" KEEP_JOBS=999 BIG_BAR=0
a40 999 1313
waitexit || fail "watcher did not exit when a keep_jobs.txt job started"
grep -q '^UP    job 1313 node1313: 1x A40, 2-00:00:00 left' "$T/w3.out" || fail "watcher 3: no UP event for job 1313"
watch "$T/w5.out" KEEP_JOBS=999 BIG_BAR=0
a40 999
waitexit || fail "watcher did not exit when a keep_jobs.txt job was lost"
grep -q '^OUT   job 1313 (node1313, 1x A40) is gone' "$T/w5.out" || fail "watcher 5: no OUT event for job 1313"
watch "$T/w6.out" KEEP_JOBS=999 BIG_BAR=0
cache      # every allocation gone: an empty cache that can be read
waitexit || fail "watcher did not exit when the cache emptied"
grep -q '^OUT   job 999 (node999, 1x A40) is gone' "$T/w6.out" || fail "watcher 6: no OUT event for job 999"

# --- BIGBAR -------------------------------------------------------------------------------------
# 7 acknowledged A100s, then 2 more join: no wake. Then a new 8x H200 job replaces them: wake.
cache "11|notch1|7|A100 80GB PCIe"
watch "$T/w4.out" KEEP_JOBS= BIG_BAR=6 BIG_BAR_ACK=11
cache "11|notch1|7|A100 80GB PCIe" "12|notch2|2|A100 80GB PCIe"
until_in "$T/w4.out" 'NEW job 12' || fail "BIGBAR: watcher 4 did not see job 12"
sleep 2; running || fail "BIGBAR: 2 cards joining an acknowledged set woke the watcher"
cache "12|notch2|2|A100 80GB PCIe" "13|notch3|8|H200"
waitexit || fail "BIGBAR: a new 8-card set replacing an acknowledged one did not wake the watcher"
grep -q '^BIGBAR notchpeak: 10 big cards (10 not reported before)' "$T/w4.out" || fail "watcher 4: wrong BIGBAR event"
echo "gpu_watch: ok"
