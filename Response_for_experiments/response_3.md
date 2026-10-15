# Response 3 — Rewritten problems: generate, verify, accept (experiment M1, gate G-M1) — *partial*

Run on CHPC (University of Utah) granite node grn030 (8× H200), 10–14 Oct 2026, by the team's
Claude Code session on the runner's side. Times are MDT (UTC−6).

*Partial.* Steps A and B are complete for the calibration and recent splits; the pool split is
deferred (§7.1). Step C has finished GLM-5.1's calibration checks and is running DeepSeek-R1's.
Step D (accept) has not run, so G-M1 is pending. This draft is meant to need only the accept
results added later. The numbers for the running step are a snapshot: `collect.py 3` merged its
records on 14 Oct at 22:57.

## 1. Summary

- **Step A is complete for calibration and recent (177 problems).**
  - The panel ran on the originals: 708 completions per panel model (177 × 4).
    `panel-qwen` also has the pool's 1,980, because it finished before the pool was deferred.
  - The generator wrote 3,540 candidates (177 × 4 families × 5).
  - The kept records hold 0 errors.
- **Step B** ran on 13 Oct at 09:35:38–09:35:51, on complete records.
  - **Keys:** 17 consensus answers for the 20 unkeyed calibration problems. 3 stay unkeyed.
  - **Panel solves 128 of 672 originals:** 28 of 36 calibration, 100 of 141 recent, and 0 of 495
    pool. GLM and DeepSeek have no pool originals.
  - **Candidates:** 2,258 passed every check (519 calibration, 1,739 recent).
  - **Requests:** 27,096 `panel_variants` requests, which is 2,076 calibration and 6,956 recent
    per panel model.
- **Step C:**
  - `pv-cal-glm` is done: 2,076 of 2,076, 0 errors, 13 Oct 09:49 to 14 Oct 12:39.
  - `pv-cal-deepseek` has run since 14 Oct 13:12: 962 of 2,076 at 22:57, 0 errors.
  - Both run on an fp8 KV cache (§7.3).
  - Still to come: `pv-cal-qwen`, `accept-cal`, then the recent split in 6 chunks, each with its
    own accept.
- **Survival per family:** pending `accept-cal` (§6).
- **What this means for Instruction 4.** Its calibration rewrites wait for `accept-cal`, which needs
  `pv-cal-deepseek` and `pv-cal-qwen` first. Its recent rewrites wait for each chunk's accept. Two
  parts already run on the fleet, both reported in Response 4:
  - the typo variants, started early;
  - the speculative variant phase on rewrites that passed the mechanical checks.
- **Deviations (§7):**
  - pool deferred;
  - GLM's two out-of-memory failures on 12 Oct: a hang at 14:48 and an engine death at 18:40;
  - an fp8 KV cache for GLM's and DeepSeek's rewrite checks;
  - GLM's own layer split;
  - the recent split checked chunk by chunk;
  - DeepSeek's recent checks split between two nodes (only grn030 has run);
  - programme relaunches;
  - DeepSeek's former placement no longer starts.
- **Step B is unchanged by the new grader.** Re-run in a temporary directory under the current
  `pipeline.py` (`aab7dac`, M3 Amendment 2), it gives byte-identical outputs (§4).

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Instruction:** `instruction_3.md` last changed in `659d06e`. **Runner:** `Response_for_experiments/response_1/code/`. `runner.py` last changed in `f8b975b` (12 Oct 00:51, scheduling only: Response 2 §5.3). `giants.py` changed between steps (§7). The running process (since 14 Oct 12:41) is at `832820a`. **`scripts/pipeline.py`:** Step B ran at `9684ac7` (sha256 `1a86902906c3f28bb007c7032cc3d6b6b6825d0a3e8736d0ad20f8816d968d19`). `collect.py 3`'s summaries ran at `aab7dac` (sha256 `1f34ee4cb85162855a44f9a764e37dcf35489db31c88b740b91967bf9bc8e507`). **Collected:** at `f9f7307`, 14 Oct 22:57. |
| Engine, every `model_key` | **vLLM 0.30.0**: every Step A–C record line has `engine` = `vllm==0.30.0` (`code/steps.py records`). Environment as in Response 1 §2. |
| Precision | **Weights:** FP8 as released. Every launch that got as far as initializing an engine logged `quantization=fp8`, `dtype=torch.bfloat16`. **KV cache:** bf16 (`kv_cache_dtype=auto`) for the originals and the generator. **fp8** for every Step C record so far (§7.3). |
| `max_tokens` | 65,536 for the three panel models and 4,096 for the generator, from `response_1/max_tokens.json`. Every id-sidecar line of every Step A–C record carries that value. |
| Hardware | grn030 (Slurm job 2063860): 8× NVIDIA H200 141 GB, capped by the site at 200 W per card. **GPU 2 runs hottest.** Qwen and DeepSeek always ran over the other 7. GLM's first `orig-glm` run used all 8, and no panel step has run on GPU 2 since; the 8-card fallback was tried for DeepSeek and did not start (§7.8). The generator is tensor-parallel over all 8 cards. A second node, grn074 (job 2153134, 8× RTX PRO 6000), ran `giants.py` from 12 Oct 13:32 until its preemption at 17:41. It never ran a step (§7.6). |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 |
| Dates | **Step A:** first server launch 10 Oct 17:59:41; first send 18:54:51 (the smoke requests; the originals at 19:01:43); last record 13 Oct 09:35:38. **Step B:** 13 Oct 09:35:38–09:35:51. **Step C:** from 13 Oct 09:49:48, running. |

## 3. Step A

`pipeline.py summary --records "data/records/panel_originals/*.jsonl" "data/records/generation/*.jsonl"`,
run by `Response_for_experiments/response_1/code/collect.py 3` on 14 Oct 22:57 (with
`--out data/derived/generation_summary.csv`), as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| generation | generator | 3540 | 0 | 0.000 | 0.000 | 3480 | 0.000 | 131.147 |
| panel_originals | panel-deepseek | 708 | 0 | 0.992 | 0.000 | 696 | 0.813 | 22424.273 |
| panel_originals | panel-glm | 708 | 0 | 0.895 | 0.103 | 696 | 0.879 | 24933.929 |
| panel_originals | panel-qwen | 2688 | 0 | 0.938 | 0.011 | 2676 | 0.887 | 16483.108 |

