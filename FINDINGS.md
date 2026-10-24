# Findings: the GPU programme at the 23 Oct 2026 stop

**All AIMO GPU work was stopped on the user's order at 21:27 MDT on 23 Oct 2026** ("kill all the AIMO work").
Nothing restarts on its own. Do not relaunch `node.sh giants`, the use-gpu dispatchers or the Ray set
without a new decision. At HEAD (3de430c), `giants.py` (STEPS_VERSION 5 since 56dd17d) still has chunks 5-6
open, and 56dd17d also emptied `fleet.py`'s SKIPPED. So:
- a relaunched giants node resumes chunks 5-6, and on its own host (grn072, grn085) takes its step's lease
  back at once;
- a relaunched fleet dispatcher, or `node.sh` once giants exits, resumes the 524 open pool typos, which
  cannot become labels.

This file records experiment state only. It is not Main Track report content (CLAUDE.md, "No paper
writing"). PLAN.md, PROGRESS.md and experiments.md (hand-written) and the generated RESULTS.md all date from
21 Oct and say the GPU runs had ended. This file covers the 23 Oct re-run they miss.

The numbers below are hand readings, not script output, so they do not meet CLAUDE.md's rule that every
number comes from a script. They are notes until a response carries them into `RESULTS.md` (section 6).
They were read on the runner's HPC checkout between 21:31 and 21:56 MDT on 23 Oct, from the file named
beside each one. The sources are under the git-ignored `data/` (not on GitHub), except three:
- `aimo_logs/`, the runner's log folder outside the repo;
- the TimeWarp GPU claims folder;
- Slurm's `sacct`.

**Update, 23 Oct after this file was written:** the runner session re-collected Responses 3 and 4 from `data/`
(`collect.py 3` and `4`) and regenerated `RESULTS.md`, so the values of section 2 (h2, `accept-rec4b`'s G-M1, the
99,476-row request file, the hmmt-27 variants, now merged and labelled: 3 labels, all robust) are saved there.
Each response has an "Update of 23 Oct" section. The stale statements listed in section 6 were corrected in
experiments.md, PLAN.md and PROGRESS.md (LF-24, LF-25).

## 1. The stop

- **Stopped:** both use-gpu dispatchers, the 23-stage Ray GLM set and its giants runner.
  - The fleet dispatcher `dispatch28` had 11 tasks on the granite and notchpeak holders.
  - `dispatch29` ran the DeepSeek giants on grn072 (job 2063874).
  - The Ray set was headed on grn085 (job 2161083).
- **Cancel times:** Slurm cancelled the steps at 21:27:50-53 (`data/fleet/dispatch29/logs/T001.log`:
  "CANCELLED AT 2026-10-23T21:27:50"; sacct ends 2161083.9362 at 21:27:51 and 2063874.132 at 21:27:53).
- **Left in place:**
  - The holder allocations, and the two pending AIMO holder jobs 2186405 (aimo-ds-rtx) and 2186404
    (aimo-glm-h200), whose batch scripts only run `sleep infinity`.
  - The two giants leases, `data/fleet/giants/pv-rec5-deepseek-r.lease` and `pv-rec5-glm.lease` (last
    heartbeat 21:27:25). They go stale for other hosts after 30 min (`giants.py` LEASE_STALE_S); a giants.py
    relaunched on the same host takes its lease back at once (`dead_here`).
  - Seven fleet unit leases in `data/fleet/leases/` (dsr1-qwen3-8b pool units, heartbeats
    21:26:54-21:27:50).
- **Released:** the AIMO GPU claims of the last 6 hours (39 files) were moved to `released_claims/` in the
  TimeWarp claims folder.

## 2. What finished on 23 Oct

| What | Result | Source |
| --- | --- | --- |
| `pv-rec4-deepseek-h2` (grn072) | 59 sent, 0 retried, 0 errors; finished 19:37:47. All 144 of the step's requests (hmmt-nov-2025:5 = 80, hmmt-nov-2025:27 = 64) now have error-free records | `data/fleet/logs/grn072-2063874-giants.log`; `data/fleet/giants/pv-rec4-deepseek-h2.done` |
| `accept-rec4b` | ran 19:37:48-19:38:35; chunk 4 is now accepted **with** hmmt-nov-2025:27 | `data/fleet/giants/accept-rec4b.done` |
| G-M1 survival after `accept-rec4b` | rephrase 0.882, distract 0.821, rename 0.773, domain 0.741 (21 Oct, as in LF-24: 0.885, 0.819, 0.777, 0.743). All four are below 0.90 in this unsaved re-run. LF-24 stands as it is until these values reach `RESULTS.md` through a response | `data/derived/g_m1.csv` (mtime 19:38:07) |
| Variant request file | 99,476 rows (Response 4 describes 99,296). The +180 are all hmmt-nov-2025:27: distract 80, rephrase 60, rename 40. "4218 of 4704 (problem, model) pairs solved at least once" | `data/requests/variant_phase.jsonl` (mtime 19:38:35, `wc -l`); giants log |
| The 180 new hmmt-27 variant requests | **already sampled**: promoted at 19:39:45 from speculative samples drawn 14-15 Oct, all error-free. They are in the fleet part files but not yet merged into `data/records/variants/`, and labels were not regenerated (`labels.parquet` is from 21 Oct 00:51), so hmmt-27 still has 0 labels | `data/fleet/logs/notch447-16300242-g5.worker.log` ("promoted 180 speculative variant records"); `data/fleet/spec/promoted.tsv` (31,975 rows) |
| Fleet pool typos | 8,055 error-free variant records, 0 errors (gptoss-120b-high 6,416, dsr1-qwen3-8b 1,242, olmo3-7b-think 397). 524 dsr1-qwen3-8b pool typos still have no record. PLAN.md and LF-23 say the pool is base-phase only, so these typos cannot become labels | `data/fleet/parts/variants/*/*.jsonl` (utc from 2026-10-23T22:00Z) |

## 3. In flight at the stop

A restart sends only the requests without an error-free record (`giants.py` run_gpu, `runner.py` done_ids),
so nothing recorded is lost. What was in the engines when the steps were cancelled is lost and is drawn again.

The records kept are the first to finish, which means the shortest draws; their in-flight siblings are drawn
again. That is a short-draw bias:
- on 43 of 444 records (rec5-r);
- on 5 of 1,116 records (GLM, 23 Oct), where the 20:04 preemption also cut 487 requests.

The next response should log both interruptions, as observations.md did on 19 Oct: the 21:27 stop as
deliberate, and 20:04 as a preemption.

| Step | Kept | Lost at the stop | Source |
| --- | --- | --- | --- |
| `pv-rec5-deepseek-r` (grn072, bf16, 32 seqs) | 43 of 444 error-free (last 21:26:45) | 48 requests in the engine (32 running, 16 waiting); 353 never sent | giants log ("43/444 done ... 0 errors", 21:27:02); server log 21:27:45 |
| `pv-rec5-glm` (23-stage Ray set) | 176 of 1,116 (171 from 19 Oct, 5 from 23 Oct) | 768 requests in the engine (172 running, 596 waiting, plus 1 deferred); 172 never sent. Since the 20:32:30 resend of 940 requests, nothing had finished in 55 min | `data/fleet/logs/grn085-2161083-giants.log` ("0/940", 21:27:33); server log 21:27:50 |
| Fleet pool typos | everything already written | seven dsr1-qwen3-8b units in flight (the leases in section 1) | `data/fleet/leases/`; fleet worker logs |

### Chunk status

| Chunk | GLM | Qwen | DeepSeek r | DeepSeek h | Accept |
| --- | --- | --- | --- | --- | --- |
| recent 4 | 904/904 | 904/904 | 584/584 | 176/176 (+ h2 144/144) | accept-rec4 (21 Oct 00:47), accept-rec4b (23 Oct 19:38) |
| recent 5 | 176/1,116 | 1,116/1,116 | 43/444 | 0/672 | none |
| recent 6 | 0/1,044 | 1,044/1,044 | 0/516 | 0/528 | none |

The pool's rewrite checks and accept-final stay deferred in `giants.py` v5. Source: request rows in
`data/requests/panel_variants.jsonl` against the error-free ids in `data/fleet/ids/panel_variants/*/*.tsv`,
and the `data/fleet/giants/*.done` markers.

## 4. Infrastructure findings a restart must know

- **grn072 and NCCL peer-to-peer.**
  - With P2P on, all 3 DeepSeek tp8 servers that reached a batch died at their first batch.
  - A hand A/B test answered 0/32 with P2P on and 32/32 with it off. 3de430c turns P2P off on every rtx
    placement.
  - With P2P off, 1 of 4 first batches still died: 19:38:36, CUBLAS_STATUS_INTERNAL_ERROR plus an illegal
    memory access, on a server that had just served h2 for about 2.5 h.
  - A similar first-batch death hit grn074 on 18 Oct, so a fault specific to grn072 is not proven.
  - Sources: `data/fleet/logs/grn072-2063874-giants.log`, its `-panel-deepseek.server.log`,
    `data/fleet/observations.md`.
- **DeepSeek runs bf16 on rtx nodes.** `data/fleet/giants/panel-deepseek.kv-fp8-failed-rtx` (16:33:29)
  forces bf16 at 32 seqs.
  - The KV cache is 734,848 tokens.
  - Server throughput: h2 averaged 219.5 tok/s; rec5-r averaged 248.5 tok/s, at 237-240 tok/s just before
    the stop.
  - Records come at about 24 an hour (43 in about 106 min). At that rate the remaining 401 rec5-r requests
    take about 16-17 h; this is an estimate.
- **The 23-stage GLM layout is cache-bound and should not be reused.**
  - It reused grn085's 4,2,2,2,1,1,1,1 split. The fp8 KV cache is 761,152 tokens (10.32x concurrency at
    73,728), the same bound the 19 Oct set hit before it was stopped for that reason (observations.md
    lines 253-256).
  - The cache reached 99% about 22 min after each send.
  - The running count then fell from 512 to between 25 and 172, and generation from about 530-550 to
    110-293 tok/s.
  - Output was 5 of 945 requests in 3 h 07 min, then 0 of 940 in 55 min.
  - The 19 Oct 6000-heavy split 3,1,1,1,1,1|7x10 had 3,557,888 cache tokens. It ran 512 at about 640 tok/s
    for about 1 h 40 min. Then its cache filled too (99.9% by 12:54), and running fell to about 156 (about
    350-380 tok/s) by its 15:01 preemption. It recorded 136 requests in about 4 h. A bigger cache delays
    the bound; it does not remove it.
  - Source: `data/fleet/logs/grn085-2161083-giants-panel-glm.server.log`.
