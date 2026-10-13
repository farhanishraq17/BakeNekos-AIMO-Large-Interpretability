# Response 2 — Base phase: 8 samples of every evaluated cell on every original problem

Run on CHPC (University of Utah) granite and notchpeak, 10–12 Oct 2026, by the team's Claude Code
session on the runner's side. **Complete**: 37,632 of 37,632 completions. Times are MDT (UTC−6).

## 1. Summary

- **Every cell is complete:** 5,376 of 5,376 completions (672 problems × 8) for each of the seven
  `model_key`s, so calibration (288 per cell), recent (1,128) and pool (3,960) all finished. The
  first base record was written on 10 Oct at 18:03 and the last on 12 Oct at 17:55.
- **Errors: 0 in every cell after the retry.** The raw per-worker files still hold 1,726 error
  lines: 1,438 for gpt-oss-120b-low and 288 for -medium. All of them were written on 10 Oct
  18:06–18:07, during the runner-fix deployment of Response 1 §7.6. Every one of those requests has
  a later error-free record, and `pipeline.py` keeps that one.
- **Truncation is at most 0.031 (qwen35-4b).** Every cell is under 0.05 (§3, check 3).
- **Accuracy** is over the 652 officially keyed problems, 5,216 keyed completions per cell:

  | cell | accuracy |
  | --- | ---: |
  | gptoss-120b-high | 0.896 |
  | qwen35-4b | 0.866 |
  | gptoss-120b-medium | 0.831 |
  | dsr1-qwen3-8b | 0.826 |
  | olmo3-7b-think | 0.780 |
  | skywork-7b | 0.720 |
  | gptoss-120b-low | 0.698 |

  With Instruction 3's consensus keys (`keys.json`, 13 Oct: 17 of the 20 unkeyed calibration
  problems keyed), 669 problems are graded and accuracy moves by at most 0.005 (§3, second table).
- **Nothing blocks Instruction 4.** The base records are final. Instruction 4's typo variants
  already started from them (the approved early start, reported in Response 4). The records
  `early_typos.py` read (merged 12 Oct 19:39) are byte-identical to the ones listed in §7: their
  sha256s were unchanged by the merge for this response.
- **Deviations (§5):**
  - Requests in flight when a worker or allocation died were sent again. This happened in 58 unit
    runs. The causes were:
    - allocation preemptions (30 runs);
    - three stops on the first evening (10 Oct);
    - grn030's restart on 11 Oct;
    - the operator's stop of grn074 on 11 Oct;
    - dispatch13's death;
    - the user-approved stop of 9 old-code workers;
    - grn030's fleet worker stopped at 03:33 on 12 Oct.
  - 1,225 requests (3.3% of the phase) have a kept draw that replaced a first draw. That first draw
    was cut part-way while other draws of the same run were kept. This is the case that leans short.
  - The runner changed once during the phase: the unit helpers, `f8b975b`. That change was
    scheduling only.

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Instructions:** `659d06e` (`instruction_2.md` unchanged since). **`scripts/pipeline.py`:** last changed in `9684ac7` (sha256 `1a86902906c3f28bb007c7032cc3d6b6b6825d0a3e8736d0ad20f8816d968d19`). **Runner:** Response 1's code until 12 Oct 00:49–00:51 (`runner.py` as of `ad1d123`, `fleet.py` as of `d2710e7`; the first evening's fixes and the records they touched are in Response 1 §7), then `f8b975b` (§5.3). **Summary and file hashes:** run at `e51b79f` on 13 Oct 00:52. |
| Engine, every `model_key` | **vLLM 0.30.0** (torch 2.13.0+cu132, transformers 5.19.0, FlashInfer 0.6.18.post1, Python 3.12.15): one environment on the shared filesystem. Every server log launches it from the same path, and every record's `engine` field is `vllm==0.30.0` (all 39,358 lines). |
| Checkpoints | Exactly the Instruction 2 §3 revisions: every `vllm serve` line in the server logs carries the pinned `--revision`. |
| Precision | **Four dense models:** bf16 (`dtype=torch.bfloat16` in the server logs). **gpt-oss-120b:** MXFP4 as released, served by vLLM's `MARLIN` MXFP4 MoE backend on both card types that produced its base records, RTX PRO 6000 Blackwell and A100 (`code/server_logs.py`). |
| Serving | One vLLM server per card (tp = 1, pp = 1) for every cell, through the OpenAI completions endpoint with token-id prompts, as in Response 1 §7.3. |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 (Response 1 §2) |
| Dates | **First record:** 10 Oct 18:03:59 (gptoss-120b-low). **Last record:** 12 Oct 17:55:34 (dsr1-qwen3-8b). |