- **Keys used for this grading.** `keys.json` from Step B: official answers plus 17 consensus
  answers. `keyed` counts every completion except those of the 3 calibration problems without
  any key: 174 × 4 for DeepSeek and GLM, 669 × 4 for Qwen, and 174 × 20 for the generator.
- **The `generator` row is not a grade.** Its replies are rewritten problems, as in Response 1 §5.
- **`panel-qwen` covers 672 problems, the others 177.** Its pool originals finished on 11 Oct at
  10:12, before the pool was deferred at 19:10 that day (§7.1).

**Per step** (`code/steps.py runs launches records`). A run goes from the giants' log line that
sends a step's requests to its result line, or to the cut. Placement columns:

- **cards:** pipeline (pp) or tensor (tp) parallel over the cards listed;
- **mem:** `--gpu-memory-utilization`;
- **seqs:** `--max-num-seqs`;
- **chunk:** `--max-num-batched-tokens`, where set;
- **layers:** layers per pipeline stage, as vLLM logged them. GLM's 13,11,11,11,11,11,10 in §5 is
  set by `giants.py` instead (§7.4).

"KV" is vLLM's logged `GPU KV cache size`. "tok/s" is the completion tokens of the run's error-free
records over the run's wall time. "vLLM" is the median of vLLM's own `Avg generation throughput`
lines while it ran anything, per launch, so it includes the smoke requests.

| step | run | placement | KV (tokens) | records in the run | completion tokens | tok/s | vLLM tok/s |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `orig-qwen` | 10 Oct 20:59:30 → 11 Oct 10:12:50 | pp 7 over GPUs 0, 1, 3–7; mem 0.88, 1,536 seqs; layers 8,8,9,9,9,9,8 | 8,994,816 | 2,688 (cal 144, rec 564, pool 1,980) | 44,306,593 | 931 | 1,059 |
| `orig-deepseek` | 11 Oct 10:32:06 → cut 19:07 | pp 7 over GPUs 0, 1, 3–7; mem 0.88, 1,536 seqs; layers 8,9,9,9,9,9,8 | 703,888 | 324 (cal 144, rec 180) | 6,714,053 | 216 | 221 |
| | 11 Oct 19:16:11 → 12 Oct 03:33:04 | the same cards and split; mem 0.95, 512 seqs, chunk 4,096 | 1,844,464 | 384 (rec) | 9,162,332 | 307 | 255 |
| `generation` | 12 Oct 04:34:15 → 04:46:15 | tp 8 over all 8 cards; mem 0.95, 512 seqs, `--max-model-len 12288` | 94,368 | 3,540 (cal 720, rec 2,820) | 464,260 | 645 | 641 |
| `orig-glm` | 12 Oct 05:15:34 → hung 14:48:37 | pp 8 over all 8 cards (GPU 2 included); mem 0.95, 512 seqs, chunk 4,096; layers 9,10,10,10,10,10,10,9 | 3,198,720 | 264 | 3,475,058 | 97 (to 15:12) | 233 |
| | 12 Oct 15:18:30 → died 18:40:12 | pp 7 over GPUs 0, 1, 3–7; mem 0.95, chunk 4,096; layers 11,11,11,11,11,12,11 | 1,378,176 | 56, and 388 errored | 1,021,185 | 84 | 264 |
| | 12 Oct 19:48:28 → 13 Oct 09:35:38 | the same cards and split; mem 0.92, chunk 2,048 | 1,130,880 | 388 | 13,156,979 | 265 | 230 |

The two throughput columns measure different things:

- **"tok/s"** counts only replies that finished. A run cut with requests open lost the tokens those
  requests had generated, which is why the two columns differ most for GLM's first two runs.
- **"vLLM"** is a median of 10-second readings, not a mean.

Totals of the kept records:

| `model_key` | kept, error-free | cal / rec / pool | error lines (all superseded) | finish stop / length | completion tokens | step marker (`data/fleet/giants/*.done`) |
| --- | ---: | --- | ---: | --- | ---: | --- |
| panel-qwen | 2,688 | 144 / 564 / 1,980 | 0 | 2,658 / 30 | 44,306,593 | 11 Oct 10:12:50 |
| panel-deepseek | 708 | 144 / 564 / 0 | 0 | 708 / 0 | 15,876,385 | 12 Oct 03:33:04 |
| panel-glm | 708 | 144 / 564 / 0 | 776 | 635 / 73 | 17,653,222 | 13 Oct 09:35:38 |
| generator | 3,540 | 720 / 2,820 / 0 | 0 | 3,540 / 0 | 464,260 | 12 Oct 04:46:15 |

- No request has two error-free records.
- No error-free record is outside the request file.
- Every finish reason is `stop` or `length`.
- The 4 smoke requests per model went through in the same load as each step: Response 1 §5 and
  §7.5.

## 4. Step B

`python scripts/pipeline.py panel-requests --generation-records "data/records/generation/*.jsonl" --panel-records "data/records/panel_originals/*.jsonl"`,
run by `giants.py`'s `panel-requests` step on 13 Oct 09:35:38–09:35:51 (`orig-glm` had finished at
09:35:38 with 0 errors). As printed in `data/fleet/logs/grn030-2063860-giants.log`:

```text
wrote data/requests/panel_variants.jsonl (27096 rows)
keys: 17 consensus answers for 20 unkeyed problems
panel solves 128 of 672 originals
| family | answer-leak | boxed | length | numbers | ok | panel-cannot-solve-original | unchanged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 6 | 5 | 2 | 0 | 625 | 240 | 7 |
| domain | 0 | 5 | 44 | 195 | 463 | 176 | 2 |
| rename | 0 | 5 | 0 | 129 | 557 | 194 | 0 |
| rephrase | 0 | 5 | 6 | 21 | 613 | 237 | 3 |
wrote 27096 panel_variants requests
```