- **Guest and soc student-QOS allocations both get preempted.**
  - grn077 (2150318, granite-gpu-guest) was PREEMPTED at 20:03:45, which killed the GLM server (SERVER DIED
    at 20:06:26; 487 error rows, still open). The set was rebuilt with 2234431.
  - After the stop, two Ray members on soc-gpu-class-grn (QOS soc-gpu-students-grn) were PREEMPTED:
    2227598 (grn075, 2x RTX PRO 6000) at 21:39:32 and 2221209 (grn073, 4x RTX PRO 6000) at 21:54:56.
  - The 23-stage set therefore cannot be rebuilt as written: `launch_rtxray23.sh`'s J6000 list and
    `data/fleet/ray_jobs.txt` still name both.
  - grn072 (2063874) is also a granite-gpu-guest allocation.
  - Source: `sacct -D -X`.
- **Three-strike rule.**
  - In `giants.py` run_gpu (lines 1674-1714): after 3 dead attempts in one run of a step (4 with an fp8
    fallback), any role but h200 raises Unrunnable.
  - `run()` then writes `<model>.unrunnable-<role>` (line 1628), which blocks that model on that role until
    a person removes it.
  - No such marker exists now, and `data/fleet/failed/` is empty.
  - The counter lives in one run_gpu call, so a relaunch starts again at attempt 1.
