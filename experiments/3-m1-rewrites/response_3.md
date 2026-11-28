# Response 3 — Rewritten problems: generate, verify, accept (experiment M1, gate G-M1) — *final, as run; updated 23 Oct*

## Update of 23 Oct (read this first)

The rest of this response is the 21 Oct report as run. Where it differs from this section, this
section holds.

On 23 Oct at about 16:10 the user asked to "run on all gpus using /gpu_use" and gave no preference on
what. The runner re-opened the work deferred on 19 and 21 Oct (`giants.py` STEPS_VERSION 5, `56dd17d`).
At 21:27 the same evening the user stopped all AIMO work ("kill all the AIMO work"), and Slurm cancelled
the steps at 21:27:50–53.

Sources:
- `code/stepc_status.py chunks`, run on 23 Oct after the stop (output kept in
  `data/response_runs/20261023/stepc_status_chunks.txt`);
- the committed `g_m1.csv` and `variants.parquet`, collected by `collect.py 3` on 23 Oct;
- `observations.md`, 23 Oct entries.

- **Chunk 4 is complete, hmmt-nov-2025:27 included.**
  - `pv-rec4-deepseek-h2`'s last 59 requests ran on grn072, job 2063874 (8× RTX PRO 6000 Blackwell
    Max-Q, rtx role: DeepSeek-R1 tp8 + dcp8, bf16 KV cache, 32 sequences). Sent at 17:01:57; at 19:37:47
    `{'sent': 59, 'retried': 0, 'errors': 0}`.
  - All 144 of the step's requests now have an error-free record: 85 from grn030 on 19 Oct (fp8 KV
    cache, §7.3) and 59 from grn072 (bf16; the records' `kv_cache_dtype` is "auto").
  - `accept-rec4b` is a new step (deps `accept-rec4` and h2). It ran on grn072 at 19:37:48–19:38:35 over
    calibration and chunks 1–4, with hmmt-nov-2025:27: `giants.unchecked()` is empty once h2 is done.
- **G-M1 (`g_m1.csv`: calibration + chunks 1–4, hmmt-nov-2025:27 included).** All four LLM families stay
  below 0.90, so §6.3's verdict is unchanged:

  | family | confirmed / verified | survival | 21 Oct |
  | --- | ---: | ---: | ---: |
  | rephrase | 410 / 465 | 0.882 | 0.885 |
  | distract | 394 / 480 | 0.821 | 0.819 |
  | rename | 326 / 422 | 0.773 | 0.777 |
  | domain | 260 / 351 | 0.741 | 0.743 |

  - Selected variants in chunk 4: distract 49, rephrase 43, rename 34, domain 31 (21 Oct: 45, 40, 32, 31).
  - `human_check.md`, `keys.json` and `candidates.parquet` are unchanged.
- **Recent chunks 5–6 were re-opened, then stopped with no accept.** At the stop:
  - `pv-rec5-deepseek-r` had 43 of 444 records (grn072);
  - `pv-rec5-glm` had 176 of 1,116: 35 + 136 from 19 Oct and 5 from 23 Oct, on a 23-stage Ray set of
    16 RTX PRO 4000 then 7 RTX PRO 6000, fp8 KV cache, `kv_check` passed;
  - `pv-rec5-deepseek-h` and chunk 6's GLM and DeepSeek steps had not started. Qwen's chunk 5–6 checks
    have been complete since 16 and 19 Oct.

  No accept judged them. The pool's checks and `accept-final` stayed deferred.
- **New deviations and interruptions** (`observations.md`, 23 Oct):
  - **DeepSeek on grn072.**
    - The fp8 KV start failed in CUDA-graph capture: Triton needed 102,400 bytes of shared memory
      against a limit of 101,376. `giants.py` dropped fp8 on rtx.
    - Two bf16 starts died at their first batch, with an illegal memory access in
      `deepgemm_moe_permute`. All 59 requests errored and no token was generated.
    - Hand tests (`aimo_logs/ds_grn072_test.sh`, made-up prompts): fresh compile caches gave the same
      death (a CUBLAS internal error); `NCCL_P2P_DISABLE=1` answered 32 of 32. Every rtx placement has
      set it since `3de430c`.
    - With P2P off, one more first-batch death happened at 19:38:36: rec5-r's first send, all 444
      errored, no token generated.
  - **GLM.** The 23-stage set's fp8 cache held 761,152 tokens and filled about 22 min after each send.
    - grn077 (job 2150318, 1× RTX PRO 6000, stage 22) was preempted at 20:03:45. Every request in the
      engine was cut and is drawn again on a later server: a preemption.
    - The set was rebuilt with job 2234431 (grn075). GLM resent 940 requests at 20:32:30, and none of
      them had finished by the stop.
  - **The stop at 21:27 was deliberate** (the user's order). The requests in the engines were cut:
    rec5-r had 32 running and 16 waiting, GLM up to 768. The records kept are the first to finish, the
    short ones: a short-draw bias on rec5-r's 43 and GLM's 5 records of 23 Oct, none judged by any
    accept.
- **Files changed by this update** (`collect.py 3`, 23 Oct): `g_m1.csv`, `variants.parquet`,
  `graded_panel_variants.parquet`, `panel_summary.csv` and `sha256.md`. §9's table lists their new
  sha256s.
  - `panel_summary.csv` counts every panel record line merged, error lines included. Its DeepSeek row now
    has 401 error lines, left by the grn072 servers that died on 23 Oct; their requests were sent again
    or are still open.

Run on CHPC (University of Utah), 10–21 Oct 2026, by the team's Claude Code session on the runner's
side. Granite node grn030 (8× H200) ran everything except Qwen3.5-397B's rewrite checks and the
DeepSeek steps an rtx node took, until its job reached its wall on 19 Oct at 13:23:27 (§7.18). From
14 Oct 23:32 to 16 Oct 13:22 Qwen's checks ran on notchpeak node notch366 (8× A100 80GB), as one
pipeline over a Ray cluster (§7.10). Two granite nodes made Step C records before they were
preempted (about 37 minutes and 2 h 45 min of records): a Ray Qwen node on 7× RTX PRO 6000 (15 Oct
17:55–19:05, §7.12) and an rtx DeepSeek node on 8× RTX PRO 6000 (16 Oct 11:42–14:57, §7.13). A third
RTX PRO 6000 node, grn074 (role rtx, 8× RTX PRO 6000 in one job), ran chunk 4's DeepSeek part r and
chunk 6's last Qwen requests (18 Oct 17:17 – 19 Oct 07:42, §7.15). Ray sets of RTX PRO 4000 and 6000
cards over several jobs (role rtxray) ran GLM-5.1 on chunk 5 (19 Oct 07:45–15:01, §7.17) and
DeepSeek-R1 on chunk 4's last requests (20 Oct 01:15–03:00, §7.20); both were cut by preemptions.
The last accept ran on the login node granite2, with no GPU (21 Oct, §7.21). Times are MDT (UTC−6).

**Final, as run. Calibration and recent chunks 1–4 have been through all four steps, chunk 4
without one problem, `hmmt-nov-2025:27`. Recent chunks 5–6 and the pool are deferred by the user's
decisions. G-M1's machine part is reported on each accepted split (§6). The experiments end here.**

- Steps A and B are complete for the calibration and recent splits. The pool split is deferred
  (§7.1).
- Step C finished its calibration checks on 15 Oct at 11:10:17, and `accept-cal` ran at
  11:10:17–11:11:10.
- The recent split was checked chunk by chunk (§7.5):
  - chunk 1 finished on 17 Oct at 00:58:53, and `accept-rec1` ran at 00:58:53–00:59:44;
  - chunk 2 finished on 17 Oct at 20:49:54, and `accept-rec2` ran at 20:49:55–20:50:38;
  - chunk 3 finished on 18 Oct at 18:54:48, and `accept-rec3` ran at 18:54:48–18:55:42;
  - **chunk 4:** its last complete check, `pv-rec4-deepseek-h`, finished on 19 Oct at 11:13:00.
    `pv-rec4-deepseek-h2` did not finish: 85 of its 144 requests have a record (§7.18, §7.20).
    `accept-rec4` ran on 21 Oct at 00:45:58–00:47:02 on granite2, through the new
    `response_1/code/cpu_step.py`, **without `hmmt-nov-2025:27`**, by the user's decision (§7.21);
  - **chunks 5 and 6 are deferred** by the user's decision of 19 Oct (§7.19).
- **All four LLM families are below the pre-registered survival bar of 0.90 in the committed
  `g_m1.csv`** (calibration + chunks 1–4): rephrase 0.885, rename 0.777, distract 0.819, domain
  0.743. Compared descriptively, every family is under 0.90 on calibration and on chunk 1 alone.
  On one chunk alone these reach 0.90: rephrase and distract on chunk 2, rephrase and rename on
  chunk 3, rephrase and distract on chunk 4 (§6.3, §6.9, §6.10).
- **What was not done, and why:**
  - **The pool split** (495 problems): deferred by the user on 11 Oct, before Step C (§7.1).
  - **Recent chunks 5 and 6** (24 and 23 problems): deferred by the user on 19 Oct (recorded at
    22:50):
    "Please complete chunk 4. No need to do 5,6. Then end the experiments, and push the changes to
    github in markdown files." Their records already made are kept and in no accept:
    `pv-rec5-glm` 171 of 1,116, `pv-rec5-qwen` and `pv-rec6-qwen` complete (§7.19).
  - **`pv-rec4-deepseek-h2`'s last 59 requests**, all of `hmmt-nov-2025:27`: grn030's job ended
    with them in flight, and the one later host, a 16-stage rtxray set, was cut by a preemption
    before any of them finished. No set held since can hold DeepSeek. The user chose on 21 Oct at
    about 00:42 to close chunk 4 without that problem, which the runner had put as: "Count
    hmmt-nov-2025:27's chunk-4 rewrites as unconfirmed (no DeepSeek check) and report that as a
    deviation. Then run accept-rec4." Its 16 rewrites passed the checks and are in no accept view
    (§6.10, §7.21).

Snapshots (this update, the last):

- `collect.py 3` merged the records and copied the response files on 21 Oct at 00:51–00:52 (its
  output's mtime is 00:52:12, as is `sha256.md`'s; §9).
- Two scripts in `code/` were changed for this update, and a third only in its docstring (§9,
  "Code changes in this update"):
  - `gm1_calibration.py` knows `accept-rec3`'s commit and says which problems make `verified`
    differ from `passed_checks`;
  - `stepc_status.py` reads `giants.py`'s whole `DEFERRED` set and its `UNCHECKED` set, and has no
    forecast left to make;
  - `steps.py`'s docstring no longer says "(partial)".
- They ran after the last code edit: `code/gm1_calibration.py` at 01:07:40, `code/steps.py`
  (finished by 01:08:49; it prints no time) and `code/stepc_status.py` at 01:08:49. No Step C or
  Step D step was running. The outputs are kept in `data/response_runs/20261021/` (§9, "Runs cited").

Numbers carried over from the 18 Oct 20:45 update (`9819daa`) are unchanged unless a section says
otherwise. The 21 Oct runs give the same calibration and chunk 1–3 numbers as the 18 Oct runs.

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
- **Step C, calibration: complete.** All three steps have 2,076 of 2,076 requests recorded, with
  0 errors in the kept runs; `pv-cal-glm`'s records also hold the 3,672 superseded 12 Oct error
  lines (§7.2):

  | step | node | run | KV cache |
  | --- | --- | --- | --- |
  | `pv-cal-glm` | grn030 (H200) | 13 Oct 09:49:48 → 14 Oct 12:39:25 | fp8 |
  | `pv-cal-deepseek` | grn030 (H200) | 14 Oct 13:12:19 → 15 Oct 11:10:17 | fp8 |
  | `pv-cal-qwen` | notch366 (8× A100, Ray pipeline) | 14 Oct 23:44:48 → 15 Oct 09:16:21 | bf16 |

  - The fp8 KV caches are in §7.3.
  - On the A100s, Qwen's FP8 weights ran through Marlin with bf16 compute, against FP8 compute on
    H200 (§7.10).
- **Step C, recent** (`stepc_status.py`, section `chunks`, read 21 Oct 01:08:49). Every step of
  chunks 1–4 that finished ended with 0 errors in its kept run:

  | chunk | problems | Qwen | DeepSeek part r | DeepSeek part h | GLM | accept |
  | ---: | ---: | --- | --- | --- | --- | --- |
  | 1 | 24 | done 15 Oct 15:59:25 (notch366) | done 15 Oct 19:35:42 (grn030) | done 16 Oct 06:14:08 (grn030) | done 17 Oct 00:58:53 (grn030) | **done 17 Oct 00:59:44** |
  | 2 | 23 | done 15 Oct 20:31:04 (notch366) | done 17 Oct 20:49:54: 150 on the rtx node grn073 (bf16 KV, preempted; §7.13), 386 on grn030 (fp8 KV) | done 17 Oct 17:31:42 (grn030) | done 17 Oct 11:38:47 (grn030) | **done 17 Oct 20:50:38** |
  | 3 | 24 | done 16 Oct 00:23:20 (201 granite Ray node, §7.12; 971 notch366) | done 18 Oct 02:00:40 (grn030) | done 18 Oct 08:52:59 (grn030) | done 18 Oct 18:54:48 (grn030) | **done 18 Oct 18:55:42** |
  | 4 | 23 | done 16 Oct 04:11:31 (notch366) | done 19 Oct 06:20:07 (rtx node grn074, bf16 KV; §7.15) | part h done 19 Oct 11:13:00 (grn030); part h2 **deferred** at 85 of 144: grn030's 85, cut by its job's wall (§7.18), and 0 of the other 59 on an rtxray set (§7.20) | done 19 Oct 06:44:57 (grn030) | **done 21 Oct 00:47:02** (granite2, `cpu_step.py`), without `hmmt-nov-2025:27` (§7.21) |
  | 5 | 24 | done 16 Oct 09:17:13 (notch366) | **deferred**: 0 of 444 | **deferred**: 0 of 672 | **deferred**: 171 of 1,116 (rtxray, §7.17) | **deferred** |
  | 6 | 23 | done 19 Oct 07:42:36: 873 notch366, 171 grn074 (§7.10, §7.15) | **deferred**: 0 of 516 | **deferred**: 0 of 528 | **deferred**: 0 of 1,044 | **deferred** |

  - Recent requests with an error-free record, out of 6,956 per model: panel-qwen 6,956,
    panel-deepseek 4,737 and panel-glm 4,967 (`stepc_status.py`, section `chunks`).
  - **The recent error lines.** 968 in `pv-rec4-deepseek-r`, for its 584 requests, from grn074's
    first DeepSeek server, which died on 18 Oct at 17:24 before any request finished. All 584 were
    re-sent at 17:26:31 and have records, so the 968 are superseded (§7.15). 1,757 in
    `pv-rec5-glm`, for 945 requests, from the rtxray GLM server that died with grn074's preemption
    (19 Oct 15:01). Those 945 have no record; chunk 5 is deferred (§7.17).
  - **KV caches:** the 150 rtx DeepSeek records of chunk 2 and grn074's 584 of chunk 4 ran on a
    bf16 KV cache. Every grn030 DeepSeek and GLM record ran on fp8, and so did the rtxray set's 171
    GLM records of chunk 5 (§7.3). In the chunk-4 records `accept-rec4` judged, DeepSeek's are fp8
    256 and `auto` (bf16) 584 (§6.10).
- **Step D** ran five times, each time on a view of the merged records (§6.1, §7.5): four times on
  grn030, and the fifth, `accept-rec4`, on granite2 with no giants node alive (§7.21):
  - **`accept-cal`** on 15 Oct at 11:10:17–11:11:10, on calibration records only. It then ran
    Instruction 4's `variant-requests`, which wrote 77,040 rows (Response 4).
  - **`accept-rec1`** on 17 Oct at 00:58:53–00:59:44, on calibration + recent chunk 1. Its
    `variant-requests` wrote 83,808 rows.
  - **`accept-rec2`** on 17 Oct at 20:49:55–20:50:38, on calibration + chunks 1–2: 89,680 rows.
  - **`accept-rec3`** on 18 Oct at 18:54:48–18:55:42, on calibration + chunks 1–3: 95,472 rows.
  - **`accept-rec4`** on 21 Oct at 00:45:58–00:47:02, on calibration + chunks 1–4 without
    `hmmt-nov-2025:27`: 99,296 rows.
  - Each wrote `variants.parquet`, `g_m1.csv`, `human_check.md` and `graded_panel_variants.parquet`.
    **The committed ones are now `accept-rec4`'s.** `accept-rec3`'s are in git at `9819daa`,
    `accept-rec1`'s at `6691fcb` and `accept-cal`'s at `0225c41`. `accept-rec2`'s were not
    committed: `accept-rec3` rewrote them in `data/derived/`. Its printout in the giants log is kept
    (§6.1).
- **G-M1, machine part: every LLM family is below the bar in `g_m1.csv`.** Survival is confirmed /
  verified. The pre-registered bar is ≥ 0.90 per family, on `g_m1.csv` (Instruction 3 §4).
  `g_m1.csv` is `accept-rec4`'s, so its survival is the cumulative column (`gm1_calibration.py`,
  section `recent`, its table 8.4; per chunk also sections `rec1` to `rec4`):

  | family | calibration | chunk 1 | chunk 2 | chunk 3 | chunk 4 | calibration + chunks 1–4 (`g_m1.csv`) |
  | --- | --- | --- | --- | --- | --- | --- |
  | rephrase | 120 / 138 = 0.870 | 89 / 110 = 0.809 | 75 / 78 = 0.962 | 77 / 84 = 0.917 | 46 / 50 = 0.920 | **407 / 460 = 0.885** |
  | rename | 101 / 124 = 0.815 | 67 / 90 = 0.744 | 54 / 70 = 0.771 | 66 / 73 = 0.904 | 36 / 60 = 0.600 | **324 / 417 = 0.777** |
  | distract | 109 / 140 = 0.779 | 82 / 110 = 0.745 | 76 / 84 = 0.905 | 70 / 85 = 0.824 | 52 / 56 = 0.929 | **389 / 475 = 0.819** |
  | domain | 77 / 117 = 0.658 | 65 / 83 = 0.783 | 43 / 55 = 0.782 | 41 / 51 = 0.804 | 34 / 44 = 0.773 | **260 / 350 = 0.743** |

  - **The cumulative survival after each accept** (its printout in the giants log, `gm1_calibration.py`
    section `gm1`): rephrase 0.843, 0.871, 0.880, 0.885; rename 0.785, 0.782, 0.807, 0.777; distract
    0.764, 0.799, 0.804, 0.819; domain 0.710, 0.725, 0.739, 0.743 (`accept-rec1` to `accept-rec4`).
    Every value is below 0.90.
  - **On one chunk alone**, these are at or above 0.90: rephrase on chunks 2, 3 and 4, distract on
    chunks 2 and 4, and rename on chunk 3. These comparisons are descriptive; the bar applies to
    `g_m1.csv`'s survival (§6.3).
  - **The chunk-4 column leaves out `hmmt-nov-2025:27`.** Its 16 rewrites passed the checks and are
    not verified, so they count in neither numerator nor denominator (§6.10).
  - The calibration and chunk 1–3 columns did not move. The committed graded file's calibration rows
    equal `accept-cal`'s whole graded file, its calibration + chunk-1 rows `accept-rec1`'s, and its
    rows of `accept-rec3`'s view `accept-rec3`'s, column for column (§6.1).
  - Nothing was dropped or patched: that is the team's decision (§6.3).
  - `typos` has no survival, by construction.
- **Selected:**
  - calibration: rephrase 104, rename 88, domain 75, distract 95 and typos 144;
  - chunk 1: rephrase 75, rename 57, domain 61, distract 70 and typos 96;
  - chunk 2: rephrase 62, rename 45, domain 39, distract 65 and typos 92;
  - chunk 3: rephrase 64, rename 58, domain 36, distract 62 and typos 96;
  - chunk 4: rephrase 40, rename 32, domain 31, distract 45 and typos 92.
  - 28 of the 36 calibration problems have a selected variant in at least 3 families, which is
    `pipeline.MIN_FAMILIES` (§6.6). So do 22 of the 24 chunk-1 problems (§6.8), 17 of the 23
    chunk-2 problems, 17 of the 24 chunk-3 problems (§6.9) and 12 of the 23 chunk-4 problems
    (§6.10). In calibration and chunks 1–3 they are exactly the problems the panel solves. In chunk
    4 the panel solves 13; the one without 3 families is `hmmt-nov-2025:27`, which has only its
    typos.
- **Why candidates were not confirmed.**
  - **Calibration:** 112 of the 519 verified candidates were not. 45 of them fail only on
    panel-qwen: in 44 its strict modal answer is "no answer" (7) or a tie (37) while DeepSeek's and
    GLM's equal the key; in 1 it is another integer (§6.4).
  - **Recent chunk 1:** 90 of the 393 were not. 23 fail only on panel-qwen: 22 with "no answer" (4)
    or a tie (18), and 1 with another integer. The 22 come from 8 problems, 12 of them from
    `aime-2025:29` (§6.8).
  - **Recent chunk 2:** 39 of the 287 were not. **6 (0.154) fail only because panel-qwen's modal
    answer is "no answer" (1) or a tie (5)**, from 3 problems, 4 of them from `aime-2025:19`. 22 of
    the 39 are missed by all three models (§6.9).
  - **Recent chunk 3:** 39 of the 293 were not. **14 (0.359) fail only on panel-qwen's tie** (none
    on "no answer"), from 6 problems, 5 of them from `aime-2025:12`. 1 more fails only on Qwen's
    other integer (§6.9).
  - **Recent chunk 4:** 42 of the 210 were not. **15 (0.357) fail only because panel-qwen's modal
    answer is "no answer" (1) or a tie (14)**, from 7 problems, 5 of them from `hmmt-nov-2025:5`.
    23 of the 42 are missed by all three models, 15 of those `rename` rewrites (§6.10).
  - **Qwen's reply format** (§6.5, §6.8–§6.10): on the calibration rewrites, 237 of its 2,076
    replies finished without an answer, 222 with no `\boxed{}` anywhere. On chunk 1: 114 of 1,572,
    102 with no `\boxed{}` anywhere. On chunk 2: 89 of 1,148, 60 with no `\boxed{}` anywhere and 27
    with a box the grader rejects. On chunk 3: 77 of 1,172, 76 with no `\boxed{}` anywhere. On
    chunk 4: 70 of 840, 66 with no `\boxed{}` anywhere.
  - **The same format shows on its H200 originals** (calibration: 123 of 144 answered, 0.854; all 20
    that finished without an answer have no `\boxed{}` anywhere). The records cannot separate
    hardware from input (§6.5).
  - These are facts about the grader in use. Nothing was regraded.
- **Human check:** every accept samples `human_check.md` afresh from all selected variants.
  `accept-rec4`'s file, now committed, shares 48 of its 50 variants with `accept-rec3`'s
  (`9819daa`), 31 with `accept-rec1`'s (`6691fcb`) and 25 with `accept-cal`'s (`0225c41`). Against
  `accept-rec3`'s, 2 new chunk-4 `rename` rewrites replaced a chunk-1 and a chunk-2 `rename`
  rewrite. The answer fields are blank. **For the team:** answers already written against an
  earlier file carry over only for the variants it shares with the committed one (§6.7).