`max_tokens` per cell, from `Response_for_experiments/response_1/max_tokens.json`. Every record of
the cell carries this value in its id sidecar (`data/fleet/ids/base/<model_key>/*.tsv`, one line
per record):

| `model_key` | `max_tokens` | records with it |
| --- | ---: | ---: |
| qwen35-4b | 98304 | 5,376 of 5,376 |
| skywork-7b | 65536 | 5,376 of 5,376 |
| olmo3-7b-think | 61440 | 5,376 of 5,376 |
| dsr1-qwen3-8b | 98304 | 5,376 of 5,376 |
| gptoss-120b-low | 65536 | 6,814 of 6,814 (5,376 kept) |
| gptoss-120b-medium | 65536 | 5,664 of 5,664 (5,376 kept) |
| gptoss-120b-high | 65536 | 5,376 of 5,376 |

**Hardware.** 53 worker ids of 8 GPU types produced the kept records. A worker id is host-job-GPU,
so one physical card can appear under several allocations. The hosts are listed below, and §4 gives
the split per cell. The GPU type of each host comes from read-only `sinfo` (GRES)
together with the card memory each worker logged at start: the map is `code/common.py`'s, and
`code/records.py` prints the logged memory.

| Host | GPU |
| --- | --- |
| grn073, grn074, grn075 | NVIDIA RTX PRO 6000 Blackwell (95 GB) |
| grn030 | H200 (140 GB). Only GPU 2, the one-card fleet worker beside the giants: power-capped at 200 W and thermally throttled. |
| notch370, notch371 | A100 80 GB |
| grn009, grn010 | L40S (44 GB) |
| notch447 | GRES `rtx6000`, 47 GB per card. The card memory says the Ada generation; the name was not logged. |
| notch368, notch428 | RTX A6000 |
| notch329, notch426, notch472, notch474 | A40 |
| notch414 | RTX A5500 (23 GB) |

grn082 (RTX PRO 4000, 23 GB) tried dsr1-qwen3-8b and olmo3-7b-think for base and recorded nothing:
every server start failed before serving (§6.5).

## 3. Results

`python scripts/pipeline.py summary --records "data/records/base/*.jsonl" --out data/derived/base_summary.csv`
(run by `Response_for_experiments/response_1/code/collect.py 2` on 13 Oct 00:52), as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | dsr1-qwen3-8b | 5376 | 0 | 0.965 | 0.022 | 5216 | 0.826 | 35870.916 |
| base | gptoss-120b-high | 5376 | 0 | 0.946 | 0.026 | 5216 | 0.896 | 12660.041 |
| base | gptoss-120b-low | 5376 | 0 | 0.959 | 0.000 | 5216 | 0.698 | 1435.264 |
| base | gptoss-120b-medium | 5376 | 0 | 0.959 | 0.000 | 5216 | 0.831 | 4022.627 |
| base | olmo3-7b-think | 5376 | 0 | 0.977 | 0.009 | 5216 | 0.780 | 14824.679 |
| base | qwen35-4b | 5376 | 0 | 0.959 | 0.031 | 5216 | 0.866 | 28978.014 |
| base | skywork-7b | 5376 | 0 | 0.961 | 0.018 | 5216 | 0.720 | 12272.464 |

This version grades against **official answers only: 652 keyed problems** (5,216 = 652 × 8 per
cell). Before running it I confirmed that `data/derived/keys.json` was absent, so
`gold_answers()` read no consensus keys.