- **How each piece was launched.** The dispatcher invocations themselves are not saved. The tasks they
  placed are saved (`data/fleet/dispatch29/tasks/T001.sh`, `data/fleet/dispatch28/queue.tsv`), and
  observations.md records their ONLY/EXCLUDE settings and task files.
  - DeepSeek: the TimeWarp use-gpu dispatcher with `ONLY=grn072` runs `code/node.sh giants` in 2063874.
    Once giants exits 0, node.sh starts fleet workers on every card.
  - GLM: the runner's `aimo_logs/launch_rtxray23.sh` builds the Ray head, the workers and the
    giantsRTXRAY23 runner. Its member list must change first.

## 5. Open team decisions (unchanged; items 1-5 are PLAN.md section 7, item 6 is PROGRESS.md LF-16)

1. Upload M11a (`dist/solution-m11a-constant-gptoss-main.zip`, 3,223 bytes, sha256 `83f26eed...07141fa`,
   no small.txt).
2. Read the 50-variant human check: all 50 answer lines in `Response_for_experiments/response_3/human_check.md`
   are still blank.
3. Ask the organizers: does gpt-oss-120b load in MXFP4 in the evaluation image, and may `are_robust` load a
   cached model other than its `model_id`?
4. Run G-M3 on the team machine. It cannot run here, because the official labels are kept off this machine;
   whether it has run anywhere is not recorded.