The three outputs the instruction asks for:

1. **Key count:** 17 consensus answers for 20 unkeyed problems. All 20 are calibration problems, and
   3 stay unkeyed.
2. **Panel solve count:** 128 of 672 originals.
3. **Check results by family:** the table above. There is no `no-problem-block` column because
   every one of the 3,540 generator replies holds a `<problem>` block.

The `panel_variants` request count is 27,096 = 2,258 candidates × 3 panel models × 4 samples.

**By split** (`code/steps.py stepb`):

| split | problems | with records of all three panel models | panel solves |
| --- | ---: | ---: | ---: |
| calibration | 36 | 36 | 28 |
| recent | 141 | 141 | 100 |
| pool | 495 | 0 (panel-qwen only) | 0 |

| split | family | answer-leak | boxed | length | numbers | ok | panel-cannot-solve-original | unchanged |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cal | distract | 0 | 0 | 0 | 0 | 140 | 40 | 0 |
| cal | domain | 0 | 0 | 7 | 24 | 117 | 32 | 0 |
| cal | rename | 0 | 0 | 0 | 27 | 124 | 29 | 0 |
| cal | rephrase | 0 | 0 | 1 | 1 | 138 | 40 | 0 |
| rec | distract | 6 | 5 | 2 | 0 | 485 | 200 | 7 |
| rec | domain | 0 | 5 | 37 | 171 | 346 | 144 | 2 |
| rec | rename | 0 | 5 | 0 | 102 | 433 | 165 | 0 |
| rec | rephrase | 0 | 5 | 5 | 20 | 475 | 197 | 3 |

`panel_variants.jsonl` holds 2,076 calibration and 6,956 recent requests for each panel model
(519 and 1,739 candidates). It has no pool requests, because no pool problem is solvable without
GLM and DeepSeek records.

**Re-run under the current grader.** `pipeline.py` changed after Step B (`aab7dac`, 13 Oct 16:44,
M3 Amendment 2: the last side of an equation in a box). `code/steps.py stepb` re-ran
`cmd_panel_requests` in a temporary directory on the same records. Results:

- `keys.json` and `candidates.parquet` are identical.
- `panel_variants.jsonl` is byte-identical.
- 0 of the 4,104 graded answers change; 247 have no integer answer under either grader.

So the amendment changes nothing in Step B. `accept` will run with it.

## 5. Step C

`pipeline.py summary --records "data/records/panel_variants/*.jsonl"`, run by `collect.py 3` on
14 Oct 22:57 (with `--out data/derived/panel_summary.csv`), as printed. **Partial:**
`panel-deepseek` is mid-step, and `panel-qwen` has not started.

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 962 | 0 | 0.983 | 0.000 | 962 | 0.905 | 17977.292 |
| panel_variants | panel-glm | 2076 | 0 | 0.946 | 0.041 | 2076 | 0.913 | 23167.937 |

`accuracy` is the share of single completions whose answer equals the original problem's key. It
is not survival. Survival needs every panel model's strict modal answer over its 4 samples, and
comes from `accept` (§6).

| step | run | placement | KV (tokens) | records | completion tokens | tok/s | vLLM median: generation tok/s, Running, Waiting |
| --- | --- | --- | ---: | --- | ---: | ---: | --- |
| `pv-cal-glm` | 13 Oct 09:49:48 → 14 Oct 12:39:25 | pp 7 over GPUs 0, 1, 3–7; mem 0.90, 512 seqs, chunk 2,048; layers 13,11,11,11,11,11,10 (§7.4); **fp8 KV cache** | 2,803,456 | 2,076 of 2,076, 0 errors (stop 1,990, length 86) | 48,096,638 | 498 | 432, 129 (max 512), 569 |
| `pv-cal-deepseek` | 14 Oct 13:12:19 → running | pp 7 over GPUs 0, 1, 3–7; mem 0.87, 1,536 seqs; layers 8,9,9,9,9,9,8; **fp8 KV cache** | 3,457,664 | 962 of 2,076 at 22:57 (966 at 23:08), 0 errors | 17,294,155 (at 22:57) | ≈ 489 | 467, 177 (max 1,536), 1,171 |

**Still to run, in `giants.py`'s order:**

1. `pv-cal-qwen` (2,076 requests);
2. `accept-cal`;
3. six recent chunks, each with three panel steps and then `accept-rec<c>` (6,956 requests per
   panel model in all; table in §7.5).

`pv-pool-*` is deferred.

## 6. Step D / G-M1

**Pending `accept-cal`.** `giants.py` runs it on whichever node is free once `pv-cal-glm`,
`pv-cal-deepseek` and `pv-cal-qwen` are all done. Its steps:

1. It merges the record parts into `data/records/panel_variants/`.
2. It runs Step D on a calibration-only copy of those records (`giants.panel_records_through(0)`):

   ```bash
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-0-None-<host>-<pid>/*.jsonl"
   ```

   This is the instruction's command, `--panel-records "data/records/panel_variants/*.jsonl"`,
   restricted to calibration records. Until the recent checks start, both hold the same records.
3. It runs Instruction 4's `variant-requests --base-records "data/records/base/*.jsonl"`.

**What will be reported** (added to this response after `accept-cal`, then after each
`accept-rec<c>`):

- **The G-M1 table.** `g_m1.csv` as a table, as printed: per family, `candidates`,
  `passed_checks`, `verified`, `confirmed`, `selected`, `survival` = confirmed / verified, and
  `problems_with_4`.
- **The verdict.** Survival per family against the pre-registered bar of ≥ 0.90. Nothing is
  dropped or patched.