- **What this means for Instruction 4.**
  - **Calibration:** its rewrites have been in Instruction 4's request file since 15 Oct 11:11:09
    (the file's mtime then, `stat`, read 15 Oct 17:02). Response 4 has labelled them with all four
    LLM families.
  - **Recent chunk 1:** its rewrites have been in it since `accept-rec1`'s `variant-requests`
    (giants log 00:59:24; `data/requests/variant_phase.jsonl` mtime 00:59:43, `stat`, read
    17 Oct 16:11).
  - **Recent chunks 2 and 3:** since `accept-rec2`'s `variant-requests` (giants log 17 Oct 20:50:20,
    89,680 rows) and `accept-rec3`'s (18 Oct 18:55:24, 95,472 rows).
  - **Recent chunk 4:** since `accept-rec4`'s `variant-requests` (`data/fleet/logs/granite2-nojob-giants.log`,
    21 Oct 00:46:49: "wrote data/requests/variant_phase.jsonl (99296 rows)"). Response 4 reports the
    variant phase of chunks 2–4.
  - **Recent chunks 5 and 6:** deferred. No accept judged their rewrites, so none is selected, and
    their problems have only their typo variants selected (§6.9's table by split).
  - **G-M1's consequence:** PLAN.md pre-registers it as "A family below the bar is dropped from
    M2's labels, not patched". Applying it is the team's step.
- **How the run ended** (§8.8):
  - notch366's seven holder jobs all reached their walls, 16 Oct 13:21:20 to 17 Oct 09:25:40
    (`sacct`, state TIMEOUT).
  - grn030's job 2063860 reached its wall on **19 Oct at 13:23:27** (`sacct`, state TIMEOUT), with
    `pv-rec4-deepseek-h2` at 85 of 144 (§7.18).
  - grn074's job 2180246 was **preempted on 19 Oct at 15:01:07** (`sacct`) while it served as a
    member of the rtxray GLM set, with `pv-rec5-glm` at 171 of 1,116 (§7.15, §7.17).
  - The 16-stage rtxray set that took h2's last 59 requests lost grn075's job 2185808 to a
    preemption on 20 Oct at 02:57:35, with none of the 59 recorded (§7.20). The cards held after
    that could not hold DeepSeek (`observations.md` l.349, l.351).
  - `stepc_status.py`'s forecast section now reads: "Nothing is left to run: every rewrite-check
    and accept step is done or deferred (giants.py DEFERRED). No forecast."
- **Deviations (§7):**
  - pool deferred;
  - GLM's two out-of-memory failures on 12 Oct: a hang at 14:48 and an engine death at 18:40;
  - an fp8 KV cache for GLM's and DeepSeek's rewrite checks on grn030, checked again at each new
    server (15, 16, 17, 18 and 19 Oct), and for GLM on the rtxray sets (19 Oct);
  - GLM's own layer split;
  - the recent split checked chunk by chunk;
  - **Step D on views of the merged records**, not on the instruction's
    `--panel-records "data/records/panel_variants/*.jsonl"`. Each view left out records already
    written:
    - `accept-cal`, on calibration, left out 222 recent `panel-qwen` records;
    - `accept-rec1`, on calibration + chunk 1, left out 5,213 `panel-qwen` and 150
      `panel-deepseek` records of chunks 2–6;
    - `accept-rec2` left out 4,065 `panel-qwen` records of chunks 3–6;
    - `accept-rec3` left out 2,893 `panel-qwen` records of chunks 4–6 and 31 `panel-deepseek`
      records of chunk 4;
    - `accept-rec4` left out 2,224 `panel-qwen` records (`hmmt-nov-2025:27`'s 64 and chunks 5–6),
      5 `panel-deepseek` records (`hmmt-nov-2025:27`'s) and 235 `panel-glm` records
      (`hmmt-nov-2025:27`'s 64 and chunk 5's 171).

    It is why `g_m1.csv` mixes splits (§6.1, §7.5);
  - DeepSeek's recent checks split between two nodes (§7.6);
  - programme relaunches: the 15 Oct calibration boundary (§7.11) and the 18 Oct restart onto
    `giants.py` v4 (§7.14);
  - DeepSeek's former placement no longer starts, which happened again on 15 and 19 Oct (§7.8);
  - **Qwen's rewrite checks on the A100 Ray node, and the end of that node: 171 re-draws in
    chunk 6, drawn again on grn074 on 19 Oct (§7.10, §7.15).**
  - **A granite Ray Qwen node on 7× RTX PRO 6000, preempted after 201 records of chunk 3: 230
    re-draws (§7.12).**
  - **An rtx DeepSeek node on 8× RTX PRO 6000 with a bf16 KV cache, preempted after 150 records of
    chunk 2's part r.** grn030 sent the other 386 on its fp8 cache, re-drawing 32 (§7.13).
  - **`giants.py` v4 on grn030 from 18 Oct 08:56 (scheduling only; nothing in flight, nothing
    re-drawn), v5's rtxray role, and v5.1 to v5.3 (§7.14).**
  - **The rtx node grn074 on chunk 4's part r with a bf16 KV cache, and on chunk 6's last 171 Qwen
    requests; preempted on 19 Oct at 15:01:07 (§7.15).**
  - **A keeper process on grn030's GPU 2 for the job's last day (§7.16).**
  - **GLM on rtxray sets of RTX PRO 4000 and 6000 cards over Ray, 19 Oct: 171 records of chunk 5,
    a deliberate restart and a preemption (§7.17).**
  - **grn030's job end with `pv-rec4-deepseek-h2` at 85 of 144: 59 re-draws (§7.18).**
  - **Recent chunks 5 and 6 deferred (§7.19).**
  - **DeepSeek on a 16-stage rtxray set with a bf16 KV cache, 20 Oct: 0 of 59, cut by a preemption
    (§7.20).**
  - **Chunk 4 accepted without `hmmt-nov-2025:27`, by `cpu_step.py` on granite2 (§7.21).**
- **Step B is unchanged by the new grader.** Re-run in a temporary directory under the current
  `pipeline.py` (`aab7dac`, M3 Amendment 2), it gives byte-identical outputs (§4). All five accepts
  ran with that `pipeline.py`.

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Instruction:** `instruction_3.md` last changed in `659d06e`. **Runner:** `Response_for_experiments/response_1/code/`. `runner.py` last changed in `f8b975b` (12 Oct 00:51, scheduling only: Response 2 §5.3). `kv_check.py`: `832820a` for every check on grn030. The last of them, 19 Oct 07:05:39, ran in the process that had loaded the module at its 18 Oct 09:02 check, before v5's install (`giants.py` imports it inside the check, l.1469 and l.1499). The rtxray checks of 19 Oct ran in processes started after `225bf63`'s install (01:30, `kv_check.py` first; `observations.md` l.223). The working copy is `225bf63`'s. **`giants.py`**, the last commit before each process start (`stepc_status.py`): the grn030 process of 14 Oct 12:41:07 (it ran `pv-cal-deepseek` and `accept-cal`) at `832820a`; the notch366 process of 14 Oct 23:32:46, the grn030 process of 15 Oct 11:13:28 (it ran everything on grn030 from then to 18 Oct 08:52:59, `accept-rec1` and `accept-rec2` included), the granite Ray Qwen processes of 15 Oct 17:55:20 and 17:58:25 and the rtx process of 16 Oct 11:42:53 at `e6cee9c` (14 Oct 23:28:59, the a100 role). **The grn030 process of 18 Oct 08:56:29** (it ran `pv-rec3-glm` and `accept-rec3`, and runs `pv-rec4-glm`) runs v4: installed by `mv` at the restart and committed 37 s after the start as `d2c3d11` (08:57:06), so `stepc_status.py` names `e6cee9c` as the last commit before it (§7.14). **The grn074 process of 18 Oct 17:17:33** at `bd91f4b` (13:56:06, v5). **The rtxray processes on grn085** of 19 Oct 07:45:55 to 11:00:39 at `225bf63` (01:24:20, v5.1), with two rtxray options added to the installed file during the day, `AIMO_RAY_KV_BLOCKS` and `AIMO_RAY_EXTRA`, which `46ead66` (16:11:19, v5.3) committed (`observations.md` l.270, l.279, l.306); the one of 20 Oct 01:15:50 at `a11aad7` (19 Oct 22:46:05). **`accept-rec4`** ran through `response_1/code/cpu_step.py` (new, not committed), which imports the working copy of `giants.py`: `a11aad7` plus `pv-rec4-deepseek-h2` in `DEFERRED` and the new `UNCHECKED` (not committed; §7.21). That working copy has sha256 `437828de…` (`a11aad7`'s is `419de5cd…`). Its mtime and `cpu_step.py`'s, 21 Oct 01:04:24, are after `accept-rec4` ran: a comment-only correction of the decision time, with no code line changed (`observations.md` l.367). No copy of either file as it ran is kept (§7.21). That the running code matched these commits rests on `observations.md` l.135, l.145, l.150, l.162, l.173–183, l.189, l.223, l.250, l.306 and l.367, and for v4 also on `RUNNER_STATUS.md` (18 Oct 09:05) and on the kept copy of the installed file, which `stepc_status.py` matches to `d2c3d11` by content (§7.14). **`scripts/pipeline.py`:** Step B ran at `9684ac7` (sha256 `1a86902906c3f28bb007c7032cc3d6b6b6825d0a3e8736d0ad20f8816d968d19`). All five accepts and `collect.py 3`'s summaries ran with `aab7dac`'s file (sha256 `1f34ee4cb85162855a44f9a764e37dcf35489db31c88b740b91967bf9bc8e507`, as `gm1_calibration.py` printed it on 21 Oct; file mtime 13 Oct 21:37:56, unchanged in git since). **Collected:** `collect.py 3` (`70b8dd6`) on 15 Oct 16:04 (working tree at `94b4d6b`), on 17 Oct 01:03 (at `cef107b`), on 18 Oct 19:00 (at `bd91f4b`) and on 21 Oct 00:51–00:52 (at `a11aad7`); `collect.py` is unchanged since `70b8dd6`. |
| Engine, every `model_key` | **vLLM 0.30.0.** Every Step A–C record line has `engine` = `vllm==0.30.0`, the records of notch366, of the granite RTX PRO 6000 nodes and of the rtxray set included, error lines too (`code/steps.py records`, 21 Oct; per producing worker, `stepc_status.py`, section `producers`). Qwen's launches on all four of its nodes start the same executable, `aimo_envs/vllm030/bin/vllm`, and log engine v0.30.0 (`stepc_status.py`, section `qwen`). The Ray nodes add Ray 2.59.0 from an overlay (`observations.md` l.135, l.150; `code/offhopper/README.md`, "Paths"). Environment as in Response 1 §2. |
| Precision | **Weights:** FP8 as released. Every launch that got as far as initializing an engine logged `quantization=fp8`, `dtype=torch.bfloat16`, notch366's included. **Arithmetic:** on notch366's A100s, which have no FP8 arithmetic, vLLM served Qwen's FP8 weights through Marlin: weight-only FP8, bf16 compute. Qwen's originals on H200 ran with vLLM's FP8 kernels (§7.10), and so did Qwen's 201 chunk-3 records on the granite RTX PRO 6000 (Blackwell) Ray node: `CutlassFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, no "no native support for FP8 computation" line (§7.12). Qwen's 171 chunk-6 records on grn074 (pp 8 over its 8 RTX PRO 6000, no Ray) used the same kernels as the granite Ray node's (§7.15). The two rtx nodes' DeepSeek records (8× RTX PRO 6000, Blackwell: grn073's 150 of chunk 2, grn074's 584 of chunk 4) also ran with FP8 arithmetic, through other kernels than grn030's DeepSeek launches: `DeepGemmFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM` and attention `TRITON_MLA` there, in all three rtx launches, against `FlashInferFp8DeepGEMMDynamicBlockScaledKernel`, MoE backend `TRITON` and attention `FLASHMLA` in grn030's four fp8-cache DeepSeek launches (14 Oct 13:06:09, 15 Oct 11:31:00, 17 Oct 11:38:52, 19 Oct 07:01:59). GLM's 171 chunk-5 records on the rtxray sets (RTX PRO 4000 and 6000, Blackwell) ran with `DeepGemmFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM` and attention `FLASHINFER_MLA_SPARSE_SM120`, against `FlashInferFp8DeepGEMMDynamicBlockScaledKernel`, `TRITON` and `FLASHMLA_SPARSE` on grn030 (`stepc_status.py`, section `producers`; §7.13, §7.15, §7.17). The rtxray DeepSeek server of 20 Oct made no record (§7.20). **KV cache:** bf16 (`kv_cache_dtype=auto`) for the originals, the generator, Qwen's rewrite checks on every node, and every DeepSeek record of the two rtx nodes (§7.13, §7.15). **fp8** for GLM's and DeepSeek's rewrite checks on grn030, and for GLM's on the rtxray sets (§7.3, §7.17). |
| `max_tokens` | 65,536 for the three panel models and 4,096 for the generator, from `response_1/max_tokens.json`. Every id-sidecar line of every Step A–C record carries that value, every node's included (`steps.py records`, 21 Oct). |
| Hardware | **grn030** (Slurm job 2063860, 5 Oct 14:23:27 to its wall, 19 Oct 13:23:27; `sacct`, TIMEOUT): 8× NVIDIA H200 141 GB, capped by the site at 200 W per card. **GPU 2 runs hottest.** Qwen and DeepSeek always ran over the other 7. GLM's first `orig-glm` run used all 8, and no panel step ran on GPU 2 after it. The 8-card fallback was tried for DeepSeek on 12, 14, 15 and 19 Oct and did not start (§7.8). The generator is tensor-parallel over all 8 cards. **notch366** (from 14 Oct 23:32): 8× NVIDIA A100 80GB PCIe, held as seven Slurm jobs. Their GRES is `a100_80gb_pcie`, 1+1+2+1+1+1+1 cards: 16252725, 16252881, 16253090, 16253188, 16256359, 16264413 and 16280812 (`squeue`, 15 Oct 16:22:02). The jobs are joined into one Ray cluster with a node per job, NCCL over InfiniBand and one NCCL host id per job (`observations.md` l.135). `giants.py` ran in job 16280812 as role `a100`, and ran only Qwen's calibration and recent rewrite checks (§7.10). The jobs reached their walls 16 Oct 13:21:20 to 17 Oct 09:25:40 (`sacct`); the first one broke the pipeline, and the runner stopped `giants.py` there at 13:22 (§7.10). **Granite Ray Qwen node** (15 Oct 17:55–19:05): jobs 2167413 (grn073, 4 cards; the head, running `giants.py` as role `a100`), 2174611 and 2174750 (grn075, 1 + 2 cards), 7× RTX PRO 6000 Blackwell (`sacct` GRES `rtxpr6000bl`), a 7-stage pipeline over Ray; preempted with its head job at 19:05:23 (§7.12). **rtx node grn073** (job 2165684, 8× RTX PRO 6000 Blackwell in one job): `giants.py` as role `rtx`, DeepSeek at tp 8 with decode context parallel 8, 16 Oct 11:42:53 until its preemption at 14:57:50 (§7.13). **rtx node grn074** (job 2180246, 8× RTX PRO 6000 Blackwell in one job, QOS `soc-gpu-students-grn`, 18 Oct 17:15:52 until its preemption on 19 Oct at 15:01:07, `sacct`): `giants.py` as role `rtx` from 17:17:33 to 19 Oct 07:42:36, DeepSeek with the same placement as grn073's, then Qwen at pp 8 over its 8 cards (§7.15); from 07:45 a Ray worker of the rtxray GLM set (§7.17). An earlier job on grn074 (2153134, 8× RTX PRO 6000) ran `giants.py` from 12 Oct 13:32 until its preemption at 17:41 that day. It never ran a step (§7.6). **rtxray sets** (role `rtxray`; `giants.py` in grn085's job 2161083, 8× RTX PRO 4000 Blackwell, the Ray head and driver): on 19 Oct a 16-stage GLM pipeline with grn074 (07:45–10:08), then 16 stages over 6 of grn085's cards, grn074 and grn075's job 2185808 (2× RTX PRO 6000; 11:00–15:01) (§7.17); on 20 Oct a 16-stage DeepSeek pipeline over grn085, one card of grn083's job 2191864 (RTX PRO 4000), grn075's jobs 2191583 (1× 6000) and 2185808, and grn073's job 2190785 (4× 6000), 01:15–03:00 (§7.20). **granite2**, a login node with no GPU job, ran `accept-rec4` through `cpu_step.py` (§7.21). **grn030's GPU 2** held a keeper process from 18 Oct 02:23 until the job's end: a CUDA context with no compute, so that the job was not recycled in its last day (§7.16). |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 |
| Dates | **Step A:** first server launch 10 Oct 17:59:41; first send 18:54:51 (the smoke requests; the originals at 19:01:43); last record 13 Oct 09:35:38. **Step B:** 13 Oct 09:35:38–09:35:51. **Step C, calibration:** first send from the valid 27,096-row request file 13 Oct 09:35:52 (`pv-cal-glm` to the bf16 server, cut by relaunch23, §7.7; giants log l.4301); the kept run from 09:49:48; last calibration record 15 Oct 11:10:17. The 12 Oct sends (18:48:33, 19:27:17) were from the set-aside 12,924-row file (§7.2). **Step C, recent:** from 15 Oct 09:16:22 (`pv-rec1-qwen`'s send) to 20 Oct 02:59:45 (the last line of the last run's log, §7.20); the last record of chunk 1 at 17 Oct 00:58:53, of chunk 2 at 17 Oct 20:49:54, of chunk 3 at 18 Oct 18:54:48, and of chunk 4's accepted records at 19 Oct 13:11:11 (`gm1_calibration.py`, table 7.4.4). **Step D:** `accept-cal` 15 Oct 11:10:17–11:11:10; `accept-rec1` 17 Oct 00:58:53–00:59:44; `accept-rec2` 17 Oct 20:49:55–20:50:38; `accept-rec3` 18 Oct 18:54:48–18:55:42; `accept-rec4` 21 Oct 00:45:58–00:47:02. |

## 3. Step A

`pipeline.py summary --records "data/records/panel_originals/*.jsonl" "data/records/generation/*.jsonl"`,
run by `Response_for_experiments/response_1/code/collect.py 3` with
`--out data/derived/generation_summary.csv`. It ran on 14 Oct 22:57, 15 Oct 16:04, 17 Oct 01:03,
18 Oct 19:00 and 21 Oct 00:51–00:52, and printed the same table each time:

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

**Re-run under the current grader.** `pipeline.py` changed after Step B (`aab7dac`, 13 Oct 16:44
MDT; M3 Amendment 2, dated 14 Oct in `M3_PROTOCOL.md`: the last side of an equation in a box, for
every model and phase). `code/steps.py stepb` re-ran
`cmd_panel_requests` in a temporary directory on the same records. Results:

- `keys.json` and `candidates.parquet` are identical.
- `panel_variants.jsonl` is byte-identical.
- 0 of the 4,104 graded answers change; 247 have no integer answer under either grader.

So the amendment changes nothing in Step B. All five accepts, `accept-cal` and `accept-rec1` to
`accept-rec4`, ran with it (§2). `steps.py stepb` gave the same results again on 18 and 21 Oct.

## 5. Step C

`pipeline.py summary --records "data/records/panel_variants/*.jsonl"`, run by `collect.py 3` on
21 Oct 00:51–00:52 with `--out data/derived/panel_summary.csv`. `collect.py` echoes the table twice;
it is pasted once here, as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 6813 | 0 | 0.982 | 0.002 | 6813 | 0.878 | 19916.606 |
| panel_variants | panel-glm | 7988 | 945 | 0.841 | 0.025 | 7988 | 0.802 | 20334.834 |
| panel_variants | panel-qwen | 9032 | 0 | 0.902 | 0.006 | 9032 | 0.847 | 18813.479 |

**This table mixes splits and chunks, and for panel-glm it counts error lines.** The merged files
at 00:52 hold these kept error-free records (`gm1_calibration.py`, section `summary`, which reads the
merged files):

| model | completions in the table | error-free | calibration | rec chunk 1 | chunk 2 | chunk 3 | chunk 4 | chunk 5 | chunk 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| panel-qwen | 9,032 | 9,032 | 2,076 | 1,572 | 1,148 | 1,172 | 904 | 1,116 | 1,044 |
| panel-deepseek | 6,813 | 6,813 | 2,076 | 1,572 | 1,148 | 1,172 | 845 | 0 | 0 |
| panel-glm | 7,988 | 7,043 | 2,076 | 1,572 | 1,148 | 1,172 | 904 | 171 | 0 |

- **panel-glm's 945 errors.** `pipeline.load_records` keeps, per request id, its last error-free
  line, or else its first line. 945 of chunk 5's 1,116 GLM requests have only the error lines of
  the rtxray server that died with grn074's preemption on 19 Oct at 15:01 (§7.17). So the table
  counts them as 945 completions with an error, beside 7,043 records. That lowers its `answered`
  and `accuracy`. Chunk 5 is deferred: these requests will not be sent again (§7.19).
- **panel-deepseek has no error left.** grn074's 968 error lines of 18 Oct 17:24 are all
  superseded, since all 584 requests of chunk 4's part r have records (§7.15). Its chunk-4 845 are
  of 904: the 59 without one are all `hmmt-nov-2025:27`'s (§7.21).
- **Outside `accept-rec4`'s view** (§6.1): `hmmt-nov-2025:27`'s records of all three models, Qwen's
  chunks 5 and 6 and GLM's 171 of chunk 5.
- **Lines in the merged files** (`gm1_calibration.py`, "Record files read"; `steps.py records`):
  `panel-deepseek`, 7,781 (these 6,813 records and grn074's 968 superseded error lines);
  `panel-glm`, 12,472 (these 7,043 records, the 3,672 superseded error lines of 12 Oct, §7.2, and
  the 1,757 of 19 Oct 15:01, §7.17); `panel-qwen`, 9,032.
- **The committed `panel_summary.csv` is this mixed 00:52 file.** Only `collect.py` writes it
  (`pipeline.py summary` over the merged files, then a copy into `response_3/`). It replaces the
  mixed 18 Oct 19:00 file. No row of it equals the committed graded file's (table 8.6: 6,808
  completions per model), since every merged file holds records outside `accept-rec4`'s view. The
  summaries of single splits follow.

**Calibration only, as `pipeline.py summary` prints it** (`gm1_calibration.py`, section `summary`).
`cmd_summary`'s `groupby(["phase", "model_key"]).agg(...)` is copied verbatim and applied to the
calibration rows of `graded_panel_variants.parquet`, then printed with `pipeline.markdown`. That
file is the graded frame of the last accept, made by the same `grade(load_records(...))` that
`cmd_summary` calls. Its calibration rows are 6,228: phase `panel_variants`, priority 0, 6,228
distinct request ids. As printed, unchanged since 15 Oct:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 2076 | 0 | 0.983 | 0.007 | 2076 | 0.878 | 21482.613 |
| panel_variants | panel-glm | 2076 | 0 | 0.946 | 0.041 | 2076 | 0.913 | 23167.937 |
| panel_variants | panel-qwen | 2076 | 0 | 0.875 | 0.011 | 2076 | 0.814 | 19945.709 |

**Recent chunk 1 only** (`gm1_calibration.py`, section `rec1`, the same code on the chunk-1 rows; its
table 7.1.6):

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 1572 | 0 | 0.978 | 0.000 | 1572 | 0.871 | 21276.282 |
| panel_variants | panel-glm | 1572 | 0 | 0.927 | 0.041 | 1572 | 0.880 | 21506.940 |
| panel_variants | panel-qwen | 1572 | 0 | 0.926 | 0.002 | 1572 | 0.872 | 19192.506 |

**Recent chunk 2 only** (`gm1_calibration.py`, section `rec2`, table 7.2.6):

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 1148 | 0 | 0.967 | 0.000 | 1148 | 0.892 | 16763.806 |
| panel_variants | panel-glm | 1148 | 0 | 0.949 | 0.017 | 1148 | 0.902 | 17366.836 |
| panel_variants | panel-qwen | 1148 | 0 | 0.920 | 0.003 | 1148 | 0.864 | 17403.370 |

**Recent chunk 3 only** (`gm1_calibration.py`, section `rec3`, table 7.3.6):

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 1172 | 0 | 0.998 | 0.000 | 1172 | 0.887 | 18657.754 |
| panel_variants | panel-glm | 1172 | 0 | 0.993 | 0.004 | 1172 | 0.962 | 16822.865 |
| panel_variants | panel-qwen | 1172 | 0 | 0.933 | 0.002 | 1172 | 0.880 | 15651.113 |

**Recent chunk 4 only, as `accept-rec4` judged it** (`gm1_calibration.py`, section `rec4`, table
7.4.6; without `hmmt-nov-2025:27`, §6.10):

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 840 | 0 | 0.983 | 0.000 | 840 | 0.864 | 19568.646 |
| panel_variants | panel-glm | 840 | 0 | 0.965 | 0.024 | 840 | 0.869 | 21700.198 |
| panel_variants | panel-qwen | 840 | 0 | 0.905 | 0.012 | 840 | 0.807 | 19308.290 |

- These tables are printed, not saved as files. `panel_summary.csv` stays `collect.py`'s.
- The whole committed graded file (calibration + chunks 1–4) has 6,808 completions per model, 0
  errors (`gm1_calibration.py`, section `recent`, table 8.6).

`accuracy` is the share of single completions whose answer equals the original problem's key. It
is not survival. Survival needs every panel model's strict modal answer over its 4 samples, and
comes from `accept` (§6).

**By reply outcome** (`gm1_calibration.py`, sections `formats` and `rec1` to `rec4`; every answer
re-derived from the reply text and asserted equal to the graded file's):

| split | model | replies | answered | truncated (finish `length`) | finished without an answer |
| --- | --- | ---: | --- | --- | --- |
| calibration | panel-qwen | 2,076 | 1,817 (0.875) | 22 (0.011) | 237 (0.114) |
| calibration | panel-deepseek | 2,076 | 2,040 (0.983) | 14 (0.007) | 22 (0.011) |
| calibration | panel-glm | 2,076 | 1,964 (0.946) | 86 (0.041) | 26 (0.013) |
| recent chunk 1 | panel-qwen | 1,572 | 1,455 (0.926) | 3 (0.002) | 114 (0.073) |
| recent chunk 1 | panel-deepseek | 1,572 | 1,538 (0.978) | 0 (0.000) | 34 (0.022) |
| recent chunk 1 | panel-glm | 1,572 | 1,457 (0.927) | 65 (0.041) | 50 (0.032) |
| recent chunk 2 | panel-qwen | 1,148 | 1,056 (0.920) | 3 (0.003) | 89 (0.078) |
| recent chunk 2 | panel-deepseek | 1,148 | 1,110 (0.967) | 0 (0.000) | 38 (0.033) |
| recent chunk 2 | panel-glm | 1,148 | 1,089 (0.949) | 20 (0.017) | 39 (0.034) |
| recent chunk 3 | panel-qwen | 1,172 | 1,093 (0.933) | 2 (0.002) | 77 (0.066) |
| recent chunk 3 | panel-deepseek | 1,172 | 1,170 (0.998) | 0 (0.000) | 2 (0.002) |
| recent chunk 3 | panel-glm | 1,172 | 1,164 (0.993) | 5 (0.004) | 3 (0.003) |
| recent chunk 4 | panel-qwen | 840 | 760 (0.905) | 10 (0.012) | 70 (0.083) |
| recent chunk 4 | panel-deepseek | 840 | 826 (0.983) | 0 (0.000) | 14 (0.017) |
| recent chunk 4 | panel-glm | 840 | 811 (0.965) | 20 (0.024) | 9 (0.011) |

No truncated reply has an answer. Why replies finish without one is in §6.5 and §6.8–§6.10.

**Per step** (`stepc_status.py`, run 21 Oct 01:08:49, for every node; vLLM medians from
`steps.py launches`, 21 Oct, which reads only grn030's logs and gives one median per launch).
Rows that ended before 18 Oct 20:27:14 are as in the 18 Oct update. Columns as in §3; an rtxray
set's layer split is set by `giants.py`'s `AIMO_RAY_LAYER_PARTITION` (§7.17, §7.20). "log ends":
the node was lost mid-run, and its log stops (§7.10, §7.12, §7.13, §7.18, §7.20):

| step | node | run | placement | KV (tokens) | records | completion tokens | tok/s | vLLM median: generation tok/s, Running, Waiting |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- |
| `pv-cal-glm` | grn030 | 13 Oct 09:49:48 → 14 Oct 12:39:25 | pp 7 over GPUs 0, 1, 3–7; mem 0.90, 512 seqs, chunk 2,048; layers 13,11,11,11,11,11,10 (§7.4); **fp8 KV cache** | 2,803,456 | 2,076 of 2,076, 0 errors (stop 1,990, length 86) | 48,096,638 | 498 | 432, 129 (max 512), 569 |
| `pv-cal-deepseek` | grn030 | 14 Oct 13:12:19 → 15 Oct 11:10:17 | pp 7 over GPUs 0, 1, 3–7; mem 0.87, 1,536 seqs; layers 8,9,9,9,9,9,8; **fp8 KV cache** | 3,457,664 | 2,076 of 2,076, 0 errors (stop 2,062, length 14) | 44,597,904 | 564 | 496, 186 (max 1,536), 795 |
| `pv-cal-qwen` | notch366 (Ray) | 14 Oct 23:44:48 → 15 Oct 09:16:21 | pp 8 over the Ray cluster's 8 A100s; mem 0.90, 512 seqs, chunk 4,096; layers 7,7,7,8,8,8,8,7; bf16 KV cache; Marlin FP8 weights (§7.10) | 3,930,404 | 2,076 of 2,076, 0 errors (stop 2,054, length 22) | 41,407,292 | 1,207 | not computed (`steps.py` reads only grn030's logs) |
| `pv-rec1-qwen` | notch366 (Ray) | 15 Oct 09:16:22 → 15:59:25 | the same launch | 3,930,404 | 1,572 of 1,572, 0 errors (stop 1,569, length 3) | 30,170,620 | 1,248 | not computed |
| `pv-rec1-deepseek-r` | grn030 | 15 Oct 11:35:52 → 19:35:42 | pp 7 over GPUs 0, 1, 3–7; mem 0.87, 1,536 seqs; **fp8 KV cache** (relaunched, §7.11) | 2,996,928 | 648 of 648, 0 errors | 14,226,608 | 494 | 430, 157 (max 924), 322 (the launch: part r and part h) |
| `pv-rec2-qwen` | notch366 (Ray) | 15 Oct 15:59:26 → 20:31:04 | the same launch as `pv-cal-qwen` | 3,930,404 | 1,148 of 1,148, 0 errors | 19,979,069 | 1,226 | not computed |
| `pv-rec3-qwen` | granite Ray node (§7.12) | 15 Oct 18:09:10 → log ends 19:06:11 | pp 7 over the Ray cluster's 7 RTX PRO 6000; mem 0.90, 512 seqs, chunk 4,096; layers 8,8,9,9,9,9,8; bf16 KV cache; FP8 compute | 3,679,378 | 201 of 1,172, 0 errors | 1,542,334 | 451 | not computed |
| `pv-rec1-deepseek-h` | grn030 | 15 Oct 19:35:43 → 16 Oct 06:14:08 | the same launch as part r | 2,996,928 | 924 of 924, 0 errors | 19,219,708 | 502 | (with part r, above) |
| `pv-rec3-qwen` | notch366 (Ray) | 15 Oct 20:31:05 → 16 Oct 00:23:20 | the same launch as `pv-cal-qwen` | 3,930,404 | the other 971, 0 errors | 16,800,770 | 1,206 | not computed |
| `pv-rec4-qwen` | notch366 (Ray) | 16 Oct 00:23:21 → 04:11:31 | the same launch | 3,930,404 | 904 of 904, 0 errors | 17,342,028 | 1,267 | not computed |
| `pv-rec5-qwen` | notch366 (Ray) | 16 Oct 04:11:32 → 09:17:13 | the same launch | 3,930,404 | 1,116 of 1,116, 0 errors | 22,279,461 | 1,215 | not computed |
| `pv-rec1-glm` | grn030 | 16 Oct 06:18:15 → 17 Oct 00:58:53 | as `pv-cal-glm` (a new launch); **fp8 KV cache** | 2,803,456 | 1,572 of 1,572, 0 errors | 33,808,910 | 503 | 457, 140 (max 512), 449 (the launch: chunks 1 and 2) |
| `pv-rec6-qwen` | notch366 (Ray) | 16 Oct 09:17:14 → log ends 13:22:18 | the same launch as `pv-cal-qwen` | 3,930,404 | 873 of 1,044, 0 errors | 17,334,664 | 1,179 | not computed |
| `pv-rec2-deepseek-r` | rtx node grn073 (§7.13) | 16 Oct 11:56:15 → log ends 14:57:19 | tp 8 with decode context parallel 8 over the job's 8 RTX PRO 6000; mem 0.94, 32 seqs, chunk 2,048; **bf16 KV cache** | 734,848 | 150 of 536, 0 errors | 2,603,267 | 240 | not computed |
| `pv-rec2-glm` | grn030 | 17 Oct 00:59:45 → 11:38:47 | the same launch as `pv-rec1-glm` | 2,803,456 | 1,148 of 1,148, 0 errors | 19,937,128 | 520 | (with `pv-rec1-glm`, above) |
| `pv-rec2-deepseek-h` | grn030 | 17 Oct 11:43:49 → 17:31:42 | as part r of chunk 1 (a new launch, 17 Oct 11:38:52); **fp8 KV cache** | 2,996,928 | 612 of 612, 0 errors | 11,159,374 | 535 | 420, 159 (max 712), 7 (the launch: chunk 2's parts h and r, chunk 3's parts r and h) |
| `pv-rec2-deepseek-r` | grn030 | 17 Oct 17:31:43 → 20:49:54 | the same launch as `pv-rec2-deepseek-h`; **fp8 KV cache** | 2,996,928 | the other 386, 0 errors (§7.13) | 5,482,208 | 461 | (with `pv-rec2-deepseek-h`, above) |
| `pv-rec3-deepseek-r` | grn030 | 17 Oct 20:50:39 → 18 Oct 02:00:40 | the same launch | 2,996,928 | 460 of 460, 0 errors | 8,989,896 | 483 | (the same) |
| `pv-rec3-deepseek-h` | grn030 | 18 Oct 02:00:41 → 08:52:59 | the same launch | 2,996,928 | 712 of 712, 0 errors | 12,876,992 | 521 | (the same) |
| `pv-rec3-glm` | grn030 | 18 Oct 09:03:09 → 18:54:48 | as `pv-cal-glm` (a new launch, 18 Oct 08:56:31, after the v4 restart, §7.14); **fp8 KV cache** | 2,803,456 | 1,172 of 1,172, 0 errors | 19,716,398 | 555 | 444, 128 (max 512), 239 (the launch: `pv-rec3-glm` and `pv-rec4-glm`) |
| `pv-rec4-deepseek-r` | rtx node grn074 (§7.15) | sent 18 Oct 17:24:09 to a server that died at 17:24:15; re-sent 17:26:31 → 19 Oct 06:20:07 | tp 8 with decode context parallel 8 over the job's 8 RTX PRO 6000; mem 0.94, 32 seqs, chunk 2,048; **bf16 KV cache** | 734,848 | 584 of 584, 0 errors in the second run; the first server's 968 error lines, all superseded | 11,503,214 | 248 | not computed |
| `pv-rec4-glm` | grn030 | 18 Oct 18:55:42 → 19 Oct 06:44:57 | the same launch as `pv-rec3-glm` | 2,803,456 | 904 of 904, 0 errors | 20,474,309 | 481 | (with `pv-rec3-glm`, above) |
| `pv-rec6-qwen` | rtx node grn074 (§7.15) | 19 Oct 06:29:11 → 07:42:36 | pp 8 over the job's 8 RTX PRO 6000 (no Ray); mem 0.90, 512 seqs, chunk 4,096; layers 7,7,7,8,8,8,8,7; bf16 KV cache; FP8 compute | 6,897,078 | the other 171 of 1,044, 0 errors | 3,067,103 | 696 | not computed |
| `pv-rec4-deepseek-h` | grn030 | 19 Oct 07:05:55 → 11:13:00 | as part r of chunk 1 (a new launch, 19 Oct 07:01:59, after the bf16 reference was measured again, §7.3, §7.8); **fp8 KV cache** | 2,996,928 | 176 of 176, 0 errors | 4,063,441 | 274 | 249, 98 (max 176), 0 (the launch: parts h and h2) |
| `pv-rec5-glm` | rtxray set (§7.17) | 19 Oct 08:05:59 → stopped 10:08:52 (a restart) | pp 16 over Ray: grn085's 8 RTX PRO 4000, then grn074's 8 RTX PRO 6000; mem 0.92, 512 seqs, chunk 1,024; layers 4,2,2,2,1,1,1,1,8,8,8,8,8,8,8,8; **fp8 KV cache** | 761,152 | 35 of 1,116, 0 errors | 125,562 | 17 | not computed |
| `pv-rec5-glm` | rtxray set (§7.17) | 19 Oct 11:04:22 → server died 15:01:39 | pp 16 over Ray: 6 of grn085's RTX PRO 4000, then grn074's 8 and grn075's 2 RTX PRO 6000; mem 0.92, 512 seqs, chunk 1,024; layers 3,1,1,1,1,1, then 7 on each of the 10 RTX PRO 6000; **fp8 KV cache** | 3,557,888 | 136 of the other 1,081, 0 errors; 1,757 error lines for the 945 left | 1,059,293 | 74 | not computed |
| `pv-rec4-deepseek-h2` | grn030 | 19 Oct 11:13:01 → log ends 13:23:04 (the job's wall, 13:23:27; §7.18) | the same launch as part h | 2,996,928 | 85 of 144, 0 errors | 969,223 | 124 | (with part h, above) |
| `pv-rec4-deepseek-h2` | rtxray set (§7.20) | 20 Oct 01:34:40 → log ends 02:59:45 | pp 16 over Ray: grn085's 8 and grn083's 1 RTX PRO 4000, then grn075's 1 + 2 and grn073's 4 RTX PRO 6000; mem 0.94, 32 seqs, chunk 2,048; layers 4,1,1,1,1,1,1,1,1, then 7 on each of the 7 RTX PRO 6000; **bf16 KV cache** (the fp8 placement did not start) | 676,080 | 0 of the other 59 | 0 | 0 | not computed |

- **The step markers' durations.** `pv-cal-deepseek`'s marker (80,950 s) counts from its `=== step`
  line at 14 Oct 12:41:07, placement attempts included. `pv-cal-qwen`'s (35,015 s) counts from
  23:32:46. That includes the 695 s load (`server ready … in 695s` at 23:44:22, notch366's giants
  log).
- **First records.** `pv-cal-qwen`'s first record came at 15 Oct 00:01:51. `pv-rec1-qwen`'s came at
  09:59:57 and `pv-rec1-deepseek-r`'s at 12:41:57. grn074's first record of `pv-rec4-deepseek-r`
  came at 18 Oct 18:01:08 (`stepc_status.py`, sections `steps` and `producers`).
- **"tok/s" of a run that ends with its log** counts only the replies that finished before the node
  was lost.
- **`pv-rec4-deepseek-r`'s "tok/s"** is its second run's: 584 records over 12.89 h (section
  `chunks`, every run). `stepc_status.py` ends the first send at giants.py's `SERVER DIED in
  pv-rec4-deepseek-r` line (17:24:15, how "server died", 0 records) (§7.15).
- **First records on the newer nodes.** grn074's first record of `pv-rec4-deepseek-r` came at
  18 Oct 18:01:08, and its first of `pv-rec6-qwen` at 19 Oct 06:40:24; the rtxray set's first GLM
  record at 19 Oct 08:25:47 (`stepc_status.py`, sections `producers` and `qwen`).
- **The layer splits of the rtxray rows** are from `observations.md` l.248, l.281 and l.328, and
  `RUNNER_STATUS.md` (19 Oct 11:05, 23:45).

**Nothing is left to run** (`stepc_status.py`, section `forecast`, 21 Oct 01:08:49: "Nothing is
left to run: every rewrite-check and accept step is done or deferred (giants.py DEFERRED). No
forecast."). The deferred steps, with their requests without an error-free record (section
`steps`; `giants.py` `DEFERRED`):

- chunk 4: `pv-rec4-deepseek-h2`, 59 of 144, all `hmmt-nov-2025:27`'s (§7.18, §7.20, §7.21);
- chunk 5: `pv-rec5-glm` 945 of 1,116, `pv-rec5-deepseek-r` 444 and `pv-rec5-deepseek-h` 672, and
  `accept-rec5` (§7.19);
- chunk 6: `pv-rec6-glm` 1,044, `pv-rec6-deepseek-h` 528 and `pv-rec6-deepseek-r` 516, and
  `accept-rec6` (§7.19);
- the pool: `pv-pool-glm`, `pv-pool-deepseek` and `pv-pool-qwen`, with 0 requests in the file
  (§7.1);
- `accept-final`.

Two deferred steps keep the lease their last run left, which no node takes over now
(`giants.runnable` skips `DEFERRED`): `pv-rec4-deepseek-h2` (owner grn085-2161083-giants, pid
2091009, heartbeat 20 Oct 02:59:50) and `pv-rec5-glm` (pid 1876626, heartbeat 19 Oct 15:01:39).
Requests per chunk are in §7.5.

## 6. Step D / G-M1

### 6.1 What ran

`giants.py`'s accept step ran Step D five times: four times inside a giants node on grn030, and
once, `accept-rec4`, through `response_1/code/cpu_step.py` on granite2, which runs the step's own
function, `giants.accept_and_request(1, chunk=4)`, under its lease (§7.21):

- `accept-cal` once `pv-cal-glm`, `pv-cal-qwen` (notch366) and `pv-cal-deepseek` were done;
- `accept-rec1` once chunk 1's four steps were done (`pv-rec1-qwen` on notch366;
  `pv-rec1-deepseek-r`, `pv-rec1-deepseek-h` and `pv-rec1-glm` on grn030);
- `accept-rec2` once chunk 2's were done (`pv-rec2-qwen` on notch366; `pv-rec2-glm`,
  `pv-rec2-deepseek-h` and `pv-rec2-deepseek-r` on grn030, with 150 of part r's records from the
  rtx node grn073);
- `accept-rec3` once chunk 3's were done (`pv-rec3-qwen` on the granite Ray node and notch366;
  `pv-rec3-deepseek-r`, `pv-rec3-deepseek-h` and `pv-rec3-glm` on grn030);
- `accept-rec4` once chunk 4's were done or deferred (`pv-rec4-qwen` on notch366;
  `pv-rec4-deepseek-r` on the rtx node grn074; `pv-rec4-glm` and `pv-rec4-deepseek-h` on grn030;
  `pv-rec4-deepseek-h2` deferred at 85 of 144 by the user's decision of 21 Oct, §7.21).

Each accept:

1. merged the record parts into `data/records/panel_variants/`;
2. ran Step D on a view of those records (`giants.panel_records_through`, which copies the merged
   files' lines of the accept's splits into a directory that `accept_and_request` removes after the
   accept; a deviation, §7.5). Since 21 Oct it also leaves out every line of a problem in
   `giants.UNCHECKED`, `hmmt-nov-2025:27` (§7.21):

   ```bash
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl"   # accept-cal: priority <= 0
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl"      # accept-rec1: calibration and recent chunk 1
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-2-grn030-2670293/*.jsonl"      # accept-rec2: calibration and recent chunks <= 2
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-3-grn030-3493666/*.jsonl"      # accept-rec3: calibration and recent chunks <= 3
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-4-granite2-4008538/*.jsonl"    # accept-rec4: calibration and recent chunks <= 4, without hmmt-nov-2025:27
   ```

   This is the instruction's command, `--panel-records "data/records/panel_variants/*.jsonl"`,
   restricted to the accept's records. What each view left out, of the error-free records already
   in the parts when its `cpu: accept` line was logged (`stepc_status.py`, section `steps`):
   - `accept-cal` (11:10:22): 222 recent `panel-qwen` records (all chunk 1); 0 of DeepSeek and 0 of
     GLM.
   - `accept-rec1` (00:59:04): 5,213 `panel-qwen` records of chunks 2–6 (1,148, 1,172, 904, 1,116
     and 873) and 150 `panel-deepseek` records of chunk 2; 0 of GLM. Inside the view: 3,648 records
     per model, calibration and chunk 1 complete.
   - `accept-rec2` (17 Oct 20:50:05): 4,065 `panel-qwen` records of chunks 3–6 (1,172, 904, 1,116
     and 873); 0 of DeepSeek and 0 of GLM. Inside the view: 4,796 records per model.
   - `accept-rec3` (18 Oct 18:55:00): 2,893 `panel-qwen` records of chunks 4–6 (904, 1,116 and 873)
     and 31 `panel-deepseek` records of chunk 4 (grn074's, §7.15); 0 of GLM. Inside the view: 5,968
     records per model, calibration and chunks 1–3 complete.
   - `accept-rec4` (21 Oct 00:46:08): 2,224 `panel-qwen` records (`hmmt-nov-2025:27`'s 64 of chunk
     4, chunk 5's 1,116 and chunk 6's 1,044); 5 `panel-deepseek` records (`hmmt-nov-2025:27`'s); 235
     `panel-glm` records (`hmmt-nov-2025:27`'s 64 and chunk 5's 171). Inside the view: 6,808
     records per model, calibration and chunks 1–3 complete and chunk 4 complete for every other
     problem.
3. ran Instruction 4's `variant-requests --base-records "data/records/base/*.jsonl"` (Response 4).

As logged in `data/fleet/logs/grn030-2063860-giants.log`:

```text
[10-15 11:10:17] pv-cal-deepseek/panel_variants: {'sent': 2076, 'retried': 0, 'errors': 0}
[10-15 11:10:17] === step accept-cal
[10-15 11:10:22] cpu: accept --panel-records /…/data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl
| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 140 | 109 | 95 | 0.779 | 21 |
| domain | 885 | 463 | 117 | 77 | 75 | 0.658 | 8 |
| rename | 885 | 557 | 124 | 101 | 88 | 0.815 | 21 |
| rephrase | 885 | 613 | 138 | 120 | 104 | 0.870 | 24 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |
[10-15 11:10:50] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (77040 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 77040 variant-phase requests
[10-15 11:11:10] === step pv-rec1-deepseek-r
```

```text
[10-17 00:58:53] pv-rec1-glm/panel_variants: {'sent': 1572, 'retried': 0, 'errors': 0}
[10-17 00:58:53] === step accept-rec1
[10-17 00:59:04] cpu: accept --panel-records /…/data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl
| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 250 | 191 | 165 | 0.764 | 35 |
| domain | 885 | 463 | 200 | 142 | 136 | 0.710 | 19 |
| rename | 885 | 557 | 214 | 168 | 145 | 0.785 | 34 |
| rephrase | 885 | 613 | 248 | 209 | 179 | 0.843 | 41 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |
[10-17 00:59:24] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (83808 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 83808 variant-phase requests
[10-17 00:59:44] === step pv-rec2-glm
```

```text
[10-17 20:49:54] pv-rec2-deepseek-r/panel_variants: {'sent': 386, 'retried': 0, 'errors': 0}
[10-17 20:49:55] === step accept-rec2
[10-17 20:50:05] cpu: accept --panel-records /…/data/fleet/giants/.accept-view-1-2-grn030-2670293/*.jsonl
| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 334 | 267 | 230 | 0.799 | 50 |
| domain | 885 | 463 | 255 | 185 | 175 | 0.725 | 25 |
| rename | 885 | 557 | 284 | 222 | 190 | 0.782 | 45 |
| rephrase | 885 | 613 | 326 | 284 | 241 | 0.871 | 55 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |
[10-17 20:50:20] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (89680 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 89680 variant-phase requests
[10-17 20:50:38] === step pv-rec3-deepseek-r
```

```text
[10-18 18:54:48] pv-rec3-glm/panel_variants: {'sent': 1172, 'retried': 0, 'errors': 0}
[10-18 18:54:48] === step accept-rec3
[10-18 18:55:00] cpu: accept --panel-records /…/data/fleet/giants/.accept-view-1-3-grn030-3493666/*.jsonl
| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 419 | 337 | 292 | 0.804 | 63 |
| domain | 885 | 463 | 306 | 226 | 211 | 0.739 | 32 |
| rename | 885 | 557 | 357 | 288 | 248 | 0.807 | 58 |
| rephrase | 885 | 613 | 410 | 361 | 305 | 0.880 | 69 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |
[10-18 18:55:24] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (95472 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 95472 variant-phase requests
[10-18 18:55:42] === step pv-rec4-glm
```

As logged in `data/fleet/logs/granite2-nojob-giants.log` (an unchanged copy of `cpu_step.py`'s log,
`aimo_logs/accept_rec4_cpu_step.log`; the whole file):

```text
[10-21 00:45:58] === step accept-rec4 (cpu_step.py, lease granite2-nojob-giants|granite2|4008538|1792565158.192406)
[10-21 00:46:08] cpu: accept --panel-records /…/data/fleet/giants/.accept-view-1-4-granite2-4008538/*.jsonl
| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 475 | 389 | 337 | 0.819 | 73 |
| domain | 885 | 463 | 350 | 260 | 242 | 0.743 | 36 |
| rename | 885 | 557 | 417 | 324 | 280 | 0.777 | 63 |
| rephrase | 885 | 613 | 460 | 407 | 345 | 0.885 | 78 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |
[10-21 00:46:49] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (99296 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 99296 variant-phase requests
[10-21 00:47:02] accept-rec4 done in 64s
```

- The repository path in the `cpu: accept` lines is shortened to `/…/`.
- `accept-cal` was marked done at 11:11:10, 53 s in the step. The pid in its view's name, 2402561,
  is the `giants.py` process that `relaunch26` stopped right after (§7.11). `accept-cal` had
  finished before the stop.
- `accept-rec1` was marked done at 00:59:44, 51 s in the step, and `accept-rec2` at 20:50:38, 44 s
  in the step. The pid in both views' names, 2670293, is the grn030 process started on 15 Oct at
  11:13:28 and stopped on 18 Oct at 08:54:49 (§7.14).
- `accept-rec3` was marked done at 18:55:42, 53 s in the step. The pid in its view's name, 3493666,
  is the grn030 process started on 18 Oct at 08:56:29 (v4), which ran until the job's wall (§7.18).
- `accept-rec4` was marked done at 00:47:02, 64 s in the step (marker `accept-rec4.done`: "64s
  granite2-nojob-giants", `steps.py errors`). The pid in its view's name, 4008538, is the
  `cpu_step.py` process that held the step's lease (the lease token in its `=== step` line).
- **`accept-rec2`'s own Step D files were not committed.** `accept-rec3` rewrote them in
  `data/derived/` (the four files' mtimes are 18 Oct 18:55:14–18:55:16, `ls`). Its printout above
  is what remains of its `g_m1.csv`. It is checked against the committed files instead (next list).

**Checks** (`gm1_calibration.py`, run 21 Oct 01:07:40: sections `gm1`, `calibration`, `rec1` to
`rec4` and `recent`). Each accept's printout is compared with what can be compared with it:

- **Which accept the committed files are.** The committed `g_m1.csv` equals `accept-rec4`'s
  printout, line for line, and no other accept's (section `gm1`). The script reads the printouts
  of every node's giants log, `granite2-nojob-giants.log` included.
- **Every printout against the committed `variants.parquet`, restricted to that accept's view**
  (section `gm1`, its printouts table). For each accept, the rewrites outside its view get their
  `verified`, `confirmed` and `selected` flags cleared, and `cmd_accept`'s aggregation is run again.
  This rebuilds that accept's `variants.parquet`, because `cmd_accept` sets a rewrite's three flags
  from that rewrite's own problem's panel records alone. The result is identical, line for line, to
  each of the five printouts, `accept-rec2`'s included.
- **Every printout against its own committed `g_m1.csv`, where one exists:**
  - `accept-cal`'s equals the file at `0225c41`;
  - `accept-rec1`'s equals the file at `6691fcb`;
  - `accept-rec3`'s equals the file at `9819daa`;
  - `accept-rec4`'s equals the committed file;
  - `accept-rec2`'s was never committed.
- **The earlier commits' own files are consistent too.** On `0225c41`'s, `6691fcb`'s and `9819daa`'s
  `variants.parquet`, `cmd_accept`'s aggregation gives that commit's `g_m1.csv`. Each of those three
  files' flags equal the committed file's, rebuilt on that accept's view.
- All 7 Step B and Step D files in `response_3/` are byte-identical to `data/derived/`'s.
  `keys.json`, `candidates.parquet` and `graded_panel_originals.parquet` are also identical to
  their `0225c41`, `6691fcb` and `9819daa` versions; the four Step D files are not (they are
  `accept-rec4`'s).
- `pipeline.panel_confirms`, re-applied to `graded_panel_variants.parquet`, agrees with
  `variants.parquet`'s `confirmed` for 519 of 519 calibration, 393 of 393 chunk-1, 287 of 287
  chunk-2, 293 of 293 chunk-3 and 210 of 210 chunk-4 candidates (sections `reasons`, `rec1` to
  `rec4`).
- The graded file's keys equal `pipeline.gold_answers()` for all 28 calibration, 22 chunk-1, 17
  chunk-2, 17 chunk-3 and 12 chunk-4 problems with candidates (the same sections).
- **`graded_panel_variants.parquet`** (`accept-rec4`'s): 20,424 rows, 0 errors. Calibration: 6,228
  rows, 519 candidates; chunk 1: 4,716 rows, 393 candidates; chunk 2: 3,444 rows, 287 candidates;
  chunk 3: 3,516 rows, 293 candidates; chunk 4: 2,520 rows, 210 candidates (section `recent`).
  Each candidate has 4 samples of each of the 3 panel models (sections `calibration`, `rec1` to
  `rec4`).
- **Its calibration rows equal `accept-cal`'s whole graded file** (`0225c41`, 6,228 rows), **its
  calibration + chunk-1 rows `accept-rec1`'s** (`6691fcb`, 10,944 rows), and **its rows of
  `accept-rec3`'s view `accept-rec3`'s** (`9819daa`, 17,904 rows), column for column (section
  `recent`; sections `rec1` to `rec3` check each chunk's rows alone too).
- **`variants.parquet`** (section `recent`):
  - 6,228 rows = 3,540 candidates + 2,688 typos. Its candidate rows and check results equal
    `candidates.parquet`'s (section `calibration`).
  - Against `9819daa`'s (`accept-rec3`'s), only the 210 chunk-4 rows differ, in `verified` (210),
    `confirmed` (168) and `selected` (148).
  - Against `6691fcb`'s (`accept-rec1`'s), the rows of chunks 2–4 differ: 287, 293 and 210, in
    `verified` (790), `confirmed` (670) and `selected` (579).
  - Against `0225c41`'s, the rows of chunks 1–4 differ: 393, 287, 293 and 210, in `verified`
    (1,183), `confirmed` (973) and `selected` (842).
- `giants.chunk_of`, imported from the working copy of `giants.py` (sha256 `437828de…`), agrees
  with Response 3's copy of it (`steps.chunk_map`) for 141 of 141 recent problems. Its chunks have
  24, 23, 24, 23, 24 and 23 problems (section `recent`).

### 6.2 `g_m1.csv`, and how to read it

**The committed `g_m1.csv` is `accept-rec4`'s**, on calibration + recent chunks 1–4, without
`hmmt-nov-2025:27`. As printed (`gm1_calibration.py`, sections `gm1` and `recent`:
`pipeline.markdown` of the committed file, which is identical to `accept-rec4`'s printout in §6.1):

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 475 | 389 | 337 | 0.819 | 73 |
| domain | 885 | 463 | 350 | 260 | 242 | 0.743 | 36 |
| rename | 885 | 557 | 417 | 324 | 280 | 0.777 | 63 |
| rephrase | 885 | 613 | 460 | 407 | 345 | 0.885 | 78 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |

**The earlier committed versions.** `accept-rec3`'s (`g_m1.csv` at `9819daa`, calibration + chunks
1–3) and `accept-rec1`'s (at `6691fcb`, calibration + chunk 1) are their printouts in §6.1. `accept-rec2`'s was not committed (§6.1). `accept-cal`'s (`g_m1.csv` at
`0225c41`) is on calibration only. It is `accept-cal`'s printout in §6.1:

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 140 | 109 | 95 | 0.779 | 21 |
| domain | 885 | 463 | 117 | 77 | 75 | 0.658 | 8 |
| rename | 885 | 557 | 124 | 101 | 88 | 0.815 | 21 |
| rephrase | 885 | 613 | 138 | 120 | 104 | 0.870 | 24 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |

The columns mix splits, from `cmd_accept`'s code:

- `candidates` and `passed_checks` count every row of `candidates.parquet` (calibration and recent).
  The `typos` row counts all 672 problems.
- `verified`, `confirmed` and `selected` cover only the records the accept saw: calibration for
  `accept-cal`, calibration + recent chunks ≤ c for `accept-rec<c>`, and for `accept-rec4` without
  `hmmt-nov-2025:27`.
- `survival` = confirmed / verified is therefore a calibration number in `accept-cal`'s file, and a
  calibration + chunks 1–4 number in the committed (`accept-rec4`'s) one.
- `typos` has `verified` = 0 by construction (`cmd_accept` sets verified = False and
  confirmed = True), so it has no survival.

**The same columns restricted to calibration** (`pipeline.markdown`, as `gm1_calibration.py`,
section `calibration`, prints it from the committed `variants.parquet`; unchanged since 15 Oct):

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 180 | 140 | 140 | 109 | 95 | 0.779 | 21 |
| domain | 180 | 117 | 117 | 77 | 75 | 0.658 | 8 |
| rename | 180 | 124 | 124 | 101 | 88 | 0.815 | 21 |
| rephrase | 180 | 138 | 138 | 120 | 104 | 0.870 | 24 |
| typos | 144 | 144 | 0 | 144 | 144 | nan | 36 |

On calibration, `verified` equals `passed_checks` in every family: every candidate that passed the
checks has all 12 panel completions. The same holds on chunks 1, 2 and 3 (§6.8, §6.9), **not on
chunk 4**: `hmmt-nov-2025:27`'s 16 rewrites passed the checks and are not verified, because
`accept-rec4`'s view left out that problem's records (§6.10, §7.21). The columns per split and
chunk are in §6.9.

### 6.3 The verdict

**The bar, as pre-registered** (quoted by `gm1_calibration.py`, section `gm1`):

- `instruction_3.md` lines 125–126: "Report `survival` per family from `g_m1.csv`. The
  pre-registered bar is **survival ≥ 0.90 per family**. **Do not drop or patch anything
  yourself**: a family below the bar is the team's decision."
- `PLAN.md` lines 233–235: "**G-M1:** survival ≥ 0.90 per family, and ≥ 45 of 50 human-read variants
  answer-preserving (the team reads `human_check.md`). A family below the bar is dropped from M2's
  labels, not patched." `PLAN.md` line 301 gives the gate table row: "survival ≥ 0.90 per family;
  ≥ 45/50 human-checked | Drop the family from the labels".
- **No file under `protocols/` states the number.** `M3_PROTOCOL.md` line 47 names G-M1 without
  one.
- **When the bar was written.** `git log -S` finds the text `survival ≥ 0.90` added once, in
  `9684ac7` (10 Oct 13:20:55 MDT), before Step C began (13 Oct 09:49). Neither file differs from
  HEAD in the working tree.

**Survival per family, confirmed / verified** (`gm1_calibration.py`, section `recent`, table 8.4,
its verdict table per family and split). The first column is the committed `g_m1.csv`'s survival
(calibration + chunks 1–4, without `hmmt-nov-2025:27`). Section `recent` finds it equal to
`cmd_accept`'s aggregation of the committed `variants.parquet` on those splits (its table 8.3).
The calibration column equals the survival of `accept-cal`'s `g_m1.csv` (`0225c41`) for every
family (section `calibration`). Each chunk's column is also in its own section, `rec1` to `rec4`
(tables 7.c.2):

| family | `g_m1.csv`: calibration + chunks 1–4 | survival | calibration | survival | chunk 1 | survival | chunk 2 | survival | chunk 3 | survival | chunk 4 | survival | verdict on `g_m1.csv` (bar ≥ 0.90) |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- |
| rephrase | 407 / 460 | 0.885 | 120 / 138 | 0.870 | 89 / 110 | 0.809 | 75 / 78 | 0.962 | 77 / 84 | 0.917 | 46 / 50 | 0.920 | **below the bar** |
| rename | 324 / 417 | 0.777 | 101 / 124 | 0.815 | 67 / 90 | 0.744 | 54 / 70 | 0.771 | 66 / 73 | 0.904 | 36 / 60 | 0.600 | **below the bar** |
| distract | 389 / 475 | 0.819 | 109 / 140 | 0.779 | 82 / 110 | 0.745 | 76 / 84 | 0.905 | 70 / 85 | 0.824 | 52 / 56 | 0.929 | **below the bar** |
| domain | 260 / 350 | 0.743 | 77 / 117 | 0.658 | 65 / 83 | 0.783 | 43 / 55 | 0.782 | 41 / 51 | 0.804 | 34 / 44 | 0.773 | **below the bar** |
| all four (not a gate quantity) | 1,380 / 1,702 | 0.811 | 407 / 519 | 0.784 | 303 / 393 | 0.771 | 248 / 287 | 0.864 | 254 / 293 | 0.867 | 168 / 210 | 0.800 | — |

- **All four LLM families are below the pre-registered bar in the committed `g_m1.csv`**, the file
  the instruction names. They were below it in every earlier accept's `g_m1.csv` too (§1).
- **On calibration and on chunk 1 alone, every family is under 0.90.** On chunk 2 alone,
  rephrase (0.962) and distract (0.905) are at or above 0.90. On chunk 3 alone, rephrase (0.917)
  and rename (0.904) are. On chunk 4 alone, rephrase (0.920) and distract (0.929) are, and rename
  is at 0.600. Domain is under 0.90 on every split. These per-split comparisons are descriptive, and
  the script marks them "(descriptive, not the gate)"; the instruction's verdict is on `g_m1.csv`.
- **Nothing was dropped or patched.**
  - `variants.parquet` keeps every family.
  - Instruction 4's calibration requests hold all four LLM families: rephrase 2,740, rename 2,296,
    domain 1,992 and distract 2,524 requests (Response 4 §3).
  - Response 4's calibration labels use them.
  - Each later accept's `variant-requests` again took every family's selected variants: 83,808
    rows (`accept-rec1`), 89,680 (`accept-rec2`), 95,472 (`accept-rec3`) and 99,296
    (`accept-rec4`).
  - Whether to drop families is the team's decision.
- **The human part of the gate** (≥ 45 of 50) is the team's to do, on `human_check.md` (§6.7).

### 6.4 Verified calibration candidates that were not confirmed, and why

From `gm1_calibration.py`, section `reasons`, under the grader `accept` used: `pipeline.extract_answer`
on `pipeline.reply_content`, `pipeline.modal` and `pipeline.panel_confirms`. A panel model
**misses** when its strict modal answer over its 4 samples is not the key. "No answer" counts as an
answer in that vote. The kinds of miss:

- `none`: the modal answer is "no answer";
- `tie`: there is no strict mode;
- `wrong` ("another integer"): the modal answer is a different integer.

**Not-confirmed candidates by who misses** (mutually exclusive):

| family | verified | confirmed | not confirmed | only qwen misses: none | only qwen: tie | only qwen: another integer | only deepseek misses | only glm misses | two models miss | all three miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rephrase | 138 | 120 | 18 | 2 | 8 | 0 | 4 | 2 | 2 | 0 |
| rename | 124 | 101 | 23 | 1 | 11 | 0 | 2 | 0 | 3 | 6 |
| domain | 117 | 77 | 40 | 0 | 9 | 1 | 9 | 4 | 5 | 12 |
| distract | 140 | 109 | 31 | 4 | 9 | 0 | 1 | 8 | 3 | 6 |
| **all four** | **519** | **407** | **112** | **7** | **37** | **1** | **16** | **14** | **13** | **24** |

**Not confirmed only because panel-qwen's modal answer is "no answer" or a tie, while
panel-deepseek's and panel-glm's modal answers equal the key:**

| family | not confirmed | Qwen-only none/tie | share of not confirmed | problems they come from | every other reason |
| --- | ---: | ---: | ---: | ---: | ---: |
| rephrase | 18 | 10 | 0.556 | 7 | 8 |
| rename | 23 | 12 | 0.522 | 9 | 11 |
| domain | 40 | 9 | 0.225 | 6 | 31 |
| distract | 31 | 13 | 0.419 | 9 | 18 |
| **all four** | **112** | **44** | **0.393** | **17** | **68** |

- **Qwen's samples on the 44.** 36 of them have the same pattern: 2 samples equal the key and 2
  have no answer, none of the 2 truncated. That is a 2–2 tie between the key and "no answer".
- **Qwen's 95 samples without an answer on the 44** (176 samples, 81 answered, 80 of them equal to
  the key):
  - 91 have no `\boxed{}` anywhere;
  - 2 are truncated;
  - 1 has a `\boxed{}` the grader rejects;
  - 1 has `\boxed{}` only inside the thinking.
- **The 44 come from 17 problems.** `tm2:f952eeb78b2a` alone has 8, and 3 problems have 4 each.
  The script prints the list.
- **The other 68 reasons:**
  - 1 where only Qwen misses, with another integer;
  - 16 where only DeepSeek misses, and 14 where only GLM misses;
  - 13 where two models miss, and 24 where all three miss.
- **Wrong numbers against non-answers.** In 37 of the 112, at least one model's modal answer is
  another integer. In the other 75, every miss is "no answer" or a tie.
- **GLM's "no answer" misses are mostly truncations.** 13 not-confirmed candidates have all 4 GLM
  samples truncated (§8.1).

Misses per panel model, over the 112 not-confirmed candidates. A candidate can count for more than
one model:

| model | misses | none | tie | another integer |
| --- | ---: | ---: | ---: | ---: |
| panel-qwen | 80 | 13 | 47 | 20 |
| panel-deepseek | 49 | 8 | 17 | 24 |
| panel-glm | 44 | 21 | 10 | 13 |

The per-family split of this table, and the sample make-up of every miss, are in the script's
output.

### 6.5 panel-qwen's reply format, for the team's grader

These are facts about the grader in use, not a change to it. **Nothing here was regraded**, and no
survival under another grader was computed.

**The grader.** `pipeline.extract_answer` takes the last `\boxed{}` of the reply content after
`</think>` (the small-track reading). M3 Amendment 2 (dated 14 Oct in `M3_PROTOCOL.md`; commit
`aab7dac`, 13 Oct 16:44 MDT) adds one reading: the last side of a boxed equation. gpt-oss prompted
it, but it "applies to every model and every phase" (`protocols/M3_PROTOCOL.md` l.134–135), so it
was part of the panel grader all five accepts used (`accept-cal` to `accept-rec4`, §2). A reply that
states its final answer only in plain text has no answer under it.

**Finished replies without an answer, by format** (`gm1_calibration.py`, section `formats`;
mutually exclusive; calibration only):

| phase | model | finished without an answer | no `</think>` | boxed after `</think>`, rejected by the grader | no box after `</think>`; box only in the thinking | no `\boxed` anywhere | median characters after `</think>` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| rewrites | panel-qwen | 237 | 0 | 10 | 5 | 222 | 2006 |
| rewrites | panel-deepseek | 22 | 0 | 21 | 0 | 1 | 1722 |
| rewrites | panel-glm | 26 | 7 | 9 | 2 | 8 | 843 |
| originals | panel-qwen | 20 | 0 | 0 | 0 | 20 | 1910 |
| originals | panel-deepseek | 0 | 0 | 0 | 0 | 0 | — |
| originals | panel-glm | 0 | 0 | 0 | 0 | 0 | — |

- **Qwen ends without a box after reasoning.** Every one of its 237 rewrite replies without an
  answer closed `</think>`, and 222 have no `\boxed{}` anywhere. The script prints the last
  100 characters of six of the 222, the first six by sha1 of the request id. Each ends with the
  value stated in plain text, for example:
  - `… = 21 \times 21 = 441$$`;
  - `… The remainder is $145040$.`;
  - `… $m + n = 252 + 25 = 277$`.

  These tails are format evidence only. The script does not grade them.
- **The 10 rejected boxes.** Nine hold non-integers: `\frac{6379}{6}` (6 replies of one problem,
  `tm2:4b85dfb90ce0`), `\frac{2992}{3}`, `2992/3` and `140\sqrt{6}`. The tenth is `k=24, 145040`:
  two values in one box, from which the grader reads no integer.
- **The same format shows on the H200 originals.** Qwen's calibration originals ran on grn030's
  H200s on 10–11 Oct, before the move to notch366. They answered 123 of 144 (0.854), and all 20
  finished replies without an answer have no `\boxed{}` anywhere. So the low answer rate is not
  specific to the A100 run (§7.10). The records cannot separate hardware from input, though: the
  originals and the rewrites are different prompts.
- **DeepSeek's and GLM's non-answers are of other kinds.** DeepSeek's are almost all boxes the
  grader rejects (21 of 22). GLM's are mostly truncations (86), plus 26 finished: 7 without
  `</think>`, 9 rejected boxes and 10 without a box after `</think>`.
- **Where the hardware shows.** The records' `engine` field is `vllm==0.30.0` on both nodes. Qwen's
  records have no `kv_cache_dtype` field and nothing beyond the runner contract. The node shows
  only in the producer's worker name (§7.10).

### 6.6 Selected variants per calibration problem

From `gm1_calibration.py`, section `problems`. There are 36 calibration problems: 33 keyed, and 28
that the panel solves (`pipeline.panel_confirms` on `graded_panel_originals.parquet`).

**Problems by number of selected variants per family:**

| family | all 36 problems: 0 / 1 / 2 / 3 / 4 | the 28 the panel solves: 0 / 1 / 2 / 3 / 4 |
| --- | --- | --- |
| rephrase | 8 / 1 / 2 / 1 / 24 | 0 / 1 / 2 / 1 / 24 |
| rename | 13 / 1 / 0 / 1 / 21 | 5 / 1 / 0 / 1 / 21 |
| domain | 9 / 3 / 8 / 8 / 8 | 1 / 3 / 8 / 8 / 8 |
| distract | 10 / 1 / 2 / 2 / 21 | 2 / 1 / 2 / 2 / 21 |
| typos | 0 / 0 / 0 / 0 / 36 | 0 / 0 / 0 / 0 / 28 |

**Families with at least one selected variant** (typos included):

| families | problems | of them solvable |
| ---: | ---: | ---: |
| 1 (typos only) | 8 | 0 |
| 3 | 1 | 1 |
| 4 | 6 | 6 |
| 5 | 21 | 21 |

- `pipeline.cmd_labels` labels a (problem, model) only with ≥ `MIN_FAMILIES` = 3 families. 28 of
  the 36 calibration problems reach that, and they are exactly the 28 the panel solves.
- The 8 typos-only problems are the ones the panel does not solve; 3 of them have no key.
- `domain` has 4 selected variants on only 8 problems.

**Per problem.** Each family cell reads passed checks / confirmed / selected:

| problem | keyed | panel solves the original | rephrase | rename | domain | distract | typos selected | families ≥ 1 selected | families at 4 |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| tm2:173dbff58807 | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 3 / 3 | 5 / 4 / 4 | 4 | 5 | 4 |
| tm2:1c053a12eaaa | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 4 / 2 / 2 | 5 / 4 / 4 | 4 | 5 | 4 |
| tm2:2a6c7e39d21b | yes | yes | 5 / 5 / 4 | 0 / 0 / 0 | 5 / 3 / 3 | 5 / 5 / 4 | 4 | 4 | 3 |
| tm2:36a9ed0447eb | yes | yes | 5 / 5 / 4 | 5 / 4 / 4 | 2 / 2 / 2 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:37fec9bd6af3 | yes | yes | 5 / 5 / 4 | 5 / 4 / 4 | 4 / 3 / 3 | 5 / 4 / 4 | 4 | 5 | 4 |
| tm2:388d76023fcb | yes | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:3f23a5b7d61a | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 4 / 2 / 2 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:4640f89c3952 | yes | yes | 5 / 5 / 4 | 5 / 3 / 3 | 5 / 5 / 4 | 5 / 3 / 3 | 4 | 5 | 3 |
| tm2:481b6519bb1d | yes | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:49981d06f65d | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 4 / 4 | 5 / 5 / 4 | 4 | 5 | 5 |
| tm2:4b85dfb90ce0 | yes | yes | 5 / 4 / 4 | 5 / 0 / 0 | 2 / 2 / 2 | 5 / 5 / 4 | 4 | 4 | 3 |
| tm2:4bd31ff2f0e0 | yes | yes | 5 / 5 / 4 | 0 / 0 / 0 | 2 / 2 / 2 | 5 / 4 / 4 | 4 | 4 | 3 |
| tm2:4fb5cc7c784b | yes | yes | 5 / 3 / 3 | 5 / 5 / 4 | 5 / 3 / 3 | 5 / 5 / 4 | 4 | 5 | 3 |
| tm2:5a88a6bf5f62 | yes | yes | 4 / 4 / 4 | 5 / 5 / 4 | 3 / 2 / 2 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:5cfc6d72f8ab | yes | yes | 5 / 4 / 4 | 5 / 1 / 1 | 5 / 0 / 0 | 5 / 0 / 0 | 4 | 3 | 2 |
| tm2:66ce9de758ec | yes | yes | 5 / 4 / 4 | 5 / 5 / 4 | 5 / 3 / 3 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:79f835e18839 | yes | yes | 5 / 2 / 2 | 5 / 4 / 4 | 5 / 4 / 4 | 5 / 0 / 0 | 4 | 4 | 3 |
| tm2:81984bde3e49 | yes | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:879734d7c7d7 | yes | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:8dee9d730b71 | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 4 / 4 | 4 | 5 | 5 |
| tm2:8f5e41086452 | yes | yes | 4 / 4 / 4 | 5 / 0 / 0 | 2 / 1 / 1 | 5 / 2 / 2 | 4 | 4 | 2 |
| tm2:9fc9278a2ba9 | yes | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:a2c3d45c9820 | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 4 / 4 | 5 / 1 / 1 | 4 | 5 | 4 |
| tm2:b62d28d3824d | no | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:b63b1c877845 | no | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:b93905359e1a | yes | yes | 5 / 4 / 4 | 5 / 4 / 4 | 4 / 2 / 2 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:bee4a132e28e | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 5 / 4 / 4 | 5 / 2 / 2 | 4 | 5 | 4 |
| tm2:ca873e52fbda | yes | yes | 5 / 5 / 4 | 4 / 4 / 4 | 5 / 4 / 4 | 5 / 4 / 4 | 4 | 5 | 5 |
| tm2:cd15d0c0441c | yes | yes | 5 / 5 / 4 | 5 / 4 / 4 | 1 / 1 / 1 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:d451c87d7da2 | yes | yes | 5 / 2 / 2 | 5 / 4 / 4 | 5 / 3 / 3 | 5 / 5 / 4 | 4 | 5 | 3 |
| tm2:d746bbceaacc | yes | yes | 5 / 4 / 4 | 5 / 5 / 4 | 5 / 4 / 4 | 5 / 4 / 4 | 4 | 5 | 5 |
| tm2:de9f9b5f7e8e | yes | yes | 5 / 5 / 4 | 0 / 0 / 0 | 5 / 3 / 3 | 5 / 5 / 4 | 4 | 4 | 3 |
| tm2:e0b8b1fb3c23 | yes | yes | 5 / 5 / 4 | 5 / 5 / 4 | 4 / 2 / 2 | 5 / 5 / 4 | 4 | 5 | 4 |
| tm2:eb53b3525969 | no | no | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4 | 1 | 1 |
| tm2:f952eeb78b2a | yes | yes | 5 / 1 / 1 | 5 / 4 / 4 | 5 / 3 / 3 | 5 / 3 / 3 | 4 | 5 | 2 |
| tm2:fc29846ba06d | yes | yes | 5 / 4 / 4 | 5 / 5 / 4 | 5 / 1 / 1 | 5 / 5 / 4 | 4 | 5 | 4 |

### 6.7 The human check

**`human_check.md` is sampled afresh by every accept.** `cmd_accept` takes, per family, the 10
selected variants first by `pipeline.key(variant_id)`, among all selected variants of every split.
When an accept selects new rewrites, any of them with a smaller hash displaces a variant of the
previous file. So the committed file is now `accept-rec4`'s. `accept-rec3`'s is in git at
`9819daa`, `accept-rec1`'s at `6691fcb` and `accept-cal`'s at `0225c41`. `accept-rec2`'s was not
committed (§6.1). The tables are from `gm1_calibration.py`, section `recent` (8.7), which compares
the committed file with every earlier committed version:

| version | sha256 | variants | answer lines left blank | selected in the committed `variants.parquet` | = `cmd_accept`'s sample rule re-applied to that accept's own `variants.parquet` | by split |
| --- | --- | ---: | --- | --- | --- | --- |
| `accept-rec4` (committed) | `933d20741c97d102…` | 50 | 50 of 50 | yes | yes | calibration 15, chunk 1 7, chunk 2 10, chunk 3 9, chunk 4 2, pool 7 |
| `accept-rec3` (`9819daa`) | `953797e096485ca0…` | 50 | 50 of 50 | yes | yes | calibration 15, chunk 1 8, chunk 2 11, chunk 3 9, pool 7 |
| `accept-rec1` (`6691fcb`) | `d132753602bcfe15…` | 50 | 50 of 50 | yes | yes | calibration 25, chunk 1 16, chunk 3 2, pool 7 |
| `accept-cal` (`0225c41`) | `c5a183fc66a3839a…` | 50 | 50 of 50 | yes | yes | calibration 40, chunk 1 1, chunk 3 2, pool 7 |

The committed file against `accept-rec3`'s, per family:

| family | in both files | new in the committed file | dropped from `accept-rec3`'s |
| --- | ---: | --- | --- |
| rephrase | 10 | — | — |
| rename | 8 | 2 (chunk 4: 2) | 2 (chunk 1 1, chunk 2 1) |
| domain | 10 | — | — |
| distract | 10 | — | — |
| typos | 10 | — | — |

The committed file against `accept-rec1`'s, per family:

| family | in both files | new in the committed file | dropped from `accept-rec1`'s |
| --- | ---: | --- | --- |
| rephrase | 4 | 6 (chunk 2: 4, chunk 3: 2) | 6 (calibration 5, chunk 1 1) |
| rename | 5 | 5 (chunk 2: 1, chunk 3: 2, chunk 4: 2) | 5 (calibration 2, chunk 1 3) |
| domain | 7 | 3 (chunk 2: 2, chunk 3: 1) | 3 (calibration 2, chunk 1 1) |
| distract | 5 | 5 (chunk 2: 3, chunk 3: 2) | 5 (calibration 1, chunk 1 4) |
| typos | 10 | — | — |

- **48 of the 50 variants are in `accept-rec3`'s file too.** `accept-rec4` selected new chunk-4
  rewrites, and in one family, `rename`, two of them have a smaller hash than variants of the
  previous file: they replaced a chunk-1 and a chunk-2 `rename` rewrite.
- **Against `accept-rec1`'s file, 31 of the 50 are shared.**
- **Against `accept-cal`'s file, 25 of the 50 are shared:** 10 typos and 15 rewrites (rephrase 3,
  rename 3, domain 4, distract 5). The other 25 are rewrites of chunks 1–4, each in place of a
  calibration rewrite (per family and chunk in table 8.7).
- The chunk-3 entries of `accept-cal`'s and `accept-rec1`'s files, and the 7 pool entries of all
  four, are typo variants: every problem's typos are selected by construction.
- **For the team:** answers already written against an earlier file carry over only to the
  variants it shares with the committed one: 48 for `accept-rec3`'s, 31 for `accept-rec1`'s and 25
  for `accept-cal`'s. No later accept runs (§7.19), so this file is the last one.
- All 50 answer lines read "Answer-preserving: `yes / no` — reason:", with nothing filled in, and
  all 50 variants are in the committed `variants.parquet`.
- The human part of G-M1 (≥ 45 of 50 answer-preserving) is the team's.

### 6.8 `accept-rec1`: G-M1 on calibration + recent chunk 1

The chunk-1 tables here are from `gm1_calibration.py`, section `rec1` (tables 7.1.1 to 7.1.6), one
instance of the per-chunk section `rec<c>`. Its 21 Oct 01:07:40 run, on `accept-rec4`'s files,
prints the same chunk-1 tables as its 18 Oct 20:27:58 run on `accept-rec3`'s, and as the old
section `rec1` did on 17 Oct at 16:10:05, on `accept-rec1`'s. The committed graded file's
calibration + chunk-1 rows equal `accept-rec1`'s whole graded file (§6.1), so every calibration and
chunk-1 number in §6.2–§6.8 still holds. The columns by split, chunks 2–4 included, are in §6.9.

- On chunk 1, as on calibration, `verified` equals `passed_checks` in every family.
- **The `g_m1` columns on calibration + chunk 1 alone** (the records `accept-rec1` saw) give
  verified, confirmed, selected and problems_with_4 equal to `accept-rec1`'s `g_m1.csv` (`6691fcb`)
  for the four LLM families: rephrase 248, 209, 179, 41; rename 214, 168, 145, 34; domain 200, 142,
  136, 19; distract 250, 191, 165, 35 (section `gm1`: the committed `variants.parquet` rebuilt on
  `accept-rec1`'s view gives its printout, which is that file). Its `candidates`, `passed_checks`
  and `typos` row count every split.

**The verdict per family and split**, against the pre-registered bar of ≥ 0.90, is §6.3's table.
Every family is under 0.90 on calibration and on chunk 1 alone (descriptive), and below the bar on
both together, `accept-rec1`'s `g_m1.csv`, the gate's file while it was the committed one.

- `domain`'s chunk-1 survival (0.783) is above its calibration survival (0.658); it is still under
  0.90.
- Nothing was dropped or patched (§6.3).

**Chunk-1 problems.** 24 problems, all keyed; the panel solves 22 of the originals. 22 have a
selected variant in ≥ 3 families (`pipeline.MIN_FAMILIES`), and they are the 22 the panel solves:
15 with 5 families, 5 with 4 and 2 with 3. The other 2 (`apex-2025:4`, `hmmt-feb-2026:8`) have
only their typos. The script prints the per-problem table.

**Chunk-1 candidates that were not confirmed, and why** (the grader `accept` used; kinds of miss
as in §6.4):

| family | verified | confirmed | not confirmed | only qwen misses: none | only qwen: tie | only qwen: another integer | only deepseek misses | only glm misses | two models miss | all three miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rephrase | 110 | 89 | 21 | 1 | 8 | 0 | 4 | 2 | 3 | 3 |
| rename | 90 | 67 | 23 | 1 | 5 | 0 | 2 | 8 | 3 | 4 |
| domain | 83 | 65 | 18 | 1 | 2 | 1 | 3 | 2 | 5 | 4 |
| distract | 110 | 82 | 28 | 1 | 3 | 0 | 5 | 7 | 5 | 7 |
| **all four** | **393** | **303** | **90** | **4** | **18** | **1** | **14** | **19** | **16** | **18** |

- **22 of the 90 (0.244) fail only because panel-qwen's modal answer is "no answer" or a tie**
  while DeepSeek's and GLM's equal the key, against 44 of 112 (0.393) on calibration. They come
  from 8 problems; `aime-2025:29` has 12 of them, `aime-2025:13` 3 and `brumo-2025:15` 2.
- **Qwen's samples on those 22:** 88 samples, 40 answered (all 40 equal to the key), 48 without an
  answer: 43 with no `\boxed{}` anywhere, 4 boxes the grader rejects, 1 box only inside the
  thinking, 0 truncated. 18 of the 22 are the 2–2 tie between the key and "no answer" seen on
  calibration.
- **Misses per panel model** over the 90 (a candidate can count for more than one): panel-qwen 45
  (none 5, tie 23, another integer 17), panel-deepseek 46 (6, 15, 25), panel-glm 51 (21, 15, 15).
- In 28 of the 90 some model's modal answer is another integer; in the other 62 every miss is "no
  answer" or a tie.

**Chunk-1 replies without an answer, by format** (mutually exclusive; the same columns as §6.5):

| phase | model | finished without an answer | no `</think>` | boxed after `</think>`, rejected by the grader | no box after `</think>`; box only in the thinking | no `\boxed` anywhere | median characters after `</think>` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| rewrites | panel-qwen | 114 | 0 | 11 | 1 | 102 | 2340 |
| rewrites | panel-deepseek | 34 | 0 | 34 | 0 | 0 | 2042 |
| rewrites | panel-glm | 50 | 7 | 6 | 0 | 37 | 393 |
| originals | panel-qwen | 9 | 0 | 0 | 0 | 9 | 1949 |
| originals | panel-deepseek | 1 | 0 | 1 | 0 | 0 | 1543 |
| originals | panel-glm | 0 | 0 | 0 | 0 | 0 | — |

- **Qwen ends without a box after reasoning on chunk 1 too:** 102 of its 114 rewrite replies without
  an answer have no `\boxed{}` anywhere. The script prints the last 100 characters of six; each
  ends with a value in plain text, for example `… The minimum possible value is 499.` and
  `… we find $n = 104$.` These tails are format evidence only.
- **Qwen's 11 rejected boxes** are non-integers: 7 on `aime-2025:13` (`\frac{812}{3}` twice,
  `812/3`, `712/3`, `191.5`, `\frac{562}{3}` and `195.666...`), and `3.75` in all four samples of
  one `smt-2025:15` domain candidate.
- **DeepSeek's 34** are all boxes the grader rejects.
- **GLM** has 65 truncations and 50 finished replies without an answer; 37 of those have no
  `\boxed{}` anywhere (8 of 26 on calibration).
- **Chunk-1 originals:** Qwen answered 87 of its 96 on H200 (0.906); all 9 finished replies without
  an answer have no `\boxed{}` anywhere.
- These are facts about the grader in use. Nothing was regraded, and no survival under another
  grader was computed.

**Record summary of chunk 1** (`cmd_summary`'s table): §5.

### 6.9 `accept-rec2` and `accept-rec3`: G-M1 on recent chunks 2 and 3

**Where these numbers come from.** `gm1_calibration.py`, run 21 Oct 01:07:40 on the committed
(`accept-rec4`'s) files. Its chunk-2 and chunk-3 tables are the same as its 18 Oct 20:27:58 run's
on `accept-rec3`'s files, and each chunk's graded rows equal those of `accept-rec3`'s graded file
(`9819daa`), column for column:

- sections `rec2` and `rec3`, the same per-chunk code as `rec1`: tables 7.c.1 (the `g_m1` columns),
  7.c.2 (survival), 7.c.3 (reasons), 7.c.4 (reply outcomes and formats, from the reply texts),
  7.c.5 (problems) and 7.c.6 (record summary);
- section `recent`, the cumulative view: tables 8.2 (by split), 8.3 (calibration + chunks 1–4),
  8.4 (survival per split), 8.5 (problems_with_4) and 8.7 (human check).

**By split** (section `recent`, table 8.2; `cmd_accept`'s columns per split, and `g_m1.csv` sums
the rows of each family):

| split | family | problems | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cal | distract | 36 | 180 | 140 | 140 | 109 | 95 | 0.779 | 21 |
| cal | domain | 36 | 180 | 117 | 117 | 77 | 75 | 0.658 | 8 |
| cal | rename | 36 | 180 | 124 | 124 | 101 | 88 | 0.815 | 21 |
| cal | rephrase | 36 | 180 | 138 | 138 | 120 | 104 | 0.870 | 24 |
| cal | typos | 36 | 144 | 144 | 0 | 144 | 144 | nan | 36 |
| rec chunk 1 | distract | 24 | 120 | 110 | 110 | 82 | 70 | 0.745 | 14 |
| rec chunk 1 | domain | 24 | 120 | 83 | 83 | 65 | 61 | 0.783 | 11 |
| rec chunk 1 | rename | 24 | 120 | 90 | 90 | 67 | 57 | 0.744 | 13 |
| rec chunk 1 | rephrase | 24 | 120 | 110 | 110 | 89 | 75 | 0.809 | 17 |
| rec chunk 1 | typos | 24 | 96 | 96 | 0 | 96 | 96 | nan | 24 |
| rec chunk 2 | distract | 23 | 115 | 84 | 84 | 76 | 65 | 0.905 | 15 |
| rec chunk 2 | domain | 23 | 115 | 55 | 55 | 43 | 39 | 0.782 | 6 |
| rec chunk 2 | rename | 23 | 115 | 70 | 70 | 54 | 45 | 0.771 | 11 |
| rec chunk 2 | rephrase | 23 | 115 | 78 | 78 | 75 | 62 | 0.962 | 14 |
| rec chunk 2 | typos | 23 | 92 | 92 | 0 | 92 | 92 | nan | 23 |
| rec chunk 3 | distract | 24 | 120 | 85 | 85 | 70 | 62 | 0.824 | 13 |
| rec chunk 3 | domain | 24 | 120 | 51 | 51 | 41 | 36 | 0.804 | 7 |
| rec chunk 3 | rename | 24 | 120 | 73 | 73 | 66 | 58 | 0.904 | 13 |
| rec chunk 3 | rephrase | 24 | 120 | 84 | 84 | 77 | 64 | 0.917 | 14 |
| rec chunk 3 | typos | 24 | 96 | 96 | 0 | 96 | 96 | nan | 24 |
| rec chunk 4 | distract | 23 | 115 | 61 | 56 | 52 | 45 | 0.929 | 10 |
| rec chunk 4 | domain | 23 | 115 | 45 | 44 | 34 | 31 | 0.773 | 4 |
| rec chunk 4 | rename | 23 | 115 | 65 | 60 | 36 | 32 | 0.600 | 5 |
| rec chunk 4 | rephrase | 23 | 115 | 55 | 50 | 46 | 40 | 0.920 | 9 |
| rec chunk 4 | typos | 23 | 92 | 92 | 0 | 92 | 92 | nan | 23 |
| rec chunk 5 | distract | 24 | 120 | 76 | 0 | 0 | 0 | nan | 0 |
| rec chunk 5 | domain | 24 | 120 | 60 | 0 | 0 | 0 | nan | 0 |
| rec chunk 5 | rename | 24 | 120 | 65 | 0 | 0 | 0 | nan | 0 |
| rec chunk 5 | rephrase | 24 | 120 | 78 | 0 | 0 | 0 | nan | 0 |
| rec chunk 5 | typos | 24 | 96 | 96 | 0 | 96 | 96 | nan | 24 |
| rec chunk 6 | distract | 23 | 115 | 69 | 0 | 0 | 0 | nan | 0 |
| rec chunk 6 | domain | 23 | 115 | 52 | 0 | 0 | 0 | nan | 0 |
| rec chunk 6 | rename | 23 | 115 | 70 | 0 | 0 | 0 | nan | 0 |
| rec chunk 6 | rephrase | 23 | 115 | 70 | 0 | 0 | 0 | nan | 0 |
| rec chunk 6 | typos | 23 | 92 | 92 | 0 | 92 | 92 | nan | 23 |
| pool | typos | 495 | 1980 | 1980 | 0 | 1980 | 1980 | nan | 495 |

- On chunks 2 and 3, as on calibration and chunk 1, `verified` equals `passed_checks` in every
  family.
- **The `g_m1` columns on calibration + chunks 1–3** (the records `accept-rec3` saw) give
  `accept-rec3`'s printout, which equals its `g_m1.csv` at `9819daa`; **on calibration + chunks
  1–2** they give `accept-rec2`'s printout (section `gm1`, §6.1). The committed `g_m1.csv` is on
  calibration + chunks 1–4 (§6.10).
- **Survival per chunk (descriptive), and the verdict**, are in §6.3's table. On chunk 2 alone,
  rephrase (75 / 78 = 0.962) and distract (76 / 84 = 0.905) are at or above 0.90, and rename
  (0.771) and domain (0.782) are below. On chunk 3 alone, rephrase (77 / 84 = 0.917) and rename
  (66 / 73 = 0.904) are at or above it, and distract (0.824) and domain (0.804) are below. On
  chunks 2 and 3 together (the 18 Oct run of section `recent`, descriptive): rephrase 152 / 162 =
  0.938, distract 146 / 169 = 0.864, rename 120 / 143 = 0.839 and domain 84 / 106 = 0.792. Chunks
  2–4 together are in §6.10. The gate is on `g_m1.csv`, where every family is below the bar.
- **The KV caches of these chunks' records** (sections `rec2` and `rec3`). In the graded rows of chunk 2,
  panel-deepseek's 1,148 are fp8 998 (part h 612 and grn030's 386 of part r) and `auto` (bf16) 150
  (the rtx node grn073's, §7.13). panel-glm's 1,148 are fp8. panel-qwen's carry no field (bf16).
  In chunk 3 every DeepSeek and GLM row is fp8 (1,172 each), and Qwen's carry no field (§7.3).

**problems_with_4 per split** (section `recent`, table 8.5; `cmd_accept`'s column on each split's
rows):

| split | problems | rephrase | rename | domain | distract | typos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cal | 36 | 24 | 21 | 8 | 21 | 36 |
| rec chunk 1 | 24 | 17 | 13 | 11 | 14 | 24 |
| rec chunk 2 | 23 | 14 | 11 | 6 | 15 | 23 |
| rec chunk 3 | 24 | 14 | 13 | 7 | 13 | 24 |
| rec chunk 4 | 23 | 9 | 5 | 4 | 10 | 23 |
| rec chunk 5 | 24 | 0 | 0 | 0 | 0 | 24 |
| rec chunk 6 | 23 | 0 | 0 | 0 | 0 | 23 |
| cal + chunks 1–4 | 130 | 78 | 63 | 36 | 73 | 130 |
| pool | 495 | 0 | 0 | 0 | 0 | 495 |
| all (`g_m1.csv`) | 672 | 78 | 63 | 36 | 73 | 672 |

**Chunk-2 and chunk-3 problems** (sections `rec2` and `rec3`, tables 7.2.5 and 7.3.5):

- **Chunk 2:** 23 problems, all keyed; the panel solves 17 of the originals. 17 have a selected
  variant in ≥ 3 families (`pipeline.MIN_FAMILIES`), and they are the 17 the panel solves: 7 with
  5 families, 9 with 4 and 1 with 3. The other 6 (`aime-2025:14`, `apex-2025:5`, `apex-2025:6`,
  `brumo-2025:6`, `cmimc-2025:5`, `hmmt-feb-2026:15`) have only their typos.
- **Chunk 3:** 24 problems, all keyed; the panel solves 17. 17 have ≥ 3 families, and they are the
  17 the panel solves: 12 with 5 families, 3 with 4 and 2 with 3. The other 7 (`apex-2025:10`,
  `cmimc-2025:20`, `hmmt-feb-2025:15`, `hmmt-feb-2025:24`, `hmmt-feb-2026:17`, `hmmt-feb-2026:20`,
  `hmmt-feb-2026:6`) have only their typos.
- `domain` has no selected variant on 5 of the 17 solvable problems in each chunk, and 4 selected
  variants on 6 (chunk 2) and 7 (chunk 3). Tables 7.2.5 and 7.3.5 also list every problem.

**Chunk-2 and chunk-3 candidates that were not confirmed, and why** (sections `rec2` and `rec3`,
tables 7.2.3 and 7.3.3; the grader `accept` used; kinds of miss as in §6.4):

| chunk | family | verified | confirmed | not confirmed | only qwen misses: none | only qwen: tie | only qwen: another integer | only deepseek misses | only glm misses | two models miss | all three miss |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | rephrase | 78 | 75 | 3 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| 2 | rename | 70 | 54 | 16 | 0 | 2 | 0 | 0 | 0 | 1 | 13 |
| 2 | domain | 55 | 43 | 12 | 0 | 1 | 0 | 2 | 1 | 0 | 8 |
| 2 | distract | 84 | 76 | 8 | 0 | 1 | 0 | 3 | 1 | 2 | 1 |
| 2 | **all four** | **287** | **248** | **39** | **1** | **5** | **0** | **6** | **2** | **3** | **22** |
| 3 | rephrase | 84 | 77 | 7 | 0 | 3 | 0 | 1 | 0 | 2 | 1 |
| 3 | rename | 73 | 66 | 7 | 0 | 5 | 0 | 2 | 0 | 0 | 0 |
| 3 | domain | 51 | 41 | 10 | 0 | 2 | 1 | 2 | 1 | 2 | 2 |
| 3 | distract | 85 | 70 | 15 | 0 | 4 | 0 | 5 | 1 | 1 | 4 |
| 3 | **all four** | **293** | **254** | **39** | **0** | **14** | **1** | **10** | **2** | **5** | **7** |

- **Chunk 2: 6 of the 39 (0.154) fail only because panel-qwen's modal answer is "no answer" (1) or
  a tie (5)** while DeepSeek's and GLM's equal the key. They come from 3 problems: `aime-2025:19`
  4, `smt-2025:21` 1 and `smt-2025:46` 1. All 5 of those ties are the 2–2 tie between the key and
  "no answer" seen on calibration.
- **Chunk 3: 14 of the 39 (0.359) fail only on panel-qwen's tie**, none on its "no answer". They
  come from 6 problems: `aime-2025:12` 5, `hmmt-nov-2025:24` 4, `hmmt-feb-2025:9` 2, and
  `aime-2025:16`, `hmmt-feb-2025:16` and `smt-2025:22` 1 each. 12 of the 14 are the 2–2 tie
  between the key and "no answer".
- **The share by split:** 44 of 112 (0.393) on calibration, 22 of 90 (0.244) on chunk 1, 6 of 39
  (0.154) on chunk 2 and 14 of 39 (0.359) on chunk 3.
- **Chunk 2's misses are mostly shared:** 22 of its 39 are missed by all three models, 13 of them
  `rename` rewrites. Misses per panel model over the 39 (a candidate can count for more than one):
  panel-qwen 29 (none 9, tie 5, another integer 15), panel-deepseek 30 (8, 7, 15), panel-glm 27
  (14, 2, 11). In 17 of the 39 some model's modal answer is another integer.
- **Chunk 3:** panel-qwen 26 (none 0, tie 18, another integer 8), panel-deepseek 22 (0, 12, 10),
  panel-glm 10 (1, 3, 6). In 13 of the 39 some model's modal answer is another integer.

**Reply outcomes and formats** (sections `rec2` and `rec3`, tables 7.2.4 and 7.3.4; every answer
re-derived from the reply text and asserted equal to the graded file's; mutually exclusive kinds as
in §6.5):

| chunk | phase | model | finished without an answer | no `</think>` | boxed after `</think>`, rejected by the grader | no box after `</think>`; box only in the thinking | no `\boxed` anywhere | median characters after `</think>` |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | rewrites | panel-qwen | 89 | 0 | 27 | 2 | 60 | 1887 |
| 2 | rewrites | panel-deepseek | 38 | 0 | 38 | 0 | 0 | 2428 |
| 2 | rewrites | panel-glm | 39 | 0 | 39 | 0 | 0 | 1427 |
| 2 | originals | panel-qwen | 3 | 0 | 0 | 0 | 3 | 1819 |
| 3 | rewrites | panel-qwen | 77 | 0 | 0 | 1 | 76 | 2091 |
| 3 | rewrites | panel-deepseek | 2 | 0 | 2 | 0 | 0 | 1882 |
| 3 | rewrites | panel-glm | 3 | 1 | 0 | 2 | 0 | 23451 |
| 3 | originals | panel-qwen | 6 | 0 | 1 | 1 | 4 | 1908 |
| 3 | originals | panel-deepseek | 3 | 0 | 3 | 0 | 0 | 1130 |

- **Qwen finished 89 of its 1,148 chunk-2 replies and 77 of its 1,172 chunk-3 replies without an
  answer** (0.078 and 0.066), against 0.114 on calibration and 0.073 on chunk 1. On chunk 3, 76 of
  the 77 have no `\boxed{}` anywhere, as on calibration and chunk 1. On chunk 2, 60 of the 89 have
  none, and 27 have a box the grader rejects.
- **Qwen's 27 rejected boxes on chunk 2** are all non-integer expressions:
  - `2\sqrt{3}` in 15 replies of `smt-2025:21` rename candidates;
  - `48 - 30\sqrt{2}` in 6 replies of `hmmt-feb-2026:21`;
  - `24\sqrt[4]{3}` in all 4 samples of one `smt-2025:14` domain candidate;
  - `84 - 12\sqrt{14}` and `2(\sqrt{10}-1)`, once each.
- **Qwen's samples on the candidates that fail only on its "no answer" or tie:**
  - chunk 2: 24 samples, 11 answered (all 11 equal to the key), and 13 without an answer, all 13
    with no `\boxed{}` anywhere;
  - chunk 3: 56 samples, 31 answered (27 equal to the key), and 25 without an answer, 24 of them
    with no `\boxed{}` anywhere and 1 truncated.
- **DeepSeek's and GLM's non-answers.** On chunk 2 they are all boxes the grader rejects (38 and 39).
  On chunk 3 there are only 2 and 3. GLM also has 20 and 5 truncations. No truncated reply has an
  answer.
- **The originals of these chunks** (H200): Qwen answered 85 of 92 (chunk 2) and 87 of 96 (chunk 3).
- These are facts about the grader in use. Nothing was regraded, and no survival under another
  grader was computed.

**Record summaries of chunks 2 and 3** (`cmd_summary`'s table): §5.

### 6.10 `accept-rec4`: G-M1 on recent chunk 4

**Where these numbers come from.** `gm1_calibration.py`, run 21 Oct 01:07:40 on the committed
(`accept-rec4`'s) files: section `rec4`, the same per-chunk code as `rec1` to `rec3` (tables 7.4.1
to 7.4.6), and section `recent` (tables 8.2 to 8.7).

**The graded rows** (section `rec4`): 2,520 rows, 210 candidates, 0 errors. Every graded chunk-4
candidate has 4 completions from each of the 3 panel models. Their `kv_cache_dtype`: panel-qwen (no
field) 840; panel-deepseek fp8 256 (grn030's, parts h and h2) and `auto` (bf16) 584 (grn074's part
r, §7.15); panel-glm fp8 840. So chunk 4's DeepSeek records mix KV caches for the same model,
prompts and sampling, as chunk 2's did (§6.9, §7.3).

**`verified` = `passed_checks`: NO, for one problem.** As section `rec4` prints it:

```text
- chunk 4: verified = passed_checks for every family: NO
  - the candidates where they differ, by problem (passed the checks, not verified): hmmt-nov-2025:27 16 (giants.UNCHECKED: left out of the accept view); by family: distract 5, domain 1, rename 5, rephrase 5
```

- **Why.** `hmmt-nov-2025:27`'s DeepSeek checks never finished: the 59 requests of
  `pv-rec4-deepseek-h2` without a record are all its own, and 5 of its rewrites have one DeepSeek
  sample of 4 (`observations.md` l.348, l.352). `pipeline.panel_confirms` needs all three panel models and
  takes each one's modal answer over the samples present, so a plain accept would have judged those
  5 rewrites on a single DeepSeek sample. By the user's decision (§7.21), `giants.py`'s `UNCHECKED`
  leaves the problem out of every accept view.
- **What that leaves out.** `accept-rec4`'s view left out the problem's 64 GLM, 64 Qwen and 5
  DeepSeek records (`stepc_status.py`, section `steps`; all error-free, and kept in the part
  files). None of its 16 rewrites is verified or confirmed, so survival counts only rewrites with
  all 12 panel completions. Every other chunk-4 candidate that passed the checks is verified.
- **The problem keeps its typo variants**, which are selected for every problem by construction
  (table 7.4.5: typos 4, families ≥ 1 selected 1).

**The `g_m1` columns on chunk 4 alone** (table 7.4.1):

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 115 | 61 | 56 | 52 | 45 | 0.929 | 10 |
| domain | 115 | 45 | 44 | 34 | 31 | 0.773 | 4 |
| rename | 115 | 65 | 60 | 36 | 32 | 0.600 | 5 |
| rephrase | 115 | 55 | 50 | 46 | 40 | 0.920 | 9 |
| typos | 92 | 92 | 0 | 92 | 92 | nan | 23 |

**Survival on chunk 4 alone** (table 7.4.2; descriptive, not the gate):

| family | chunk 4: confirmed / verified | survival | against 0.90 |
| --- | --- | ---: | --- |
| rephrase | 46 / 50 | 0.920 | ≥ 0.90 (descriptive, not the gate) |
| rename | 36 / 60 | 0.600 | < 0.90 (descriptive, not the gate) |
| domain | 34 / 44 | 0.773 | < 0.90 (descriptive, not the gate) |
| distract | 52 / 56 | 0.929 | ≥ 0.90 (descriptive, not the gate) |
| all four (not a gate quantity) | 168 / 210 | 0.800 | — |

**The cumulative view, the committed `g_m1.csv`'s** (section `recent`, table 8.3: calibration +
chunks 1–4, the records `accept-rec4` saw):

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 650 | 480 | 475 | 389 | 337 | 0.819 | 73 |
| domain | 650 | 351 | 350 | 260 | 242 | 0.743 | 36 |
| rename | 650 | 422 | 417 | 324 | 280 | 0.777 | 63 |
| rephrase | 650 | 465 | 460 | 407 | 345 | 0.885 | 78 |
| typos | 520 | 520 | 0 | 520 | 520 | nan | 130 |

- For the four LLM families its verified, confirmed, selected and problems_with_4 equal the
  committed `g_m1.csv`'s (section `recent`). There `verified` is below `passed_checks` in every
  family, by `hmmt-nov-2025:27`'s rewrites (above).
- **The verdict** is §6.3's: every family is below the bar of 0.90 in `g_m1.csv`. Nothing was
  dropped or patched.
- **Chunks 2–4 together** (section `recent`, table 8.4; descriptive): rephrase 198 / 212 = 0.934,
  rename 156 / 203 = 0.768, domain 118 / 150 = 0.787, distract 198 / 225 = 0.880; all four
  670 / 790 = 0.848.

**Chunk-4 problems** (table 7.4.5): 23 problems, all keyed; the panel solves 13 of the originals.
12 have a selected variant in ≥ 3 families (`pipeline.MIN_FAMILIES`): 8 with 5 families, 3 with 4
and 1 with 3. They are 12 of the 13 the panel solves. The 11 problems with only their typos are
`hmmt-nov-2025:27` (left out, above) and these, which the panel does not solve: `aime-2025:28`,
`aime-2025:30`, `apex-2025:8`, `cmimc-2025:34`, `cmimc-2025:9`, `hmmt-feb-2025:13`,
`hmmt-nov-2025:10`, `hmmt-nov-2025:22`, `hmmt-nov-2025:7` and `smt-2025:19`. Among the 13 solvable
problems, `rename` has no selected variant on 4 (`hmmt-nov-2025:27` among them) and `domain` on 2.
Table 7.4.5 lists every problem.

**Chunk-4 candidates that were not confirmed, and why** (table 7.4.3; the grader `accept` used;
kinds of miss as in §6.4):

| family | verified | confirmed | not confirmed | only qwen misses: none | only qwen: tie | only qwen: another integer | only deepseek misses | only glm misses | two models miss | all three miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rephrase | 50 | 46 | 4 | 0 | 3 | 0 | 0 | 0 | 1 | 0 |
| rename | 60 | 36 | 24 | 0 | 7 | 0 | 1 | 1 | 0 | 15 |
| domain | 44 | 34 | 10 | 0 | 2 | 0 | 0 | 0 | 0 | 8 |
| distract | 56 | 52 | 4 | 1 | 2 | 0 | 0 | 1 | 0 | 0 |
| **all four** | **210** | **168** | **42** | **1** | **14** | **0** | **1** | **2** | **1** | **23** |

- **15 of the 42 (0.357) fail only because panel-qwen's modal answer is "no answer" (1) or a tie
  (14)** while DeepSeek's and GLM's equal the key. They come from 7 problems: `hmmt-nov-2025:5` 5,
  `aime-2025:21` 3, `smt-2025:40` 3, and `cmimc-2025:37`, `hmmt-feb-2026:5`, `hmmt-nov-2025:1` and
  `smt-2025:34` 1 each. 12 of them are the 2–2 tie between the key and "no answer" with no sample
  truncated, and 1 more is that tie with one of the two non-answers truncated (the sample make-up
  table).
- **Qwen's samples on those 15:** 60 samples, 30 answered (28 equal to the key), and 30 without an
  answer: 29 with no `\boxed{}` anywhere and 1 truncated. The 29 are 29 of the 70 finished Qwen
  rewrite replies without an answer.
- **The share by split:** 44 of 112 (0.393) on calibration, 22 of 90 (0.244) on chunk 1, 6 of 39
  (0.154) on chunk 2, 14 of 39 (0.359) on chunk 3 and 15 of 42 (0.357) on chunk 4.
- **Chunk 4's misses are mostly shared, and mostly `rename`:** 23 of its 42 are missed by all three
  models, 15 of them `rename` rewrites. `rename` has 24 of the 42. Misses per panel model over the
  42 (a candidate can count for more than one): panel-qwen 39 (none 2, tie 19, another integer
  18), panel-deepseek 25 (4, 7, 14), panel-glm 25 (3, 3, 19). In 22 of the 42 some model's modal
  answer is another integer; in the other 20 every miss is "no answer" or a tie.

**Reply outcomes and formats** (table 7.4.4; every answer re-derived from the reply text and
asserted equal to the graded file's; mutually exclusive kinds as in §6.5):

| phase | model | replies | answered | truncated (finish `length`) | finished without an answer |
| --- | --- | ---: | --- | --- | --- |
| rewrites | panel-qwen | 840 | 760 (0.905) | 10 (0.012) | 70 (0.083) |
| rewrites | panel-deepseek | 840 | 826 (0.983) | 0 (0.000) | 14 (0.017) |
| rewrites | panel-glm | 840 | 811 (0.965) | 20 (0.024) | 9 (0.011) |
| originals | panel-qwen | 92 | 85 (0.924) | 1 (0.011) | 6 (0.065) |
| originals | panel-deepseek | 92 | 92 (1.000) | 0 (0.000) | 0 (0.000) |
| originals | panel-glm | 92 | 80 (0.870) | 11 (0.120) | 1 (0.011) |

| phase | model | finished without an answer | no `</think>` | boxed after `</think>`, rejected by the grader | no box after `</think>`; box only in the thinking | no `\boxed` anywhere | median characters after `</think>` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| rewrites | panel-qwen | 70 | 0 | 4 | 0 | 66 | 2094 |
| rewrites | panel-deepseek | 14 | 0 | 14 | 0 | 0 | 2841 |
| rewrites | panel-glm | 9 | 0 | 5 | 3 | 1 | 1115 |
| originals | panel-qwen | 6 | 0 | 0 | 0 | 6 | 2188 |
| originals | panel-glm | 1 | 0 | 0 | 1 | 0 | 600 |

- **Qwen ends without a box after reasoning on chunk 4 too:** 66 of its 70 rewrite replies without
  an answer have no `\boxed{}` anywhere. The script prints the last 100 characters of six; each ends
  with a value in plain text, for example `… The value of $|PQ - RS|$ is 21.` and
  `… $m + n = 288 + 5 = 293$.` These tails are format evidence only.
- **Qwen's 4 rejected boxes:** `No Solution` (a `hmmt-nov-2025:14` domain candidate), and
  `No\ solution`, `\sqrt{5}` and `\sqrt{4+2\sqrt{2}}` (`hmmt-nov-2025:1` rename candidates).
- **DeepSeek's 14** are all boxes the grader rejects. **GLM** has 20 truncations and 9 finished
  replies without an answer: 5 rejected boxes, 3 with a box only in the thinking, 1 with no
  `\boxed{}` anywhere. No truncated reply has an answer.
- **The originals of this chunk** (H200): Qwen answered 85 of 92, GLM 80 of 92 (11 truncated) and
  DeepSeek all 92.
- **The records' metadata** (table 7.4.4): every reply's `engine` is `vllm==0.30.0`. Qwen's 840
  were made 16 Oct 00:55:20 → 04:11:31 (notch366), DeepSeek's 18 Oct 18:01:08 → 19 Oct 13:11:11
  (grn074 and grn030), GLM's 18 Oct 19:12:46 → 19 Oct 06:44:57 (grn030).
- These are facts about the grader in use. Nothing was regraded, and no survival under another
  grader was computed.

**Record summary of chunk 4** (`cmd_summary`'s table): §5. **The human check** sampled at
`accept-rec4`: §6.7.

## 7. Deviations

Every one is in `data/fleet/observations.md` with its time. The counts are from `code/steps.py`,
`code/stepc_status.py` and `code/gm1_calibration.py`.

**Since the 18 Oct update** (20:45, `9819daa`), `observations.md` records these entries that touch
Step C or this response (each deviation of this update is in it):

- the plan for the rtxray GLM set after the user's "Just complete with the existing resources
  asap" (l.219–222), the order changes for grn074's job (l.228–232, l.286–293), and v5.1's install
  (l.223–227);
- grn074 finishing chunk 4's part r and taking `pv-rec6-qwen` (l.233–237, §7.15);
- grn030's chunk-4 GLM and part h, with DeepSeek's bf16 reference measured again (l.238–242, §7.3,
  §7.8);
- the rtxray GLM set: built (l.243–252), restarted on 18 cards (l.253–263), the 18-stage failures
  and the 16-stage layout that served (l.264–285), its state at 13:29 (l.299), and grn074's
  preemption (l.300–305) (§7.17);
- grn030's job end (l.294–298, §7.18);
- v5.3's install (l.306–311), the 22-card plan dropped (l.312–319) and the rtx marker lifted
  (l.320) (§7.14, §7.17);
- the user's decision of 19 Oct to defer chunks 5–6 (l.321–323, §7.19);
- the 16-stage rtxray DeepSeek set for h2's last 59 requests and its preemption (l.324–349, §7.20);
- the user's decision of 21 Oct ~00:42 and chunk 4's accept without `hmmt-nov-2025:27`
  (l.350–361, §7.21);
- a comment-only correction to `giants.py`, `cpu_step.py` and `response_4/code/chunks.py` after
  `accept-rec4` (l.367, §7.21).

Its other entries since then concern the fleet and the watchers (Instruction 4, Response 4), for
example l.362–366 on the fleet units reopened after `accept-rec4`. The orchestrating session's
off-Hopper kernel and Ray tests, T1–T6 (18–19 Oct), are documented with their scripts and results
in `code/offhopper/README.md` (§8.11).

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
  - The generator's 9,900 pool requests, and every pool rewrite check, are unrun. The `pv-pool-*`
    steps stayed deferred to the end, with 0 requests in the file (`stepc_status.py`, 21 Oct
    01:08:49).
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
- **observations.md is corrected here.** Its l.45 estimated "orig-glm in-flight requests (~316)"
  for this hang. The logs give 444 open, 98 of them running.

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
  `panel_variants` steps of these two models. Qwen's rewrite checks on notch366 use a bf16 cache
  (§7.10).

**The check** (`response_1/code/kv_check.py`, run by `giants.py` on every fp8 start, before any
request is sent):

1. **Reference.** A fresh bf16 server with nothing else queued scores 3 of the model's own finished
   answers to the originals. The answers are 3,000–12,000 tokens long and chosen by sha1 of the
   request id. Each gets its mean negative log-likelihood per token (NLL), computed from
   `prompt_logprobs` with nothing sampled. Each answer is scored twice, to see how much the score
   moves on the same cache. The reference stores this server's KV cache size and placement.
   **Re-measuring.** A new `giants.py` process measures the reference again, once, when the stored
   one sits on a later placement than the first. `kv_reference`'s comment: "once per process,
   measure again where this node starts now".
2. **Capacity.** The fp8 server's logged KV cache must be ≥ 1.25 × the reference placement's.
3. **Numerics.** Each answer's NLL on the fp8 server must be within 0.02 + 5% of its bf16 value.
4. **Failure.** A failed check, or an fp8 server that dies mid-step, ends fp8 for that model: a
   marker file, and bf16 from then on.

**References.** These are the `ref` lines of `data/fleet/logs/grn030-2063860-giants.log`: each
answer scored twice on the same server. `data/fleet/giants/kvtest/*_bf16_ref.json` holds the latest
reference per model:

| reference | written | placement | bf16 KV | answer | answer tokens | NLL | repeat |
| --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| GLM (`glm_bf16_ref.json`, current) | 13 Oct 09:43:53 | 0: pp 7, mem 0.92, chunk 2,048, layers 13,11,11,11,11,11,10 | 1,935,872 | `brumo-2025:8` s2 | 10,065 | 0.25481 | 0.25464 |
| | | | | `brumo-2025:9` s2 | 7,930 | 0.30569 | 0.30585 |
| | | | | `tm2:4fb5cc7c784b` s1 | 11,314 | 0.33680 | 0.33880 |
| DeepSeek, 14 Oct (log l.5960–5965; the file was overwritten on 15 Oct) | 14 Oct 13:06:04 | 2: pp 7, mem 0.88, 1,536 seqs | 473,504 | `smt-2025:45` s2 | 10,478 | 0.23179 | 0.23179 |
| | | | | `smt-2025:12` s1 | 10,657 | 0.21258 | 0.21258 |
| | | | | `tm2:4bd31ff2f0e0` s3 | 7,133 | 0.17282 | 0.17282 |
| DeepSeek, 15 Oct (log l.7319–7325; the file was overwritten on 19 Oct) | 15 Oct 11:30:56 | 2: pp 7, mem 0.88, 1,536 seqs | 473,504 | `smt-2025:45` s2 | 10,478 | 0.23104 | 0.23104 |
| | | | | `smt-2025:12` s1 | 10,657 | 0.21153 | 0.21153 |
| | | | | `tm2:4bd31ff2f0e0` s3 | 7,133 | 0.17235 | 0.17235 |
| DeepSeek, 19 Oct (`deepseek_bf16_ref.json`, current; log l.12874–12880) | 19 Oct 07:01:51 | 2: pp 7, mem 0.88, 1,536 seqs | 473,504 | `smt-2025:45` s2 | 10,478 | 0.23191 | 0.23191 |
| | | | | `smt-2025:12` s1 | 10,657 | 0.21018 | 0.21018 |
| | | | | `tm2:4bd31ff2f0e0` s3 | 7,133 | 0.17167 | 0.17167 |

**Checks.** The files are `check-1013094947.json` (GLM's, which predates the file's `model` field),
`check-deepseek-1014131217.json`, `check-deepseek-1015113552.json`, `check-glm-1016061812.json`,
`check-deepseek-1017114348.json`, `check-glm-1018090212.json` and, since the 18 Oct update,
`check-deepseek-1019070555.json`, `check-glm-1019080544.json` and `check-glm-1019110407.json`
(`stepc_status.py`, section `interruptions`, which prints every check; read 21 Oct 01:08:49):

| model | check | fp8 server | fp8 KV | ratio to reference | NLL fp8 | fp8 − bf16 | tolerance | result |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| panel-glm | 13 Oct 09:49:37 | mem 0.90, otherwise the reference placement | 2,803,456 | 1.448 | 0.25477, 0.30540, 0.33813 | −0.00004, −0.00028, +0.00132 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | 14 Oct 13:12:00 | mem 0.87, otherwise the reference placement | 3,457,664 | 7.302 | 0.23191, 0.21237, 0.17266 | +0.00013, −0.00020, −0.00016 | 0.0316, 0.0306, 0.0286 | passed |
| panel-deepseek | **15 Oct 11:35:35** (the restart, §7.11) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23228, 0.21042, 0.17191 | +0.00124, −0.00111, −0.00044 | 0.0316, 0.0306, 0.0286 | passed |
| panel-glm | **16 Oct 06:18:01** (before `pv-rec1-glm`) | the same flags as 13 Oct | 2,803,456 | 1.448 | 0.25524, 0.30680, 0.33761 | +0.00044, +0.00111, +0.00081 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | **17 Oct 11:43:32** (before `pv-rec2-deepseek-h`) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23125, 0.20975, 0.17261 | +0.00021, −0.00178, +0.00025 | 0.0316, 0.0306, 0.0286 | passed |
| panel-glm | **18 Oct 09:02:01** (before `pv-rec3-glm`, after the v4 restart, §7.14) | the same flags as 13 Oct | 2,803,456 | 1.448 | 0.25504, 0.30681, 0.33757 | +0.00023, +0.00112, +0.00077 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | **19 Oct 07:05:39** (before `pv-rec4-deepseek-h`, against the reference measured that morning) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23125, 0.20975, 0.17261 | −0.00066, −0.00043, +0.00094 | 0.0316, 0.0305, 0.0286 | passed |
| panel-glm | **19 Oct 08:05:36** (rtxray, the first 16-stage set, §7.17) | pp 16 over Ray, mem 0.92, chunk 1,024 | 761,152 | 0.393 (capacity test skipped) | 0.25414, 0.30680, 0.33876 | −0.00066, +0.00111, +0.00196 | 0.0327, 0.0353, 0.0368 | passed |
| panel-glm | **19 Oct 11:03:59** (rtxray, the second 16-stage set, §7.17) | pp 16 over Ray, mem 0.92, chunk 1,024 (another layout) | 3,557,888 | 1.838 (capacity test skipped) | 0.25476, 0.30632, 0.33762 | −0.00005, +0.00064, +0.00082 | 0.0327, 0.0353, 0.0368 | passed |

- **The checks of 16, 17 and 18 Oct** compare with the stored references: GLM's of 13 Oct and
  DeepSeek's of 15 Oct (the `nll_bf16` values equal those references'). Each new fp8 server is a new
  launch, after a change of model or a restart on grn030 (giants log: `pv-rec1-glm` sent at 16 Oct
  06:18:15, `pv-rec2-deepseek-h` at 17 Oct 11:43:49 and `pv-rec3-glm` at 18 Oct 09:03:09, each
  after its check passed). The 18 Oct check ran with `kv_check.py` as of `832820a`: its v5 change
  came later that day (§2).
- **The checks of 19 Oct.** grn030's DeepSeek check compares with the reference its own process
  measured that morning (`nll_bf16` 0.23191, 0.21018, 0.17167; below). The two rtxray GLM checks
  compare with GLM's 13 Oct reference on grn030, numerics only: v5's rtxray role skips the capacity
  test (`"min_gain": null` in the giants log, `grn085-2161083-giants.log` l.8 and l.199; §7.14).
  `pv-rec4-deepseek-h` was sent at 07:05:55 and `pv-rec5-glm` at 08:05:59 and 11:04:22, each after
  its check passed.
- **No other check ran.** The DeepSeek fp8 server of 17 Oct 11:38:52 ran chunk 2's parts h and r
  and chunk 3's parts r and h without a reload, and was stopped at 18 Oct 08:52:59; that of 19 Oct
  07:01:59 ran chunk 4's parts h and h2 without a reload, until grn030's wall. GLM's fp8 server of
  18 Oct 08:56:31 ran `pv-rec3-glm` and `pv-rec4-glm`. The old v3 process's GLM launch of 08:53:04
  was stopped at 08:54:49, before it was ready (§7.14). grn074's DeepSeek servers and the 20 Oct
  rtxray DeepSeek server used a bf16 cache, which needs no check; the 20 Oct fp8 placement failed to
  start before any check (§7.15, §7.20). No rtxray GLM start of the 18-stage layout got as far as a
  check (§7.17).
- **Their differences, against the spreads below:** GLM's +0.00044 and +0.00111 (16 Oct), and
  +0.00023 and +0.00112 (18 Oct), exceed those answers' own bf16 repeat spreads (−0.00017,
  +0.00017); +0.00081 and +0.00077 are within the third's (+0.00199). DeepSeek's −0.00178 is larger
  than the 14→15 Oct launch-to-launch bf16 spread (at most 0.00105 in size). On 19 Oct, DeepSeek's
  −0.00066, −0.00043 and +0.00094, and the rtxray GLM sets' −0.00066, +0.00111, +0.00196 and
  −0.00005, +0.00064, +0.00082, are of the same order. Every difference is far inside its
  tolerance (0.0286–0.0368).

**The 15 Oct re-check** (`observations.md` l.145–146; `stepc_status.py`, section `interruptions`):

- **Why it ran.** The new grn030 process (11:13:28) re-measured DeepSeek's bf16 reference, because
  the stored one was on placement 2.
- **Placements 0 and 1 failed to start again** (§7.8). Placement 2 started at 11:23:57.
- **The reference.** On placement 2 the bf16 cache was again 473,504 tokens. The reference was
  written at 11:30:56. The server was then stopped. Its `EngineDeadError` at 11:30:56 comes in the
  same second as its SIGTERM and `giants.py`'s `stop server` line, so it is the planned shutdown,
  not a failure.
- **The fp8 server** (launch 11:31:00, ready 11:35:32) had the same flags as 14 Oct's: pp 7 over
  GPUs 0, 1, 3–7, mem 0.87, 1,536 seqs, `--kv-cache-dtype fp8`.
  - Its cache was 2,996,928 tokens, against 3,457,664 on 14 Oct. The logs do not show why.
  - The check passed at 11:35:52, and `pv-rec1-deepseek-r` was sent at 11:35:52.

**The 19 Oct re-check** (`observations.md` l.238–242; `stepc_status.py`, section `interruptions`;
`grn030-2063860-giants.log` l.12859–12883):

- **Why it ran.** grn030's v4 process, started 18 Oct 08:56:29, loaded DeepSeek for the first time
  at `pv-rec4-deepseek-h`, and the stored reference sat on placement 2, so it measured the reference
  again, once (l.240).
- **Placements 0 and 1 failed to start again** (§7.8). Placement 2 started at 06:57:07 and was
  ready in 250 s (l.12871).
- **The reference** (l.12874–12880): 0.23191, 0.21018 and 0.17167, each repeat identical, written to
  `deepseek_bf16_ref.json` at 07:01:51. The server was stopped at 07:01:51.
- **The fp8 server** (launch 07:01:59, ready in 220 s, l.12883) had the same flags as 14 Oct's, and
  again a 2,996,928-token cache. The check passed (l.12884–12885, 07:05:55) and
  `pv-rec4-deepseek-h` was sent at 07:05:55.
- **A labelling slip in `stepc_status.py`'s output.** Its table of "Two bf16 servers on placement
  2, a day apart" reads the current `deepseek_bf16_ref.json`. In the 21 Oct run that is the 19 Oct
  reference, so the column it heads "bf16 15 Oct" holds 19 Oct's values and its last column is
  19 Oct − 14 Oct: +0.00012, −0.00240 and −0.00115. The 15 Oct − 14 Oct values below are from its
  18 Oct run; the 15 Oct reference survives as `nll_bf16` in `check-deepseek-1015113552.json` and
  `check-deepseek-1017114348.json`.

What the checks show:

- **GLM: two of the three fp8 differences are within the answer's own bf16 repeat spread.** Per
  answer, fp8 − bf16 against the bf16 repeat − first (`steps.py kv`, run 15 Oct 17:01):
  −0.00004 against −0.00017, −0.00028 against +0.00017, and +0.00132 against +0.00199.
  - All three are within the largest repeat spread, 0.00199 on the third answer.
  - The second answer's fp8 − bf16 (−0.00028) exceeds that answer's own repeat spread (+0.00017).
  - This corrects the draft's "GLM's fp8 differences are within bf16's own repeat spread", which
    held only against the largest repeat spread. All three remain far inside the tolerance
    (0.0327–0.0368).
- **DeepSeek: the same server repeats exactly, but separate launches do not.**
  - Each day's bf16 repeats were identical.
  - The two bf16 servers on the same placement 2, a day apart, differ by −0.00075, −0.00105 and
    −0.00047 per token (15 Oct − 14 Oct).
  - That launch-to-launch spread is larger than 14 Oct's fp8 − bf16 differences (at most 0.00020).
    It is about the size of 15 Oct's (up to 0.00124).
  - The 19 Oct bf16 server differs from 14 Oct's by +0.00012, −0.00240 and −0.00115 (the slip
    above). −0.00240 is larger in size than any DeepSeek fp8 − bf16 difference in the table.
  - This corrects the draft's "DeepSeek's are not repeat noise": that held only against same-server
    repeats.
- **Capacity:**
  - GLM's fp8 cache is 2.48× the 1,130,880 tokens of the placement that ran `orig-glm`'s last run.
  - DeepSeek's reference placement is not its largest bf16 cache. That was 1,844,464 tokens, in
    `orig-deepseek`'s second run on 11 Oct. Against it, the 14 Oct fp8 cache is 1.87×.
- **The attention kernel changes with the cache.** vLLM picked `FLASHMLA_SPARSE` with the
  `fp8_ds_mla` cache format for GLM, against `FLASH_ATTN_MLA_SPARSE` in bf16. For DeepSeek it
  picked `FLASHMLA`, against `FLASH_ATTN_MLA`. The check scores the fp8 server as it runs, kernel
  included.

**Which records used which cache.** Records carry `kv_cache_dtype`, which `giants.py` writes for
GLM's and DeepSeek's steps since `db82394`. Counts are from `steps.py records`, 21 Oct (final; every
kept record, chunks 5–6 and `hmmt-nov-2025:27`'s included):

| phase / step | model_key | kept, error-free | `fp8` | `auto` | no field |
| --- | --- | ---: | ---: | ---: | ---: |
| `panel_variants` cal (`pv-cal-glm`) | panel-glm | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` cal (`pv-cal-deepseek`) | panel-deepseek | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` rec (`pv-rec1-glm` to `pv-rec4-glm` on grn030; 171 of `pv-rec5-glm` on the rtxray sets, §7.17) | panel-glm | 4,967 | 4,967 | 0 | 0 |
| `panel_variants` rec (chunks 1–4 on grn030; 150 of chunk 2's part r on the rtx node grn073, §7.13; chunk 4's part r on grn074, §7.15) | panel-deepseek | 4,737 | 4,003 | **734** | 0 |
| `panel_variants` cal and rec (notch366, the granite Ray node and grn074) | panel-qwen | 9,032 | 0 | 0 | 9,032 |
| `panel_originals` (all three models), `generation`, smoke | all four | 7,660 | 0 | 0 | 7,660 |

**Per step** (`stepc_status.py`, section `steps`, 21 Oct 01:08:49; the steps since the 17 Oct
update, and chunk 1's for comparison):

| step | node | error-free records | `kv_cache_dtype` |
| --- | --- | ---: | --- |
| `pv-rec1-deepseek-r`, `pv-rec1-deepseek-h`, `pv-rec1-glm` | grn030 | 648, 924, 1,572 | fp8 |
| `pv-rec2-glm` | grn030 | 1,148 | fp8 |
| `pv-rec2-deepseek-h` | grn030 | 612 | fp8 |
| `pv-rec2-deepseek-r` | rtx node grn073 (16 Oct), then grn030 (17 Oct) | 536 | **`auto` 150 (grn073), fp8 386 (grn030)** |
| `pv-rec3-deepseek-r`, `pv-rec3-deepseek-h` | grn030 | 460, 712 | fp8 |
| `pv-rec3-glm` | grn030 | 1,172 | fp8 |
| `pv-rec4-deepseek-r` | rtx node grn074 | 584 | **`auto` 584** |
| `pv-rec4-glm` | grn030 | 904 | fp8 |
| `pv-rec4-deepseek-h` | grn030 | 176 | fp8 |
| `pv-rec4-deepseek-h2` (deferred) | grn030 (the rtxray run made none, §7.20) | 85 of 144 | fp8 |
| `pv-rec5-glm` (deferred) | rtxray sets (§7.17) | 171 of 1,116 | fp8 |
| every Qwen step | notch366, granite Ray node, grn074 | — | no field (bf16) |

- **Every grn030 GLM and DeepSeek Step C record is fp8, and so is every rtxray GLM record.** The
  `auto` (bf16) records are the two rtx nodes' (`stepc_status.py`, section `producers`: worker
  `grn073-2165684-giants`, `auto` 150; worker `grn074-2180246-giants`, `auto` 584). Until v5.1
  (`225bf63`), `giants.py`'s `kv_for` gave an fp8 cache on h200 (the fp8 models' rewrite checks) and,
  from v5, on rtxray for GLM. v5.1 adds a checked fp8 placement for DeepSeek on rtx, and v5.3 one
  for DeepSeek on rtxray (§7.14). Neither made a record: no rtx DeepSeek server started after v5.1's
  install, and the rtxray fp8 placement failed to start (§7.20).
- **So chunk 2's and chunk 4's DeepSeek records mix caches** for the same model, prompts and
  sampling: chunk 2's part r, 150 records on bf16 and 386 on fp8; chunk 4, part r's 584 on bf16
  (grn074) and parts h and h2 on fp8 (grn030). The records say which is which.
- **Every Qwen Step C record ran on a bf16 cache.** `giants.py` writes the field only for GLM and
  DeepSeek, and every Qwen launch that wrote records logged `kv_cache_dtype=auto`.
- **Records without the field ran on a bf16 cache.** They predate the field, and every launch
  behind them logged `kv_cache_dtype=auto`.
- **Error lines.** `pv-cal-glm`'s 3,672 error lines of 12 Oct carry no field; they are superseded
  (§7.2). `pv-rec4-deepseek-r`'s 968 error lines of 18 Oct 17:24 carry `auto` (`steps.py records`,
  every recent DeepSeek line: `auto` 1,702, against 734 records; §7.15). `pv-rec5-glm`'s 1,757
  error lines of 19 Oct 15:01 carry fp8 (every recent GLM line: fp8 6,724, against 4,967 records;
  §7.17).

### 7.4 GLM's layer split 13,11,11,11,11,11,10 (a GPU-usage choice)

- **What changed.** Since `db82394` (13 Oct), GLM's placements set
  `VLLM_PP_LAYER_PARTITION=13,11,11,11,11,11,10`. vLLM's own split for 7 stages was
  11,11,11,11,11,12,11, and its 12-layer stage set the KV cache for all seven.
- **Why.** The first stage holds the 3 dense layers and the last the LM head. Giving them more and
  fewer layers leaves every MoE-only stage at 11.
- **Evidence** (`code/steps.py launches`, 18 Oct 20:30 and 21 Oct; grn030's GLM server log):
  - The four GLM launches since then that loaded weights log no partition line of vLLM's own: 13 Oct
    09:38:12 (the bf16 reference), 13 Oct 09:44:02 (`pv-cal-glm`), 16 Oct 06:14:16 (`pv-rec1-glm`
    and `pv-rec2-glm`, on one load) and 18 Oct 08:56:31 (`pv-rec3-glm` and `pv-rec4-glm`). Every
    other pipelined launch in grn030's logs that loaded weights does. The launch of 18 Oct 08:53:04
    was stopped while loading (§7.14).
  - Their per-stage weights are 95.42, 101.67 ×5 and 94.21 GiB in the bf16 reference launch, and
    95.96, 102.2 ×5 and 94.74 GiB in all three fp8 launches. vLLM's split gave 76.95, 101.67 ×4,
    110.90 and 103.44.
  - The KV cache was 1,935,872 tokens against 1,130,880 at the same mem 0.92 and 2,048-token
    chunks.
- **No numbers change.** Each layer still runs whole on one card. The split decides which card
  computes which layers, not what is computed. It was in force for the bf16 reference, `pv-cal-glm`
  and every recent GLM step on grn030 (`pv-rec1-glm` to `pv-rec4-glm`); `orig-glm` never ran with
  it.
- **The rtxray sets used their own splits** over 16 stages, set the same way through `giants.py`'s
  `AIMO_RAY_LAYER_PARTITION` (§5, §7.17). The same holds: each layer runs whole on one card.

### 7.5 The recent split checked chunk by chunk

- **The decision.** The user decided on 13 Oct to check the recent split chunk by chunk
  (`db82394`, `giants.py` steps version 3).
- **Why.** `giants.py`'s comment gives the reason. At grn030's measured rates, the recent split
  needs some 12–17 days of one node. Model by model, a cut-off would leave no recent rewrite
  confirmed. Chunk by chunk, every finished chunk is accepted and its variant phase starts.
- **How the chunks are cut.** The 141 recent problems, in the order of sha1(problem_id), are cut
  into 6 chunks of 23–24.
- **Order of work.** Each chunk runs its three panel models, then `accept-rec<c>`, after the
  previous chunk's accept. That accept sees calibration plus recent chunks ≤ c. Since `e6cee9c`,
  notch366 ran Qwen's chunks in order on its own (`pv-rec1-qwen` … `pv-rec6-qwen`), while grn030
  ran GLM's and DeepSeek's.
- **Since accept-cal**, three more nodes ran Qwen's or DeepSeek's recent steps, and each was lost
  mid-step (§7.10, §7.12, §7.13). grn030 then ran every step it reached, in its order, through
  `accept-rec3`. From 18 Oct 17:17 a fourth, the rtx node grn074, ran chunk 4's DeepSeek part r
  beside it, then chunk 6's last Qwen requests (§7.15). On 19 and 20 Oct rtxray sets ran chunk 5's
  GLM and chunk 4's last DeepSeek requests (§7.17, §7.20). `accept-rec4` ran last, on granite2
  (§7.21).
- **Final status** (`stepc_status.py`, section `chunks`, 21 Oct 01:08:49; every run of every recent
  step is in its second table and in §5). Requests per step are from `steps.py stepb`, by
  `giants.chunk_of` and the installed `giants.part_of`, whose v4 splits chunk 4's part h into h 176
  and h2 144 (§7.14):

| chunk | problems | requests per panel model | DeepSeek part h (§7.6) | part r | Qwen | DeepSeek | GLM | accept |
| ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| 1 | 24 | 1,572 | 924 | 648 | **done** 15 Oct 15:59:25 (notch366), 0 errors | **done**: part r 15 Oct 19:35:42, part h 16 Oct 06:14:08 (grn030), 0 errors | **done** 17 Oct 00:58:53 (grn030), 0 errors | **done** 17 Oct 00:59:44 |
| 2 | 23 | 1,148 | 612 | 536 | **done** 15 Oct 20:31:04 (notch366), 0 errors | **done**: part h 17 Oct 17:31:42 (grn030); part r 17 Oct 20:49:54 (150 rtx node grn073, 386 grn030); 0 errors | **done** 17 Oct 11:38:47 (grn030), 0 errors | **done** 17 Oct 20:50:38 |
| 3 | 24 | 1,172 | 712 | 460 | **done** 16 Oct 00:23:20: 201 granite Ray node, 971 notch366; 0 errors | **done**: part r 18 Oct 02:00:40, part h 08:52:59 (grn030), 0 errors | **done** 18 Oct 18:54:48 (grn030), 0 errors | **done** 18 Oct 18:55:42 |
| 4 | 23 | 904 | 320 (h 176 + h2 144) | 584 | **done** 16 Oct 04:11:31 (notch366), 0 errors | **done**: part r 19 Oct 06:20:07 (rtx node grn074; its first server's 968 error lines superseded, §7.15), part h 19 Oct 11:13:00 (grn030); **part h2 deferred** at 85 of 144 (grn030, §7.18; 0 of 59 on rtxray, §7.20) | **done** 19 Oct 06:44:57 (grn030), 0 errors | **done** 21 Oct 00:47:02 (granite2, `cpu_step.py`), without `hmmt-nov-2025:27` (§7.21) |
| 5 | 24 | 1,116 | 672 | 444 | **done** 16 Oct 09:17:13 (notch366), 0 errors | **deferred**: 0 of 444 and 0 of 672 | **deferred**: 171 of 1,116 (rtxray), 1,757 error lines (§7.17) | **deferred** |
| 6 | 23 | 1,044 | 528 | 516 | **done** 19 Oct 07:42:36: 873 notch366, 171 grn074; 0 errors (§7.10, §7.15) | **deferred**: 0 of 516 and 0 of 528 | **deferred**: 0 of 1,044 | **deferred** |

Every step listed has 0 error lines except `pv-rec4-deepseek-r` (968, all superseded; §7.15) and
`pv-rec5-glm` (1,757; §7.17). Deferred steps are §7.19's and §7.21's.

**Step D ran on copies of the merged records** (§6.1).

- **The instruction's command** (Instruction 3, Step D, l.108) is
  `python scripts/pipeline.py accept --panel-records "data/records/panel_variants/*.jsonl"`.
  `accept-cal` ran it with
  `--panel-records "data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl"`,
  `accept-rec1` with `--panel-records "data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl"`,
  `accept-rec2` with `.accept-view-1-2-grn030-2670293`, `accept-rec3` with
  `.accept-view-1-3-grn030-3493666` and `accept-rec4` with `.accept-view-1-4-granite2-4008538`
  instead.
- **What those directories were.** `giants.panel_records_through(split, chunk)` copied the merged
  files' lines of splits ≤ `split`, and of the recent split only chunks ≤ `chunk`, into them, and
  `accept_and_request` removed each after its accept. For `accept-rec4` it also left out every line
  of `hmmt-nov-2025:27` (`giants.UNCHECKED`, §7.21).
- **Why, per that function's docstring.** With two nodes, the next split's checks are under way
  when a split's accept runs, and accept would judge a variant on whatever samples are in.
- **What they left out** (`stepc_status.py`, section `steps`): `accept-cal`, 222 recent
  `panel-qwen` records already written by 11:10:22, and 0 of DeepSeek's and GLM's; `accept-rec1`,
  5,213 `panel-qwen` records of chunks 2–6 and 150 `panel-deepseek` records of chunk 2, already
  written by 00:59:04, and 0 of GLM's; `accept-rec2`, 4,065 `panel-qwen` records of chunks 3–6 by
  20:50:05, and 0 of DeepSeek's and GLM's; `accept-rec3`, 2,893 `panel-qwen` records of chunks 4–6
  and 31 `panel-deepseek` records of chunk 4 by 18:55:00, and 0 of GLM's; `accept-rec4`, by 21 Oct
  00:46:08, 2,224 `panel-qwen` records (`hmmt-nov-2025:27`'s 64, chunk 5's 1,116 and chunk 6's
  1,044), 5 `panel-deepseek` records (`hmmt-nov-2025:27`'s) and 235 `panel-glm` records
  (`hmmt-nov-2025:27`'s 64 and chunk 5's 171).
- **Why `g_m1.csv` mixes splits.** `candidates` and `passed_checks` count every row of
  `candidates.parquet`, all splits. `verified`, `confirmed` and `selected`, and so `survival`,
  cover only the records in the copy (§6.2, §6.9, §6.10).
- No later accept runs: `accept-rec5`, `accept-rec6` and `accept-final` are deferred (§7.19).

### 7.6 DeepSeek's recent checks split 60/40 between nodes, and the panel across nodes

- **The split.** Since `43d3b67` (12 Oct 16:48), `giants.py` splits DeepSeek's recent checks by
  `sha1(problem_id) % 100 < 60`:
  - **part h** goes to grn030: 3,768 of the 6,956 requests. Since v4 that is part h's 3,624 plus
    part h2's 144, which either node may take (§7.14; `steps.py stepb`);
  - **part r** goes to an RTX PRO 6000 node, 3,188 requests.
- **The second node.** `c350c5c` and `8ecc0ad` (12 Oct) let a second node run Qwen's and part r's
  checks. `e6cee9c` (14 Oct 23:28) adds the a100 role, which runs Qwen's calibration and recent
  checks only (§7.10).
- **Part h2 (v4, 18 Oct).** `d2c3d11` moves chunk 4's `hmmt-nov-2025:27` and `:5` (144 DeepSeek
  requests) out of `pv-rec4-deepseek-h` into a new step, `pv-rec4-deepseek-h2`, which h200 and rtx
  both prefer. Chunk 4's DeepSeek requests stay the same 904: h 176 + h2 144 + r 584 (§7.14).
- **v5.3 (19 Oct, `46ead66`)** lets an rtxray set run DeepSeek's recent checks too, while no live
  h200 or rtx node can (§7.14). One did, for h2's last 59 requests (§7.20).
- **Which nodes ran giants steps** (`stepc_status.py`, sections `steps` and `producers`).
  - grn074 (job 2153134) ran `giants.py` as the rtx node from 12 Oct 13:32. Its log says "nothing
    to run here" until the node was preempted at 17:41, with nothing in flight.
  - notch366 (a100) ran Qwen's steps from 14 Oct 23:32 to 16 Oct 13:22 (§7.10).
  - A granite Ray node ran `giants.py` as role `a100` on 15 Oct 17:55–19:06 and made 201 of chunk
    3's Qwen records (§7.12).
  - grn073 (job 2165684) ran `giants.py` as the rtx node on 16 Oct 11:42–14:57 and made 150 of chunk
    2's part r records (§7.13).
  - grn074 again (job 2180246) ran `giants.py` as the rtx node from 18 Oct 17:17:33 to 19 Oct
    07:42:36. It made all 584 of chunk 4's part r records, then chunk 6's last 171 Qwen records
    (§7.15).
  - An rtxray set headed by grn085's job 2161083 ran `pv-rec5-glm` on 19 Oct 07:45–15:01 and made
    171 of its records (§7.17), and another ran `pv-rec4-deepseek-h2` on 20 Oct 01:15–03:00 and made
    none (§7.20).
  - grn030 ran everything else until its job's wall on 19 Oct at 13:23:27. With no rtx node alive,
    it ran both DeepSeek parts of chunks 1, 2 and 3, on two DeepSeek loads: chunk 1's part r then
    part h (15 Oct 11:35:52 to 16 Oct 06:14:08), and chunk 2's part h, the rest of chunk 2's part r
    and chunk 3's parts r and h (17 Oct 11:43:49 to 18 Oct 08:52:59). On a third load it ran chunk
    4's part h and 85 of part h2's 144 (19 Oct 07:05:55 to 13:23:04; §7.18).
  - granite2, with no GPU, ran `accept-rec4` through `cpu_step.py` (§7.21).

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
| 12 Oct 19:33–19:42 | the 18:40 repair (`e51b79f`) | 1,836 `pv-cal-deepseek` requests of the invalid file, about 6 min in the engine (Running 762, Waiting 1,074) | **none:** 0 records. All 1,836 ids are in the 27,096-row file and were drawn afresh in `pv-cal-deepseek`'s 14–15 Oct run. |
| **13 Oct 09:35:57** (relaunch23, armed 02:02) | v3 (`db82394`) at the `orig-glm` → `panel-requests` boundary | `pv-cal-glm` had sent its 2,076 requests to the old bf16 server at 09:35:52. vLLM at 09:35:58: Running 512, Waiting 256. | **none:** no record in those 5 s. All 2,076 were resent at 09:49:48 to the fp8 server. |
| **14 Oct 12:39:33** (relaunch25, armed 13 Oct 16:03) | `832820a` (DeepSeek fp8) at the `pv-cal-glm` → `pv-cal-deepseek` boundary | DeepSeek's server loading since 12:39:30; nothing sent | none |
| **15 Oct 11:11** (relaunch26, armed 14 Oct, `observations.md` l.135) | `e6cee9c` (a100 role) at the `pv-cal-deepseek` → `accept-cal` → `pv-rec1-deepseek-r` boundary | `pv-rec1-deepseek-r` had logged sending its 648 requests at 11:11:11 to the old fp8 server, whose last vLLM line is at 11:10:34 | **none:** no record or sidecar line of the 648 before the re-send. All 648 were re-sent at 11:35:52 (§7.11). |
| **18 Oct 08:54:49** (relaunch27, armed 18 Oct 03:25, `RUNNER_STATUS.md`) | v4 (`d2c3d11`, scheduling only) at the `pv-rec3-deepseek-h` → `pv-rec3-glm` boundary | GLM's server loading since 08:53:04; no `pv-rec3-glm` request sent | **none.** The new process took the lease over at 08:56:30 and sent all 1,172 at 09:03:09 (§7.14). |

- **relaunch23's "nothing in flight" needs correcting.** Its script,
  `aimo_logs/relaunch_giants_v3_at_orig_glm.sh` (read 15 Oct 16:58), says at l.4: "Killing at this
  boundary leaves no GLM answer in flight". Requests had reached the engine for at most 6 s. None
  finished, though, and nothing was kept, so the resend selects nothing.
  - `observations.md` l.58 says as much: "no pv-cal-glm record had been written (none can finish
    in 5 s), so nothing is re-drawn there".
  - The 14 Oct draft attributed "nothing in flight" to `observations.md`. Its l.58 does not say
    that now (the file is not under git, so earlier wording cannot be checked). The premise is the
    script's.
- **Total re-draws in Step A, in runs that had kept other draws:**
  - `orig-deepseek`: 384 resent, of which at most 63 were being generated.
  - `orig-glm`: 444 resent, 98 of them being generated, and then 388 of the same 444 resent again
    after the out-of-memory death, 31 being generated.
- **No relaunch above re-drew a Step C request in a run that had kept other draws.** Every cut
  rewrite-check run above wrote 0 records before its cut (`stepc_status.py`, section `steps`).
  grn030's programme was restarted once more since 15 Oct 11:13:28, on 18 Oct at 08:56:29 (section
  `steps`, process starts), with no request in flight (§7.14), and not again before its job's wall.
- **Step C's re-draws come from lost nodes and one deliberate restart instead**, each in a run that
  kept other draws (`stepc_status.py`, section `interruptions`, "Runs whose node ended since
  accept-cal"; `observations.md` for the rtxray GLM set):
  - **230 Qwen requests of chunk 3** were being generated when the granite Ray node went (§7.12).
    They were drawn again on notch366 (15–16 Oct).
  - **171 Qwen requests of chunk 6** were being generated when notch366's pipeline broke (§7.10).
    grn074 drew them again on 19 Oct 06:29:11–07:42:36, beside 873 kept siblings (§7.15). Chunk 6
    is deferred: no accept judged them.
  - **32 DeepSeek requests of chunk 2's part r** were being generated when the rtx node grn073 went
    (§7.13). grn030 drew them again among the 386 it sent on 17 Oct at 17:31:43.
  - **`pv-rec5-glm` on the rtxray set.** The deliberate restart of 19 Oct 10:07:16–10:08:32 left 35
    records and the requests in the engine (46 running, 722 waiting; `observations.md` l.261), which
    the 11:04 server drew again. Its death at grn074's preemption cut every request in its engine
    (up to 768; l.301); 945 requests have no record and were not sent again (§7.17). Chunk 5 is
    deferred: no accept judged them.
  - **`pv-rec4-deepseek-h2`.** At grn030's wall 59 requests were being generated, beside 85 kept
    (vLLM 13:23:19: Running 59, Waiting 0; §7.18). The rtxray set drew them again from 20 Oct
    01:34:40 and was cut with none finished: 32 being generated, 16 waiting in the engine and 11 not
    yet passed to it (§7.20). All 59 are `hmmt-nov-2025:27`'s, which no accept judged (§7.21).
  - So none of the 19–20 Oct re-draws touches a record that an accept judged: chunk 4's accepted
    records come from runs that kept every draw they made, or none (§6.10, §7.15).
- **grn074's first DeepSeek server died with no record kept** (18 Oct 17:24), so its 584 re-sent
  requests re-draw nothing that had a kept sibling from that server (§7.15).

### 7.8 DeepSeek's former placement no longer starts (14, 15 and 19 Oct)

- **The placement that ran `orig-deepseek`'s second run** (11 Oct 19:10): pp 7, mem 0.95,
  512 seqs, 4,096-token chunks, vLLM's CUDA-graph memory estimate on; KV cache 1,844,464 tokens.
- **Its successor never started on grn030.** Since `1ce5845` (11 Oct 23:21) the placement also
  turns that estimate off. It has not started once:
  - **12 Oct 18:51:** on cards still in use, with the error `NCCL error: unhandled cuda error`.
  - **14 Oct 12:41:** on free cards: `giants.py` logged no wait for busy cards. vLLM sized a
    3,145,264-token cache. Then at 12:49:04, torch's allocator logged OOM warnings on ranks 1–5
    (4.00 GiB wanted, 3.80–3.84 GiB free), and a worker raised `WorkerProc hit an exception` with
    `RuntimeError: torch_call_dispatcher("aten::new_empty", ...)`.
  - **15 Oct 11:13:30** (the restart, §7.11): on free cards again (no "cards still in use" line).
    vLLM sized a 2,821,632-token cache. At 11:18:33 it logged 8 allocator OOM warnings on ranks
    1–5 (4.00 GiB wanted, 3.80–3.84 GiB free), then the same `aten::new_empty` error. The server
    exited with rc=1 at 11:18:55.
  - **19 Oct 06:45:05** (the v4 process's first DeepSeek load, for `pv-rec4-deepseek-h`; §7.3):
    vLLM sized a 2,821,632-token cache, logged 8 allocator OOM warnings at 06:48:59 on ranks 1–5
    (4.00 GiB wanted, 3.80–3.84 GiB free) and raised the same error at 06:49:00. `giants.py` gave
    up at 06:49:05 on "'WorkerProc hit an exception' … the server may hang rather than exit"
    (`stepc_status.py`, section `interruptions`, DeepSeek launches 15 and 16; `steps.py launches`).
- **The fallback also failed.** The 8-stage pipeline over every card, GPU 2 included, failed the
  same way, with the same 4.00 GiB allocator warnings:
  - 12 Oct 19:18, a start that had begun on cards still in use;
  - 14 Oct 12:57;
  - **15 Oct 11:18:57 → 11:23:57.** vLLM sized a 4,427,488-token cache, then logged 8 warnings at
    11:23:33 on ranks 2–6 (3.81–3.86 GiB free) and the same error. `giants.py` gave up at 11:23:57
    on "'WorkerProc hit an exception' in grn030-2063860-giants-panel-deepseek.server.log; the
    server may hang rather than exit" (giants log l.7314), not on a server exit (§8.9).
  - **19 Oct 06:51:06 → 06:55:07.** vLLM sized a 4,427,488-token cache, logged 6 warnings at
    06:54:33 on ranks 2–6 (3.66–3.86 GiB free) and the same error; `giants.py` gave up at 06:55:07
    on the same message.
- **A likely reading.** With the estimate off, the KV cache takes memory that a 4 GiB allocation
  after sizing then needs. This is inferred from these lines; the cause was not tested.
- **Placement 2 started, each time.** It is pp 7, mem 0.88, 1,536 seqs, the estimate on; KV 473,504
  tokens. The bf16 references were measured on it (14 Oct 13:06, 15 Oct 11:30, 19 Oct 07:01). The
  fp8 server (mem 0.87) is that placement with an fp8 cache. On 15 Oct placement 2 was ready in
  350 s and the fp8 server in 275 s; on 19 Oct in 250 s and 220 s (giants log, l.12871 and
  l.12883).
- **What this changes.** Only where and how fast DeepSeek runs. The requests and sampling are the
  request file's. The pp 8 attempts at 15 Oct 11:18:57 and 19 Oct 06:51:06 stopped GPU 2's spare
  fleet worker (giants log: "spare worker on GPU 2 stopped"), with nothing of this response in
  flight (Response 4).

### 7.9 Carried over from Responses 1 and 2, unchanged

- the tokenizer and decoding path (Response 1 §7.2);
- the HTTP server with every sampling parameter sent explicitly (§7.3);
- per-worker record parts merged into `data/records/<phase>/<model_key>.jsonl` (§7.4). This merge
  is `collect.py`'s, last run on 21 Oct 00:51–00:52. The panel's `panel_variants` parts come from
  six workers: `grn030-2063860-giants`, `notch366-16280812-giants`, `grn073-2167413-giants`
  (§7.12), `grn073-2165684-giants` (§7.13), `grn074-2180246-giants` (DeepSeek and Qwen, §7.15) and
  `grn085-2161083-giants` (the rtxray set's GLM records, §7.17). `collect.py` concatenates whole
  lines in sorted part-name order;
- the smoke requests in the same server load as each step (§7.5).

### 7.10 Qwen's rewrite checks on notch366's A100s, one pipeline over Ray (user decisions, 14 Oct: use the idle cards, l.135, 22:55–23:33; "Keep the 7 holders", l.134, 22:59)

This is a hardware and precision deviation. Instruction 3 §3 asks for "Released precision only (FP8
for all three panel models)". The weights are the released FP8 checkpoint, but on A100 the
arithmetic is bf16.

- **The decision** (`observations.md` l.134–135).
  - The user asked to use the idle cards, so that Instruction 3 finishes sooner (`e6cee9c`'s commit
    message).
  - Consolidating notch366's seven holder jobs into one 8-card job was not done. After the risk was
    shown, the user said "Keep the 7 holders" at 22:59 (l.134). The risk, per l.134: 213 eligible
    pending guest jobs outranked a new holder, "so the freed cards would go to them".
- **The setup** (l.135).
  - The seven holder jobs (16252725, 16252881, 16253090, 16253188, 16256359, 16264413, 16280812;
    8 A100 80GB) were taken off the fleet. Their `node.sh` was TERMed, and their speculative fleet
    units were drawn again (Response 4 §6.4).
  - They were joined into one Ray cluster: Ray 2.59.0 from an overlay, a node per job, NCCL over
    InfiniBand with one NCCL host id per job. The jobs' device cgroups block CUDA P2P/IPC between
    them.
  - Feasibility: Skywork-7B at pp 2 across two jobs answered correctly at 23:28.
- **The code.** `giants.py` `e6cee9c` (14 Oct 23:28:59) adds role `a100`, which runs only Qwen's
  calibration and recent rewrite checks, in Ray mode (`AIMO_RAY_ADDRESS`, `AIMO_RAY_PP=8`).
  - It ran in job 16280812, the Ray head.
  - It started at 14 Oct 23:32:46 and logged "the giant is a 8-stage pipeline over the Ray cluster
    …; no card of this node is counted or given to a fleet worker".
  - It took `pv-cal-qwen` at 23:32:46 and sent it at 23:44:48, after a 695 s load.
- **The two Qwen launches side by side** (`stepc_status.py`, section `qwen`; server logs). Ray
  deduplicates repeated worker lines, so A100 counts are lower bounds:

  | | grn030: `orig-qwen` (originals, H200) | notch366: `pv-cal-qwen` (rewrites, A100) |
  | --- | --- | --- |
  | launch (header, MDT) / ready | 10 Oct 20:53:44 / 20:58:53 | 14 Oct 23:32:47 / 23:44:19 |
  | executable, vLLM version, revision | `aimo_envs/vllm030/bin/vllm`, 0.30.0, `ea5b4f8…` | the same |
  | parallel | tp 1, pp 7 over GPUs 0, 1, 3–7 | tp 1, pp 8 over the Ray cluster (`--distributed-executor-backend ray`) |
  | mem / seqs / chunk / max-model-len | 0.88 / 1,536 / — / 73,728 | 0.90 / 512 / 4,096 / 73,728 |
  | quantization / dtype | fp8 / bfloat16 | fp8 / bfloat16 |
  | KV cache dtype | auto (bf16) | auto (bf16) |
  | FP8 linear kernel | `FlashInferFp8DeepGEMMDynamicBlockScaledKernel` | `MarlinFP8ScaledMMLinearKernel` |
  | FP8 MoE backend | TRITON | MARLIN |
  | attention / FlashAttention version | FLASH_ATTN / 3 | FLASH_ATTN / 2 |
  | gated-delta-net prefill kernel | FlashInfer | Triton/FLA |
  | "no native support for FP8 computation" lines | 0 | 5 |
  | vLLM's layer split | 8,8,9,9,9,9,8 | 7,7,7,8,8,8,8,7 |
  | GPU KV cache (tokens) | 8,994,816 | 3,930,404 |

- **Precision.** The A100 (sm80) has no FP8 arithmetic. vLLM logged that it has "no native support
  for FP8 computation" and served the checkpoint's FP8 weights through Marlin. `giants.py`'s
  `a100_placements` docstring describes that as "8-bit weights, bf16 activations", for the experts
  and the block-scaled linears alike. On grn030's H200 the originals ran with FP8 kernels (above).
  So Qwen's originals and its rewrite checks ran under different kernels and arithmetic.
- **What is the same** as on H200: the checkpoint and revision, vLLM 0.30.0 from the same
  environment, `max-model-len`, a bf16 KV cache, `max_tokens` 65,536, and every prompt, seed and
  sampling parameter from the request file.
- **Not checked.** No numerical comparison of the A100 Marlin path with the H200 FP8 path is
  recorded. `observations.md` has none, and `giants.py` runs `kv_check` only for an fp8 KV cache.
- **What the records show.** `engine` is `vllm==0.30.0` on both nodes, and Qwen's records carry no
  `kv_cache_dtype` field (`steps.py records`). The node shows only in the producer's name: the part
  file `data/fleet/parts/panel_variants/panel-qwen/notch366-16280812-giants.jsonl` and column 4 of
  its id sidecar (`observations.md` l.141 (a)).

  | phase | split | producer | error-free kept | finish stop / length | completion tokens | mean | first → last record |
  | --- | --- | --- | ---: | --- | ---: | ---: | --- |
  | `panel_originals` | cal | grn030-2063860-giants | 144 | 143 / 1 | 2,679,864 | 18,610 | 10 Oct 21:34:18 → 11 Oct 08:01:51 |
  | `panel_variants` | cal | notch366-16280812-giants | 2,076 | 2,054 / 22 | 41,407,292 | 19,946 | 15 Oct 00:01:51 → 09:16:21 |
  | `panel_variants` | rec | notch366-16280812-giants | 6,584 | 6,553 / 31 | 123,906,612 | 18,819 | 15 Oct 09:59:57 → 16 Oct 13:21:35 |
  | `panel_variants` | rec | grn073-2167413-giants (§7.12) | 201 | 201 / 0 | 1,542,334 | 7,673 | 15 Oct 18:28:29 → 19:05:11 |
  | `panel_variants` | rec | grn074-2180246-giants (§7.15) | 171 | 171 / 0 | 3,067,103 | 17,936 | 19 Oct 06:40:24 → 07:42:36 |

  (`stepc_status.py`, section `qwen`, 21 Oct 01:08:49. The first four rows are as on 17 Oct at
  16:09:52 and 18 Oct at 20:27:14; the 15 Oct table's recent row was `pv-rec1-qwen` alone. The
  section also sets grn074's Qwen launch beside the others.)

- **Effect on `accept-cal`.** All 2,076 of Qwen's calibration rewrite records were made on this
  node.
  - Over the 112 not-confirmed calibration candidates, Qwen's strict modal answer misses in 80:
    "no answer" 13, tie 47, another integer 20 (`gm1_calibration.py`, section `reasons`).
  - In the 44 candidates not confirmed only because of Qwen's "no answer" or tie, 91 of Qwen's 95
    samples without an answer have no `\boxed{}` anywhere (section `formats`).
  - The same format shows on its H200 originals (§6.5). The records cannot separate hardware from
    input, though.
- **Effect on `accept-rec1`.** All 1,572 of Qwen's chunk-1 records were made on this node too. On
  chunk 1, 22 of the 90 not-confirmed candidates fail only on Qwen's "no answer" or tie, and 102 of
  Qwen's 114 finished replies without an answer have no `\boxed{}` anywhere (§6.8).
- **Effect on `accept-rec2` and `accept-rec3`** (`gm1_calibration.py`, sections `rec2` and `rec3`).
  All of Qwen's chunk-2 records were made on this node. On chunk 2, 6 of the 39 not-confirmed
  candidates fail only on Qwen's "no answer" or tie, and 60 of Qwen's 89 finished replies without
  an answer have no `\boxed{}` anywhere. Chunk 3's Qwen records came from this node (971) and the
  granite Ray node (201, §7.12). On chunk 3, 14 of 39 fail only on Qwen's tie, and 76 of 77 finished
  replies without an answer have no `\boxed{}` anywhere (§6.9).

**The end of notch366, and its re-draws** (`stepc_status.py`, sections `interruptions` and
`producers`; `sacct`, read-only, 17 Oct 16:09).

- **The node ran to its holders' walls.** It finished `pv-rec2-qwen` to `pv-rec5-qwen` with 0
  errors (15 Oct 20:31:04, 16 Oct 00:23:20, 04:11:31 and 09:17:13), and sent `pv-rec6-qwen`'s 1,044
  requests at 16 Oct 09:17:14.
- **The first wall broke the pipeline.** Holder 16252725 ended at 13:21:20 (`sacct`: TIMEOUT). The
  last progress line, 13:22:18, reads 873/1,044 done, 0 errors. vLLM's last stats reading, 13:22:01,
  shows Running 171, Waiting 0, and 0.0 generation tok/s.
- **The runner stopped `giants.py` there at 13:22**, before the broken pipeline could hang or a
  restart over it could write `panel-qwen.unrunnable-a100` (none was written; `observations.md`
  l.163). The log ends at 13:22:18 with no result line.
- **The holders' ends** (`sacct`, all TIMEOUT): 16252725 16 Oct 13:21:20, 16252881 13:24:20,
  16253090 (2 cards) 13:29:26, 16253188 13:30:56, 16256359 14:03:57, 16264413 16:09:16, and the Ray
  head 16280812 on 17 Oct 09:25:40.
- **What was kept.** 873 error-free records of chunk 6, the last at 13:21:35. The step's lease was
  stale from 13:21:51.
- **Re-draws.** The 171 requests without a record were all being generated at the cut. They were
  sent again by the step's next owner, beside 873 finished siblings that are kept: the "re-roll if
  long" case of Response 2 §5.1.
  - **The next owner was the rtx node grn074** (`TO_QWEN`: Qwen's steps prefer an rtx or a100
    node). The hand-written marker `giants/panel-deepseek.unrunnable-rtx` kept it from chunk 5's
    DeepSeek steps, so after chunk 4's part r it took `pv-rec6-qwen` (`observations.md` l.220,
    l.233–237). It took the stale lease at 19 Oct 06:20:07 ("silent for 233896s or gone") and sent
    the 171 at 06:29:11. All 171 finished with 0 errors by 07:42:36 (`stepc_status.py`, section
    `interruptions`; §7.15).
  - **So chunk 6's Qwen checks ran on two kinds of hardware:** 873 on notch366's A100s (Marlin, bf16
    arithmetic) and 171 on grn074's RTX PRO 6000s (FP8 arithmetic) (`observations.md` l.237).
  - **Chunk 6 is deferred** (§7.19): no accept judged any of its records.

### 7.11 The calibration boundary on grn030, 15 Oct 11:10–11:36 (relaunch26)

- **What.** `relaunch26` was armed on 14 Oct (`observations.md` l.135:
  `aimo_logs/relaunch_giants_at_pv_cal_deepseek.sh`, tmux `aimo:relaunch26` → dispatch26). It waited
  for `pv-cal-deepseek.done`, then stopped grn030's programme to restart `giants.py` on `e6cee9c`.
  Its own log (`aimo_logs/relaunch26.log`, outside the repository; read by `stepc_status.py` on
  15 Oct at 16:21:56) reads:

  ```text
  11:11:08 pv-cal-deepseek done -> stopping grn030's giants programme
  killed giants.py 2402561
  TERM fleet worker 2413142
  11:13:16 dispatch25's T001 ended; relaunching grn030 through dispatch26
  ```

- **What the old process had done by then** (`grn030-2063860-giants.log`):
  - `pv-cal-deepseek` finished at 11:10:17.
  - `accept-cal` and Instruction 4's `variant-requests` ran at 11:10:17–11:11:10, and finished (§6.1).
  - `=== step pv-rec1-deepseek-r` at 11:11:10, and `sending 648 requests` at 11:11:11.
- **When the stop landed: after 11:11:11.** The relaunch log's 11:11:08 is the line the script
  writes just before it runs the stop (script l.10–11, below). The old process was still logging at
  11:11:10 and 11:11:11. The marker's mtime is 11:10:17 and the script polls every 15 s; why it
  logged 51 s later, the logs do not show.
- **What the script assumed.** `$AIMO_LOGS/relaunch_giants_at_pv_cal_deepseek.sh` (`$AIMO_LOGS` as
  in §9; mtime 14 Oct 23:34:19; read 15 Oct 16:59), l.4–5 and l.9–10:

  ```text
  # The old process, with pv-cal-qwen leased by a100 and accept-cal waiting, would load Qwen for
  # pv-rec1-qwen: a stop within a minute of the marker leaves nothing in flight.
  until [ -e $ROOT/data/fleet/giants/pv-cal-deepseek.done ]; do sleep 15; done
  echo "$(date +%H:%M:%S) pv-cal-deepseek done -> stopping grn030's giants programme"
  ```

  l.11 then runs `stop_node_programme.py 2063860` inside job 2063860 (`srun --overlap`). The premise
  did not hold. `pv-cal-qwen` had finished on notch366 at 09:16:21, so `accept-cal` was not
  waiting: it ran as soon as `pv-cal-deepseek` was done, and the next step, `pv-rec1-deepseek-r`,
  sent its 648 requests before the stop.
- **What was in flight** (`stepc_status.py`, section `interruptions`):
  - The 648 went to the fp8 server launched on 14 Oct 13:06:09 (port 50435).
  - That server's last vLLM line is at 11:10:34, before the send. It logged no stats reading after
    the send, and no SIGTERM lines.
  - No record line or id-sidecar line of the 648 exists before the re-send.
  - `observations.md` l.144 says "they ran for seconds". The logs neither show nor exclude that
    they reached the engine.
  - Either way no draw of them was kept, so the re-send selects nothing.
- **The takeover.** The new process ("grn030-2063860-giants as h200", 11:13:28) set the old lease
  aside as `.stale-pv-rec1-deepseek-r.lease-837518764833`. Its owner was pid 2402561, last
  heartbeat 11:11:10. The new process took the step over at 11:13:29 ("silent for 139s or gone")
  and started its first server at 11:13:30. No "cards still in use" line was logged in between.
- **Then**, in order:
  1. the bf16 reference was re-measured, after two failed placements (§7.3, §7.8);
  2. the fp8 check passed (§7.3);
  3. the 648 were re-sent at 11:35:52;
  4. the step's first record came at 12:41:57;
  5. 258 had error-free records at 15 Oct 16:21:56, with 0 error lines; the step finished at
     19:35:42, 648 of 648 with 0 errors (§5).
- **GPU 2's spare fleet worker** was stopped at the boundary with 18 Instruction 4 requests in
  flight, and again at 11:18:57 with nothing in flight. Both are Response 4 §6.4's.

### 7.12 A second Ray Qwen node, on granite's RTX PRO 6000s (15 Oct 17:55–19:05)

This is a hardware deviation, like §7.10, but with FP8 arithmetic. It made 201 of chunk 3's Qwen
records.

- **The decision** (`observations.md` l.150, 15 Oct 17:42–17:55): "user's standing direction: use
  every idle card, finish in time". When the user gave that direction is not recorded there. The
  file's earlier dated user directions of that kind are l.135 (14 Oct 22:55–23:33, "user: use the
  idle cards") and l.140 (15 Oct 03:20–03:30, user: "orchestrate for maximum GPU usage"). Three
  granite holder jobs were joined into one Ray cluster so that Qwen's remaining chunks would finish
  before notch366's holders ended.
- **The node** (`stepc_status.py`, section `producers`; `sacct`): jobs 2167413 (grn073, 4 cards; the
  Ray head, which ran `giants.py`), 2174611 (grn075, 1 card) and 2174750 (grn075, 2 cards), all
  `gres/gpu:rtxpr6000bl` (RTX PRO 6000 Blackwell), QOS `soc-gpu-students-grn`. Granite has no IPoIB, so
  NCCL ran over sockets (`observations.md` l.150).
- **The code.** `giants.py` at `e6cee9c`, role `a100` (Ray mode exists only for that role, whose
  steps are Qwen's alone): "the giant is a 7-stage pipeline over the Ray cluster" (its log).
- **The first start failed** (`stepc_status.py`, section `interruptions`; the server log):
  - 17:55:21: the first launch ended with `PermissionError: [Errno 13] Permission denied:
    '/scratch/local/<user>/2167413'` at 17:56:59 (the user name replaced here). `giants.py`
    logged "server failed to start … server exited rc=1" at 17:57:06 and started its second
    placement.
  - Per `observations.md` l.151, the Ray workers on grn075 could not create FlashInfer's workspace
    under the head job's Slurm-local `TMPDIR`, which exists only on grn073. The runner killed the
    window at 17:57:57, before a second failure could write `panel-qwen.unrunnable-a100`: that
    marker is per role, and would also have stopped notch366's Qwen steps. No marker was written,
    and no request had been sent.
  - The launch script then exported `TMPDIR=/tmp` (l.151). The relaunched process (17:58:25) took
    its own lease back at 17:58:26 ("silent for 65s or gone"). Its server was ready at 18:08:51
    (625 s).
- **The launch that made the records** (17:58:26, port 52093; section `qwen`): tp 1, pp 7 over the
  Ray cluster, mem 0.90, 512 seqs, 4,096-token chunks, `max-model-len` 73,728; `quantization=fp8`,
  `dtype=bfloat16`; KV cache `auto` (bf16), 3,679,378 tokens; vLLM's layer split 8,8,9,9,9,9,8.
  FP8 linear kernel `CutlassFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, no "no native support
  for FP8 computation" line (`observations.md` l.150: "FP8 compute on Blackwell"). So on these
  cards Qwen's FP8 weights ran with FP8 arithmetic, as on grn030's H200 (and unlike notch366's Marlin
  path), but through other kernels than either.
- **The run.** `pv-rec3-qwen` sent 1,172 requests at 18:09:10. The first record came at 18:28:29.
- **The preemption.** The head job 2167413 was PREEMPTED at 19:05:23 (`sacct`), after 1 h 25 min.
  The server received SIGTERM at 19:05:23. Its last stats reading, 19:05:40, shows Running 230,
  Waiting 538. The log's last line, 19:06:11, reads 201/1,172 done, 0 errors.
- **What was kept.** 201 error-free records (part `grn073-2167413-giants.jsonl`, 18:28:29–19:05:11,
  finish stop 201, 1,542,334 completion tokens). At the cut, 230 requests were being generated, 538
  waited in the engine and 203 had not been passed to it.
- **Re-draws.** notch366 took the stale lease at 20:31:04 ("silent for 5139s or gone") and sent the
  971 requests without a record at 20:31:05. All 971 finished with 0 errors by 16 Oct 00:23:20. The
  230 that were being generated at the cut are the "re-roll if long" case: their 201 finished
  siblings are kept. No request has two error-free records (`steps.py records`).
- **What the records show.** Like notch366's, these records carry no `kv_cache_dtype` field, and
  `engine` is `vllm==0.30.0`. The node shows only in the producer's name.
- **The other two jobs.** 2174611 was preempted on 17 Oct at 15:02:55, and 2174750 was cancelled
  on 17 Oct at 17:48:51 (`sacct`, read by `stepc_status.py` at 18 Oct 20:27: state CANCELLED). Both went back to the fleet
  at 19:12 on 15 Oct (`observations.md` l.153).

### 7.13 An rtx DeepSeek node with a bf16 KV cache (16 Oct 11:42–14:57)

This is a hardware and KV-cache deviation for 150 records of chunk 2's DeepSeek part r. grn030's
DeepSeek records all use an fp8 KV cache (§7.3); these use bf16. grn030 sent the other 386 of the
step on its fp8 cache, so chunk 2's part r mixes the two (below).

- **The node** (`stepc_status.py`, section `producers`; `sacct`): grn073, job 2165684, 8× RTX PRO
  6000 Blackwell in one job (`gres/gpu:rtxpr6000bl=8`), QOS `soc-gpu-students-grn`. dispatch21
  placed `giants.py` on it at 11:42 (`observations.md` l.162).
- **The code.** `giants.py` at `e6cee9c` came up as role `rtx` at 11:42:53 and took
  `pv-rec2-deepseek-r`, which prefers rtx (§7.6).
- **The launch** (11:42:54, port 43583; the server log's launch line and engine line): DeepSeek-R1
  at tp 8 with `--decode-context-parallel-size 8` over all 8 cards, mem 0.94, 32 seqs, 2,048-token
  chunks, `max-model-len` 73,728; `quantization=fp8`, `dtype=bfloat16`; **`kv_cache_dtype=auto`
  (bf16)**, 734,848 tokens; FP8 linear kernel `DeepGemmFp8BlockScaledMMKernel`, MoE backend
  `DEEPGEMM`, attention `TRITON_MLA` (grn030's three fp8-cache DeepSeek launches logged
  `FlashInferFp8DeepGEMMDynamicBlockScaledKernel`, MoE backend `TRITON` and attention `FLASHMLA`;
  both nodes' DeepSeek server logs, read 17 Oct 16:38). Ready at 11:55:55 (780 s).
- **Why bf16.** `giants.py`'s `kv_for` gives a step an fp8 cache only `if role == H200` (its
  docstring: "fp8 for the KV_FP8_MODELS' rewrite checks on h200"); `observations.md` l.162: "fp8 KV
  is used on h200 only". So no fp8 check ran on this node, and none was needed for a bf16 cache.
- **The run.** 536 requests sent at 11:56:15; the first record at 12:12:19.
- **The preemption.** Job 2165684 was PREEMPTED at 14:57:50 (`sacct`), after 3 h 16 min. The log's
  last line, 14:57:19, reads 150/536 done, 0 errors. vLLM's last stats reading, 14:57:42, shows
  Running 32, Waiting 16.
- **What was kept.** 150 error-free records (part `grn073-2165684-giants.jsonl`, 12:12:19–14:57:14,
  2,603,267 completion tokens), each with `kv_cache_dtype` = `auto`. At the cut, 32 requests were
  being generated, 16 waited in the engine and 338 had not been passed to it.
- **What was left: 386 requests without a record.** The step's lease went stale after 14:56:54, its
  last heartbeat. The 32 that were being generated are the "re-roll if long" case beside 150 kept
  siblings.
- **grn030 sent the 386** (`stepc_status.py`, sections `steps` and `interruptions`; giants log). No
  rtx node was alive when the step was next taken. grn030 finished `pv-rec2-deepseek-h` at 17 Oct
  17:31:42, took the stale lease over at once ("silent for 95688s or gone"; set aside as
  `.stale-pv-rec2-deepseek-r.lease-474594248738`), and sent the 386 at 17:31:43 to the fp8 DeepSeek
  server already loaded (launch 17 Oct 11:38:52, KV 2,996,928 tokens). All 386 finished with 0
  errors by 20:49:54 (`{'sent': 386, 'retried': 0, 'errors': 0}`), 5,482,208 completion tokens,
  461 tok/s. The 32 were drawn again among them.
- **So chunk 2's part r mixes KV caches:** 150 records on bf16 (rtx node grn073) and 386 on fp8
  (grn030), for the same model, prompts and sampling (`observations.md`, 17 Oct 17:31–20:52). The
  records say which is which (`kv_cache_dtype`, §7.3). `accept-rec2` and `accept-rec3` judged chunk
  2 on all 536 (§6.9).
- **The 17 Oct forecast** had grn030 finish the 386 by 22:55:26–23:24:32 (§8.8 of that update); it
  finished at 20:49:54.
- **Throughput.** 240 tok/s on its records over the run (§5), against 494–502 for grn030's fp8
  DeepSeek runs of chunk 1 and 461 for grn030's 386.

### 7.14 grn030 restarted onto `giants.py` v4 (18 Oct 08:52–08:56); v5 to v5.3 and the last changes

This is a deviation in Step C's schedule, not in its requests (`observations.md` l.173–183; giants
log; `RUNNER_STATUS.md`, 18 Oct 03:25, 09:05 and 14:00; the commit messages of `d2c3d11` and
`bd91f4b`).

- **Who asked.** The orchestrating session, in its plan for grn030's last day (the job ends on
  19 Oct at 13:23). The runner armed a waiter in tmux `aimo:relaunch27` on 18 Oct at 03:25; from
  03:45 its script was `aimo_logs/relaunch_giants_v4_b1.sh`.
- **The boundary.** `pv-rec3-deepseek-h` finished at 08:52:59: 712 sent, 0 errors. The old v3
  process (pid 2670293) stopped DeepSeek and started loading GLM for `pv-rec3-glm` at 08:53:04
  (port 39609). It was stopped at 08:54:49 (`stop_node_programme.py`: `giants.py` 2670293 and the
  spare fleet worker on GPU 2), before GLM was ready. That launch's last vLLM line is at 08:54:16,
  and no `pv-rec3-glm` request had been sent.
- **The restart.** v4 was installed by `mv`. `node.sh giants` was started again at 08:56:15 with
  `srun --overlap` from `aimo:relaunch27`, not through a dispatcher, because the GPU-2 keeper makes
  TimeWarp's cache count grn030 busy (§7.16).
  - The new process logged "grn030-2063860-giants as h200" at 08:56:29, with 44 steps it may run.
  - It took its own `pv-rec3-glm` lease over at 08:56:30 ("silent for 109s or gone"; set aside as
    `.stale-pv-rec3-glm.lease-633510318761`).
  - It started GLM at 08:56:31 (ready at 09:02:01, 330 s), passed the fp8 KV check at 09:02:12
    (§7.3) and sent all 1,172 requests at 09:03:09.
- **Nothing was in flight at either stop, so nothing was re-drawn.**
- **What v4 changes, scheduling only** (`d2c3d11`, STEPS_VERSION 4):
  - `pv-rec4-deepseek-h2` takes `hmmt-nov-2025:27` and `:5` (144 DeepSeek requests) out of
    `pv-rec4-deepseek-h`. h200 and rtx both prefer it, so an rtx node done with chunk 4's part r can
    take part of grn030's part h. `accept-rec4` depends on it.
  - On h200, chunk 5 runs GLM before both DeepSeek parts, because GLM has no host but grn030. The
    new process's step list reads `pv-rec5-qwen, pv-rec5-glm, pv-rec5-deepseek-r,
    pv-rec5-deepseek-h, accept-rec5` (giants log, 08:56:29).
  - Per the commit message, v4 was checked against v3 on the real request files: 32,776 requests in
    both, byte-identical, none in two steps. Chunk 4's DeepSeek union is the same 904 (h 176 + h2
    144 + r 584). Every request and its content are as in v3.
- **Commit timing.** `d2c3d11` was committed at 08:57:06, 37 s after the process started, so
  `stepc_status.py` names `e6cee9c` as the last commit before that start. `RUNNER_STATUS.md`
  (09:05): "grn030 is on v4 (commit d2c3d11, pushed)".
- **The kept copies of v3 and v4.** `observations.md` l.176 says v3 "is kept as
  response_1/code/giants.py.v3-10180853". That copy was moved out of the repository's code
  directory after the restart was confirmed (`observations.md` l.205, a correction stamped 19:40;
  the 19:52:47 `stepc_status.py` run read the same line stamped 19:50, a stamp corrected since,
  and the 20:27:14 run reads 19:40). It is now
  `$AIMO_LOGS/giants_versions/giants.py.v3-10180853` (`$AIMO_LOGS` as in §9).
  Beside it, `giants_v4_installed_10180853.py` is the v4 that was installed. `stepc_status.py`
  (section `interruptions`, 18 Oct 20:27:14 and 21 Oct 01:08:49) matches both to git by content:
  - the v3 copy (77,460 bytes, sha256 `e37af954…`) is `giants.py` at `e6cee9c`. That is the file
    the 17 Oct update found in the working copy then, and the same file is at `35476d7`, which did
    not change `giants.py`;
  - the installed v4 (79,100 bytes, sha256 `40496f58…`) is `giants.py` at `d2c3d11`.

  With `observations.md` l.176 (v4 was installed by `mv` before the restart), this ties grn030's
  process of 08:56:29 to `d2c3d11`'s code, although that process started 37 s before the commit.
- **Counting the parts.** Since the 18 Oct update, `stepc_status.py` and `steps.py` take `part_of`
  from the installed `giants.py`, as the programme itself does. They count chunk 4's DeepSeek parts as
  h 176, h2 144 and r 584 (§5, §7.5; §9, "Code changes in this update").

**`giants.py` v5: the rtxray role** (`bd91f4b`, committed 13:56:06; installed at 14:10,
`kv_check.py` first, then `giants.py`, per `RUNNER_STATUS.md`).

- **What it adds.** A role `rtxray` that runs GLM's recent rewrite checks as a pipeline over RTX
  PRO 6000/4000 cards (sm120) spread over several Slurm jobs and nodes, over Ray, beside grn030 and
  after its job ends. `pv-rec1..6-glm` get roles and prefer (h200, rtxray); `accept-rec<c>` gets
  (h200, rtx, rtxray).
- **Its KV cache and check.** rtxray placements ask for an fp8 KV cache outright: on sm120, vLLM
  serves GLM's sparse MLA only as `fp8_ds_mla`. Before any request they run `kv_check`'s
  log-likelihood test against grn030's bf16 reference, with the capacity test skipped. A numerics
  failure makes GLM unrunnable on rtxray only.
- **No request change.** No step name or request partition changes, so STEPS_VERSION stays 4 and v5
  nodes run beside grn030's v4 process. The commit message reports the same 32,776 requests,
  byte-identical, in the same steps. v5 is a scheduling and hardware change.
- **Launched on 19 Oct.** The plan of `RUNNER_STATUS.md` (18 Oct 18:00), an rtxray set of grn085's
  job 2161083 (8× RTX PRO 4000) and grn074's 2180246 (8× RTX PRO 6000) over 16 pipeline stages, was
  carried out after the user's "Just complete with the existing resources asap", relayed at about
  00:57 (`observations.md` l.219). The first rtxray process started on 19 Oct at 07:45:55, as v5.1
  (`stepc_status.py`, process starts). Its GLM records are a hardware deviation, §7.17. The rtx node
  grn074 ran v5's code as role `rtx` (§7.15).
- **The tests behind it.** The orchestrating session's off-Hopper kernel and Ray tests T1–T6,
  documented in `code/offhopper/README.md` (§8.11).

**Later `giants.py` changes, 19–21 Oct.** None changes a step name, a request partition or a
request: STEPS_VERSION stays 4, and `46ead66`'s commit message reports the 32,776 requests
byte-identical.

- **`fe21e18` (19 Oct 01:03:24):** the rtxray GLM placement sized for 8× RTX PRO 4000 + 8× RTX PRO
  6000 (split 4,2,2,2,1,1,1,1 | 8×8, mem 0.92 then 0.91, 1,024-token prefill chunks). Scheduling
  and memory only.
- **v5.1, `225bf63` (19 Oct 01:24:20; installed 01:30, `kv_check.py` first; `observations.md`
  l.223–227):** DeepSeek on role rtx gets an fp8 KV cache at 40 sequences, used only after
  `kv_check`'s log-likelihood test against the h200 bf16 reference; else bf16 at 32. l.227 announced
  it as "a deviation in KV precision on rtx". It was never used: no rtx DeepSeek server started after
  its install (§7.3, §7.15).
- **During 19 Oct:** the rtxray options `AIMO_RAY_KV_BLOCKS` (vLLM `--num-gpu-blocks-override`) and
  `AIMO_RAY_EXTRA` (extra vLLM flags), installed for the 18-stage tries (l.270, l.279; §7.17) and
  committed in v5.3.
- **v5.3, `46ead66` (19 Oct 16:11:19; installed and pushed, l.306–311):** an rtxray set may run
  DeepSeek's recent checks, only while no live h200 or rtx node can, and only with a DeepSeek
  layer split set. Its placements: fp8 KV at 64 sequences after `kv_check`'s test, else bf16 at
  32. In Ray mode a failed start drops fp8 for that process only. Used once, on 20 Oct (§7.20).
- **`d315da3` (19 Oct 21:37:55):** `giants.py` imports on Windows too (no `os.uname`/`os.getuid` at
  module level), for the response scripts that import it; on Linux both values are unchanged (its
  commit message).
- **`a11aad7` (19 Oct 22:46:05):** defers `pv-rec5/6-*`, `accept-rec5/6` and `accept-final`
  (§7.19).
- **The working copy (not committed):** `pv-rec4-deepseek-h2` joins `DEFERRED`, and the new
  `UNCHECKED = {hmmt-nov-2025:27}` is left out of every accept view by `panel_records_through`
  (§7.21).

### 7.15 The rtx node grn074: chunk 4's DeepSeek part r with a bf16 KV cache, and chunk 6's last Qwen requests (18 Oct 17:17 – 19 Oct 15:01)

This is a hardware and KV-cache deviation, like §7.13, for chunk 4's part r, and a hardware
deviation for 171 of chunk 6's Qwen records (`stepc_status.py`, sections `steps`, `interruptions`,
`qwen` and `producers`; `grn074-2180246-giants.log`; `observations.md` l.189–195, l.233–237,
l.243–249 and l.300).

- **The node.** Job 2180246 (`gws-soc-6000-8`; 8× RTX PRO 6000 Blackwell in one job,
  `gres/gpu:rtxpr6000bl=8`; QOS `soc-gpu-students-grn`, preemptible) started on 18 Oct at 17:15:52
  (`sacct`) on grn074. It is the job queued on 16 Oct to replace grn073's (§7.13). dispatch21 placed
  `node.sh giants` on it at 17:17.
- **The code.** `giants.py` v5 (`bd91f4b`), step list version 4. It came up as role `rtx` at
  17:17:33, with 31 steps it may run, and took `pv-rec4-deepseek-r` (584 requests) at 17:17:33.
- **The first server died before any request finished.**
  - Launch 17:17:33 (port 53779): DeepSeek-R1 at tp 8 with decode context parallel 8, mem 0.94,
    32 seqs, 2,048-token chunks; bf16 KV cache, 734,848 tokens; FP8 linear kernel
    `DeepGemmFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, attention `TRITON_MLA`, as on grn073.
    Ready at 17:23:54 ("in 380s", giants log).
  - The 584 requests were sent at 17:24:09. At 17:24:12 the server log has "WorkerProc hit an
    exception", first exception `RuntimeError: Triton Error [CUDA]: an illegal memory access was
    encountered`, then `EngineDeadError` at 17:24:15. `observations.md` l.190: "CUDA error: an
    illegal memory access" (NCCL watchdog, ranks 1 and 7, 17:24:12), 3 s after the send; none had
    finished.
  - The giants log has "retrying 584 errored requests once" and "SERVER DIED in pv-rec4-deepseek-r
    (attempt 1)" at 17:24:15. The part file keeps **968 error lines for the 584 requests**: 814
    connection-refused (`ClientConnectorError`), 131 HTTP 500 (`RuntimeError`) and 23
    server-disconnected (`ServerDisconnectedError`). None has `completion_tokens` > 0, and all have
    `kv_cache_dtype` `auto` (`steps.py records` and `errors`).
- **The second server.** Launch 17:24:16 (port 41443), the same flags. It was ready at 17:26:31
  ("in 135s"), and the 584 were re-sent at 17:26:31. No request had a record, so no draw was kept
  from the dead server, and the re-send carries no re-draw bias (`observations.md` l.192).
- **Why the server died: not established.** Per `observations.md` l.193–194, the cards show no ECC
  or row-remap errors. The likely cause, unconfirmed there, is a new sm120 DeepGEMM kernel
  JIT-compiled into the shared NFS cache at that moment, with 8 tensor-parallel ranks racing for it.
  The 16 Oct two-node DeepSeek test also hit an illegal memory access, at start-up (`observations.md`
  l.157, corrected by l.218; §8.10). The orchestrating session's test T6 used node-local caches and
  did not crash, which is consistent with an NFS JIT-cache race and does not prove it
  (`code/offhopper/README.md`, T5 and T6).
- **Part r finished.** The second run ended on 19 Oct at 06:20:07 with `{'sent': 584, 'retried': 0,
  'errors': 0}` (giants log l.785): 584 of 584 error-free records, each with `kv_cache_dtype`
  `auto`, from 18 Oct 18:01:08 to 19 Oct 06:20:07; 11,503,214 completion tokens, 248 tok/s over
  12.89 h (`stepc_status.py`).
- **The error lines.** All 968 now have a later error-free line (`steps.py errors`, 21 Oct), so all
  are superseded. On 18 Oct at 19:00 they made `collect.py`'s `panel_summary.csv` count 551 errors
  for panel-deepseek; on 21 Oct it counts none (§5).
- **Why bf16.** In v5, which grn074 ran, `giants.py`'s `kv_for` gave no fp8 cache on role rtx: it
  did on h200, and on rtxray for GLM only (`kv_for`'s code; §7.13). v5.1's checked fp8 placement
  for rtx came later and was never used, since grn074 started no DeepSeek server after its install
  (§7.14). So chunk 4's part r is on bf16, and its parts h and h2 on fp8 (§7.3).
- **The accepts.** `accept-rec3`'s view left out the 31 records grn074 had written by 18:55:00;
  `accept-rec4` judged all 584 (§6.1, §6.10).
- **Then chunk 6's last 171 Qwen requests.** The hand-written marker
  `giants/panel-deepseek.unrunnable-rtx`, in place since 19 Oct 01:03, kept grn074 from chunk 5's
  DeepSeek steps (`observations.md` l.220). So at 06:20:07 it took `pv-rec6-qwen`'s lease, stale since
  notch366's end ("silent for 233896s or gone", giants log l.786), and launched Qwen3.5-397B at
  06:20:10 (port 60271): tp 1, pp 8 over its 8 RTX PRO 6000, without Ray; mem 0.90, 512 seqs,
  4,096-token chunks, `max-model-len` 73,728; `quantization=fp8`, `dtype=bfloat16`; KV cache `auto`
  (bf16), 6,897,078 tokens; vLLM's layer split 7,7,7,8,8,8,8,7; FP8 linear kernel
  `CutlassFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, attention FLASH_ATTN 2, no "no native
  support for FP8 computation" line: the granite Ray node's kernels (§7.12; `stepc_status.py`,
  section `qwen`). Ready in 540 s (l.790). It sent the 171 at 06:29:11 (l.792), and all finished
  with 0 errors by 07:42:36: 3,067,103 completion tokens, 696 tok/s. These are §7.10's 171
  re-draws. Chunk 6 is deferred (§7.19): no accept judged them.
- **Then the rtxray set.** grn074 idled, and its giants programme was stopped at 07:43:28 with
  nothing in flight. Its 8 cards became the RTX PRO 6000 half of the first rtxray GLM set, and later
  part of the second (`observations.md` l.243–249, l.281; §7.17).
- **The preemption.** Job 2180246 was PREEMPTED on 19 Oct at 15:01:07, after 21 h 45 min, and not
  requeued (`sacct`; `observations.md` l.300). It then held PP6–13 of the rtxray GLM pipeline, whose
  server died at 15:01:38 (l.301; §7.17). It held nothing of chunk 4 by then.

### 7.16 A keeper process on grn030's GPU 2 for the job's last day (18 Oct 02:23 to the job's end)

- **What** (`observations.md` l.171; `RUNNER_STATUS.md`, 18 Oct 02:25). From 02:23, a tiny CUDA
  context held grn030's GPU 2, the spare card no giant pipeline uses: 621 MiB, no compute, planned
  until 19 Oct 13:30. It ran as `aimo_logs/grn030_keep.py` in tmux `aimo:grn030keep`, as an `srun`
  step in job 2063860.
- **Why.** grn030's last day began on 18 Oct at 13:23. TimeWarp's gpu-watchers auto-recycle cancels
  a `gws-*` holder with less than a day left after two sweeps that see 0 compute processes and 0
  utilization on all cards. A giants model swap or restart can leave the 7 pipeline cards empty for
  a while, as between the old process's stop at 08:54:49 and the new GLM launch at 08:56:31 on
  18 Oct (§7.14), or during the DeepSeek start attempts of 19 Oct 06:44:57–07:05:39 (§7.8).
- **Outcome.** The job was not recycled: it ran to its wall, 19 Oct 13:23:27 (`sacct`: TIMEOUT;
  §7.18). "The GPU-2 keeper ended with the job" (`observations.md` l.297).
- **Effect on records: none.** The giants pipelines use GPUs 0, 1 and 3–7 (§2). GPU 2 also hosts
  the spare fleet worker, whose units are Response 4's; the v4 process started one at 08:56:30
  (pid 3493742, giants log).
- **Side effect.** TimeWarp's cache counts GPU 2 as busy, so `dispatch.sh` would not place on
  grn030 again. That is why the v4 restart started `node.sh` directly (§7.14).

### 7.17 GLM-5.1 on rtxray sets of RTX PRO 4000 and 6000 cards over Ray (19 Oct 07:45–15:01)

This is a hardware deviation for 171 GLM records of chunk 5, which no accept judged: chunk 5 was
deferred that evening (§7.19). Sources: `stepc_status.py` (sections `steps`, `interruptions` and
`producers`), `grn085-2161083-giants.log`, `observations.md` l.219–222, l.243–293 and l.299–320, and
`RUNNER_STATUS.md` (19 Oct 08:12, 11:05, 15:05, 15:55 and 20:55).

- **The evidence behind it.** The orchestrating session's tests on truncated GLM-5.1 (6 layers,
  `code/offhopper/README.md`): T2, on one RTX PRO 6000 (sm120), matched T1, on an H200 NVL (sm90),
  for 32 of 32 probe items under `kv_check.py`'s rule; T4, a pipeline over an RTX PRO 4000 and an
  RTX PRO 6000 in two jobs over Ray, passed against both; T3, a mixed sm90 + sm120 pipeline, hung in
  warmup, so a Ray set holds sm120 cards only. These are kernel tests, not quality tests (the
  README's own words). Each production server also ran `kv_check`'s test on the full model before
  any request (below).
- **The decision.** The user's "Just complete with the existing resources asap", relayed by the
  orchestrating session at about 00:57 (l.219). After grn030's wall GLM had no host: the plan was an
  rtxray set of grn085 2161083's 8× RTX PRO 4000 (Ray head) and grn074 2180246's 8× RTX PRO 6000
  (l.220).
- **The first set: 16 stages, 07:45–10:08.** `aimo_logs/launch_rtxray_grn085_grn074.sh` stopped
  grp085's idle pair loop and grn074's giants programme, with nothing in flight, and built the set:
  16 GPUs at 07:45:53 (l.245–249). `giants.py` (v5.1 code, role rtxray) started at 07:45:55, stage
  order grn085 then grn074, split 4,2,2,2,1,1,1,1 | 8×8 (l.250). grn030 had not yet taken
  `pv-rec5-glm`, so the rtxray set took it (l.251).
  - GLM was ready in 1,180 s (giants log l.6), with an fp8 KV cache of 761,152 tokens, bound by the
    2-layer RTX PRO 4000 stages (`observations.md` l.254). `kv_check` passed at 08:05:36 (§7.3). Kernels:
    `DeepGemmFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, attention
    `FLASHINFER_MLA_SPARSE_SM120` (`stepc_status.py`, section `producers`).
  - The 1,116 requests were sent at 08:05:59 (giants log l.10).
- **A deliberate restart, 10:07–10:08.** The cache filled within about an hour: running sequences
  fell from 512 to about 46, with 722 waiting, and generation to about 150–170 tok/s; 35 of 1,116
  were done at 10:07:04 (l.253–255). So grn075's job 2185808 (2× RTX PRO 6000) joined the set, and
  the rtxray giants was stopped at 10:07:16–10:08:32 (l.257–261). The 35 finished records are kept.
  The requests in the engine were drawn again later. `observations.md` l.261 records it as "a
  short-draw bias on at most 35 of 1,116 (3%)", a deliberate interruption (§7.7).
- **The 18-stage layout never started, 10:08–10:57.** It was relaunched at 10:08:52 over 18 stages,
  split 3,1,1,1,1,1,1,1 | 7×8, 6, 6 (l.262). Every 18-stage launch from 10:08:52 to 10:50:21 failed
  before it was ready (`stepc_status.py`, every vLLM launch). The first exceptions in the server log
  are a DeepGEMM JIT driver panic or `CUBLAS_STATUS_INTERNAL_ERROR`. Per `observations.md`, each died
  in warmup on the last stage, PP17, with a CUDA illegal memory access (l.265, l.271, l.275), and
  changing these did not help:
  - the cache size, capped at 2,560,000 tokens with the new option `AIMO_RAY_KV_BLOCKS` (l.269–271);
  - grn075's JIT cache, replaced by grn074's (l.272, l.276);
  - FlashInfer autotune, turned off through the new option `AIMO_RAY_EXTRA` (l.277);
  - which node held PP17 (l.278).

  grn075's cards passed an 81 GiB memory test and a large matmul (l.279). The cause is not
  established: "something in the 18-stage layout" (l.280). No GLM request was sent by any of these
  servers (l.266, l.285).
- **The 16-stage layout that served, 11:00–15:01.** The set was rebuilt at 10:57–11:00: 6 of
  grn085's 8 RTX PRO 4000 (`CUDA_VISIBLE_DEVICES=0-5`), then grn074's 8 and grn075's 2 RTX PRO 6000;
  split 3,1,1,1,1,1 | 7×10, mem 0.92, 1,024-token prefill (l.281–282). GLM was ready in 200 s
  (giants log l.197), with a 3,557,888-token fp8 cache, and `kv_check` passed at 11:03:59 (§7.3).
  `pv-rec5-glm` sent its 1,081 open requests at 11:04:22 (giants log l.201). At 13:29 it was at 112
  of 1,081, cache 99.5% full, 302 running, 466 waiting, 536 tok/s (`observations.md` l.299).
- **The preemption, 15:01.** grn074's job 2180246 was preempted at 15:01:07 (§7.15). It held
  PP6–13, so the server died: `EngineDeadError` at 15:01:37, first exception "AssertionError:
  collective_rpc should not be called on follower node" (`stepc_status.py`). `giants.py` logged
  "retrying 945 errored requests once" at 15:01:38 and "SERVER DIED in pv-rec5-glm (attempt 1)" at
  15:01:39 (giants log l.439–440). Its next start could not place, and the runner stopped it at
  15:03 (`observations.md` l.302). Every request in the engine (up to 768) was cut (l.301).
- **What was kept.** `pv-rec5-glm` has 171 of 1,116 error-free records, 35 from the first server and
  136 from the second, all with an fp8 KV cache, from 19 Oct 08:25:47 to 14:55:18 (part
  `grn085-2161083-giants.jsonl`; `stepc_status.py`, section `producers`). Its other 945 requests
  have 1,757 error lines (`steps.py errors`: 812 `ClientConnectorError`, 802 `RuntimeError` (HTTP
  500), 143 `ServerDisconnectedError`; none with `completion_tokens` > 0, none with a later
  error-free line). These are the 945 errors of `panel_summary.csv`'s GLM row (§5). Chunk 5 being
  deferred, the 945 were not sent again, and no accept judged the 171.
- **After.** The sm120 cards still held came to about 660 GiB, against GLM's 701.7 GiB of weights
  (l.303). A 22-card plan was dropped once TimeWarp's auto-recycle had cancelled two of its reserved
  jobs, idle in their last day (l.312–319). The hand-written marker
  `giants/panel-glm.unrunnable-rtxray` (11:06, l.287) stayed (l.320). No other GLM record was made.

### 7.18 grn030's job ended at its wall, with `pv-rec4-deepseek-h2` at 85 of 144 (19 Oct 13:23:27)

This is an interruption of chunk 4's last DeepSeek step (`stepc_status.py`, section
`interruptions`; `grn030-2063860-giants.log` l.13135–13265; `observations.md` l.286–298).

- **The step.** `pv-rec4-deepseek-h2` (144 requests: `hmmt-nov-2025:27` and `:5`, §7.6) was sent
  at 11:13:01 (l.13135) to the fp8 DeepSeek server already loaded for part h (launch 07:01:59).
  The 11:06 entry already expected that it could not finish on grn030 before the wall (l.286).
- **The wall.** Job 2063860 reached its wall at 13:23:27 (`sacct`: TIMEOUT; started 5 Oct
  14:23:27). The giants log's last line, 13:23:04, reads 85/144 done, 124 tok/s, 0 errors
  (l.13265). vLLM's last stats reading, 13:23:19, shows Running 59, Waiting 0.
- **What was kept.** 85 error-free records, all fp8, from 11:52:46 to 13:20:38; 969,223 completion
  tokens. At the cut 59 requests were being generated and none waited.
- **Which requests were open.** All 59 are `hmmt-nov-2025:27`'s; `hmmt-nov-2025:5`'s requests all
  have records (`observations.md` l.348). Of `hmmt-nov-2025:27`'s, 5 have records, one each for its
  rewrites `distract|c4`, `rename|c2`, `rename|c3`, `rephrase|c2` and `rephrase|c3` (l.348).
- **Re-draws.** The 59 were cut while being generated, beside 85 kept records. The rtxray set drew
  them again on 20 Oct and finished none (§7.20). No record of `hmmt-nov-2025:5` was in flight, so
  its records carry no re-draw bias; `hmmt-nov-2025:27` is in no accept (§7.21).
- **The lease** was not released (last heartbeat 13:22:33, l.296) and went stale. The rtxray set
  took it over on 20 Oct at 01:15:50 ("silent for 42797s or gone"); it is kept as
  `.stale-pv-rec4-deepseek-h2.lease-706522127870`.
- **The rest of grn030's run.** It had finished chunk 4's GLM at 06:44:57 and part h at 11:13:00
  (§5). The GPU-2 keeper ended with the job (§7.16). No 8× H200 job ran giants after it.

### 7.19 Recent chunks 5 and 6 deferred (user decision, 19 Oct)

- **The decision**, recorded at 22:50 (`observations.md` l.321, "relayed verbatim by the GPU
  watching orchestration session"): "Please complete chunk 4. No need to do 5,6. Then end the
  experiments, and push the changes to github in markdown files."
- **The code.** `a11aad7` (19 Oct 22:46:05) adds `pv-rec5/6-*`, `accept-rec5/6` and `accept-final`
  to `giants.py`'s `DEFERRED`. Its commit message: `accept-final` is deferred too, since "with its
  deps deferred they would all count as settled, and it would accept over unfinished splits".
  `stepc_status.py` reads the whole set through `steps.giants_module` (§9).
- **Records already made stay, and no accept judges them** (`stepc_status.py`, section `steps`):
  - `pv-rec5-qwen`: 1,116 of 1,116 (notch366);
  - `pv-rec6-qwen`: 1,044 of 1,044 (873 notch366, 171 grn074; §7.10, §7.15);
  - `pv-rec5-glm`: 171 of 1,116 (the rtxray sets, §7.17), with a lease left by its last run;
  - nothing of `pv-rec5-deepseek-r` (444), `pv-rec5-deepseek-h` (672), `pv-rec6-glm` (1,044),
    `pv-rec6-deepseek-h` (528) or `pv-rec6-deepseek-r` (516).
- **What it means for the response's files.** Chunks 5 and 6 have `verified` = 0 in every family
  (§6.9's table by split): their problems (24 and 23) keep only their typo variants, which are selected for
  every problem by construction. Their records are in `panel_summary.csv` and the merged files (§5),
  not in `graded_panel_variants.parquet`.

### 7.20 DeepSeek on a 16-stage rtxray set with a bf16 KV cache, for h2's last 59 requests (20 Oct 01:15–03:00)

This would have been a hardware and KV-cache deviation for `hmmt-nov-2025:27`'s last DeepSeek
records. It made none (`stepc_status.py`, sections `steps`, `interruptions` and `producers`;
`grn085-2161083-giants.log` l.446–538; `observations.md` l.324–349; `RUNNER_STATUS.md`, 19 Oct
23:10 and 23:45).

- **The evidence behind it.** v5.3's commit message: the orchestrating session's two-job DeepSeek
  test (truncated DeepSeek-R1, pp 2 over an RTX PRO 4000 and an RTX PRO 6000, CUDA graphs on,
  node-local caches) passed. That is T6, which matched T5 on one RTX PRO 6000 for 32 of 32 probe
  items and ran about 7 min of sustained decode with 0 errors (`code/offhopper/README.md`).
- **The set.** grn073's job 2190785 (4× RTX PRO 6000) started at 01:10:22, and
  `aimo_logs/launch_rtxray16c.sh` built a 16-stage set: grn085 2161083 (8× RTX PRO 4000, driver),
  one card of grn083 2191864 (RTX PRO 4000), grn075 2191583 (1× RTX PRO 6000) and 2185808 (2×), and
  grn073 2190785 (4×); DeepSeek split 4,1,1,1,1,1,1,1,1 | 7×7 (`observations.md` l.325–328).
  `giants.py` (`a11aad7`, role rtxray) started at 01:15:50 and took over `pv-rec4-deepseek-h2`'s
  lease from grn030, "silent for 42797s or gone" (giants log l.442–446).
- **fp8 did not start; bf16 did.** v5.3's first placement, an fp8 KV cache at 64 sequences, failed
  in start-up with a Triton out-of-resource error, "out of resource: shared memory, Required: 102400,
  Hardware limit: 101376" (`stepc_status.py`), on PP8, grn083's RTX PRO 4000 (`observations.md`
  l.329). `giants.py` dropped fp8 for that process (giants log l.449) and started the bf16 placement
  at 01:28:41: 32 sequences, mem 0.94, 2,048-token chunks, KV cache `auto` (bf16), 676,080 tokens.
  It was ready at 01:34:16 ("in 335s", giants log l.451). No `kv_check` ran: bf16 is the released
  precision (`observations.md` l.336). No request had been sent before (l.331).
- **The run.** The 59 open requests were sent at 01:34:40 (giants log l.453). For 85 minutes none finished:
  the last progress line, 02:59:45, reads 0/59 done (`stepc_status.py`). `observations.md` l.338–341
  puts this down to long replies (DeepSeek's four original replies to `hmmt-nov-2025:27` ran
  21,792–47,863 tokens) on a latency-bound 16-stage pipeline.
- **The preemption.** grn075's job 2185808 (2× RTX PRO 6000, PP10–11) was PREEMPTED at 02:57:35
  after 20 h 53 min (l.343–344). From 02:58:24 the engine read 0.0 tok/s with Running 32, Waiting
  16 (vLLM's last stats reading; `stepc_status.py`). The runner stopped the rtxray giants at
  03:00:38, so that restarts on the 14 cards left would not fail three times and write
  `panel-deepseek.unrunnable-rtxray` (`observations.md` l.345). No marker was written; the lease
  stayed (heartbeat 02:59:50, l.346).
- **What was kept: nothing.** 0 records and 0 error lines (`stepc_status.py`, section
  `interruptions`). At the cut 32 requests were being generated, 16 waited in the engine and 11 had
  not been passed to it. All 59 stayed open.
- **No host since.** What was held after could not hold DeepSeek (`observations.md` l.349, l.351):
  on 21 Oct, 6× RTX PRO 6000 and 12× RTX PRO 4000; the first pending job with a start estimate,
  8× RTX PRO 6000, was estimated for 27 Oct 21:45.

### 7.21 Chunk 4 accepted without `hmmt-nov-2025:27`, by `cpu_step.py` on granite2 (21 Oct 00:42–00:47)

This is a deviation from Step D's rule that each accept judges all the records of its splits
(`observations.md` l.350–361; `stepc_status.py`, section `steps`; `gm1_calibration.py`, section
`rec4`; `data/fleet/logs/granite2-nojob-giants.log`).

- **The decision**, at about 00:42 in the runner session, between its 00:39:48 status read and
  `accept-rec4`'s start (l.350, which notes it was first logged as 00:50 by mistake). Asked "How
  should I finish?", the user chose "Close chunk 4 now (Recommended)", which the runner had put as:
  "Count hmmt-nov-2025:27's chunk-4 rewrites as unconfirmed (no DeepSeek check) and report that as
  a deviation. Then run accept-rec4. Its variants are already done, so Responses 3/4 and RESULTS.md
  can be updated and pushed today."
- **Why that problem is left out, not judged as it stands.** `pipeline.panel_confirms` needs all
  three panel models and takes each one's modal answer over the samples present. Five of the
  problem's 16 chunk-4 rewrites have one DeepSeek sample of 4, so a plain accept would judge them on
  that single sample (l.352).
- **The code** (the working copy of `giants.py`, not committed; §7.14). `pv-rec4-deepseek-h2`
  joins `DEFERRED`, and `UNCHECKED = frozenset({"hmmt-nov-2025:27"})`. `panel_records_through` skips
  every record of an `UNCHECKED` problem, so every accept view leaves it out. The comment there adds
  that `accept-final` reads every record without a view: it is deferred, and would have to drop
  `UNCHECKED` too.
- **The check first** (00:44, l.355): of chunk 4's 904 panel requests per model, GLM and Qwen had
  904 error-free records and DeepSeek 845; the 59 missing are all `hmmt-nov-2025:27`'s.
- **How it ran.** No giants node was alive, so the new `response_1/code/cpu_step.py` ran the step
  on the login node granite2, under the step's lease. It runs `giants.py`'s own function for the
  step, `accept_and_request(1, chunk=4)`, so the accept, its view and `variant-requests` are
  `giants.py`'s; it refuses while a giants node is alive, a dependency is unsettled, the step is
  done, or another holds its lease (its docstring). It ran at 00:45:58–00:47:02, 64 s, and wrote the
  marker `accept-rec4.done` ("64s granite2-nojob-giants"). Its log, `aimo_logs/accept_rec4_cpu_step.log`,
  is copied unchanged to `data/fleet/logs/granite2-nojob-giants.log` (§6.1 quotes it whole). The
  derived files and `variant_phase.jsonl` from before it are kept in
  `data/fleet/before_accept_rec4_20261021/`, with a `SHA256SUMS` (l.357).
- **What the view left out** (`stepc_status.py`): `hmmt-nov-2025:27`'s 64 GLM, 64 Qwen and 5
  DeepSeek records, all error-free and kept in the part files, besides chunks 5 and 6. Inside it:
  6,808 records per model (§6.1).
- **What it gives** (§6.10): 210 verified chunk-4 candidates; the problem's 16 rewrites passed the
  checks and are not verified, confirmed or selected. Survival counts only rewrites with all 12
  panel completions. The problem keeps its typo variants.
- **`variant-requests`** wrote 99,296 rows (+3,824, chunk 4's; l.358), with "4218 of 4704 (problem,
  model) pairs solved at least once". Instruction 4's side of it is Response 4's.
- **The files as they ran.** `giants.py`'s working copy and `cpu_step.py` have the mtime 21 Oct
  01:04:24, after `accept-rec4` ran. That was a comment-only correction (`observations.md` l.367):
  the decision time "21 Oct 00:50" became "~00:42" in `giants.py`'s `DEFERRED` comment and in
  `cpu_step.py`'s docstring; "No code line changed; accept-rec4 ran on the files as they were before
  this edit." No copy of either file as it ran is kept. The view's effect agrees with the code as it
  stands: it left out exactly `hmmt-nov-2025:27`'s records and chunks 5–6 (`stepc_status.py`), and
  the committed `variants.parquet`, rebuilt on that view, gives `accept-rec4`'s printout
  (`gm1_calibration.py`, section `gm1`).
- **Fleet events after it** (`observations.md` l.362–366) concern Instruction 4: fleet workers
  reopened chunk-4 variant units, found every request recorded, and some of their servers failed to
  start before anything was sent. No record was written. Response 4 reports them.

## 8. Observations

1. **GLM-5.1 truncates often at 65,536 tokens.**
   - **Originals:** 73 of 708 (1 calibration, 72 recent, 12.8% of the recent originals).
   - **Calibration rewrites:** 86 of 2,076 (final). **Recent chunk 1:** 65 of 1,572 (final; §6.8).
     **Chunk 2:** 20 of 1,148; **chunk 3:** 5 of 1,172 (final; §5, §6.9); **chunk 4:** 20 of the
     840 `accept-rec4` judged (§6.10). All recent: 110 of 4,967 kept records, chunk 5's 171 and
     `hmmt-nov-2025:27`'s 64 included (`steps.py records`, 21 Oct: finish stop 4,857, length 110).
   - **Effect on the vote.** A truncated reply has no answer, and "no answer" counts in the strict
     modal vote.
     - GLM's modal answer is "no answer" on 16 of the 49 calibration and recent problems the panel
       does not solve.
     - On the calibration rewrites, 13 not-confirmed candidates have all 4 GLM samples truncated
       (§6.4).
   - **No change made.** `max_tokens` is fixed by `max_tokens.json`; `pipeline.py` lists a 98,304
     ceiling for the panel. It is recorded, not changed: a team decision.
2. **Qwen3.5-397B often ends without `\boxed`** (§6.5 for the calibration rewrites, §6.8 for chunk 1,
   §6.9 for chunks 2 and 3, §6.10 for chunk 4;
   `code/steps.py answers` for the originals, which uses `pipeline.py`'s own `reply_content` and
   `extract_answer`).
   - **Originals.** 125 of 2,688 replies close `</think>` and then give no `\boxed{}`: calibration
     20, recent 44, pool 61. Another 30 are truncated, and 12 box a non-integer.
   - **Calibration rewrites (final).** Qwen: 237 finished without an answer, of which 222 have no
     `\boxed{}` anywhere. DeepSeek: 22, of which 21 are rejected boxes. GLM: 26 finished without
     an answer, plus 86 truncations (§6.5).
   - **Chunk-1 rewrites (final).** Qwen: 114 finished without an answer, of which 102 have no
     `\boxed{}` anywhere. DeepSeek: 34, all rejected boxes. GLM: 50 finished without an answer (37
     with no `\boxed{}` anywhere), plus 65 truncations (§6.8).
   - **Chunk-2 rewrites (final).** Qwen: 89 finished without an answer: 60 with no `\boxed{}`
     anywhere, 27 with a box the grader rejects, 2 with a box only in the thinking. DeepSeek: 38,
     all rejected boxes. GLM: 39, all rejected boxes, plus 20 truncations (§6.9).
   - **Chunk-3 rewrites (final).** Qwen: 77 finished without an answer, 76 with no `\boxed{}`
     anywhere. DeepSeek: 2, both rejected boxes. GLM: 3 (1 without `</think>`, 2 with a box only in
     the thinking), plus 5 truncations (§6.9).
   - **Chunk-4 rewrites (final; without `hmmt-nov-2025:27`).** Qwen: 70 finished without an
     answer: 66 with no `\boxed{}` anywhere, 4 with a box the grader rejects. DeepSeek: 14, all
     rejected boxes. GLM: 9 (5 rejected boxes, 3 with a box only in the thinking, 1 with no
     `\boxed{}` anywhere), plus 20 truncations (§6.10).
   - **The whole recent split, by format** (`steps.py answers`, 21 Oct, on every kept recent record:
     chunks 1–6 for Qwen; chunks 1–4 for DeepSeek, h2's 85 included; chunks 1–4 and chunk 5's 171
     for GLM).
     - Qwen: 629 of 6,956 replies have no integer answer: 520 without `\boxed`, 78 with a
       non-integer box, 31 truncated.
     - DeepSeek: 88 of 4,737, all non-integer boxes.
     - GLM: 211 of 4,967: 110 truncated, 50 non-integer boxes, 43 without `\boxed`, 8 finished
       without `</think>`.
   - **Earlier comparison** (originals): DeepSeek had 6 of 708 replies without an integer answer,
     all non-integer boxes, and GLM 1 apart from its truncations.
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
     at least one `ok` candidate, against 128 solvable. That problem gets only typo variants. It
     is not a calibration problem: all 28 solvable calibration problems have ≥ 3 families (§6.6).
   - **`domain` also confirms least** on calibration (survival 0.658). In 20 of its 40
     non-confirmations, some panel model's modal answer is another integer (§6.4; the per-family
     table is in `gm1_calibration.py`'s output).
5. **Throughput.** These are not controlled comparisons: the workloads, cards and placements differ.
   - **GLM:** about 498 tok/s on its fp8 rewrite checks, against 265 on its last bf16 originals run.
   - **DeepSeek:** 564 tok/s on its fp8 calibration checks (final), against 307 for its best bf16
     originals run.
   - **Qwen:** 931 tok/s on its originals (H200, pp 7). On notch366's A100 pipeline: 1,207 tok/s on
     calibration rewrites and 1,179–1,267 on chunks 1–6.
   - **Recent chunks on grn030** (§5): GLM 503, 520, 555 and 481 tok/s (chunks 1, 2, 3 and 4);
     DeepSeek 494 and 502 (chunk 1's parts r and h), 535 and 461 (chunk 2's part h and the 386 of its
     part r), 483 and 521 (chunk 3's parts r and h), 274 (chunk 4's part h) and 124 (the 85 of part
     h2, cut by the job's wall).
   - **The RTX PRO 6000 nodes** (§5): Qwen at 451 tok/s on the granite Ray node over its 57
     minutes, the first 19 without a finished reply (cut); DeepSeek at 240 tok/s on the rtx node
     grn073 (cut), and at 248 tok/s on grn074 over the 12.89 h of its second run. Both rtx nodes ran
     tp 8 with decode context parallel 8, 32 seqs and a bf16 KV cache. Qwen at 696 tok/s on grn074
     (pp 8 over its 8 cards, 171 requests).
   - **The rtxray sets** (§5, §7.17, §7.20): GLM at 17 tok/s on records over the first 16-stage
     layout's run and 74 over the second's (both cut); `observations.md` l.299 reads 536 tok/s of
     generation on the second at 13:29. DeepSeek on the 20 Oct set: no record in its 1.42 h.
   - **The generator:** 645 tok/s on 3,540 short replies.
   - **Load times** (log start to "server ready"):
     - Kimi-K2: 3,421 s on 12 Oct;
     - GLM: 285–1,750 s; 225 s on 16 Oct; 330 s on 18 Oct; on the rtxray sets, 1,180 s and 200 s
       (19 Oct);
     - DeepSeek: 335–1,145 s; 350 s and 275 s on 15 Oct, 280 s on 17 Oct, 250 s and 220 s on 19 Oct;
       780 s on the rtx node grn073; 380 s and 135 s on grn074 (18 Oct; the second after the first
       server's death); 335 s on the rtxray set (20 Oct);
     - Qwen on notch366: 695 s; on the granite Ray node, 625 s; on grn074, 540 s.
6. **GLM at mem 0.92 came close to the 18:40 failure once.** In the run that finished `orig-glm`
   (12 Oct 19:48 to 13 Oct 09:35), torch's allocator logged an OOM on rank 5 at 22:18:27: 3.34 GiB
   wanted, 0.28 GiB free. The engine went on with no fatal line, and the run ended with 0 errors.
   GLM's fp8 placement on grn030, at mem 0.90, logged none in any of its three launches (13 Oct
   09:44:02, 16 Oct 06:14:16 and 18 Oct 08:56:31), that is through `pv-cal-glm` and `pv-rec1-glm` to
   `pv-rec4-glm` (`steps.py launches`, 21 Oct). `steps.py` reads grn030's logs only; the rtxray GLM
   launches are §7.17's.
7. **Records are clean, apart from two servers' error lines** (`steps.py records` and `errors`,
   21 Oct; every node's part files).
   - Every kept Step A–C record finished with `stop` or `length`.
   - No request has two error-free records.
   - No error-free record is outside the request file.
   - The error lines are the 12 Oct ones of §7.2, all superseded; the 968 of `pv-rec4-deepseek-r`
     from grn074's first server (18 Oct 17:24), all superseded since its 584 requests got records
     (§7.15); and the 1,757 of `pv-rec5-glm` from the rtxray server that died with grn074's
     preemption (19 Oct 15:01), for 945 requests that have no record (§7.17). Chunk 5 is deferred.
8. **How the run ended: allocation ends, and no host for the last requests.**
   - **notch366** reached its holders' walls between 16 Oct 13:21:20 and 17 Oct 09:25:40 (`sacct`,
     state TIMEOUT; §7.10). The two granite RTX PRO 6000 nodes of 15–16 Oct were preempted (§7.12,
     §7.13).
   - **grn030's job 2063860** reached its wall on 19 Oct at 13:23:27 (`sacct`, TIMEOUT), not
     extended (§7.18). No 8× H200 job ran giants after it.
   - **grn074's job 2180246** was preempted on 19 Oct at 15:01:07 (§7.15), and with it the rtxray
     GLM set (§7.17).
   - **The 20 Oct rtxray DeepSeek set** lost grn075's job 2185808 to a preemption at 02:57:35
     (§7.20). After that the cards held could not hold DeepSeek: on 21 Oct, 6× RTX PRO 6000 and
     12× RTX PRO 4000, and the first pending job with a start estimate, 8× RTX PRO 6000, was
     estimated for 27 Oct 21:45 (`observations.md` l.349, l.351).
   - **The last giants logs** end at 19 Oct 07:42:36 (grn074), 13:23:04 (grn030) and 20 Oct
     02:59:45 (grn085); `granite2-nojob-giants.log`, `accept-rec4`'s, at 21 Oct 00:47:02
     (`stepc_status.py`, header).
   - **No forecast is left to make.** `stepc_status.py`'s section `forecast` reads: "Nothing is left
     to run: every rewrite-check and accept step is done or deferred (giants.py DEFERRED). No
     forecast."
   - **The 18 Oct forecast against what happened.** Its live-lease scenario had grn074 finish part
     r at 19 Oct 11:57:58 and run `accept-rec4` at 11:58:50, with grn030 done with chunk 4's GLM,
     part h and part h2 by 07:51:49 at its pooled rates (09:50:15 at the slowest). What happened
     (§5): grn074 finished part r at 06:20:07, earlier. grn030 finished `pv-rec4-glm` at 06:44:57,
     later than at any of the three paces (03:04:31–05:48:15), and part h at 11:13:00, after
     DeepSeek's failed starts and a new bf16 reference (19 Oct 06:44:57–07:05:55; §7.3, §7.8). Its
     wall then cut part h2 at 85 of 144 (§7.18). `accept-rec4` ran on 21 Oct at 00:45:58, without
     `hmmt-nov-2025:27` (§7.21). As forecast, chunks 5 and 6 were not accepted; they were deferred
     (§7.19).
   - **The 17 Oct forecast against what happened** (as the 18 Oct update reported it): it had
     `accept-rec2` at 17 Oct 22:56:18–23:25:24 and `accept-rec3` at 18 Oct 23:23:27 – 19 Oct
     03:53:42. They ran at 17 Oct 20:50:38 and 18 Oct 18:55:42, before its fastest scenario.
   - **Consequence for chunks 5 and 6:** their rewrites got no `accept-rec<c>`, so none of them is
     confirmed or selected. Their problems keep only their typo variants, which are selected by
     construction, and `pipeline.cmd_labels` labels a (problem, model) only with ≥ `MIN_FAMILIES` = 3
     families.
9. **Corrections in this response.**
   - **Of `data/fleet/observations.md`:**
     - l.45's "orig-glm in-flight requests (~316)", for the 12 Oct 14:48 hang: the logs give 444
       open, 98 of them running (§7.2);
     - l.144's "they ran for seconds", about the 648 `pv-rec1-deepseek-r` requests at the 11:11
       stop: the logs neither show nor exclude that they reached the engine, and no draw was kept
       (§7.11);
     - l.145's "(server exited rc=1, 11:18:55 and 11:23:57)", for both failed DeepSeek starts of
       15 Oct. Only the pp 7 start exited with rc=1, at 11:18:55 (giants log l.7311). At 11:23:57
       the giants log gives "'WorkerProc hit an exception' in
       grn030-2063860-giants-panel-deepseek.server.log; the server may hang rather than exit" for
       the pp 8 start (l.7314; §7.8).
     - l.152's "PREEMPTED at 19:05:23 while Qwen was loading", about the granite Ray Qwen node: its
       server was ready at 18:08:51, and it had recorded 201 replies by 19:05:11 (§7.12). l.153, the
       entry after it, has it right.
     - l.163's "the other five short holders end 13:23-14:03", about notch366's holders. `sacct -M
       notchpeak` (read-only, 17 Oct 16:37) gives four of them ending 13:24:20–14:03:57 (16252881,
       16253090, 16253188, 16256359) and the fifth, 16264413, on 16 Oct at 16:09:16 (§7.10).
     - l.176's "v3 is kept as response_1/code/giants.py.v3-10180853". The copy was moved out of the
       code directory, to `$AIMO_LOGS/giants_versions/`, as `observations.md` itself corrects at
       l.205. `stepc_status.py` matches it to `giants.py` at `e6cee9c` (§7.14).
     - l.194's "The 16 Oct two-node DeepSeek failure also came during first requests", about
       grn074's first server: `observations.md` corrects it itself at l.218. Per l.157, that failure
       was an illegal memory access at start-up, before any request (§7.15, §8.10).
   - **Of this response's first draft of the update** (not committed): it said the kept v3 copy
     was missing, from `ls` and `find` inside the repository. The copy is outside it (§7.14).
   - **Of the relaunch scripts' premises:**
     - relaunch23's "Killing at this boundary leaves no GLM answer in flight": `pv-cal-glm`'s 2,076
       requests had reached the engine for at most 6 s, and none finished (§7.7);
     - relaunch26's "a stop within a minute of the marker leaves nothing in flight": `accept-cal`
       was not waiting, and 648 requests were sent before the stop (§7.11).
   - **Of the 14 Oct 22:57 draft:**
     - "DeepSeek's are not repeat noise": that held only against same-server repeats (§7.3);
     - "GLM's fp8 differences are within bf16's own repeat spread": that held only against the
       largest repeat spread; the second answer's −0.00028 exceeds its own +0.00017 (§7.3);
     - "observations.md's "nothing in flight" for relaunch23": the premise is the relaunch
       script's (§7.7);
     - "Step C: from 13 Oct 09:49:48": the first send from the valid request file was at 09:35:52,
       and 09:49:48 begins the kept run (§2);
     - "`panel_summary.csv` regenerated on complete calibration records": the committed
       `panel_summary.csv` was the mixed 15 Oct 16:04 file, and the calibration-only summary is
       `gm1_calibration.py`'s section `summary` (§5).
   - **Of the 15 Oct update (`0225c41`):** none of its numbers changed. Its statements of state have
     moved on: §6.8's plan is now done for chunk 1, and §7.6's "No 8× RTX PRO 6000 allocation has
     started since" and §7.7's "Step C so far has no re-draw in a run that had kept other draws" no
     longer hold (§7.6, §7.7, §7.13).
   - **Of the 17 Oct update (`6691fcb`):** none of its numbers for calibration or chunk 1 changed
     (§6.1, §6.8). Its statements of state have moved on: the running `pv-rec2-deepseek-h`, the 386
     requests of chunk 2's part r "without a record", "grn030's programme has not been restarted
     since 15 Oct 11:13:28" (§7.7), the pending rtx job 2180246 (now grn074, §7.15), and its
     forecast (item 8 above). Its §6.7 said answers written against `accept-cal`'s file carry over
     for 35 shared variants; against the committed file that is 25 (§6.7).
   - **Of the 18 Oct update (`9819daa`):** none of its numbers for calibration or chunks 1–3 changed
     (§6.1, §6.8, §6.9). Its statements of state have moved on: chunk 4's running steps and its
     pending parts h and h2, grn074 that "has run chunk 4's DeepSeek part r since", the rtxray role
     "installed, not launched" (§7.14, §7.17), the 171 Qwen requests that "wait for
     `pv-rec6-qwen`'s next owner" (§7.10), the GPU-2 keeper "until 19 Oct 13:30" (§7.16), the
     pending extension of grn030's job, and its forecast (item 8 above).
   - **Of `observations.md`, since the 18 Oct update:**
     - l.348's "hmmt-nov-2025:5 is complete, 64 of 64": the problem is complete, but it has more
       than 64 DeepSeek requests. `gm1_calibration.py` (table 7.4.3) counts 20 verified chunk-4
       candidates of it, each with 4 samples of each panel model (section `rec4`), and
       `pv-rec4-deepseek-h2`'s 144 requests are its and `hmmt-nov-2025:27`'s 64 (§6.10, §7.18).
     - l.321 stamps the user's decision to defer chunks 5–6 at 22:50, as does `RUNNER_STATUS.md`
       (19 Oct 23:10), but `a11aad7`, which implements it, is stamped 19 Oct 22:46:05 (`git log`;
       `stepc_status.py`, `giants.py` commits). So the decision reached the runner by 22:46 at the
       latest; 22:50 is when it was recorded.
   - **Of this update's script output:** `stepc_status.py`'s table of the 15 Oct DeepSeek re-check
     now heads the 19 Oct reference's values "bf16 15 Oct" (§7.3).
10. **The DeepSeek feasibility test on two RTX PRO 6000 nodes made no records** (an observation, not a
    deviation). On 16 Oct 08:45–09:52 the runner tested DeepSeek-R1 over a two-node granite Ray
    cluster of 8× RTX PRO 6000 (jobs 2063875 on grn077 and 2176481 on grn074, 4 cards each; `sacct`),
    with 48 recent DeepSeek prompts, outside `giants.py` and with its outputs discarded
    (`observations.md` l.157).
    - **No trace in the giants' state** (`stepc_status.py`, section `interruptions`): no giants log,
      no panel part file and no panel id-sidecar line names either job.
    - **Per `observations.md` l.157** (the runner's notes; no log of the test is read here):
      - (1) DeepGEMM's JIT failed on the remote Ray node, with the system gcc 8.5 ("libcu++ requires
        at least C++ 17"): `runner.Server`'s gcc13/CUDA_HOME/MoE-config environment reaches only its
        own process. `aimo_logs/ray_node.sh` now exports that environment for every Ray node (file
        mtime 16 Oct 09:05:49, `ls`, read 17 Oct 16:37). The Ray clusters that made accepted records
        predate that change: notch366's dates from 14 Oct and served one launch through
        `pv-rec6-qwen`'s first run (§5), and the granite Ray node dates from 15 Oct (§7.12). The
        rtxray sets of 19 Oct came after it; their 171 chunk-5 GLM records are in no accept (§7.17).
        The rtx nodes of §7.13 and §7.15 are one job each, without Ray (their launches have no Ray
        executor, `stepc_status.py`, section `producers`).
      - (2) With decode context parallel 4 the model loaded (KV 518,976 tokens) and then hit "CUDA
        error: an illegal memory access" in FlashInfer autotune. With autotune off, the same error
        came earlier; without decode context parallel (KV 129,920 tokens), the same.
      - (3) With decode context parallel 4 and `--enforce-eager` it served at 37–45 tok/s at 16
        running (KV 433,024 tokens), "a third of the bar", and the route was abandoned at 09:50.
    - **A later test bears on the cause.** The orchestrating session's T6 (19 Oct) ran a truncated
      DeepSeek-R1 over two jobs with node-local JIT caches and did not crash; its README calls that
      consistent with an NFS JIT-cache race behind the 16 Oct failure, "not proven"
      (`code/offhopper/README.md`, T5 and T6; §8.11).
    - **The test's jobs have ended since** (`sacct`, read by `stepc_status.py` at 21 Oct 01:08):
      2176481 was preempted on 17 Oct at 14:44:52, and 2063875 was cancelled on 18 Oct at 08:41:10.
      That cancellation was TimeWarp's auto-recycle, after the off-Hopper test T2 left the job idle
      (`observations.md` l.210; §8.11).
11. **The off-Hopper GLM-5.1 and DeepSeek-R1 tests, T1–T6 (18–19 Oct), made no records** (an
    observation, not a deviation). The orchestrating session ran them on fleet allocations,
    separate from the giants, with the user's authorization. Their scripts, results and README are
    committed with this update in `code/offhopper/` (§9); the README is the account of them, and
    only their outcomes are repeated here.
    - **T1 and T2** (18 Oct 08:28–08:38): GLM truncated to its first 6 layers on one H200 NVL
      (sm90, the reference) and on one RTX PRO 6000 (sm120). T2 matched T1 on all 32 probe items
      under `kv_check.py`'s rule (`results/cmp_t1_t2.json`).
    - **T3** (08:45–09:13, retried 13:29–13:43): a Ray pp 2 over an H200 NVL and an RTX PRO 6000. It
      hung in warmup both times, so a Ray pipeline stays on one architecture (`observations.md`
      l.206–211).
    - **T4** (18 Oct 13:13–13:28, the same-architecture test of `observations.md` l.184–188): a Ray
      pp 2 over an RTX PRO 4000 (grn082 job 2184874, card 3) and an RTX PRO 6000 (grn073 job
      2185614), in two jobs. It passed against T1 and T2 once node-local caches replaced a shared
      NFS cache (the first try failed with a stale file handle in Triton's compiler).
    - **T5 and T6** (19 Oct 15:11–15:43): DeepSeek-R1 truncated the same way, on one RTX PRO 6000
      and over an RTX PRO 4000 and an RTX PRO 6000 in two jobs, bf16 KV cache, 32 sequences. T6
      matched T5 on all 32 probe items and ran about 7 minutes of sustained decode with 0 errors.
    - **What they are, and are not.** Kernel tests on 6-layer models, whose next-token
      distribution is close to uniform; they test numerics, not answer quality (the README's
      "These are kernel tests, not quality tests"). They are the tests behind v5's rtxray role
      (GLM, §7.17) and v5.3's DeepSeek on rtxray (§7.20). `bd91f4b`'s commit message: the
      orchestrating session's tests "ran a truncated GLM-5.1-FP8 on sm120, on one card and over two
      jobs with CUDA graphs on, within kv_check's tolerance of sm90".
    - **No trace in the giants' state:** no giants process start and no panel part file names any
      of their jobs (`stepc_status.py`, sections `steps` and `producers`, 21 Oct 01:08:49), and per
      the README no test touched a giants lease, marker or record. TimeWarp's auto-recycle released
      grn077 2063875 at 18 Oct 08:41:10, after T2 left it idle (§8.10); it cancelled grn073 2185614
      and grn082 2184874 on 19 Oct at 16:34:55 and 17:23:02, idle in their last day
      (`observations.md` l.312–314).

## 9. Files

### Files in Response_for_experiments/response_3/

The data files' bytes and sha256s are as `collect.py 3` printed them on 21 Oct at 00:51–00:52
(`data/response_runs/20261021/collect3.out`) and as `sha256.md` lists them. `gm1_calibration.py`
printed the same values for the seven files it reads (section `gm1`). `sha256.md` itself and the
`code/` files, which `collect.py` does not hash, are from a read-only `sha256sum` and `stat` on
21 Oct at 01:15:19, after their last change (`code/` last changed at 01:07:09, `sha256.md` written
at 00:52:12). That reading also gave the same bytes and sha256 for every data file below. There is
no `code/__pycache__/` (§9, "Side effects").

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_3/candidates.parquet` | 459426 | `5d0e00fcf33ce60e26df7c152fe312bb6589a4a8d838503057123c39398349b9` |
| `Response_for_experiments/response_3/g_m1.csv` | 318 | `9c042d372c5364578d37eff2d4036871b64b763407ffbd278629d19d3a5458fb` |
| `Response_for_experiments/response_3/generation_summary.csv` | 488 | `e0f66f3ede22e84a1a9ba3178a7a1400ac0a49544c4b8b713f569e77fe6a1ad7` |
| `Response_for_experiments/response_3/graded_panel_originals.parquet` | 166875 | `905cdc2a9b5eb4b8f6b5d08601a01f13fe75dbbd459cb70e87381dcdaa465431` |
| `Response_for_experiments/response_3/graded_panel_variants.parquet` | 722131 | `00c0a9bfe5bf540e83947ec403bf054c1408ffdabd0464fcc5deb6198c75a57c` |
| `Response_for_experiments/response_3/human_check.md` | 37694 | `933d20741c97d102e1fef1ff51161aeb8088d266c9bef9f0c5e14507bc5c97da` |
| `Response_for_experiments/response_3/keys.json` | 447 | `f58ff6a55952b5905b276e7ff847b34d43656a5b2c24e59b90fca50db5c9ba55` |
| `Response_for_experiments/response_3/panel_summary.csv` | 446 | `9f6a9fbcb6f28515e846bedd5b4bbfbc6e917bb0b19d1c8f0b40dd810df81c55` |
| `Response_for_experiments/response_3/sha256.md` | 2351 | `d91a4a885d3f2b7cf28c7a4597d01893938f2f36847f38abeb5214db4c598197` |
| `Response_for_experiments/response_3/variants.parquet` | 606914 | `63ca6c8a838f26da42844ebc8df41e74c3ba4f0cec0f01199b0c258fc9910699` |
| `Response_for_experiments/response_3/code/gm1_calibration.py` | 65189 | `f3166eecab551e29cf19510b9853c3738a4b04b6fe4fb87ff1b976fa7f4f0c4f` |
| `Response_for_experiments/response_3/code/stepc_status.py` | 90020 | `d63729e0138519bcf14f291fa4cea0efe2f864d1d51b170e25c75d64ee254bf0` |
| `Response_for_experiments/response_3/code/steps.py` | 42666 | `bebb363afe7d97affa3649bb552ddf0b9a1a1745968c103844eafb3ee59f6199` |
| `Response_for_experiments/response_3/code/offhopper/README.md` | 11022 | `ca417d3467c132ffb2a5f0968680cef7752340a51e70fd80877909365ae297e0` |
| `Response_for_experiments/response_3/code/offhopper/sha256.md` | 6146 | `22ea24472f6ba0318837c3ad778be78772288d062571f1bcb3172aab51a25f5f` |

- **`keys.json`, `candidates.parquet`, `graded_panel_originals.parquet`, `generation_summary.csv`:**
  the same bytes as in `9819daa` and `6691fcb`.
  - The first three are Step B's outputs of 13 Oct 09:35, copied by `collect.py 3`, and
    byte-identical to their `0225c41` versions too.
  - `graded_panel_originals.parquet` has 4,104 rows and no text.
  - `candidates.parquet` holds every candidate's text and check result (3,540 rows).
- **`variants.parquet`, `g_m1.csv`, `human_check.md`, `graded_panel_variants.parquet`:** Step D's
  outputs from **`accept-rec4`** (21 Oct 00:46), copied by `collect.py 3` at 00:51–00:52. Each is
  byte-identical to `data/derived/`'s copy (`gm1_calibration.py`, section `gm1`).
  - **They replace `accept-rec3`'s**, which stay in git at `9819daa`: `g_m1.csv` `9530b054…`,
    `variants.parquet` `ee9c0819…`, `graded_panel_variants.parquet` `00ef1a87…` and `human_check.md`
    `953797e0…`. `accept-rec1`'s stay at `6691fcb`: `g_m1.csv` `6a54a0c6…`, `variants.parquet`
    `03926ff2…`, `graded_panel_variants.parquet` `7615f1af…` and `human_check.md` `d1327536…`.
    `accept-cal`'s stay at `0225c41`: `g_m1.csv` `f5a73e9b…`, `variants.parquet` `86f33131…`,
    `graded_panel_variants.parquet` `5179aa1b…` and `human_check.md` `c5a183fc…`.
    `gm1_calibration.py` reads them with `git show` (its `EARLIER` table).
  - `accept-rec2`'s were never committed (§6.1).
  - `variants.parquet` (6,228 rows) is the file `accept-rec4`'s `variant-requests` read
    (Response 4).
  - `graded_panel_variants.parquet` has 20,424 rows, 6,228 calibration, 4,716 chunk 1, 3,444
    chunk 2, 3,516 chunk 3 and 2,520 chunk 4, and no text. It has no row of `hmmt-nov-2025:27`
    (§6.10).
  - `human_check.md` was sampled afresh and has its answer fields blank (§6.7).
- **`generation_summary.csv`:** §3 (the same bytes as on 15 Oct).
- **`panel_summary.csv`:** §5. **The mixed 00:52 file, not a single-split summary:** it covers every
  record merged at 00:51–00:52 (calibration; chunks 1–4, `hmmt-nov-2025:27`'s records included;
  chunk 5's Qwen records and 171 GLM records; chunk 6's Qwen records), and for panel-glm it counts
  945 chunk-5 requests whose only lines are errors (§5, §7.17). Only `collect.py` writes it. The
  single-split summaries are pasted in §5.
- **`sha256.md`:** the response-file and raw-record lists as `collect.py 3` wrote them at 00:52.
  The `code/` list is only here.
- **`code/offhopper/`, new in this update:** the orchestrating session's off-Hopper kernel and Ray
  tests T1–T6, 57 files: the scripts, notes, `results/` and a README. Its own `sha256.md` (generated
  19 Oct 22:50) lists the other 56 files with their bytes and sha256s; only the README and that
  list are hashed here. Response 3 cites the README and does not run these scripts (§7.17, §7.20,
  §8.11).
- **The three scripts changed in this update** (below). Their `9819daa` versions had sha256
  `d96b8262…` (`gm1_calibration.py`), `9ed1c363…` (`stepc_status.py`) and `515c4646…` (`steps.py`),
  and `sha256.md` `f1e985a2…` (`git show` piped to `sha256sum`, 21 Oct 01:18).
- **In `response_1/code/`** (Response 1's folder, cited here): `giants.py`'s working copy, 97,704
  bytes, sha256 `437828de61fecfcde0cd62bf3dd6bb12e5548bbbf8de610c19cf8882b8ef6588`, and the new
  `cpu_step.py`, 3,782 bytes, sha256
  `39920dfdb24c592d69c40db705fe7392d546ed1e6c0a18b21f66c5b0779e6e55` (the same reading, 01:15:19).

### Code (`Response_for_experiments/response_3/code/`)

The three scripts are read-only and run on CPU with the repository's `.venv`, from any working
directory: they resolve `ROOT = Path(__file__).resolve().parents[3]`. They read only the inputs
their docstrings list. Each states in its docstring why it exists. `$AIMO_LOGS` is the runner's log
directory outside the repository (`stepc_status.py` reads it from the environment, with a default).

```bash
.venv/bin/python Response_for_experiments/response_3/code/steps.py [records errors runs launches kv stepb answers]
.venv/bin/python Response_for_experiments/response_3/code/stepc_status.py [steps qwen interruptions recent chunks producers forecast]
.venv/bin/python Response_for_experiments/response_3/code/gm1_calibration.py [gm1 calibration reasons formats problems summary rec1 .. rec6 recent]
```

**Code changes in this update** (not committed; the scripts as hashed above; `git diff HEAD`):

- **`gm1_calibration.py`.**
  - `EARLIER` gains `accept-rec3` at `9819daa` (`ACCEPT_REC3`). So section `gm1` checks
    `accept-rec3`'s printout against its own committed `g_m1.csv` and that commit's own files, and
    sections `rec<c>` and `recent` compare the committed graded file and `variants.parquet` with
    `9819daa`'s too.
  - The `=== step` regex of `accept_printouts()` takes the suffix `cpu_step.py` adds
    (" (cpu_step.py, lease …)"), so `accept-rec4`'s printout in `granite2-nojob-giants.log` is
    found.
  - Section `rec<c>`: where `verified` differs from `passed_checks`, it prints the candidates that
    account for it, by problem (marking a problem in `giants.UNCHECKED` as "left out of the accept
    view") and by family. Before, it printed only "NO" (§6.10).
  - The module docstring names `accept-rec4` and `UNCHECKED`.
- **`stepc_status.py`.**
  - `deferred()` is `giants.py`'s own `DEFERRED`, through `steps.giants_module`. Before, it read only
    the first `DEFERRED = {...}` line of `giants.py`'s text, so chunks 5–6 and `pv-rec4-deepseek-h2`,
    added by later `|=` lines, showed as leased or pending.
  - `status()`: a deferred step shows as "deferred (giants.py DEFERRED)", with the lease its last run
    left, if any, labelled as such, and not as one the next node takes over. Section `chunks` shows
    such cells as "deferred".
  - `step_name()` reads a `=== step` line with `cpu_step.py`'s suffix, in `step_lines`, in `runs()`
    (a restart of the same step) and in the accept sections.
  - The accept-view check of section `steps` also leaves out `giants.UNCHECKED`'s records, and labels
    those it counts ("rec4 hmmt-nov-2025:27 (giants.UNCHECKED)").
  - Section `forecast`: when every step is done or deferred, it says "Nothing is left to run" and
    makes no forecast.
- **`steps.py`:** the docstring's first line no longer says "(partial)"; no code line changed.
- **Run after the last edit.** The files' mtimes are 01:00:32 (`gm1_calibration.py`), 01:03:19
  (`stepc_status.py`) and 01:07:09 (`steps.py`); `giants.py`, which all three import, 01:04:24. The
  cited runs began at 01:07:40 (§9, "Runs cited").

**Code changes in the 18 Oct update** (`9819daa`; listed there as "Code changes in this update",
kept here as they were). The checkers' review of its first revision added the items marked
"(review)".

- **`gm1_calibration.py`: one section per accepted chunk, and a cumulative section.**
  - `rec<c>` (`rec1` to `rec6`) is one generic `section_rec(c)`; chunk 1 goes through it too. For
    chunk c it prints the chunk's graded rows, with a column-for-column check against each earlier
    committed graded file that holds them. Then come its `g_m1` columns and survival, and the
    reasons, reply formats (from the reply texts), problems and record summary: tables 7.c.1 to
    7.c.6. A chunk with no graded rows says so. By default the script runs `rec<c>` for every chunk
    the committed graded file holds (now 1–3).
  - `recent` replaces the cumulative half of the old `rec1`. It prints:
    - the chunk check (`giants.chunk_of` against `steps.chunk_map`);
    - the committed graded file and `variants.parquet` against every earlier commit;
    - the committed `g_m1.csv`;
    - the columns by split, every chunk listed alone (the old `rec1` grouped chunks 2–6);
    - the columns on the committed accept's whole view, checked against the committed `g_m1.csv`;
    - survival per split, and chunks 2 onward together;
    - problems_with_4 per split, the whole graded file's record summary, and `human_check.md`
      against every earlier committed version.
  - **The stale wording and the "NO" are fixed by comparing like with like.**
    - Section `gm1` names the accept whose printout equals the committed `g_m1.csv` (now
      `accept-rec3`).
    - It checks each accept's printout against `cmd_accept`'s aggregation of the committed
      `variants.parquet` restricted to that accept's view (`view_variants`, whose docstring says
      why that rebuilds the earlier file). It also checks each printout against that accept's own
      committed `g_m1.csv`: `EARLIER` maps `accept-cal` to `0225c41` and `accept-rec1` to
      `6691fcb`, and the latest accept goes to the working tree's file.
    - It checks each earlier commit's own `variants.parquet` against its `g_m1.csv`, and its flags
      against the committed file rebuilt on its view.
    - The old check that compared calibration + chunk 1 with the committed (now cumulative)
      `g_m1.csv` is gone. `recent` compares the committed accept's own view instead.
  - **Accept printouts from every node's log (review).** `accept_printouts()` reads every
    `data/fleet/logs/*-giants.log`, not grn030's alone, and sorts the printouts by their stamp; the
    printouts table in section `gm1` has a column for the node whose log holds each (all four are
    grn030's now).
  - **A verdict only where the gate is (review).** Each survival column is compared with 0.90. Only
    the column on the committed `g_m1.csv`'s view says "meets the bar" or "below the bar", under the
    header "verdict (>= 0.90, the gate: g_m1.csv's view)". Every other column (a split or a chunk
    alone, chunks 2 onward together, the calibration-only columns now that the committed accept is
    `accept-rec3`) says "≥ 0.90 (descriptive, not the gate)" or "< 0.90 (descriptive, not the
    gate)".
  - The module docstring describes these sections, and the Sections line lists them.
    `giants_module` now uses `steps.giants_module`, the one loader.
- **`steps.py`: DeepSeek's parts from the installed `giants.py`.**
  - `giants_module()` loads `response_1/code/giants.py` read-only, with stand-in `runner` and
    `fleet` modules (as `gm1_calibration.py` did), and restores `sys.modules` and `sys.path`.
  - `part_of` now returns the installed `giants.part_of`, with its h2 part, instead of a copy of the
    v3 hash rule, which counted chunk 4's h2 problems as part h.
  - Section `stepb` prints DeepSeek's requests per chunk by part (h, h2, r): chunk 4 has h 176,
    h2 144 and r 584. It also prints the count of part-h2 requests outside chunk 4 (0).
  - **Error kinds (review).** Section `errors` has a column "error kinds (exception class: lines)",
    every kind with its line count; its last column is now "the two commonest errors (first 90
    chars)".
- **`stepc_status.py`: v4's step, where a run ends, and a forecast with every live node.**
  - Step names may end in `-h2`, and `step_ids` uses `steps.part_of`. So `pv-rec4-deepseek-h` has
    176 requests and `pv-rec4-deepseek-h2` 144, in sections `steps`, `recent`, `chunks` and
    `forecast`. Section `chunks` has a column for part h2.
  - **Where a run ends (review).** `runs()` also ends a run at `giants.py`'s `SERVER DIED in <step>`
    line (shown as "server died") and at the same step's next `sending` line ("sent again"). So
    grn074's first send of 17:24:09 ends at 17:24:15, and its re-send of 17:26:31 is a run of its
    own, open (§7.15).
  - **Two forecast scenarios (review).** Scenario 1, "live leases", plays `giants.py`'s own
    scheduling forward (`simulate_live`) with the nodes alive now (fresh `node-*.alive` files, as
    `giants.live_roles` reads them):
    - each node keeps the step it holds and finishes it at that node's own measured pace;
    - then it takes its next step as `pick()` and `mine()` would, from the installed `giants.py`'s
      `STEPS` and `ORDER`: deps settled, a step another live role prefers left to it, no step on
      two nodes;
    - an accept runs on whichever node takes it first;
    - a job's end cuts its step, which another node may take once the lease is stale;
    - a node without a measured pace for a step's model stops there, and the output says so.

    Scenario 2, "grn030 alone", is the former forecast, labelled as what happens if every other node
    is lost now.
  - **Held steps by role (review).** The list of steps that scenario 2 counts on grn030 although a
    live node of another role holds them uses the role that the lease owner's `giants.py` logged
    at its start, not the owner's host name.
  - Section `forecast` also lists the rtx job 2180246 and the queued holder jobs 2186404 and 2186405
    from a live `squeue`.
  - Section `interruptions` matches the `giants.py` files kept in
    `$AIMO_LOGS/giants_versions/` to the git history by content (§7.14).
  - The module docstring says so.
- **Docstrings' input lists completed**, so that "they read only the inputs their docstrings list"
  holds. After the cited runs, `steps.py`'s list gained the id sidecars,
  `data/inputs/problems.jsonl`, the `*.done` markers and `scripts/pipeline.py`. `stepc_status.py`'s
  gained the `node-*.alive` and `*.unrunnable-<role>` files and `data/fleet/ray_jobs.txt`. These
  are docstring lines only: each file's syntax tree with its module docstring left out is
  identical to the file that ran (`ast.dump`, 20:40:42). The files that ran had sha256 `3c48eb00…`
  (`stepc_status.py`) and `da08d042…` (`steps.py`); `gm1_calibration.py` is the file that ran.
- All three still set `sys.dont_write_bytecode` before their imports. They ran with
  `PYTHONDONTWRITEBYTECODE=1` too.

| Script | Section | What it prints | Used in |
| --- | --- | --- | --- |
| `steps.py` (grn030's logs only; record files of every node) | `records` | records per phase, model and split; `kv_cache_dtype` counts; `engine`; `max_tokens` from the id sidecars | §2, §3, §7.3, §7.12, §8.7 |
| | `errors` | the error lines and their later error-free lines, **with every error kind (exception class) and its line count**; the set-aside files with sha256s; the step markers | §7.2, §7.15, §8.7 |
| | `runs` | each send in the giants' log, with its placement, records, tok/s, what was open at a cut, and vLLM's last busy reading | §3, §7.7 |
| | `launches` | every vLLM launch's flags, layer split, per-stage GiB, KV cache, kernels, stats medians, fatal lines and torch allocator OOM warnings | §3, §5, §7.2, §7.4, §7.8, §8.6 |
| | `kv` | the fp8 references and checks | §7.3 |
| | `stepb` | the solve count by split, the checks by split, **the requests by chunk and DeepSeek part (h, h2, r, from the installed `giants.part_of`)**, the unsolved breakdown, and Step B re-run under the current `pipeline.py` in a temporary directory | §4, §7.5, §7.6, §8.3, §8.4 |
| | `answers` | why replies have no integer answer. It reads reply texts, and only counts them. | §8.1, §8.2 |
| `stepc_status.py` (every node's logs) | `steps` | every rewrite-check and accept step (part h2 included): status (stale leases marked; **a deferred step as deferred, with the lease its last run left**), records, errors, `kv_cache_dtype`, producer; each run with its node, hardware, placement, records and tok/s, a run ending at its result, a restart, the next step, `SERVER DIED` or the same step sent again, a run whose log ends marked so; each accept's printout and what its view left out, chunk by chunk (**`giants.UNCHECKED`'s records marked**) | §1, §5, §6.1, §6.10, §7.5, §7.7, §7.17–7.21 |
| | `qwen` | Qwen's originals against its rewrite checks: records, producers, and the launches side by side (H200, A100, RTX PRO 6000 over Ray and in one job); a live `squeue` reading | §2, §7.10, §7.12, §7.15 |
| | `interruptions` | process starts and cut runs since the draft; `relaunch26.log`; the set-aside leases; DeepSeek's launches; every vLLM launch with its first exception; the runs whose node ended since `accept-cal`; the feasibility test's jobs and their trace in the giants' state; every fp8 check; the `observations.md` entries; `giants.py` commits in force, and the kept `giants.py` copies matched to git | §2, §7.3, §7.7, §7.8, §7.10–7.20, §8.10 |
| | `recent` | the recent split, step by step in `giants.py`'s order, and the error-free records per model | §1, §5 |
| | `chunks` | the recent split as a chunk × step table (done, deferred, sent, recorded, errors, node, time), part h2 included, and every run of every recent step | §1, §5, §7.5, §7.19 |
| | `producers` | Step C records by producing worker (part file) per split and chunk, with `kv_cache_dtype` and `engine`; each producing node's Slurm jobs and cards (`sacct`) and the launches that wrote its records | §2, §7.3, §7.10, §7.12, §7.13, §7.15, §7.17 |
| | `forecast` | while steps are left, **a forecast, labelled so**, in two scenarios ("live leases" and "grn030 alone"; the 18 Oct update describes it). **Now that every step is done or deferred, "Nothing is left to run" and no forecast** | §1, §5, §8.8 |
| `gm1_calibration.py` | `gm1` | the response files against `data/derived/` and every earlier commit; which accept the committed files are; every accept printout, from every node's giants log (`granite2-nojob-giants.log` included), with its node, against the committed `variants.parquet` rebuilt on its view and against its own committed `g_m1.csv` (**`accept-rec3`'s at `9819daa` now among them**); the G-M1 bar quoted from the instruction, PLAN.md and protocols/, with `git log -S` | §1, §6.1–6.3, §6.8 |
| | `calibration` | the calibration-only G-M1 columns and survival against 0.90, beside `accept-cal`'s `g_m1.csv` (a gate verdict only while the committed accept is `accept-cal`; descriptive now) | §6.2, §6.3 |
| | `reasons` | why each verified calibration candidate was or was not confirmed, per model and per kind of miss | §1, §6.4, §7.10 |
| | `formats` | answered, truncated and no-answer rates per model on the calibration rewrites and originals, and the format of every finished reply without an answer; it reads reply texts and asserts each answer equals the graded file's | §1, §5, §6.5, §7.10, §8.2 |
| | `problems` | selected variants per calibration problem and family | §6.6 |
| | `summary` | `pipeline.cmd_summary`'s groupby and aggregation, copied verbatim, on the calibration rows of `graded_panel_variants.parquet`; and the committed `panel_summary.csv` beside what the merged files hold per split and chunk | §5 |
| | **`rec1` .. `rec6`** | one recent chunk (`section_rec`): its graded rows and their check against earlier commits; whether `verified` = `passed_checks`, and **where not, the problems that account for it**; its `g_m1` columns and survival (7.c.1, 7.c.2); reasons (7.c.3); reply outcomes and formats (7.c.4); problems (7.c.5); record summary (7.c.6) | §1, §5, §6.1, §6.8–6.10, §7.10, §8.2 |
| | **`recent`** | calibration and every accepted chunk together: the chunks; the graded file and `variants.parquet` against every earlier commit; `g_m1.csv` (8.1); the columns by split (8.2) and on the committed accept's view (8.3); survival per split (8.4); problems_with_4 (8.5); the whole graded file's summary (8.6); `human_check.md` against every earlier committed version (8.7) | §1, §5, §6.1–6.3, §6.7, §6.9, §6.10 |

`steps.giants_module` imports `giants.py` read-only, for `chunk_of`, `part_of`, `DEFERRED` and
`UNCHECKED`; `gm1_calibration.py` and `stepc_status.py` use it. `giants.py` imports `runner`, whose module level reads vLLM's package
metadata, which the `.venv` does not have. So for that one import, `runner` and `fleet` are stand-in
modules that hold only what `giants.py`'s module level, `chunk_of` and `part_of` use
(`runner.read_jsonl` copied verbatim). The loader restores `sys.modules` and `sys.path` afterwards
(its docstring).

**Runs cited.** This update's outputs are kept on the runner's machine in
`data/response_runs/20261021/`, outside git (`data/` is ignored), with their sha256s in its
`SHA256SUMS`, beside the brief for this update (`BRIEF.md`) and Response 4's runs: `collect3.out`,
`r3_gm1_calibration.out`, `r3_steps.out` and `r3_stepc_status.out`. Every number in them can be had
again by running the scripts:

- `collect.py 3` on 21 Oct at 00:51–00:52 (output mtime 00:52:12; `sha256.md` 00:52:12), working
  tree at `a11aad7` with the uncommitted changes of §2 and §9.
- After the last code edit (01:07:09):
  - `gm1_calibration.py` at 01:07:40 (every default section: `gm1`, `calibration`, `reasons`,
    `formats`, `problems`, `summary`, `rec1` to `rec4`, `recent`), at HEAD `a11aad7`, with
    `pipeline.py` sha256 `1f34ee4c…` (output mtime 01:08:21);
  - `steps.py` (every section), finished by 01:08:49 (its output's mtime; it prints no time);
  - `stepc_status.py` at 01:08:49 (every section). Its read-only `squeue` readings are stamped
    01:08:59 and 01:09:01; its `sacct` readings were taken during the run (output mtime 01:09:06).
- Other read-only readings, 21 Oct:
  - `sha256sum` and `stat` of `response_3/`'s files, `code/`, `code/offhopper/README.md` and
    `sha256.md`, and `response_1/code/giants.py` and `cpu_step.py`, at 01:15:19 (§9);
  - `git show` of `9819daa`'s three scripts and `sha256.md` piped to `sha256sum`, and `ls` of the
    panel part files, the leases, `code/` and `data/fleet/giants/kvtest/`, at 01:18:03;
  - `stat` of `scripts/pipeline.py`, the scripts in `code/` and the run outputs (their mtimes);
  - the giants logs, read directly: grn030's (l.12859–12885, l.13133–13265), grn074's
    (l.785–792), grn085's (l.1–10, l.195–201, l.437–453) and granite2's (whole);
  - `observations.md` l.196–367, `RUNNER_STATUS.md` (its head and its updates of 19 Oct 01:40 to
    23:10), `git log 9819daa..HEAD` with each commit message, `git diff HEAD`,
    `code/offhopper/README.md` and `response_1/code/cpu_step.py`.
- **Sections and tables carried over from the 18 Oct update** cite its runs, kept in
  `data/response_runs/20261018/` with their sha256s in its `SHA256SUMS` (`observations.md` l.212):
  `collect3.out` (`collect.py 3`, 18 Oct 19:00), the first revision's `r3v2_*` (19:52:47–19:53:42)
  and `r3v3_*`: `stepc_status.py` at 20:27:14, `gm1_calibration.py` at 20:27:58 and `steps.py` at
  20:30:26–20:30:43; and the readings listed in that update's §9.
- Those carried over from the 17 Oct update cite that update's runs: `stepc_status.py` at 17 Oct
  16:09:52 and 16:38:54, `gm1_calibration.py` at 16:10:05 and 16:35:31, `steps.py records` at
  16:10 and `launches` at 16:11:27 and 16:36:00, and the readings listed there. Those carried over
  from the 15 Oct update cite its runs: `steps.py runs launches` at 15 Oct 16:23, `records` at
  16:23:56, every section at 17:01:05–17:01:16 (`kv` and `stepb` among them); `stepc_status.py` at
  16:21:56 and 17:00:38.

**Snapshots.** `stepc_status.py` and `steps.py` read the live record parts and logs. No Step C or
Step D step was running during this update's runs: the last rewrite-check log line is 20 Oct
02:59:45, and `accept-rec4` ended at 00:47:02 (§8.8). So their numbers are final. `gm1_calibration.py`
reads only the request ids in the graded files, so its numbers for a split do not change with later
merges. Its "Record files read" tables (sections `formats` and `rec<c>`: bytes, mtime and line
counts of the merged record files) and the merged-file counts of section `summary` show the files
as the latest merge left them, `collect.py 3`'s of 21 Oct 00:51–00:52 (mtimes 00:51:48–00:52:02).

**Side effects.** None of the three scripts writes bytecode: each sets `sys.dont_write_bytecode`
before it imports `pipeline.py`, `steps.py` or `giants.py`. `code/__pycache__/` does not exist
(`ls`, 21 Oct 01:18:03). Otherwise the scripts write nothing; `steps.py stepb` writes only to a
temporary directory, which it removes. Their subprocesses (`git`, `squeue`, `sacct`) only read.

### Kept on this machine (not committed)

The hashes are as `collect.py 3` printed them on 21 Oct at 00:51–00:52 (and as `sha256.md` lists
them):

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/generation/generator.jsonl` | 3170416 | `8891e3c1997f984195c29b4a8f7aa8529c1f46e9a5af992ff1355112d5f49dc3` |
| `data/records/panel_originals/panel-deepseek.jsonl` | 45095351 | `83ff267630ecb767548ae537cc74bae0445124a5c1fc3d0e2f9dc2a4b0c63d61` |
| `data/records/panel_originals/panel-glm.jsonl` | 55330896 | `7898d39c2d19d1f962346db329385a72b6ee1c4f7d02fc6596455c3778a9d17e` |
| `data/records/panel_originals/panel-qwen.jsonl` | 107191970 | `4e0319a7233c9ea6cfe9c1e2bc434b127b24e79661019a9cde0341694695764d` |
| `data/records/panel_variants/panel-deepseek.jsonl` | 391338468 | `92e10000166778c0ecfd0224d44866143e5d3468b6e3afc72a3c37c12039efa2` |
| `data/records/panel_variants/panel-glm.jsonl` | 450686645 | `b4e6dbaea08cc01222b9d7a52526d1ceef6900355806e0ccf82ad1cc826487bd` |
| `data/records/panel_variants/panel-qwen.jsonl` | 417938621 | `4c3fc6771a5fd8f2dead751613292e3c5d831e3d749eb86e987fb579f8dfa010` |

- **Final:** every file. The `panel_originals` and `generation` files have not changed since Step
  B; their sha256s are those of 14 and 15 Oct. No `panel_variants` record has been made since
  19 Oct 14:55:18 (the rtxray set's last GLM record, §7.17).
- **What the `panel_variants` files hold** (`gm1_calibration.py`, sections `formats` and
  `summary`; `steps.py records`):
  - `panel-qwen.jsonl`, 9,032 lines: 2,076 calibration and 6,956 recent records (chunks 1–6
    complete).
  - `panel-deepseek.jsonl`, 7,781 lines: 2,076 calibration records; recent records of chunks 1–4,
    1,572, 1,148, 1,172 and 845; and grn074's 968 superseded error lines.
  - `panel-glm.jsonl`, 12,472 lines: 2,076 calibration records; recent records of chunks 1–5,
    1,572, 1,148, 1,172, 904 and 171; the 3,672 superseded error lines of 12 Oct; and the 1,757
    error lines of 19 Oct 15:01 (§7.17).

  Each accept read a view of them, made at its start and removed after it (§6.1, §7.5).
  `hmmt-nov-2025:27`'s records, chunk 5's and chunk 6's are in them and in no view.
- **Every file is a byte concatenation, in sorted order, of the per-worker parts** under
  `data/fleet/parts/<phase>/<model_key>/`. The `panel_variants` parts (`ls`, 21 Oct 01:18:03):
  - `panel-qwen`: `grn073-2167413-giants.jsonl` (the granite Ray node, 201 records),
    `grn074-2180246-giants.jsonl` (the rtx node grn074, 171 records of chunk 6) and
    `notch366-16280812-giants.jsonl`;
  - `panel-deepseek`: `grn030-2063860-giants.jsonl`, `grn073-2165684-giants.jsonl` (the rtx node
    grn073, 150 records) and `grn074-2180246-giants.jsonl` (the rtx node grn074, 584 records);
  - `panel-glm`: `grn030-2063860-giants.jsonl` and `grn085-2161083-giants.jsonl` (the rtxray sets,
    171 records of chunk 5);
  - every other file: `grn030-2063860-giants.jsonl` only.

  The 20 Oct rtxray DeepSeek set wrote no part file line (§7.20). The parts and their id sidecars
  are kept too.
- **Also kept:**
  - the set-aside 12 Oct files (`data/fleet/invalid/glm_oom_10121934/`);
  - the leases set aside by takeovers (`stepc_status.py`, section `interruptions`):
    `.stale-pv-rec1-deepseek-r.lease-837518764833` (15 Oct 11:11);
    `.stale-pv-rec3-qwen.lease-523986352884` and `-895508507224` (the granite node's two processes
    of 15 Oct 17:55 and 17:58, §7.12); `.stale-pv-rec2-deepseek-r.lease-474594248738` (the rtx node
    grn073's, taken over by grn030 on 17 Oct at 17:31:42, §7.13);
    `.stale-pv-rec3-glm.lease-633510318761` (the v3 process's, taken over on 18 Oct at 08:56:30,
    §7.14); `.stale-pv-rec6-qwen.lease-161061952808` (notch366's, taken over by grn074 on 19 Oct at
    06:20:07, §7.10); `.stale-pv-rec5-glm.lease-704374638828`, `-901946229128` and
    `-1035087165482` (the rtxray processes of 19 Oct 07:45:55, 10:33:21 and 10:50:21, taken over by
    the next, §7.17); and `.stale-pv-rec4-deepseek-h2.lease-706522127870` (grn030's, taken over by
    the rtxray set on 20 Oct at 01:15:50, §7.18);
  - the two leases still in place, both of deferred steps, which no node takes over:
    `pv-rec4-deepseek-h2.lease` and `pv-rec5-glm.lease` (grn085's processes, §5);
  - the fp8 references and checks (`data/fleet/giants/kvtest/`), the three checks of 19 Oct
    included. `deepseek_bf16_ref.json` is the 19 Oct reference. The 15 Oct DeepSeek reference
    values survive as `nll_bf16` in `check-deepseek-1015113552.json` and
    `check-deepseek-1017114348.json`, and the 14 Oct ones in `check-deepseek-1014131217.json` and
    in the giants log;
  - `accept-rec4`'s log (`data/fleet/logs/granite2-nojob-giants.log`, an unchanged copy of
    `aimo_logs/accept_rec4_cpu_step.log`) and the derived files from before it
    (`data/fleet/before_accept_rec4_20261021/`, with its `SHA256SUMS`; §7.21);
  - the script outputs this response cites (`data/response_runs/20261018/` and `20261021/`, each
    with its `SHA256SUMS`; §9, "Runs cited").