5. Choose among LF-24's three options. There is no pre-registration for option 3 (`protocols/` holds only
   M3_PROTOCOL.md and README.md).
6. Revisit the Skywork/Olmo fallback constants before the freeze (PROGRESS.md line 258, under LF-16).

Dates (PLAN.md): freeze 27 Oct, and Instruction 7 is not written yet (only instructions 1-6 exist).
Submissions close 1 Nov 2026 at 12:55 UTC. The report and code are due 15 Nov.

## 6. Not saved yet, and docs now out of date

- **None of the 23 Oct values are in `RESULTS.md`**, which is still the 21 Oct version. Per CLAUDE.md, a value
  not in `RESULTS.md` is not saved.
  - `scripts/write_results.py` takes Responses 3-4's values only from the committed
    `Response_for_experiments/` files. It reads none of `data/requests/`, `data/derived/` or `data/fleet/`,
    so running it now changes nothing.
  - The runner has to re-collect a response from `data/` first: the h2 records, `accept-rec4b`'s G-M1, the
    99,476-row request file and the promoted hmmt-27 variants.
  - Until then these values exist only in the runner's git-ignored `data/`: `data/requests/`,
    `data/derived/g_m1.csv`, `data/records/panel_variants/`, `data/fleet/{parts,ids,spec,giants,logs}/`
    and `data/fleet/observations.md`.
- **Stale statements in the committed docs:**
  - "Every GPU run has ended (21 Oct)": experiments.md lines 6 and 54-58, PROGRESS.md section 1, and PLAN.md
    section 0 item 6.
  - "Chunk 4 accepted without hmmt-nov-2025:27", superseded by `accept-rec4b`: experiments.md lines 60-66,
    PLAN.md line 33, and RESULTS.md line 261.
  - "Recent chunks 5-6 deferred", reversed by 56dd17d: PLAN.md lines 32, 63, 214, 324 and 333;
    experiments.md lines 8, 63 and 220; PROGRESS.md line 362 (LF-25); and RESULTS.md line 261.
  - The request file is now 99,476 rows, not 99,296: experiments.md lines 41 and 226. Response 4's own
    99,296 lines (response_4.md lines 41, 46, 54, 445-446, 449, 499, 517) record the 21 Oct state as run.
  - PLAN.md section 1's batch table ("Status (14 Oct)") is out of date. Section 6's 21-22 Oct row (G-M3
    decided) has passed unrecorded, and its 22-25 Oct row (M4-M7, after G-M3) cannot start until G-M3 runs.