- **Two things to read alongside `g_m1.csv`** (from `cmd_accept`'s code):
  - `candidates` and `passed_checks` count every row of `candidates.parquet`, recent included,
    while `verified`, `confirmed` and `selected` cover only the calibration records `accept-cal`
    sees. The response will add the same columns restricted to calibration, from
    `variants.parquet`.
  - `typos` rows have `verified` = 0 by construction, so their `survival` is empty.
- **The human check.** `human_check.md` (10 selected variants per family, chosen by hash), with
  the answer fields left blank for the team.
- **The record summary.** `panel_summary.csv` regenerated on complete calibration records.

## 7. Deviations

Every one is in `data/fleet/observations.md` with its time. The counts are from `code/steps.py`.

### 7.1 Pool split deferred

- **The decision.** The user decided on 11 Oct to defer the pool. The commit, `ce492fb` (11 Oct
  19:10), records it as the team's decision. `giants.py` sets `MAX_SPLIT = 1` and
  `DEFERRED = {pv-pool-glm, pv-pool-deepseek, pv-pool-qwen}`. Its comment says the pool's rewrite
  checks alone would need about 50 days of giant time, and grn030's allocation ends on 19 Oct.
  Instruction 3 §4 "Partial completion" covers this: calibration and recent go through all four
  steps before pool.
- **What ran:**
  - `panel-qwen` had already finished all 2,688 originals.
  - `panel-deepseek`'s first run had sent the pool too. It was cut at 19:07 before any pool record
    (§7.7), and the pool was never sent again.
  - `panel-glm` and the generator ran calibration and recent only: 708 and 3,540 requests, out of
    2,688 and 13,440.
  - The generator's 9,900 pool requests, and every pool rewrite check, are unrun.
- **Instruction 4.** The pool's typo variants are also skipped on the fleet, since 13 Oct 16:25
  (user decision, `f60d078`). That is reported in Response 4.

### 7.2 The 12 Oct GLM incidents

**14:48, the engine hangs.** This was GLM's first `orig-glm` run: pp 8 over all 8 cards, mem 0.95.

- **The failure was out of memory.** At 14:48:36, torch's allocator on rank 1 logged
  `memory allocation failed with OOM on device 1 while trying to allocate 3487563776 bytes (free:
  1058013184 ...)`, that is 3.25 GiB wanted and 0.99 GiB free.
- **Then the pipeline stalled.** At 14:48:37 stage 1 raised `RuntimeError: torch_call_dispatcher(
  "aten::new_empty", ...) API call failed` inside FlashAttention's MLA forward. Stage 2 followed
  with tensor-size mismatches. The engine then generated nothing, and NCCL's watchdog timed out a
  `pp_broadcast` at 14:58:36.
- **The restart.** The programme restarted at 15:12:38 on the two-node `giants.py`, with GLM over
  the 7 healthy cards.
- **Open at the cut:** 444 requests (cal 30, rec 414). 264 records of that run had been kept.
  vLLM's reading after the exception (14:48:50) was Running 98, Waiting 346.
- **Re-draws.** All 444 were sent again at 15:18:30. The 98 being generated had a first draw
  that had not finished. In a run that kept other draws, re-drawing them keeps short first draws
  and re-rolls long ones, the bias Response 2 §5.1 describes.
- **observations.md is corrected here.** It estimated "~316 in-flight" for this hang. The logs
  give 444 open, 98 of them running.

**18:40, out of memory.** This was GLM's second `orig-glm` run: pp 7, mem 0.95, 4,096-token chunks.

- **The failure.** At 18:40:12, torch's allocator on rank 5 logged an OOM: 3,219,128,320 bytes
  wanted (3.00 GiB), 678,428,672 free (0.63 GiB). observations.md's "3.2 GiB wanted, 0.7 free" is
  the same pair in GB. The worker then raised the same `aten::new_empty` error, and vLLM logged
  `EngineDeadError`. vLLM's reading at 18:40:12 was Running 31, Waiting 357.
- **The requests became error records.** vLLM answered the 388 open requests with HTTP 500 before
  its process exited. The retry pass then met a dead server (connection errors). So
  `panel_originals/panel-glm` holds 776 error lines for 388 requests (cal 8, rec 380). None has
  `completion_tokens` > 0.
- **The bad chain that followed:**
  - `giants.py` marked `orig-glm` done.
  - `panel-requests` ran on those records at 18:40:14 and printed `keys: 14 consensus answers for
    20 unkeyed problems`, `panel solves 62 of 672 originals` and 12,924 `panel_variants` rows.
  - A relaunch onto `giants.py` v2 (`43d3b67`) at 18:42:46 restarted `pv-cal-glm`. Its server died
    in the first prefill burst (18:48:43), after an allocator OOM on rank 5 (1.68 GiB wanted,
    1.04 GiB free). All 1,836 requests got two error lines each (3,672 lines, all calibration). The
    step was marked done at 18:48:48.
  - `pv-cal-deepseek` then started: placement 0 failed on cards still in use, and placement 1
    failed with the same `aten::new_empty` error. Placement 2 sent 1,836 requests at 19:27:17.
    At 19:32:50 vLLM read Running 762, Waiting 1,074. The programme was stopped at 19:33 with 0
    records written.
- **The repair** (19:34–19:42, `e51b79f`, relaunched at 19:41:59):
  - Errors left by a server that has exited, or that fails `/health`, now count as a server death,
    so the step restarts and resends instead of finishing.
  - GLM moved to mem 0.92 with 2,048-token chunks.
  - The three done markers and the derived files built from the errored records were set aside in
    `data/fleet/invalid/glm_oom_10121934/`. The orig-glm marker read 12,455 s; panel-requests,
    17 s; pv-cal-glm, 361 s.
  - `orig-glm` then resent the 388 at 19:48:28. All 388 finished with 0 errors by 13 Oct 09:35:38.
    Of those 388, the 31 that were being generated at 18:40 are re-draws in a run that had kept
    56 others.
- **Every error line is superseded.**
  - Each of the 388 original requests and of the 1,836 rewrite requests has a later error-free
    line, and `pipeline.load_records` keeps that one.
  - All 12,924 request ids of the set-aside 12 Oct file are in today's 27,096-row file.
- **13 Oct finding: copied, not moved** (00:51, new runner session). The 19:34 repair had copied
  the derived files rather than moving them. `keys.json`, `candidates.parquet`,
  `graded_panel_originals.parquet` and `panel_variants.jsonl` were still live, byte-identical to
  the set-aside copies. They were moved to `invalid/glm_oom_10121934/live_copies_moved_10130051/`.
  `code/steps.py errors` lists every set-aside file with its sha256; each live copy is identical to
  its twin.
  - Before they were moved, no `pipeline.py` summary, accept or labels run read them.
    `early_typos.py` used a temporary directory.
  - `status.py`'s projection did read `candidates.parquet` (observations.md).
  - Step B rebuilt all four files on 13 Oct at 09:35 from complete records.

### 7.3 fp8 KV cache for GLM's and DeepSeek's rewrite checks

**The decisions.**

- **GLM-5.1:** test, then switch, decided by the user on 13 Oct (`db82394`, 02:01).
- **DeepSeek-R1:** the same, decided by the user on 13 Oct at 14:30 (`832820a`, 16:03).
- **Scope.** Only the KV cache changes. Weights stay FP8 as released, and activations bf16. The
  originals keep the bf16 cache they ran on. fp8 applies on grn030 only, and only to the
  `panel_variants` steps of these two models.

**The check** (`response_1/code/kv_check.py`, run by `giants.py` on every fp8 start, before any
request is sent):

1. **Reference.** Once per model, a fresh bf16 server with nothing else queued scores 3 of the
   model's own finished answers to the originals. The answers are 3,000–12,000 tokens long and
   chosen by sha1 of the request id. Each gets its mean negative log-likelihood per token (NLL),
   computed from `prompt_logprobs` with nothing sampled. Each answer is scored twice, to see how
   much the score moves on the same cache. The reference stores this server's KV cache size and
   placement.
2. **Capacity.** The fp8 server's logged KV cache must be ≥ 1.25 × the reference placement's.
3. **Numerics.** Each answer's NLL on the fp8 server must be within 0.02 + 5% of its bf16 value.
4. **Failure.** A failed check, or an fp8 server that dies mid-step, ends fp8 for that model: a
   marker file, and bf16 from then on.

**References** (`data/fleet/giants/kvtest/*_bf16_ref.json`):

| reference | written | placement | bf16 KV | answer | answer tokens | NLL | repeat |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `glm_bf16_ref.json` | 13 Oct 09:43:53 | 0: pp 7, mem 0.92, chunk 2,048, layers 13,11,11,11,11,11,10 | 1,935,872 | `brumo-2025:8` s2 | 10,065 | 0.25481 | 0.25464 |
| | | | | `brumo-2025:9` s2 | 7,930 | 0.30569 | 0.30585 |
| | | | | `tm2:4fb5cc7c784b` s1 | 11,314 | 0.33680 | 0.33880 |
| `deepseek_bf16_ref.json` | 14 Oct 13:06:04 | 2: pp 7, mem 0.88, 1,536 seqs | 473,504 | `smt-2025:45` s2 | 10,478 | 0.23179 | 0.23179 |
| | | | | `smt-2025:12` s1 | 10,657 | 0.21258 | 0.21258 |
| | | | | `tm2:4bd31ff2f0e0` s3 | 7,133 | 0.17282 | 0.17282 |

**Checks** (`check-1013094947.json`, which is GLM's and predates the file's `model` field, and
`check-deepseek-1014131217.json`):

| model | check | fp8 server | fp8 KV | ratio to reference | NLL fp8 | fp8 − bf16 | tolerance | result |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| panel-glm | 13 Oct 09:49:37 | mem 0.90, otherwise the reference placement | 2,803,456 | 1.448 | 0.25477, 0.30540, 0.33813 | −0.00004, −0.00028, +0.00132 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | 14 Oct 13:12:00 | mem 0.87, otherwise the reference placement | 3,457,664 | 7.302 | 0.23191, 0.21237, 0.17266 | +0.00013, −0.00020, −0.00016 | 0.0316, 0.0306, 0.0286 | passed |

What the checks show:

- **GLM's fp8 differences are within bf16's own repeat spread,** which reaches 0.00199 on the third
  answer.
- **DeepSeek's are not repeat noise.** Its bf16 repeats were identical, so its fp8 differences are
  real, though at most 0.0002 nats per token.
- **Capacity:**
  - GLM's fp8 cache is 2.48× the 1,130,880 tokens of the placement that ran `orig-glm`'s last run.
  - DeepSeek's reference placement is not its largest bf16 cache. That was 1,844,464 tokens, in
    `orig-deepseek`'s second run on 11 Oct. Against it, the fp8 cache is 1.87×.
- **The attention kernel changes with the cache.** vLLM picked `FLASHMLA_SPARSE` with the
  `fp8_ds_mla` cache format for GLM, against `FLASH_ATTN_MLA_SPARSE` in bf16. For DeepSeek it
  picked `FLASHMLA`, against `FLASH_ATTN_MLA`. The check scores the fp8 server as it runs, kernel
  included.

**Which records used which cache.** Records carry `kv_cache_dtype`. `giants.py` writes it for
these two models' steps since `db82394`.

| phase / step | model_key | kept, error-free | `fp8` | `auto` | no field |
| --- | --- | ---: | ---: | ---: | ---: |
| `panel_variants` cal (`pv-cal-glm`) | panel-glm | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` cal (`pv-cal-deepseek`, at 22:57) | panel-deepseek | 962 | 962 | 0 | 0 |
| `panel_originals` (all three models), `generation`, smoke | all four | 7,660 | 0 | 0 | 7,660 |

- **Every Step C record so far is fp8.**
- **Records without the field ran on a bf16 cache.** They predate the field, and every launch
  behind them logged `kv_cache_dtype=auto`.
- **The 12 Oct error lines.** `pv-cal-glm`'s 3,672 error lines carry no field. They are superseded
  (§7.2).

### 7.4 GLM's layer split 13,11,11,11,11,11,10 (a GPU-usage choice)

- **What changed.** Since `db82394` (13 Oct), GLM's placements set
  `VLLM_PP_LAYER_PARTITION=13,11,11,11,11,11,10`. vLLM's own split for 7 stages was
  11,11,11,11,11,12,11, and its 12-layer stage set the KV cache for all seven.
- **Why.** The first stage holds the 3 dense layers and the last the LM head. Giving them more and
  fewer layers leaves every MoE-only stage at 11.
- **Evidence** (`code/steps.py launches`):
  - Both launches since then log no partition line of vLLM's own; every other pipelined launch
    does.
  - Their per-stage weights are 95.42, 101.67 ×5 and 94.21 GiB. vLLM's split gave 76.95,
    101.67 ×4, 110.90 and 103.44.
  - The KV cache was 1,935,872 tokens against 1,130,880 at the same mem 0.92 and 2,048-token
    chunks.
- **No numbers change.** Each layer still runs whole on one card. The split decides which card
  computes which layers, not what is computed. It was in force for `pv-cal-glm` and its bf16
  reference; `orig-glm` never ran with it.

### 7.5 The recent split checked chunk by chunk

- **The decision.** The user decided on 13 Oct to check the recent split chunk by chunk
  (`db82394`, `giants.py` steps version 3).
- **Why.** `giants.py`'s comment gives the reason. At grn030's measured rates, the recent split
  needs some 12–17 days of one node. Model by model, a cut-off would leave no recent rewrite
  confirmed. Chunk by chunk, every finished chunk is accepted and its variant phase starts.
- **How the chunks are cut.** The 141 recent problems, in the order of sha1(problem_id), are cut
  into 6 chunks of 23–24.
- **Order of work.** Each chunk runs its three panel models, then `accept-rec<c>`, after the
  previous chunk's accept. That accept sees calibration plus recent chunks ≤ c.
- **Status.** No recent check has run yet. Requests per chunk:

| chunk | problems | requests per panel model | of which DeepSeek part h (§7.6) |
| ---: | ---: | ---: | ---: |
| 1 | 24 | 1,572 | 924 |
| 2 | 23 | 1,148 | 612 |
| 3 | 24 | 1,172 | 712 |
| 4 | 23 | 904 | 320 |
| 5 | 24 | 1,116 | 672 |
| 6 | 23 | 1,044 | 528 |

### 7.6 DeepSeek's recent checks split 60/40 between nodes, and the panel across two nodes

- **The split.** Since `43d3b67` (12 Oct 16:48), `giants.py` splits DeepSeek's recent checks by
  `sha1(problem_id) % 100 < 60`:
  - **part h** goes to grn030, 3,768 of the 6,956 requests;
  - **part r** goes to an RTX PRO 6000 node, 3,188 requests.
- **The second node.** `c350c5c` and `8ecc0ad` (12 Oct) let a second node run Qwen's and part r's
  checks.
- **Only grn030 has run giants steps.**
  - grn074 (job 2153134) ran `giants.py` as the rtx node from 12 Oct 13:32. Its log says "nothing
    to run here" until the node was preempted at 17:41, with nothing in flight.
  - No 8× RTX PRO 6000 allocation has started since.
  - With no rtx node alive, grn030 runs both parts back to back on one DeepSeek load.

### 7.7 Programme relaunches, and what each interrupted

Restarts of `giants.py` on grn030 after Step A began. Every stop also TERMed the spare fleet worker
on GPU 2, whose typo-variant and speculative units are reported in Response 4.

| stop | why | what was in flight | effect on records |
| --- | --- | --- | --- |
| 10 Oct 19:10, 19:24, 19:44, 20:00, 20:26, 20:43 | Qwen's placement being chosen. The six cut runs used tp 8 (256 seqs, then 512 three times), tp 4, and pp 7 at mem 0.92 with 512 seqs. pp 7 at 0.92 with 1,536 seqs then failed to start (`ncclUnhandledCudaError` after allocator OOM warnings). pp 7 at 0.88 with 1,536 seqs ran the step. | `orig-qwen`: all 2,688 sent each time; vLLM held up to 768 | **none.** No record was written in any of these runs. The last run sent all 2,688 afresh, so nothing is selected. |
| 11 Oct 19:07–19:10 | deploy `ce492fb` (pool deferred; DeepSeek at mem 0.95) | `orig-deepseek` mid-run: 2,364 open (rec 384, pool 1,980). vLLM at 19:07:31: Running 63, Waiting 2,241. | **Re-draws:** the 384 recent requests were resent at 19:16:11, in a run that had kept 324 others. The pool was never resent. |
| 12 Oct 03:33–03:36 | step boundary, `orig-deepseek` → `generation` | Kimi-K2 loading; nothing sent | none |
| 12 Oct 15:12 | after the 14:48 GLM hang | 444 `orig-glm` (§7.2) | re-draws, §7.2 |
| 12 Oct 18:42 | v2 relaunch at the `panel-requests` boundary | `pv-cal-glm`'s server loading; nothing sent | none |
| 12 Oct 19:33–19:42 | the 18:40 repair (`e51b79f`) | 1,836 `pv-cal-deepseek` requests of the invalid file, about 6 min in the engine (Running 762, Waiting 1,074) | **none:** 0 records. All 1,836 ids are in today's file and are being drawn afresh now. |
| **13 Oct 09:35:57** (relaunch23, armed 02:02) | v3 (`db82394`) at the `orig-glm` → `panel-requests` boundary | `pv-cal-glm` had sent its 2,076 requests to the old bf16 server at 09:35:52. vLLM at 09:35:58: Running 512, Waiting 256. | **none:** no record in those 5 s. All 2,076 were resent at 09:49:48 to the fp8 server. |
| **14 Oct 12:39:33** (relaunch25, armed 13 Oct 16:03) | `832820a` (DeepSeek fp8) at the `pv-cal-glm` → `pv-cal-deepseek` boundary | DeepSeek's server loading since 12:39:30; nothing sent | none |

- **observations.md's "nothing in flight" for relaunch23 needs correcting.** Requests had reached
  the engine for at most 6 s. None finished, though, and nothing was kept, so the resend selects
  nothing.
- **Total re-draws in Step A, in runs that had kept other draws:**
  - `orig-deepseek`: 384 resent, of which at most 63 were being generated.
  - `orig-glm`: 444 resent, 98 of them being generated, and then 388 of the same 444 resent again
    after the out-of-memory death, 31 being generated.

### 7.8 DeepSeek's former placement no longer starts (14 Oct)

- **The placement that ran `orig-deepseek`'s second run** (11 Oct 19:10): pp 7, mem 0.95,
  512 seqs, 4,096-token chunks, vLLM's CUDA-graph memory estimate on; KV cache 1,844,464 tokens.
- **Its successor never started on grn030.** Since `1ce5845` (11 Oct 23:21) the placement also
  turns that estimate off. It has not started once:
  - **12 Oct 18:51:** on cards still in use, with the error `NCCL error: unhandled cuda error`.
  - **14 Oct 12:41:** on free cards: `giants.py` logged no wait for busy cards. vLLM sized a
    3,145,264-token cache. Then at 12:49:04, torch's allocator logged OOM warnings on ranks 1–5
    (4.00 GiB wanted, 3.80–3.84 GiB free), and a worker raised `WorkerProc hit an exception` with
    `RuntimeError: torch_call_dispatcher("aten::new_empty", ...)`.
- **The fallback also failed.** The 8-stage pipeline over every card, GPU 2 included, failed the
  same way, with the same 4.00 GiB allocator warnings:
  - 12 Oct 19:18, a start that had begun on cards still in use;
  - 14 Oct 12:57.
- **A likely reading.** With the estimate off, the KV cache takes memory that a 4 GiB allocation
  after sizing then needs. This is inferred from these lines; the cause was not tested.
- **Placement 2 started.** It is pp 7, mem 0.88, 1,536 seqs, the estimate on; KV 473,504 tokens.
  The bf16 reference was measured on it. The fp8 server (mem 0.87) is that placement with an fp8
  cache.
- **What this changes.** Only where and how fast DeepSeek runs. The requests and sampling are the
  request file's.

### 7.9 Carried over from Responses 1 and 2, unchanged

- the tokenizer and decoding path (Response 1 §7.2);
- the HTTP server with every sampling parameter sent explicitly (§7.3);
- per-worker record parts merged into `data/records/<phase>/<model_key>.jsonl` (§7.4); this merge
  is `collect.py`'s, on 14 Oct 22:57;
- the smoke requests in the same server load as each step (§7.5).

## 8. Observations

1. **GLM-5.1 truncates often at 65,536 tokens.**
   - **Originals:** 73 of 708 (1 calibration, 72 recent, 12.8% of the recent originals).
   - **Calibration rewrites:** 86 of 2,076.
   - **Effect on the vote.** A truncated reply has no answer, and "no answer" counts in the strict
     modal vote. GLM's modal answer is "no answer" on 16 of the 49 calibration and recent problems
     the panel does not solve.
   - **No change made.** `max_tokens` is fixed by `max_tokens.json`; `pipeline.py` lists a 98,304
     ceiling for the panel. It is recorded, not changed: a team decision.
2. **Qwen3.5-397B sometimes ends without `\boxed`** (`code/steps.py answers`, which uses `pipeline.py`'s
   own `reply_content` and `extract_answer`).
   - **Originals.** 125 of 2,688 replies close `</think>` and then give no `\boxed{}`: calibration
     20, recent 44, pool 61. Another 30 are truncated, and 12 box a non-integer.
   - **DeepSeek, for comparison:** 6 of 708 replies have no integer answer, all non-integer boxes.
     GLM: 1 apart from its truncations.
   - **Rewrites so far.** GLM has 112 replies of 2,076 without an integer answer: 86 truncated,
     7 finished without `</think>`, 10 without `\boxed`, 9 non-integer boxes. DeepSeek has 16
     non-integer boxes.
3. **Why 49 calibration and recent problems are not solvable** (strict modal answer ≠ key, per
   model):

   | models whose modal answer is not the key | problems |
   | --- | ---: |
   | all three | 15 |
   | panel-qwen only | 14 |
   | panel-deepseek only | 9 |
   | panel-deepseek and panel-glm | 3 |
   | panel-glm only | 3 |
   | panel-deepseek and panel-qwen | 2 |
   | no key (unkeyed calibration problems) | 3 |

   - **Ties are the commonest failure:** a 2–2 split, or four different answers. That covers
     DeepSeek on 16 problems, Qwen on 19 and GLM on 4.
   - **"Another integer":** DeepSeek 12, Qwen 8, GLM 1.
   - **"No answer":** GLM 16, Qwen 4, DeepSeek 1.
4. **Generator and checks:**
   - **No refusals:** every one of the 3,540 replies holds a `<problem>` block.
   - **`domain` fails mechanically most often.** 195 of its 885 candidates change a number (22%),
     and 44 fail the length check. `rename` fails the number check 129 times.
   - **One recent problem** has all 20 of its candidates containing `\boxed`.
   - **`answer-leak`** hits 6 `distract` candidates from 4 problems. 12 candidates over 10
     problems came back unchanged.
   - **One problem the panel solves has no candidate that passed the checks.** 127 problems have
     at least one `ok` candidate, against 128 solvable. That problem will get only typo variants.
5. **Throughput on the power-capped H200s.** These are not controlled comparisons: the workloads
   and placements differ.
   - **GLM:** about 498 tok/s on its fp8 rewrite checks, against 265 on its last bf16 originals run.
   - **DeepSeek:** about 489 tok/s on fp8, against 307 for its best bf16 originals run.
   - **Qwen:** 931 tok/s on its originals.
   - **The generator:** 645 tok/s on 3,540 short replies.
   - **Load times** (log start to "server ready"):
     - Kimi-K2: 3,421 s on 12 Oct;
     - GLM: 285–1,750 s;
     - DeepSeek: 335–1,145 s.
6. **GLM at mem 0.92 came close to the 18:40 failure once.** In the run that finished `orig-glm`
   (12 Oct 19:48 to 13 Oct 09:35), torch's allocator logged an OOM on rank 5 at 22:18:27: 3.34 GiB
   wanted, 0.28 GiB free. The engine went on with no fatal line, and the run ended with 0 errors.
   GLM's fp8 placement, at mem 0.90, has logged none.
7. **Records are clean.**
   - Every Step A–C record finished with `stop` or `length`.
   - No request has two error-free records.
   - The only error lines are the 12 Oct ones of §7.2, all superseded.

## 9. Files

### Files in Response_for_experiments/response_3/

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_3/candidates.parquet` | 459426 | `5d0e00fcf33ce60e26df7c152fe312bb6589a4a8d838503057123c39398349b9` |
| `Response_for_experiments/response_3/generation_summary.csv` | 488 | `e0f66f3ede22e84a1a9ba3178a7a1400ac0a49544c4b8b713f569e77fe6a1ad7` |
| `Response_for_experiments/response_3/graded_panel_originals.parquet` | 166875 | `905cdc2a9b5eb4b8f6b5d08601a01f13fe75dbbd459cb70e87381dcdaa465431` |
| `Response_for_experiments/response_3/keys.json` | 447 | `f58ff6a55952b5905b276e7ff847b34d43656a5b2c24e59b90fca50db5c9ba55` |
| `Response_for_experiments/response_3/panel_summary.csv` | 305 | `801ef5fa329918f043cb02283a6888e96edcdfdd59dce6801031896e448b47e2` |

- **`keys.json`, `candidates.parquet`, `graded_panel_originals.parquet`:** Step B's outputs of
  13 Oct 09:35, copied by `collect.py 3`. `graded_panel_originals.parquet` has 4,104 rows and no
  text. `candidates.parquet` holds every candidate's text and check result (3,540 rows).
- **`generation_summary.csv`:** §3.
- **`panel_summary.csv`:** §5. **Partial:** it is regenerated once Step C is complete.
- **Pending `accept-cal`:**
  - `variants.parquet`
  - `g_m1.csv`
  - `human_check.md`
  - `graded_panel_variants.parquet`
- **`sha256.md`:** these lists, as `collect.py 3` writes them, with the `code/` list appended.

### Code (`Response_for_experiments/response_3/code/`)

**`steps.py`** is read-only. It runs on CPU with the repository's `.venv`, from any working
directory, and prints every table above that does not come from `collect.py 3` or the giants' log:

```bash
.venv/bin/python Response_for_experiments/response_3/code/steps.py [records errors runs launches kv stepb answers]
```

| Section | What it prints | Used in |
| --- | --- | --- |
| `records` | records per phase, model and split, `kv_cache_dtype` counts, `engine`, and `max_tokens` from the id sidecars | §2, §3, §7.3 |
| `errors` | the error lines and their later error-free lines; the set-aside files with sha256s; the step markers | §7.2 |
| `runs` | each send in the giants' log, with its placement, records, tok/s, what was open at a cut, and vLLM's last busy reading | §3, §5, §7.7 |
| `launches` | every vLLM launch's flags, layer split, per-stage GiB, KV cache, kernels, stats medians, fatal lines and torch allocator OOM warnings | §3, §5, §7.2, §7.4, §7.8, §8.6 |
| `kv` | the fp8 references and checks | §7.3 |
| `stepb` | the solve count by split, the checks by split, the requests by chunk and part, the unsolved breakdown, and Step B re-run under the current `pipeline.py` in a temporary directory | §4, §7.5, §7.6, §8.3, §8.4 |
| `answers` | why replies have no integer answer. This is the only section that reads reply texts, and it only counts them. | §8.1, §8.2 |

- **Snapshot:** it reads the live record parts, so `pv-cal-deepseek`'s numbers grow while that
  step runs. This response quotes them at 22:57 (`collect.py 3`'s merge), or at 23:08 where it
  says so.
- **Step B re-run:** `stepb` writes only to a temporary directory. `data/manifest.json`,
  `data/derived/` and `data/requests/panel_variants.jsonl` were checked to be unchanged after it
  ran.

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_3/code/steps.py` | 38149 | `f550ce7c570fdd6d021dfc6e81d45b3634ef42ec9c5a0039d06d28ddd0709fc1` |

### Kept on this machine (not committed)

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/generation/generator.jsonl` | 3170416 | `8891e3c1997f984195c29b4a8f7aa8529c1f46e9a5af992ff1355112d5f49dc3` |
| `data/records/panel_originals/panel-deepseek.jsonl` | 45095351 | `83ff267630ecb767548ae537cc74bae0445124a5c1fc3d0e2f9dc2a4b0c63d61` |
| `data/records/panel_originals/panel-glm.jsonl` | 55330896 | `7898d39c2d19d1f962346db329385a72b6ee1c4f7d02fc6596455c3778a9d17e` |
| `data/records/panel_originals/panel-qwen.jsonl` | 107191970 | `4e0319a7233c9ea6cfe9c1e2bc434b127b24e79661019a9cde0341694695764d` |
| `data/records/panel_variants/panel-deepseek.jsonl` | 50875634 | `f29e6b90a1fb8b4af597b9a67975a95a8628f3ffb7c7e04da6c050fed6e0a838` |
| `data/records/panel_variants/panel-glm.jsonl` | 148678418 | `a7a669d536361f2c9af72c1b40f98092e3972a68bbb4033ffef9973e7ab7ad0c` |

- **Final:** the `panel_originals` and `generation` files. Their parts have not changed since Step
  B; the `orig-glm` part was last written at 13 Oct 09:35.
- **Snapshots of running steps:**
  - `panel_variants/panel-deepseek.jsonl` holds `pv-cal-deepseek`'s 962 records at 22:57.
  - `panel_variants/panel-glm.jsonl` is final for calibration. It also holds the 3,672 superseded
    error lines of 12 Oct, and it grows when the recent chunks run.
- **Every file is a byte concatenation, in sorted order, of the per-worker parts** under
  `data/fleet/parts/<phase>/<model_key>/`, one part per model: `grn030-2063860-giants.jsonl`.
  The parts and their id sidecars are kept too.
- **Also kept:** the set-aside 12 Oct files (`data/fleet/invalid/glm_oom_10121934/`) and the fp8
  references and checks (`data/fleet/giants/kvtest/`).