**Re-run with Instruction 3's keys** (§4 of Instruction 2). Instruction 3's Step B
(`pipeline.py panel-requests`, 13 Oct 09:35 MDT, on complete panel records) wrote
`data/derived/keys.json` (sha256 `f58ff6a55952b5905b276e7ff847b34d43656a5b2c24e59b90fca50db5c9ba55`):
17 consensus answers for the 20 calibration problems without an official one. The same command
with `--out data/derived/base_summary_keyed.csv`, as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | dsr1-qwen3-8b | 5376 | 0 | 0.965 | 0.022 | 5352 | 0.825 | 35870.916 |
| base | gptoss-120b-high | 5376 | 0 | 0.946 | 0.026 | 5352 | 0.899 | 12660.041 |
| base | gptoss-120b-low | 5376 | 0 | 0.959 | 0.000 | 5352 | 0.695 | 1435.264 |
| base | gptoss-120b-medium | 5376 | 0 | 0.959 | 0.000 | 5352 | 0.831 | 4022.627 |
| base | olmo3-7b-think | 5376 | 0 | 0.977 | 0.009 | 5352 | 0.775 | 14824.679 |
| base | qwen35-4b | 5376 | 0 | 0.959 | 0.031 | 5352 | 0.868 | 28978.014 |
| base | skywork-7b | 5376 | 0 | 0.961 | 0.018 | 5352 | 0.715 | 12272.464 |

669 keyed problems (5,352 = 669 × 8 per cell); 3 calibration problems stay unkeyed (no strict
consensus of the three panel models). Only `keyed` and `accuracy` change; the files are
`base_summary_keyed.csv` and `base_summary_keyed.graded.parquet`.

**Checks (Instruction 2 §4):**

1. **Completeness.** Every cell has 5,376 completions:

   - calibration 288;
   - recent 1,128;
   - pool 3,960.

   No request is missing and none is extra, compared with `data/requests/base.jsonl`.
2. **Errors.** There are 0 in every cell. The 1,726 error lines in the raw parts are all from
   10 Oct 18:06–18:07 (§5.2). Each of those requests has a later error-free record. No request has
   only error records.
3. **Truncation compared with the smoke test** (Response 1 §5; the smoke value is at the final
   `max_tokens`, out of 72 completions, so one truncation = 0.014):

   | `model_key` | `max_tokens` | base truncated | smoke truncated |
   | --- | ---: | ---: | ---: |
   | qwen35-4b | 98304 | 0.031 (169) | 0.014 (ceiling run) |
   | skywork-7b | 65536 | 0.018 (97) | 0.014 (ceiling run) |
   | olmo3-7b-think | 61440 | 0.009 (47) | 0.000 (ceiling run) |
   | dsr1-qwen3-8b | 98304 | 0.022 (119) | 0.028 (ceiling run) |
   | gptoss-120b-low | 65536 | 0.000 (0) | 0.000 |
   | gptoss-120b-medium | 65536 | 0.000 (0) | 0.000 |
   | gptoss-120b-high | 65536 | 0.026 (140) | 0.000 |

   - No cell is above 0.05, so nothing is reported for re-run.
   - qwen35-4b, skywork-7b, olmo3-7b-think and gpt-oss high truncate more than at the smoke test;
     dsr1-qwen3-8b truncates less.
4. **Accuracy,** as printed:
   - gpt-oss-120b orders as expected: low 0.698 < medium 0.831 < high 0.896.
   - The lowest cells are gpt-oss low (0.698) and skywork-7b (0.720). No cell is far below the
     rest.
   - gpt-oss-120b-high has the lowest `answered` (0.946): 140 truncated replies, plus 150 that
     finished without an integer answer (§6.1).

## 4. Throughput

Measured from the records by `code/records.py`:

- **Generated tokens:** the sum of `completion_tokens` over the kept record of each request
  (`pipeline.load_records`' rule).
- **Discarded tokens:** the error lines' `completion_tokens`.
- **Wall-clock:** from the first to the last record `utc` of the cell.

The cells overlapped and shared cards, and none ran continuously on a fixed set of cards. So
wall-clock is elapsed time, not busy time.

| `model_key` | generated tokens (kept records) | tokens in discarded error records | first record | last record | wall-clock hours |
| --- | ---: | ---: | --- | --- | ---: |
| qwen35-4b | 155,785,801 | 0 | 10 Oct 19:09 | 12 Oct 00:48 | 29.6 |
| skywork-7b | 65,976,767 | 0 | 10 Oct 18:43 | 12 Oct 00:10 | 29.5 |
| olmo3-7b-think | 79,697,472 | 0 | 10 Oct 20:06 | 12 Oct 03:45 | 31.6 |
| dsr1-qwen3-8b | 192,842,045 | 0 | 11 Oct 01:03 | 12 Oct 17:55 | 40.9 |
| gptoss-120b-low | 7,715,980 | 50,964 | 10 Oct 18:03 | 11 Oct 14:18 | 20.2 |
| gptoss-120b-medium | 21,625,644 | 66,049 | 10 Oct 18:07 | 11 Oct 15:02 | 20.9 |
| gptoss-120b-high | 68,060,381 | 0 | 10 Oct 18:23 | 11 Oct 20:02 | 25.6 |

The kept records hold 591,704,090 generated tokens in total, and the whole phase took 47.9 h
(10 Oct 18:03 to 12 Oct 17:55). Tokens generated by draws lost at an interruption (§5.1) are in
no record and are not counted.

**Hardware that produced the kept records.** Records per GPU type. The "worker ids" column counts
distinct worker ids (host-job-gpu, the part-file names under `data/fleet/parts/base/<model_key>/`);
hosts map to types as in §2.

| `model_key` | worker ids | RTX PRO 6000 Blackwell | H200 | A100 80GB | L40S | RTX 6000 (Ada) | RTX A6000 | A40 | RTX A5500 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 15 | 2,078 | — | 384 | 164 | — | 308 | 2,184 | 258 |
| skywork-7b | 10 | 2,072 | — | — | — | — | 741 | 712 | 1,851 |
| olmo3-7b-think | 21 | 2,678 | 289 | 385 | 132 | 435 | 259 | 1,198 | — |
| dsr1-qwen3-8b | 33 | 3,785 | 61 | 544 | 145 | — | 92 | 749 | — |
| gptoss-120b-low | 7 | 1,792 | — | 3,584 | — | — | — | — | — |
| gptoss-120b-medium | 8 | 2,552 | — | 2,824 | — | — | — | — | — |
| gptoss-120b-high | 11 | 4,408 | — | 968 | — | — | — | — | — |
| all | 53 | 19,365 | 350 | 8,689 | 441 | 435 | 1,400 | 4,843 | 2,109 |

Two things could not be determined from what was kept:

- **notch447's card name.** It was not logged; see §2.
- **Per-card busy time for each cell.** A card served several cells over the phase, and one
  gpt-oss server serves all three efforts at once. The records do not say when a card was idle.

## 5. Deviations

### 5.1 Re-draws of requests in flight at an interruption

A request in flight when its worker, server or allocation dies leaves no record. The fleet resumes
by `request_id`, so the request is sent again later.

- **Same seed, new draw.** The resend uses the same seed, but same-seed reruns are not bitwise
  identical (Response 1, Observation 3), so the kept record is a new draw.
- **Where the bias comes from.** In a run that kept some draws, a request that was *being
  generated* when the run was cut had a first draw that had not finished by then. Replacing it
  with a fresh draw keeps short first draws and re-rolls long ones. Kept lengths and truncation
  therefore lean short.
- **Where there is none.**
  - Requests still queued in the engine at the cut had generated nothing.
  - Runs in which nothing had been kept re-drew everything.

  Neither of these selects anything.

**Counts per cell:**

| `model_key` | interrupted unit runs | requests in flight, re-sent (sum over runs) | distinct requests re-sent | being generated at the cut | of which in runs that had kept other draws |
| --- | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 5 | 810 | 810 | 426 | 170 |
| skywork-7b | 1 | 11 | 11 | 13 | 13 |
| olmo3-7b-think | 13 | 1,887 | 1,725 | 649 | 137 |
| dsr1-qwen3-8b | 28 | 5,259 | 2,836 | 470 | 470 |
| gptoss-120b-low | 1 | 271 (+584 that never reached an engine) | 271 | 256 | 256 |
| gptoss-120b-medium | 1 | 288 | 288 | 256 | 0 |
| gptoss-120b-high | 9 | 2,342 | 1,403 | 435 | 179 |
| **total** | **58** | **10,868** | **7,344** | **2,505** | **1,225** |

**By cause** (cross-checked with `data/fleet/observations.md`, and with read-only `sacct` through
`code/interruptions.py --sacct`):

| When | What | runs | re-sent | being generated |
| --- | --- | ---: | ---: | ---: |
| 10 Oct 18:06–18:07 | Runner-fix deployment: two gpt-oss servers on grn075 stopped. vLLM returned `finish_reason: "abort"`, recorded as errors (§5.2; Response 1 §7.6). | 2 | 559 | 512 |
| 10 Oct 18:18 | grn073's worker restarted (new process 18:20:00) 85 s into gpt-oss-120b-high calibration. Nothing had been kept. | 1 | 288 | 256 |
| 10 Oct 20:22 | grn030's three fleet workers stopped (`stop server` 20:22:45) 61 s into their units. Nothing had been kept. | 3 | 912 | 768 |
| 11 Oct 15:04 – 12 Oct 14:46 | Allocation preempted (17 events) or at its time limit (notch368 16190311, 11 Oct 18:05): 18 events on 13 allocations, every end time matching `sacct`. The 11 Oct recycling in `observations.md` (notch371 16187196 20:12, 16185263 20:52, notch474 15869045 20:58) is among them; grn075 2153193 (19:33) and grn073 2155457 (20:03) had no base request in flight. | 30 | 5,581 | 486 |
| 11 Oct 19:06 | grn030 restart (`observations.md`, 19:10) | 1 | 342 | 38 |
| 11 Oct 21:05–21:06 | Operator's SIGTERM of grn074's 8 workers to start `features__gptoss-120b` | 8 | 1,307 | 156 |
| 12 Oct 01:08 | dispatch13 died (its tmux window was closed), and its `node.sh` tasks with it: grn010 g0 (olmo pool b10, 131/336 done) and g1 (dsr1 pool b08), notch371 16187196 g0 (dsr1 pool b10) | 3 | 637 | 29 |
| 12 Oct 03:02–03:03 | **The user's decision:** SIGTERM to the 9 old-code workers holding base units, so that new-code workers could reclaim them with unit helpers. The units and owners are listed below this table. | 9 | 1,074 | 144 |
| 12 Oct 03:32–03:33 | grn030's one-card fleet worker (GPU 2, dsr1 pool b11, reclaimed at 03:07) stopped its server at 03:33:08. That was 4 s after the giants' `orig-deepseek` step finished, in the relaunch gap. The stray catch-all `node.sh` placed on grn030 at 03:35:52 started 8 workers that sent **no** base request. | 1 | 168 | 116 |

The 9 units and owners stopped at 03:02–03:03 on 12 Oct (pool split only; calibration and recent
base were complete):

- olmo pool b08: grn030-2063860-g2
- dsr1 pool b04: grn073-2156389-g0
- dsr1 pool b01, b07, b09 and b06: grn074-2153134-g0, g2, g3 and g6
- olmo pool b09: notch329-16183837-g1
- dsr1 pool b00: notch426-15885233-g2
- dsr1 pool b11: notch472-15874517-g0

**Method.** `code/interruptions.py` parses every
`data/fleet/logs/<worker>.worker.log`. A **unit run** goes from `<unit>: sending N requests` to
`done <unit>` or `helped <unit>`. A run that ended any other way is *interrupted*: a new worker
process, the next unit, the log stopping, or `SERVER DIED` during the run.

- **Startup-only server deaths.** 42 `SERVER DIED` lines name a base unit. 41 of them died while
  the server was starting, before any request was sent (§6.5); the remaining one is the 18:07
  line.
- **Requests in flight, old code** (no "in flight" in the progress lines). Computed as
  min(1.5 × `--max-num-seqs`, N − this run's error-free records of the unit). The runner sends its
  todo list through that many FIFO slots.
- **Requests in flight, new code** (`f8b975b`). The last `k in flight` progress reading, taken at
  most 60 s before the end.
- **Cross-check.** vLLM's own last `Running: X reqs, Waiting: Y reqs` line in the worker's server
  log gives X + Y = 10,151, against 10,309 from the two counts above. The 18:06–18:07 rows are
  excluded from both.
- **"Being generated at the cut".** That `Running` X. For the 18:06–18:07 rows it is instead the
  aborted records with `completion_tokens` > 0.
- **Distinct requests.** The sent set is a prefix of the todo list in `base.jsonl` order, which
  identifies them. For the 6 new-code runs it is approximate: there they are the first k requests
  still open.
- **Check that every request came back.** Every request open at an interruption has a kept record
  that started after it.

The one approximation is that the engine's `Running` count is a reading taken at most 10 s before
the cut.

### 5.2 Error records from 10 Oct 18:06–18:07 (carried over from Response 1 §7.6)

These are base records of gpt-oss-120b-low and -medium:

- 559 in-flight requests answered `abort`: 271 low and 288 medium. 512 of them had already
  generated tokens.
- 1,167 connection errors over 584 low requests whose server was already down. These never reached
  an engine.

The error lines stay in the per-worker parts. Every one of these requests was re-run, and
`pipeline.py` keeps the error-free record.

- **Medium** (cal b00 on grn075-g3, first abort 18:07:02): nothing of that run had been kept
  before the abort, so its 288 re-draws select nothing.
- **Low** (rec b00 on grn075-g1, first abort 18:06:47): one error-free record of that unit had been
  kept before the abort, so §5.1 counts its 256 as being in a run that kept other draws.

(`code/records.py`, `code/interruptions.py`.)

### 5.3 The runner changed during the phase: unit helpers (`f8b975b`, 12 Oct 00:51)

`runner.py` and `fleet.py` changed once after Response 1, in `f8b975b`. What changed:

- An idle worker can help a running unit through per-request claims (`data/fleet/help/`).
- A worker sends a request only while it holds that request's claim, and keeps the result only
  while the claim is still its own.
- The owner paces itself to its engine's running count + 16.

What did not change:

- The request payload: prompt token ids, `sampling_body` (every sampling parameter, the seed and
  `max_tokens`), the endpoint and the record fields. The diff does not touch `_complete`,
  `sampling_body` or `prompt_ids`.

How it played out:

- Fleet workers picked the code up between units at 00:49–00:51 (logged as `code changed, exiting
  for a restart`). Old-code owners kept their units until the 03:03 SIGTERM (§5.1).
- 11 helper runs on base units all finished (`helped …`).
- No request in any cell has two error-free records.
- The other commits to `code/` between Response 1 (`3731c4e`) and the end of the phase touched none
  of the code that writes base records. They changed:
  - `comp_job.sh` (Instructions 5/6) and the ldexp patch;
  - `giants.py`, `gpu_watch.sh`, `bench_giant.py`, `tune_moe.py` and `restart_slot.py`;
  - the task lists.
- Fleet workers restart between units when `runner.py`, `fleet.py` or `comp_job.sh` change. Every
  `code changed, exiting for a restart` line in the worker logs follows one of these, never a unit
  in progress: a finished unit (or the server stop after one), a worker start, a gate decision, a
  written file, or a failed server start. So no code-change restart cut a unit.

The code is `Response_for_experiments/response_1/code/` at `f8b975b`. It is not copied into
`response_2/`.

### 5.4 Carried over from Response 1, unchanged

- The tokenizer and decoding path (§7.2).
- The HTTP server with every sampling parameter sent explicitly (§7.3).
- Per-worker record parts merged into `data/records/base/<model_key>.jsonl` (§7.4). This merge was
  `collect.py`'s, on 13 Oct 00:52, of 105 part files.
- Each cell's base phase started as soon as its own gate decided (§7.8).
  - First records: gpt-oss low 10 Oct 18:03, medium 18:07, high 18:23, skywork 18:43, qwen
    19:09, olmo 20:06; dsr1-qwen3-8b 11 Oct 01:03.
  - The scheduler orders units calibration → recent → pool, and an idle card takes the first unit
    in that order that no other worker holds. So pool records began on 11 Oct at 14:04, before dsr1-qwen3-8b's last
    calibration record (14:55) and last recent record (19:30). Every other cell's calibration and
    recent had finished by 07:57 that day.
  - Instruction 2 §3's "if time is short" order never had to apply: every cell finished.

## 6. Observations

1. **Replies without an answer** (`code/unanswered.py`). The table breaks down each cell's
   unanswered kept records. It uses `pipeline.py`'s own `reply_content` and `extract_answer` on the
   kept text. Each cell's total equals the count of `answered` = false in
   `base_summary.graded.parquet`.

   | `model_key` | unanswered | truncated, no answer | finished, `\boxed{}` not an integer | of which an equation ending in an integer | finished, reply without `\boxed{}` | finished without `</think>` |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 218 | 167 | 41 | 0 | 7 | 3 |
   | skywork-7b | 208 | 95 | 109 | 0 | 1 | 3 |
   | olmo3-7b-think | 126 | 47 | 66 | 0 | 13 | 0 |
   | dsr1-qwen3-8b | 188 | 119 | 69 | 0 | 0 | 0 |
   | gptoss-120b-low | 223 | 0 | 223 | 65 | 0 | 0 |
   | gptoss-120b-medium | 218 | 0 | 218 | 101 | 0 | 0 |
   | gptoss-120b-high | 290 | 140 | 149 | 66 | 1 | 0 |

   - **gpt-oss-120b's equation boxes.** Response 1's Observation 1 pattern recurs at scale: 232 of
     its unanswered replies box an equation whose last `=` side is an integer. Examples:
     `\boxed{13+85=98}` (high, `tm2:de9f9b5f7e8e`, sample 1) and `\boxed{a+b = 507+3 = 510}`
     (high, `aime-2025:12`, sample 2). They count as unanswered. Whether to read the value after the
     last `=` is still a grading decision for the team.
   - **Four truncated replies do count as answered:** qwen35-4b 2 and skywork-7b 2. They closed
     `</think>` and boxed an integer before the length limit cut the reply section, so
     `pipeline.py` grades them. That is why the truncated counts here (167, 95) are 2 below the
     summary's truncation (169, 97).
   - **Other models.** They box fractions, radicals and powers, for example `\dfrac{487}{3}` and
     `2^{625}`.
   - **Six replies stopped with EOS before `</think>`** (qwen35-4b 3, skywork-7b 3), so they have
     no answer. The smoke test had none of these.
2. **Truncation is above the smoke values** for four cells (§3, check 3). The smoke set was 9
   problems per cell, so a difference of one or two replies there is 0.014–0.028.
3. **Mixed hardware per cell** (§4). The cells ran on four GPU architectures: Ampere, Ada, Hopper
   and Blackwell. vLLM picks kernels per architecture, so draws are not bitwise reproducible across
   cards, just as they are not across server loads (Response 1, Observation 3).
   - **Dense models:** the server logs checked show `FLASH_ATTN` attention on every card type.
   - **gpt-oss-120b:** `FLASHINFER` attention on the RTX PRO 6000 Blackwell cards but `TRITON_ATTN`
     on the A100s. Its MXFP4 MoE backend was `MARLIN` on both. The A100s produced 3,584 of
     gpt-oss-120b-low's kept records, 2,824 of medium's and 968 of high's (§4).
   - **Outside base:** gpt-oss-120b servers on H200 and H200 NVL cards (the variant phase; no
     base records) chose `FLASH_ATTN` and the `TRITON` MXFP4 backend.
   - All of the above is from `code/server_logs.py`.
4. **No base grading used the invalid keys.** Until 13 Oct 00:51 an invalid `data/derived/keys.json`
   (from the 12 Oct 18:40 GLM incident, Response 3) was still in `data/derived/`. It was moved
   before this summary ran (00:52).
5. **Server start failures.** 41 server starts for base units died before `server ready` (rc 1,
   `EngineCore failed to start`), so none sent a request:

   - **dsr1-qwen3-8b: 33.**
     - 18 on 24 GB cards: grn082 RTX PRO 4000 ×6 and notch414 RTX A5500 ×12. Every failed engine
       in these server logs reports vLLM's `ValueError` that the KV cache cannot hold one sequence
       of the server length (106,496 tokens).
     - 15 on grn030 cards next to the giants, 12 Oct 11:15–11:52: five workers, three tries each.
       Each failed engine reports vLLM's `ValueError` that free memory on the device is below the
       requested fraction.
   - **olmo3-7b-think: 7.** grn082 ×3 and notch414 ×3 (the same KV-cache `ValueError` at 65,536),
     plus notch472 ×1 on 11 Oct 14:03.
   - **skywork-7b: 1.** notch474, 11 Oct 14:02.

   The units ran on other cards.

## 7. Files

### Files in Response_for_experiments/response_2/

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_2/base_summary.csv` | 812 | `198f074bd382a3fb21965de2fd06a6497d2cc1c0d6e3c6ce36bb96bbc52eb069` |
| `Response_for_experiments/response_2/base_summary.graded.parquet` | 1190132 | `839d4ce87552c4186aeb6db301899fe9f2492fc1d5bdd3d6ebcc9d4ede987a90` |
| `Response_for_experiments/response_2/base_summary_keyed.csv` | 811 | `c2fb56c0b497dbaad7e7d8389f100e488f756c5b0670f1f83cd7d8d4dfe2e60d` |
| `Response_for_experiments/response_2/base_summary_keyed.graded.parquet` | 1190916 | `a4222e7c8f22aa0b65709428eccb7bd779d0ee01846282598d355e611fc773ba` |

- **`base_summary.graded.parquet`:** 37,632 rows, one per completion. It holds request fields,
  `finish_reason`, token counts, `answer`, `gold`, `answered`, `truncated` and `correct`, and no
  text.
- **`sha256.md`:** the same lists. `collect.py` wrote the first two; the `code/` list is appended
  in its format.
- **`code/`:** the analysis scripts below. The runner itself changed only as §5.3 describes, and
  that code is in `Response_for_experiments/response_1/code/`.

### Code (`Response_for_experiments/response_2/code/`)

These scripts are read-only, run on CPU with the repository's `.venv`, and resolve their own paths
(any working directory). Each prints the tables it is listed with. The base summary itself
(§3) and the file hashes come from `Response_for_experiments/response_1/code/collect.py 2`.

- **`common.py`:** the shared paths, the host → GPU map (from `sinfo` GRES, read 13 Oct), and the
  record readers, including `pipeline.load_records`' kept-record rule.
- **`records.py`:**
  - §1 and §3 checks 1–3: completeness, errors, engine, truncation against the smoke test;
  - §2: `max_tokens` from the sidecars, and the card memory each worker logged;
  - §4: throughput, and kept records per GPU type;
  - §5.2: the 18:06–18:07 error records;
  - §5.3: no request with two error-free records;
  - §5.4: split timing.
- **`interruptions.py`:**
  - §5.1: the interrupted runs, the per-cell and per-cause tables, the distinct-request
    reconstruction and the engine cross-check; with `--sacct`, the `sacct` match of every
    preemption or time-limit event;
  - §5.3: code-change restarts and helper runs;
  - §6.5: the `SERVER DIED` tally and its errors.
- **`unanswered.py`:** §6.1. It reads the full texts and checks its totals against
  `base_summary.graded.parquet`.
- **`server_logs.py`:** §2 (revisions, binary, dtype, tp/pp) and §6.3 (attention and MXFP4
  backends by GPU type).

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_2/code/common.py` | 5381 | `9eef20620041c161b12d98209f0bd4d19253eefbbff5da0addc45a255a1c36c5` |
| `Response_for_experiments/response_2/code/interruptions.py` | 19943 | `e46f6941cd6cd27720999f89a4e2b88b75481f1f3475d4f86def6f19fa29f49f` |
| `Response_for_experiments/response_2/code/records.py` | 9392 | `3dfc2c2141da09eb2adfdc69f0788d999e8ffe4028b758e67155367ea558e1fa` |
| `Response_for_experiments/response_2/code/server_logs.py` | 4376 | `eaf5d809175d990f79e79af54b3b932f9bb253f46c7eace10c6d65cb4ca340dd` |
| `Response_for_experiments/response_2/code/unanswered.py` | 4309 | `747431cb44d90380d7f1730c4bf064c2de1d11f72a522e6193509ff82243008e` |

### Kept on this machine (not committed)

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/base/dsr1-qwen3-8b.jsonl` | 531121707 | `b8d094044d32d4c0f5d6e6a4325e11120821ebf105e5c63f539d1f2924b63b5b` |
| `data/records/base/gptoss-120b-high.jsonl` | 228099424 | `9b740a6ff404549597f0d65bb8c4d761620e47f3f8304e5d6df6cf51207e8ebd` |
| `data/records/base/gptoss-120b-low.jsonl` | 26014566 | `d2b6af9ee4c76e57a9e8d669ff8c3d9c9cae840d3578533f4c66047857d0d2ce` |
| `data/records/base/gptoss-120b-medium.jsonl` | 70789228 | `4881d1375f46fe4b04bc07a26eef53c4c7829cec83072401e88b9bd74a6621dd` |
| `data/records/base/olmo3-7b-think.jsonl` | 253536093 | `6c82f9f731291e2b31e490de1ce73091653996c5ae79030691904b42108d3952` |
| `data/records/base/qwen35-4b.jsonl` | 417504790 | `7003925887c79c55b37593c68ada47ed45b326060b072b007db94e07ae00d661` |
| `data/records/base/skywork-7b.jsonl` | 192379939 | `ad675e13c8128668e8d80dbd867b2c2612d61282d21b1530d2da9aa8e19ed47f` |

These are the byte concatenation, in sorted order, of the 105 per-worker parts under
`data/fleet/parts/base/<model_key>/`. Those parts are also kept, together with their id sidecars
under `data/fleet/ids/base/`.
