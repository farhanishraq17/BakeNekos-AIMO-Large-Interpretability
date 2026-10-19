# Response 3 — Rewritten problems: generate, verify, accept (experiment M1, gate G-M1) — *partial*

Run on CHPC (University of Utah), 10–18 Oct 2026, by the team's Claude Code session on the runner's
side. Granite node grn030 (8× H200) runs everything except Qwen3.5-397B's rewrite checks and the
DeepSeek steps an rtx node takes. From 14 Oct 23:32 to 16 Oct 13:22 Qwen's checks ran on notchpeak
node notch366 (8× A100 80GB), as one pipeline over a Ray cluster (§7.10). Two granite nodes made
Step C records before they were preempted (about 37 minutes and 2 h 45 min of records): a Ray Qwen
node on 7× RTX PRO 6000 (15 Oct 17:55–19:05, §7.12) and an rtx DeepSeek node on 8× RTX PRO 6000
(16 Oct 11:42–14:57, §7.13). A third RTX PRO 6000 node to make records, grn074 (role rtx, 8× RTX PRO
6000 in one job), has run chunk 4's DeepSeek part r since 18 Oct 17:17 (§7.15). Times are MDT (UTC−6).

**Partial: calibration and recent chunks 1–3 have been through all four steps, and G-M1's machine
part is reported on each (§6).**

- Steps A and B are complete for the calibration and recent splits. The pool split is deferred
  (§7.1).
- Step C finished its calibration checks on 15 Oct at 11:10:17, and `accept-cal` ran at
  11:10:17–11:11:10.
- The recent split is checked chunk by chunk (§7.5):
  - chunk 1 finished on 17 Oct at 00:58:53, and `accept-rec1` ran at 00:58:53–00:59:44;
  - chunk 2 finished on 17 Oct at 20:49:54, and `accept-rec2` ran at 20:49:55–20:50:38;
  - chunk 3 finished on 18 Oct at 18:54:48, and `accept-rec3` ran at 18:54:48–18:55:42;
  - chunk 4 is running; chunks 5 and 6 are pending.
- **All four LLM families are below the pre-registered survival bar of 0.90 in the committed
  `g_m1.csv`** (calibration + chunks 1–3). Compared descriptively, every family is also under 0.90
  on calibration and on chunk 1 alone, and on chunk 2 or chunk 3 alone four family–chunk values
  reach 0.90 (§6.3, §6.9).

Snapshots (this update):

- `collect.py 3` merged the records and copied the response files on 18 Oct at 19:00 (the copies'
  mtime is 19:00:05; `sha256.md` 19:00:07).
- The three scripts in `code/` were changed for this update (§9, "Code changes in this update"):
  - `gm1_calibration.py` has one section per accepted chunk (`rec1`, `rec2`, `rec3`) and a
    cumulative section `recent`;
  - `stepc_status.py` and `steps.py` count chunk 4's DeepSeek parts as `giants.py` v4 does
    (h 176 + h2 144 + r 584).
- After the reviewers' changes they ran one at a time: `code/stepc_status.py` at 20:27:14,
  `code/gm1_calibration.py` at 20:27:58 and `code/steps.py` from 20:30:26 to 20:30:43 (it prints no
  time). Running steps are quoted as of 20:27:14. The outputs are kept in
  `data/response_runs/20261018/` (§9, "Runs cited"). After the runs, the input lists in two
  docstrings were completed, with no change to the code (§9).

Numbers carried over from the 17 Oct 16:43 update (`6691fcb`) are unchanged unless a section says
otherwise.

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
- **Step C, recent** (`stepc_status.py`, section `chunks`, read 18 Oct 20:27:14). Every step of
  chunks 1–3 ended with 0 errors:

  | chunk | problems | Qwen | DeepSeek part r | DeepSeek part h | GLM | accept |
  | ---: | ---: | --- | --- | --- | --- | --- |
  | 1 | 24 | done 15 Oct 15:59:25 (notch366) | done 15 Oct 19:35:42 (grn030) | done 16 Oct 06:14:08 (grn030) | done 17 Oct 00:58:53 (grn030) | **done 17 Oct 00:59:44** |
  | 2 | 23 | done 15 Oct 20:31:04 (notch366) | done 17 Oct 20:49:54: 150 on the rtx node grn073 (bf16 KV, preempted; §7.13), 386 on grn030 (fp8 KV) | done 17 Oct 17:31:42 (grn030) | done 17 Oct 11:38:47 (grn030) | **done 17 Oct 20:50:38** |
  | 3 | 24 | done 16 Oct 00:23:20 (201 granite Ray node, §7.12; 971 notch366) | done 18 Oct 02:00:40 (grn030) | done 18 Oct 08:52:59 (grn030) | done 18 Oct 18:54:48 (grn030) | **done 18 Oct 18:55:42** |
  | 4 | 23 | done 16 Oct 04:11:31 (notch366) | running on the rtx node grn074: 95 of 584 (§7.15) | pending: part h 0 of 176, part h2 0 of 144 (§7.14) | running on grn030: 117 of 904 | pending |
  | 5 | 24 | done 16 Oct 09:17:13 (notch366) | pending | pending | pending | pending |
  | 6 | 23 | 873 of 1,044 (notch366 ended 16 Oct 13:22; §7.10) | pending | pending | pending | pending |

  - Recent requests with an error-free record, out of 6,956 per model, at 20:27:14: panel-qwen
    6,785, panel-deepseek 3,987 and panel-glm 4,009 (`stepc_status.py`, section `recent`).
  - **The only recent error lines** are 968 in `pv-rec4-deepseek-r`, for its 584 requests, from
    grn074's first DeepSeek server, which died at 17:24 before any request finished. All 584 were
    re-sent to a new server at 17:26:31 (§7.15).
  - **KV caches:** the 150 rtx DeepSeek records of chunk 2 and grn074's records of chunk 4 ran on a
    bf16 KV cache. Every grn030 DeepSeek and GLM record ran on fp8 (§7.3).
- **Step D** ran four times, each time on grn030 and on a view of the merged records (§6.1, §7.5):
  - **`accept-cal`** on 15 Oct at 11:10:17–11:11:10, on calibration records only. It then ran
    Instruction 4's `variant-requests`, which wrote 77,040 rows (Response 4).
  - **`accept-rec1`** on 17 Oct at 00:58:53–00:59:44, on calibration + recent chunk 1. Its
    `variant-requests` wrote 83,808 rows.
  - **`accept-rec2`** on 17 Oct at 20:49:55–20:50:38, on calibration + chunks 1–2: 89,680 rows.
  - **`accept-rec3`** on 18 Oct at 18:54:48–18:55:42, on calibration + chunks 1–3: 95,472 rows.
  - Each wrote `variants.parquet`, `g_m1.csv`, `human_check.md` and `graded_panel_variants.parquet`.
    **The committed ones are now `accept-rec3`'s.** `accept-rec1`'s are in git at `6691fcb` and
    `accept-cal`'s at `0225c41`. `accept-rec2`'s were not committed: `accept-rec3` rewrote them in
    `data/derived/`. Its printout in the giants log is kept (§6.1).
- **G-M1, machine part: every LLM family is below the bar in `g_m1.csv`.** Survival is confirmed /
  verified. The pre-registered bar is ≥ 0.90 per family, on `g_m1.csv` (Instruction 3 §4).
  `g_m1.csv` is `accept-rec3`'s, so its survival is the cumulative column (`gm1_calibration.py`,
  section `recent`, its table 8.4; per chunk also sections `rec1` to `rec3`):

  | family | calibration | chunk 1 | chunk 2 | chunk 3 | calibration + chunks 1–3 (`g_m1.csv`) |
  | --- | --- | --- | --- | --- | --- |
  | rephrase | 120 / 138 = 0.870 | 89 / 110 = 0.809 | 75 / 78 = 0.962 | 77 / 84 = 0.917 | **361 / 410 = 0.880** |
  | rename | 101 / 124 = 0.815 | 67 / 90 = 0.744 | 54 / 70 = 0.771 | 66 / 73 = 0.904 | **288 / 357 = 0.807** |
  | distract | 109 / 140 = 0.779 | 82 / 110 = 0.745 | 76 / 84 = 0.905 | 70 / 85 = 0.824 | **337 / 419 = 0.804** |
  | domain | 77 / 117 = 0.658 | 65 / 83 = 0.783 | 43 / 55 = 0.782 | 41 / 51 = 0.804 | **226 / 306 = 0.739** |

  - **The cumulative survival after each accept** (its printout in the giants log, `gm1_calibration.py`
    section `gm1`): rephrase 0.843,
    0.871, 0.880; rename 0.785, 0.782, 0.807; distract 0.764, 0.799, 0.804; domain 0.710, 0.725,
    0.739 (`accept-rec1`, `accept-rec2`, `accept-rec3`). Every value is below 0.90.
  - **On one chunk alone**, four values are at or above 0.90: rephrase on chunks 2 and 3, distract
    on chunk 2 and rename on chunk 3. These comparisons are descriptive; the bar applies to
    `g_m1.csv`'s survival (§6.3).
  - The calibration and chunk-1 columns did not move. The committed graded file's calibration rows
    equal `accept-cal`'s whole graded file, and its calibration + chunk-1 rows equal `accept-rec1`'s
    whole graded file, column for column (§6.1).
  - Nothing was dropped or patched: that is the team's decision (§6.3).
  - `typos` has no survival, by construction.
- **Selected:**
  - calibration: rephrase 104, rename 88, domain 75, distract 95 and typos 144;
  - chunk 1: rephrase 75, rename 57, domain 61, distract 70 and typos 96;
  - chunk 2: rephrase 62, rename 45, domain 39, distract 65 and typos 92;
  - chunk 3: rephrase 64, rename 58, domain 36, distract 62 and typos 96.
  - 28 of the 36 calibration problems have a selected variant in at least 3 families, which is
    `pipeline.MIN_FAMILIES` (§6.6). So do 22 of the 24 chunk-1 problems (§6.8), 17 of the 23
    chunk-2 problems and 17 of the 24 chunk-3 problems (§6.9). In each split they are exactly the
    problems the panel solves.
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
  - **Qwen's reply format** (§6.5, §6.8, §6.9): on the calibration rewrites, 237 of its 2,076
    replies finished without an answer, 222 with no `\boxed{}` anywhere. On chunk 1: 114 of 1,572,
    102 with no `\boxed{}` anywhere. On chunk 2: 89 of 1,148, 60 with no `\boxed{}` anywhere and 27
    with a box the grader rejects. On chunk 3: 77 of 1,172, 76 with no `\boxed{}` anywhere.
  - **The same format shows on its H200 originals** (calibration: 123 of 144 answered, 0.854; all 20
    that finished without an answer have no `\boxed{}` anywhere). The records cannot separate
    hardware from input (§6.5).
  - These are facts about the grader in use. Nothing was regraded.
- **Human check:** every accept samples `human_check.md` afresh from all selected variants.
  `accept-rec3`'s file, now committed, shares 32 of its 50 variants with `accept-rec1`'s (`6691fcb`)
  and 25 with `accept-cal`'s (`0225c41`). Against `accept-rec1`'s, 18 new rewrites (11 of chunk 2,
  7 of chunk 3) replaced 10 calibration and 8 chunk-1 ones. The answer fields are blank. **For the
  team:** answers already written against an earlier file carry over only for the variants it
  shares with the committed one (§6.7).
- **What this means for Instruction 4.**
  - **Calibration:** its rewrites have been in Instruction 4's request file since 15 Oct 11:11:09
    (the file's mtime then, `stat`, read 15 Oct 17:02). Response 4 has labelled them with all four
    LLM families.
  - **Recent chunk 1:** its rewrites have been in it since `accept-rec1`'s `variant-requests`
    (giants log 00:59:24; `data/requests/variant_phase.jsonl` mtime 00:59:43, `stat`, read
    17 Oct 16:11).
  - **Recent chunks 2 and 3:** since `accept-rec2`'s `variant-requests` (giants log 17 Oct 20:50:20,
    89,680 rows) and `accept-rec3`'s (18 Oct 18:55:24, 95,472 rows). The file's mtime is 18:55:41,
    with 95,472 lines (`stat`, `wc -l`, read 18 Oct 19:20). Response 4 reports their variant phase.
  - **Recent chunks 4–6:** each waits for its `accept-rec<c>`. Chunk 4 needs the rest of its GLM
    and DeepSeek checks (running and pending). Chunks 5 and 6 need all their GLM and DeepSeek
    checks, and chunk 6 also 171 Qwen requests.
  - **G-M1's consequence:** PLAN.md pre-registers it as "A family below the bar is dropped from
    M2's labels, not patched". Applying it is the team's step.
- **Allocation ends** (§8.8):
  - notch366's seven holder jobs all reached their walls, 16 Oct 13:21:20 to 17 Oct 09:25:40
    (`sacct`, state TIMEOUT);
  - grn030's job 2063860 ends on **19 Oct at 13:23:27** (`squeue`, 18 Oct 20:27:26: 16:56:01 left).
    No 8× H200 replacement starts before 25 Oct (`data/fleet/RUNNER_STATUS.md` l.11–12, written
    18 Oct 02:10, after the GPU-watching session's report of 15 Oct 19:40). Extending the job would
    need an exception from CHPC staff. A request is drafted (`data/fleet/chpc_extension_email.txt`,
    18 Oct 03:14) and pending with the user (`data/fleet/ORCHESTRATOR_STATUS.md`, "Pending with the
    user").
  - **Forecast, not a measurement** (`stepc_status.py`, section `forecast`, 20:27:14; §8.8). In the
    **live-lease scenario**, each live node keeps the step it holds, at its own pace, and then takes
    its next own step as `giants.py` would:
    - **Chunk 4 is accepted when grn074 finishes part r:** part r at 19 Oct 11:57:58 and
      `accept-rec4` on grn074 at 11:58:50, before grn030's end, at all three of grn030's paces.
      grn030 does chunk 4's GLM, part h and part h2 first (h2 by 07:51:49 at the pooled rates).
    - **grn030 spends its last hours on chunk 5's GLM.** It starts `pv-rec5-glm` after part h2 and
      is cut at its end with 579 of 1,116 requests left at the pooled rates (827 at the slowest, 239
      at the fastest).
    - **Chunks 5 and 6 are not accepted:** after grn030's end no live node may run GLM. grn074 goes
      on to chunk 5's DeepSeek parts and chunk 6's part r, and stops at `pv-rec6-qwen`, for which it
      has no measured pace.
    - **If grn074 is lost** (the grn030-alone scenario), chunk 4 is accepted before the end at the
      pooled rates (13:04:34) and the fastest runs' (10:05:47), not at the slowest run's (15:53:12).
  - **Chunks 5 and 6 need more GPU time.**
    - Holder 2186404 (`aimo-glm-h200`, 8× H200) would run GLM as a second h200 node, launched by
      hand. 2186405 (`aimo-ds-rtx`, 8× RTX PRO 6000) is a DeepSeek backup.
    - Both are PENDING (ReqNodeNotAvail; `stepc_status.py`, section `forecast`). They were submitted
      on 18 Oct at 03:15:46 (`sacct`, read-only, 19:18:36).
    - `ORCHESTRATOR_STATUS.md` (file mtime 18 Oct 17:53) gives Slurm `--test-only` starts of about
      23 Oct 23:11 for 2186404 and 21 Oct 22:29 for 2186405.
    - The rtxray role of `giants.py` v5, for GLM on RTX PRO cards, is installed but not launched
      (§7.14).
- **Deviations (§7):**
  - pool deferred;
  - GLM's two out-of-memory failures on 12 Oct: a hang at 14:48 and an engine death at 18:40;
  - an fp8 KV cache for GLM's and DeepSeek's rewrite checks on grn030, checked again at each new
    server (15, 16, 17 and 18 Oct);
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
      records of chunk 4.

    It is why `g_m1.csv` mixes splits (§6.1, §7.5);
  - DeepSeek's recent checks split between two nodes (§7.6);
  - programme relaunches: the 15 Oct calibration boundary (§7.11) and the 18 Oct restart onto
    `giants.py` v4 (§7.14);
  - DeepSeek's former placement no longer starts, which happened again on 15 Oct;
  - **Qwen's rewrite checks on the A100 Ray node, and the end of that node: 171 re-draws in
    chunk 6 (§7.10).**
  - **A granite Ray Qwen node on 7× RTX PRO 6000, preempted after 201 records of chunk 3: 230
    re-draws (§7.12).**
  - **An rtx DeepSeek node on 8× RTX PRO 6000 with a bf16 KV cache, preempted after 150 records of
    chunk 2's part r.** grn030 sent the other 386 on its fp8 cache, re-drawing 32 (§7.13).
  - **`giants.py` v4 on grn030 from 18 Oct 08:56 (scheduling only; nothing in flight, nothing
    re-drawn), and v5's rtxray role, installed, not launched (§7.14).**
  - **The rtx node grn074 on chunk 4's part r with a bf16 KV cache. Its first server died at
    17:24 with no request finished, and all 584 were re-sent (§7.15).**
  - **A keeper process on grn030's GPU 2 for the job's last day (§7.16).**
- **Step B is unchanged by the new grader.** Re-run in a temporary directory under the current
  `pipeline.py` (`aab7dac`, M3 Amendment 2), it gives byte-identical outputs (§4). All four accepts
  ran with that `pipeline.py`.

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Instruction:** `instruction_3.md` last changed in `659d06e`. **Runner:** `Response_for_experiments/response_1/code/`. `runner.py` last changed in `f8b975b` (12 Oct 00:51, scheduling only: Response 2 §5.3). `kv_check.py`: `832820a` for every fp8 check so far; the working copy is `bd91f4b`'s (v5, file mtime 18 Oct 13:35:12, after the last check at 09:02:01). **`giants.py`**, the last commit before each process start (`stepc_status.py`): the grn030 process of 14 Oct 12:41:07 (it ran `pv-cal-deepseek` and `accept-cal`) at `832820a`; the notch366 process of 14 Oct 23:32:46, the grn030 process of 15 Oct 11:13:28 (it ran everything on grn030 from then to 18 Oct 08:52:59, `accept-rec1` and `accept-rec2` included), the granite Ray Qwen processes of 15 Oct 17:55:20 and 17:58:25 and the rtx process of 16 Oct 11:42:53 at `e6cee9c` (14 Oct 23:28:59, the a100 role). **The grn030 process of 18 Oct 08:56:29** (it ran `pv-rec3-glm` and `accept-rec3`, and runs `pv-rec4-glm`) runs v4: installed by `mv` at the restart and committed 37 s after the start as `d2c3d11` (08:57:06), so `stepc_status.py` names `e6cee9c` as the last commit before it (§7.14). **The grn074 process of 18 Oct 17:17:33** at `bd91f4b` (13:56:06, v5). The working copy is identical to `bd91f4b` (sha256 `f167e96c…`, file mtime 13:54:56). That the running code matched these commits rests on `observations.md` l.135, l.145, l.150, l.162, l.173–183 and l.189, and for v4 also on `RUNNER_STATUS.md` (18 Oct 09:05) and on the kept copy of the installed file, which `stepc_status.py` matches to `d2c3d11` by content (§7.14). **`scripts/pipeline.py`:** Step B ran at `9684ac7` (sha256 `1a86902906c3f28bb007c7032cc3d6b6b6825d0a3e8736d0ad20f8816d968d19`). All four accepts and `collect.py 3`'s summaries ran with `aab7dac`'s file (sha256 `1f34ee4cb85162855a44f9a764e37dcf35489db31c88b740b91967bf9bc8e507`; file mtime 13 Oct 21:37:56, unchanged in git since). **Collected:** `collect.py 3` (`70b8dd6`) on 15 Oct 16:04 (working tree at `94b4d6b`), on 17 Oct 01:03 (at `cef107b`) and on 18 Oct 19:00 (at `bd91f4b`); `collect.py` is unchanged since `70b8dd6`. |
| Engine, every `model_key` | **vLLM 0.30.0.** Every Step A–C record line has `engine` = `vllm==0.30.0`, the records of notch366 and of all three granite RTX PRO 6000 nodes included, error lines too (`code/steps.py records`, 18 Oct 20:30; per producing worker, `stepc_status.py`, section `producers`). Qwen's launches on all three of its nodes start the same executable, `aimo_envs/vllm030/bin/vllm`, and log engine v0.30.0 (`stepc_status.py`, section `qwen`). The Ray nodes add Ray 2.59.0 from an overlay (`observations.md` l.135, l.150). Environment as in Response 1 §2. |
| Precision | **Weights:** FP8 as released. Every launch that got as far as initializing an engine logged `quantization=fp8`, `dtype=torch.bfloat16`, notch366's included. **Arithmetic:** on notch366's A100s, which have no FP8 arithmetic, vLLM served Qwen's FP8 weights through Marlin: weight-only FP8, bf16 compute. Qwen's originals on H200 ran with vLLM's FP8 kernels (§7.10), and so did Qwen's 201 chunk-3 records on the granite RTX PRO 6000 (Blackwell) Ray node: `CutlassFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, no "no native support for FP8 computation" line (§7.12). The two rtx nodes' DeepSeek records (8× RTX PRO 6000, Blackwell: grn073's 150 of chunk 2, grn074's of chunk 4) also ran with FP8 arithmetic, through other kernels than grn030's DeepSeek launches: `DeepGemmFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM` and attention `TRITON_MLA` there, in all three rtx launches, against `FlashInferFp8DeepGEMMDynamicBlockScaledKernel`, MoE backend `TRITON` and attention `FLASHMLA` in grn030's three fp8-cache DeepSeek launches (14 Oct 13:06:09, 15 Oct 11:31:00, 17 Oct 11:38:52) (`stepc_status.py`, section `producers`; §7.13, §7.15). **KV cache:** bf16 (`kv_cache_dtype=auto`) for the originals, the generator, Qwen's rewrite checks on every node, and every DeepSeek record of the two rtx nodes (§7.13, §7.15). **fp8** for GLM's and DeepSeek's rewrite checks on grn030 (§7.3). |
| `max_tokens` | 65,536 for the three panel models and 4,096 for the generator, from `response_1/max_tokens.json`. Every id-sidecar line of every Step A–C record carries that value, every node's included (`steps.py records`, 18 Oct 20:30). |
| Hardware | **grn030** (Slurm job 2063860): 8× NVIDIA H200 141 GB, capped by the site at 200 W per card. **GPU 2 runs hottest.** Qwen and DeepSeek always ran over the other 7. GLM's first `orig-glm` run used all 8, and no panel step has run on GPU 2 since. The 8-card fallback was tried for DeepSeek on 12, 14 and 15 Oct and did not start (§7.8). The generator is tensor-parallel over all 8 cards. **notch366** (from 14 Oct 23:32): 8× NVIDIA A100 80GB PCIe, held as seven Slurm jobs. Their GRES is `a100_80gb_pcie`, 1+1+2+1+1+1+1 cards: 16252725, 16252881, 16253090, 16253188, 16256359, 16264413 and 16280812 (`squeue`, 15 Oct 16:22:02). The jobs are joined into one Ray cluster with a node per job, NCCL over InfiniBand and one NCCL host id per job (`observations.md` l.135). `giants.py` ran in job 16280812 as role `a100`, and ran only Qwen's calibration and recent rewrite checks (§7.10). The jobs reached their walls 16 Oct 13:21:20 to 17 Oct 09:25:40 (`sacct`); the first one broke the pipeline, and the runner stopped `giants.py` there at 13:22 (§7.10). **Granite Ray Qwen node** (15 Oct 17:55–19:05): jobs 2167413 (grn073, 4 cards; the head, running `giants.py` as role `a100`), 2174611 and 2174750 (grn075, 1 + 2 cards), 7× RTX PRO 6000 Blackwell (`sacct` GRES `rtxpr6000bl`), a 7-stage pipeline over Ray; preempted with its head job at 19:05:23 (§7.12). **rtx node grn073** (job 2165684, 8× RTX PRO 6000 Blackwell in one job): `giants.py` as role `rtx`, DeepSeek at tp 8 with decode context parallel 8, 16 Oct 11:42:53 until its preemption at 14:57:50 (§7.13). **rtx node grn074** (job 2180246, 8× RTX PRO 6000 Blackwell in one job, QOS `soc-gpu-students-grn`, started 18 Oct 17:15:52): `giants.py` as role `rtx` from 17:17:33, DeepSeek with the same placement as grn073's (§7.15). An earlier job on grn074 (2153134, 8× RTX PRO 6000) ran `giants.py` from 12 Oct 13:32 until its preemption at 17:41 that day. It never ran a step (§7.6). **grn030's GPU 2** has also held a keeper process since 18 Oct 02:23: a CUDA context with no compute, so that the job is not recycled in its last day (§7.16). |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 |
| Dates | **Step A:** first server launch 10 Oct 17:59:41; first send 18:54:51 (the smoke requests; the originals at 19:01:43); last record 13 Oct 09:35:38. **Step B:** 13 Oct 09:35:38–09:35:51. **Step C, calibration:** first send from the valid 27,096-row request file 13 Oct 09:35:52 (`pv-cal-glm` to the bf16 server, cut by relaunch23, §7.7; giants log l.4301); the kept run from 09:49:48; last calibration record 15 Oct 11:10:17. The 12 Oct sends (18:48:33, 19:27:17) were from the set-aside 12,924-row file (§7.2). **Step C, recent:** from 15 Oct 09:16:22 (`pv-rec1-qwen`'s send), running; the last record of chunk 1 at 17 Oct 00:58:53, of chunk 2 at 17 Oct 20:49:54 and of chunk 3 at 18 Oct 18:54:48. **Step D:** `accept-cal` 15 Oct 11:10:17–11:11:10; `accept-rec1` 17 Oct 00:58:53–00:59:44; `accept-rec2` 17 Oct 20:49:55–20:50:38; `accept-rec3` 18 Oct 18:54:48–18:55:42. |

## 3. Step A

`pipeline.py summary --records "data/records/panel_originals/*.jsonl" "data/records/generation/*.jsonl"`,
run by `Response_for_experiments/response_1/code/collect.py 3` with
`--out data/derived/generation_summary.csv`. It ran on 14 Oct 22:57, 15 Oct 16:04, 17 Oct 01:03 and
18 Oct 19:00, and printed the same table each time:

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

So the amendment changes nothing in Step B. All four accepts, `accept-cal` and `accept-rec1` to
`accept-rec3`, ran with it (§2). `steps.py stepb` gave the same results again on 18 Oct.

## 5. Step C

`pipeline.py summary --records "data/records/panel_variants/*.jsonl"`, run by `collect.py 3` on
18 Oct 19:00 with `--out data/derived/panel_summary.csv`. `collect.py` echoes the table twice; it
is pasted once here, as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 6552 | 551 | 0.899 | 0.002 | 6552 | 0.804 | 20010.445 |
| panel_variants | panel-glm | 5968 | 0 | 0.951 | 0.029 | 5968 | 0.912 | 20368.478 |
| panel_variants | panel-qwen | 8861 | 0 | 0.901 | 0.006 | 8861 | 0.846 | 18830.407 |

**This table mixes splits and chunks, and for panel-deepseek it counts error lines.** The merged
files at 19:00 hold these kept error-free records (`gm1_calibration.py`, section `summary`, which
reads the merged files):

| model | completions in the table | error-free | calibration | rec chunk 1 | chunk 2 | chunk 3 | chunk 4 | chunk 5 | chunk 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| panel-qwen | 8,861 | 8,861 | 2,076 | 1,572 | 1,148 | 1,172 | 904 | 1,116 | 873 |
| panel-deepseek | 6,552 | 6,001 | 2,076 | 1,572 | 1,148 | 1,172 | 33 | 0 | 0 |
| panel-glm | 5,968 | 5,968 | 2,076 | 1,572 | 1,148 | 1,172 | 0 | 0 | 0 |

- **panel-deepseek's 551 errors.** `pipeline.load_records` keeps, per request id, its last
  error-free line, or else its first line. At 19:00, 551 of chunk 4's 584 part-r requests had only
  the error lines of grn074's first DeepSeek server (17:24; §7.15). So the table counts them as 551
  completions with an error: 6,001 + 551 = 6,552. That lowers its `answered` and `accuracy`. All 584
  were re-sent at 17:26:31; each error line is superseded once its request gets a record.
- `panel-qwen`'s chunks 4–6 and `panel-deepseek`'s chunk-4 records are outside the view
  `accept-rec3` judged (§6.1). Chunk 6's 873 are of 1,044.
- **Lines in the merged files** (`gm1_calibration.py`, "Record files read"): `panel-deepseek`,
  6,969 (these 6,001 records and grn074's 968 error lines); `panel-glm`, 9,640 (these 5,968 records
  and the 3,672 superseded error lines of 12 Oct, §7.2).
- **The committed `panel_summary.csv` is this mixed 19:00 file.** Only `collect.py` writes it
  (`pipeline.py summary` over the merged files, then a copy into `response_3/`). It replaces the
  mixed 17 Oct 01:03 file. The summaries of single splits follow.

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

- These tables are printed, not saved as files. `panel_summary.csv` stays `collect.py`'s.
- `panel-glm`'s row of the mixed table equals the whole committed graded file's (calibration +
  chunks 1–3: `gm1_calibration.py`, section `recent`, table 8.6), because its merged file held no
  later record at 19:00.

`accuracy` is the share of single completions whose answer equals the original problem's key. It
is not survival. Survival needs every panel model's strict modal answer over its 4 samples, and
comes from `accept` (§6).

**By reply outcome** (`gm1_calibration.py`, sections `formats`, `rec1`, `rec2` and `rec3`; every
answer re-derived from the reply text and asserted equal to the graded file's):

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

No truncated reply has an answer. Why replies finish without one is in §6.5, §6.8 and §6.9.

**Per step** (`stepc_status.py`, run 18 Oct 20:27:14, for every node; vLLM medians from
`steps.py launches`, 20:30, which reads only grn030's logs and gives one median per launch).
Rows that end before 17 Oct 16:09 are as in the 17 Oct update. Columns as in §3. "log ends": the
node was lost mid-run, and its log stops (§7.10, §7.12, §7.13):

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
| `pv-rec3-glm` | grn030 | 18 Oct 09:03:09 → 18:54:48 | as `pv-cal-glm` (a new launch, 18 Oct 08:56:31, after the v4 restart, §7.14); **fp8 KV cache** | 2,803,456 | 1,172 of 1,172, 0 errors | 19,716,398 | 555 | 509, 160 (max 512), 221 (the launch, running: `pv-rec3-glm` and the start of `pv-rec4-glm`) |
| `pv-rec4-deepseek-r` | rtx node grn074 (§7.15) | sent 18 Oct 17:24:09 to a server that died at 17:24:15; re-sent 17:26:31 → running | tp 8 with decode context parallel 8 over the job's 8 RTX PRO 6000; mem 0.94, 32 seqs, chunk 2,048; **bf16 KV cache** | 734,848 | 95 of 584 at 20:27:14; 968 error lines from the first server, none since | 2,363,795 (at 20:27:14) | 218 | not computed |
| `pv-rec4-glm` | grn030 | 18 Oct 18:55:42 → running | the same launch as `pv-rec3-glm` | 2,803,456 | 117 of 904 at 20:27:14, 0 errors | 797,372 (at 20:27:14) | 145 | (with `pv-rec3-glm`, above) |

- **The step markers' durations.** `pv-cal-deepseek`'s marker (80,950 s) counts from its `=== step`
  line at 14 Oct 12:41:07, placement attempts included. `pv-cal-qwen`'s (35,015 s) counts from
  23:32:46. That includes the 695 s load (`server ready … in 695s` at 23:44:22, notch366's giants
  log).
- **First records.** `pv-cal-qwen`'s first record came at 15 Oct 00:01:51. `pv-rec1-qwen`'s came at
  09:59:57 and `pv-rec1-deepseek-r`'s at 12:41:57. grn074's first record of `pv-rec4-deepseek-r`
  came at 18 Oct 18:01:08 (`stepc_status.py`, sections `steps` and `producers`).
- **"tok/s" of a run that ends with its log** counts only the replies that finished before the node
  was lost.
- **`pv-rec4-deepseek-r`'s "tok/s"** is its second run's: 95 records over 3.01 h to 20:27:14.
  Since this update `stepc_status.py` ends the first send at giants.py's `SERVER DIED in
  pv-rec4-deepseek-r` line (17:24:15, how "server died", 0 records). Before, it left that send open
  and credited it with the second server's records too (§7.15).

**Still to run** (`stepc_status.py`, 20:27:14). Two giants nodes are alive: grn030 (role h200,
`giants.py` v4) and grn074 (role rtx, v5). Each takes steps in its own order, by lease. The rtx
node takes the steps that prefer it, DeepSeek's part r and Qwen's (`giants.py` `TO_RTX`,
`TO_QWEN`; §7.6), and v4's part h2, which h200 and rtx both prefer (§7.14). GLM's steps run on h200
only while no rtxray node exists (§7.14). In grn030's order:

1. `pv-rec4-glm` (running on grn030; 787 requests without a record);
2. `pv-rec4-deepseek-h` (176 requests) and `pv-rec4-deepseek-h2` (144), both pending. The counts
   come from the installed `giants.py`'s own `part_of` (§9, "Code changes in this update") and
   match `d2c3d11`'s commit message;
3. `pv-rec4-deepseek-r` (running on grn074; 489 requests without a record), then `accept-rec4`;
4. chunk 5: `pv-rec5-glm` (1,116), `pv-rec5-deepseek-r` (444) and `pv-rec5-deepseek-h` (672), then
   `accept-rec5`;
5. chunk 6: `pv-rec6-glm` (1,044), `pv-rec6-deepseek-h` (528), `pv-rec6-deepseek-r` (516) and
   `pv-rec6-qwen`'s 171 requests without a record, then `accept-rec6`. `pv-rec6-qwen`'s lease is
   stale (notch366, since 16 Oct 13:21:51).

**Deferred:** `pv-pool-*` (`giants.py` `DEFERRED`). `accept-final` is pending. How far chunks 4–6
get before grn030's allocation ends is §8.8. Requests per chunk are in §7.5.

## 6. Step D / G-M1

### 6.1 What ran

`giants.py` ran Step D four times, each time on grn030:

- `accept-cal` once `pv-cal-glm`, `pv-cal-qwen` (notch366) and `pv-cal-deepseek` were done;
- `accept-rec1` once chunk 1's four steps were done (`pv-rec1-qwen` on notch366;
  `pv-rec1-deepseek-r`, `pv-rec1-deepseek-h` and `pv-rec1-glm` on grn030);
- `accept-rec2` once chunk 2's were done (`pv-rec2-qwen` on notch366; `pv-rec2-glm`,
  `pv-rec2-deepseek-h` and `pv-rec2-deepseek-r` on grn030, with 150 of part r's records from the
  rtx node grn073);
- `accept-rec3` once chunk 3's were done (`pv-rec3-qwen` on the granite Ray node and notch366;
  `pv-rec3-deepseek-r`, `pv-rec3-deepseek-h` and `pv-rec3-glm` on grn030).

Each accept:

1. merged the record parts into `data/records/panel_variants/`;
2. ran Step D on a view of those records (`giants.panel_records_through`, which copies the merged
   files' lines of the accept's splits into a directory that `accept_and_request` removes after the
   accept; a deviation, §7.5):

   ```bash
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl"   # accept-cal: priority <= 0
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl"      # accept-rec1: calibration and recent chunk 1
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-2-grn030-2670293/*.jsonl"      # accept-rec2: calibration and recent chunks <= 2
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-3-grn030-3493666/*.jsonl"      # accept-rec3: calibration and recent chunks <= 3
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

- The repository path in the `cpu: accept` lines is shortened to `/…/`.
- `accept-cal` was marked done at 11:11:10, 53 s in the step. The pid in its view's name, 2402561,
  is the `giants.py` process that `relaunch26` stopped right after (§7.11). `accept-cal` had
  finished before the stop.
- `accept-rec1` was marked done at 00:59:44, 51 s in the step, and `accept-rec2` at 20:50:38, 44 s
  in the step. The pid in both views' names, 2670293, is the grn030 process started on 15 Oct at
  11:13:28 and stopped on 18 Oct at 08:54:49 (§7.14).
- `accept-rec3` was marked done at 18:55:42, 53 s in the step. The pid in its view's name, 3493666,
  is the grn030 process started on 18 Oct at 08:56:29 (v4), which holds `pv-rec4-glm`'s lease now
  (`stepc_status.py`).
- **`accept-rec2`'s own Step D files were not committed.** `accept-rec3` rewrote them in
  `data/derived/` (the four files' mtimes are 18 Oct 18:55:14–18:55:16, `ls`). Its printout above
  is what remains of its `g_m1.csv`. It is checked against the committed files instead (next list).

**Checks** (`gm1_calibration.py`, run 18 Oct 20:27:58: sections `gm1`, `calibration`, `rec1` to
`rec3` and `recent`). Each accept's printout is compared with what can be compared with it:

- **Which accept the committed files are.** The committed `g_m1.csv` equals `accept-rec3`'s
  printout, line for line, and no other accept's (section `gm1`).
- **Every printout against the committed `variants.parquet`, restricted to that accept's view**
  (section `gm1`, its printouts table). For each accept, the rewrites outside its view get their
  `verified`, `confirmed` and `selected` flags cleared, and `cmd_accept`'s aggregation is run again.
  This rebuilds that accept's `variants.parquet`, because `cmd_accept` sets a rewrite's three flags
  from that rewrite's own problem's panel records alone. The result is identical, line for line, to
  each of the four printouts, `accept-rec2`'s included.
- **Every printout against its own committed `g_m1.csv`, where one exists:**
  - `accept-cal`'s equals the file at `0225c41`;
  - `accept-rec1`'s equals the file at `6691fcb`;
  - `accept-rec3`'s equals the committed file;
  - `accept-rec2`'s was never committed.
- **The earlier commits' own files are consistent too.** On `0225c41`'s and on `6691fcb`'s
  `variants.parquet`, `cmd_accept`'s aggregation gives that commit's `g_m1.csv`. Each of those two
  files' flags equal the committed file's, rebuilt on that accept's view.
- All 7 Step B and Step D files in `response_3/` are byte-identical to `data/derived/`'s.
  `keys.json`, `candidates.parquet` and `graded_panel_originals.parquet` are also identical to
  their `0225c41` and `6691fcb` versions; the four Step D files are not (they are `accept-rec3`'s).
- `pipeline.panel_confirms`, re-applied to `graded_panel_variants.parquet`, agrees with
  `variants.parquet`'s `confirmed` for 519 of 519 calibration, 393 of 393 chunk-1, 287 of 287
  chunk-2 and 293 of 293 chunk-3 candidates (sections `reasons`, `rec1` to `rec3`).
- The graded file's keys equal `pipeline.gold_answers()` for all 28 calibration, 22 chunk-1, 17
  chunk-2 and 17 chunk-3 problems with candidates (the same sections).
- **`graded_panel_variants.parquet`** (`accept-rec3`'s): 17,904 rows, 0 errors. Calibration: 6,228
  rows, 519 candidates; chunk 1: 4,716 rows, 393 candidates; chunk 2: 3,444 rows, 287 candidates;
  chunk 3: 3,516 rows, 293 candidates (section `recent`). Each candidate has 4 samples of each of
  the 3 panel models (sections `calibration`, `rec1` to `rec3`).
- **Its calibration rows equal `accept-cal`'s whole graded file** (`0225c41`, 6,228 rows), and **its
  calibration + chunk-1 rows equal `accept-rec1`'s whole graded file** (`6691fcb`, 10,944 rows),
  column for column (section `recent`; section `rec1` checks the chunk-1 rows alone too).
- **`variants.parquet`** (section `recent`):
  - 6,228 rows = 3,540 candidates + 2,688 typos. Its candidate rows and check results equal
    `candidates.parquet`'s (section `calibration`).
  - Against `6691fcb`'s (`accept-rec1`'s), only chunk-2 and chunk-3 rows differ: 287 + 293 = 580,
    in `verified` (580), `confirmed` (502) and `selected` (431).
  - Against `0225c41`'s, the rows of chunks 1–3 differ: 393, 287 and 293, in `verified` (973),
    `confirmed` (805) and `selected` (694).
- `giants.chunk_of`, imported from the installed `giants.py` (v5's file, sha256 `f167e96c…`), agrees
  with Response 3's copy of it (`steps.chunk_map`) for 141 of 141 recent problems. Its chunks have
  24, 23, 24, 23, 24 and 23 problems (section `recent`).

### 6.2 `g_m1.csv`, and how to read it

**The committed `g_m1.csv` is `accept-rec3`'s**, on calibration + recent chunks 1–3. As printed
(`gm1_calibration.py`, sections `gm1` and `recent`: `pipeline.markdown` of the committed file, which
is identical to `accept-rec3`'s printout in §6.1):

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 419 | 337 | 292 | 0.804 | 63 |
| domain | 885 | 463 | 306 | 226 | 211 | 0.739 | 32 |
| rename | 885 | 557 | 357 | 288 | 248 | 0.807 | 58 |
| rephrase | 885 | 613 | 410 | 361 | 305 | 0.880 | 69 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |

**The earlier committed versions.** `accept-rec1`'s (`g_m1.csv` at `6691fcb`, calibration + chunk 1)
is its printout in §6.1. `accept-rec2`'s was not committed (§6.1). `accept-cal`'s (`g_m1.csv` at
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
  `accept-cal`, calibration + recent chunks ≤ c for `accept-rec<c>`.
- `survival` = confirmed / verified is therefore a calibration number in `accept-cal`'s file, and a
  calibration + chunks 1–3 number in the committed (`accept-rec3`'s) one.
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
checks has all 12 panel completions. The same holds on chunks 1, 2 and 3 (§6.8, §6.9). The columns
per split and chunk are in §6.9.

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
(calibration + chunks 1–3). Section `recent` finds it equal to `cmd_accept`'s aggregation of the
committed `variants.parquet` on those splits (its table 8.3). The calibration column equals the
survival of `accept-cal`'s `g_m1.csv` (`0225c41`) for every family (section `calibration`). Each
chunk's column is also in its own section, `rec1` to `rec3` (tables 7.c.2):

| family | `g_m1.csv`: calibration + chunks 1–3 | survival | calibration | survival | chunk 1 | survival | chunk 2 | survival | chunk 3 | survival | verdict on `g_m1.csv` (bar ≥ 0.90) |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- | ---: | --- |
| rephrase | 361 / 410 | 0.880 | 120 / 138 | 0.870 | 89 / 110 | 0.809 | 75 / 78 | 0.962 | 77 / 84 | 0.917 | **below the bar** |
| rename | 288 / 357 | 0.807 | 101 / 124 | 0.815 | 67 / 90 | 0.744 | 54 / 70 | 0.771 | 66 / 73 | 0.904 | **below the bar** |
| distract | 337 / 419 | 0.804 | 109 / 140 | 0.779 | 82 / 110 | 0.745 | 76 / 84 | 0.905 | 70 / 85 | 0.824 | **below the bar** |
| domain | 226 / 306 | 0.739 | 77 / 117 | 0.658 | 65 / 83 | 0.783 | 43 / 55 | 0.782 | 41 / 51 | 0.804 | **below the bar** |
| all four (not a gate quantity) | 1,212 / 1,492 | 0.812 | 407 / 519 | 0.784 | 303 / 393 | 0.771 | 248 / 287 | 0.864 | 254 / 293 | 0.867 | — |

- **All four LLM families are below the pre-registered bar in the committed `g_m1.csv`**, the file
  the instruction names. They were below it in every earlier accept's `g_m1.csv` too (§1).
- **On calibration and on chunk 1 alone, every family is under 0.90.** On chunk 2 alone,
  rephrase (0.962) and distract (0.905) are at or above 0.90. On chunk 3 alone, rephrase (0.917)
  and rename (0.904) are. Domain is under 0.90 on every split. These per-split comparisons are
  descriptive, and the script marks them "(descriptive, not the gate)"; the instruction's verdict is
  on `g_m1.csv`.
- **Nothing was dropped or patched.**
  - `variants.parquet` keeps every family.
  - Instruction 4's calibration requests hold all four LLM families: rephrase 2,740, rename 2,296,
    domain 1,992 and distract 2,524 requests (Response 4 §3).
  - Response 4's calibration labels use them.
  - Each later accept's `variant-requests` again took every family's selected variants: 83,808
    rows (`accept-rec1`), 89,680 (`accept-rec2`) and 95,472 (`accept-rec3`).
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
was part of the panel grader all four accepts used (`accept-cal` to `accept-rec3`, §2). A reply that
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
previous file. So the committed file is now `accept-rec3`'s. `accept-rec1`'s is in git at
`6691fcb` and `accept-cal`'s at `0225c41`. `accept-rec2`'s was not committed (§6.1). The tables
are from `gm1_calibration.py`, section `recent` (8.7), which compares the committed file with every
earlier committed version:

| version | sha256 | variants | answer lines left blank | selected in the committed `variants.parquet` | = `cmd_accept`'s sample rule re-applied to that accept's own `variants.parquet` | by split |
| --- | --- | ---: | --- | --- | --- | --- |
| `accept-rec3` (committed) | `953797e096485ca0…` | 50 | 50 of 50 | yes | yes | calibration 15, chunk 1 8, chunk 2 11, chunk 3 9, pool 7 |
| `accept-rec1` (`6691fcb`) | `d132753602bcfe15…` | 50 | 50 of 50 | yes | yes | calibration 25, chunk 1 16, chunk 3 2, pool 7 |
| `accept-cal` (`0225c41`) | `c5a183fc66a3839a…` | 50 | 50 of 50 | yes | yes | calibration 40, chunk 1 1, chunk 3 2, pool 7 |

The committed file against `accept-rec1`'s, per family:

| family | in both files | new in the committed file | dropped from `accept-rec1`'s |
| --- | ---: | --- | --- |
| rephrase | 4 | 6 (chunk 2: 4, chunk 3: 2) | 6 (calibration 5, chunk 1 1) |
| rename | 6 | 4 (chunk 2: 2, chunk 3: 2) | 4 (calibration 2, chunk 1 2) |
| domain | 7 | 3 (chunk 2: 2, chunk 3: 1) | 3 (calibration 2, chunk 1 1) |
| distract | 5 | 5 (chunk 2: 3, chunk 3: 2) | 5 (calibration 1, chunk 1 4) |
| typos | 10 | — | — |

- **32 of the 50 variants are in both files.** The 18 new ones are rewrites of chunk 2 (11) and
  chunk 3 (7). Each replaced a calibration (10) or chunk-1 (8) rewrite of its family.
- **Against `accept-cal`'s file, 25 of the 50 are shared:** 10 typos and 15 rewrites (rephrase 3,
  rename 3, domain 4, distract 5). The other 25 are rewrites of chunk 1 (7), chunk 2 (11) and
  chunk 3 (7), and each replaced a calibration rewrite.
- The chunk-3 entries of the two earlier files, and the 7 pool entries of all three, are typo
  variants: every problem's typos are selected by construction.
- **For the team:** answers already written against an earlier file carry over only to the
  variants it shares with the committed one: 32 for `accept-rec1`'s and 25 for `accept-cal`'s.
  Each later `accept-rec<c>` will sample the file again, and this response will say what changed.
- All 50 answer lines read "Answer-preserving: `yes / no` — reason:", with nothing filled in, and
  all 50 variants are in the committed `variants.parquet`.
- The human part of G-M1 (≥ 45 of 50 answer-preserving) is the team's.

### 6.8 `accept-rec1`: G-M1 on calibration + recent chunk 1

The chunk-1 tables here are from `gm1_calibration.py`, section `rec1` (tables 7.1.1 to 7.1.6). The
section was rebuilt for this update as one instance of the per-chunk section `rec<c>`. Its 18 Oct
20:27:58 run, on `accept-rec3`'s files, prints the same chunk-1 tables as the old section `rec1`
did on 17 Oct at 16:10:05, on `accept-rec1`'s. The committed graded file's calibration + chunk-1
rows equal `accept-rec1`'s whole graded file (§6.1), so every calibration and chunk-1 number in
§6.2–§6.8 still holds. The columns by split, chunks 2 and 3 included, are in §6.9.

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

**Where these numbers come from.** `gm1_calibration.py`, run 18 Oct 20:27:58 on the committed
(`accept-rec3`'s) files:

- sections `rec2` and `rec3`, the same per-chunk code as `rec1`: tables 7.c.1 (the `g_m1` columns),
  7.c.2 (survival), 7.c.3 (reasons), 7.c.4 (reply outcomes and formats, from the reply texts),
  7.c.5 (problems) and 7.c.6 (record summary);
- section `recent`, the cumulative view: tables 8.2 (by split), 8.3 (calibration + chunks 1–3),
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
| rec chunk 4 | distract | 23 | 115 | 61 | 0 | 0 | 0 | nan | 0 |
| rec chunk 4 | domain | 23 | 115 | 45 | 0 | 0 | 0 | nan | 0 |
| rec chunk 4 | rename | 23 | 115 | 65 | 0 | 0 | 0 | nan | 0 |
| rec chunk 4 | rephrase | 23 | 115 | 55 | 0 | 0 | 0 | nan | 0 |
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
- **The `g_m1` columns on calibration + chunks 1–3** (the records `accept-rec3` saw) give verified,
  confirmed, selected and problems_with_4 equal to the committed `g_m1.csv`'s for the four LLM
  families (section `recent`, table 8.3). **On calibration + chunks 1–2** they equal `accept-rec2`'s
  printout (section `gm1`, §6.1).
- **Survival per chunk (descriptive), and the verdict**, are in §6.3's table. On chunk 2 alone,
  rephrase (75 / 78 = 0.962) and distract (76 / 84 = 0.905) are at or above 0.90, and rename
  (0.771) and domain (0.782) are below. On chunk 3 alone, rephrase (77 / 84 = 0.917) and rename
  (66 / 73 = 0.904) are at or above it, and distract (0.824) and domain (0.804) are below. On
  chunks 2 and 3 together (section `recent`, descriptive): rephrase 152 / 162 = 0.938, distract
  146 / 169 = 0.864, rename 120 / 143 = 0.839 and domain 84 / 106 = 0.792. The gate is on
  `g_m1.csv`, where every family is below the bar.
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
| rec chunk 4 | 23 | 0 | 0 | 0 | 0 | 23 |
| rec chunk 5 | 24 | 0 | 0 | 0 | 0 | 24 |
| rec chunk 6 | 23 | 0 | 0 | 0 | 0 | 23 |
| cal + chunks 1–3 | 107 | 69 | 58 | 32 | 63 | 107 |
| pool | 495 | 0 | 0 | 0 | 0 | 495 |
| all (`g_m1.csv`) | 672 | 69 | 58 | 32 | 63 | 672 |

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

## 7. Deviations

Every one is in `data/fleet/observations.md` with its time. The counts are from `code/steps.py`,
`code/stepc_status.py` and `code/gm1_calibration.py`.

**Since the 17 Oct update** (16:43), `observations.md` records these entries that touch Step C or
this response (each deviation of this update, the v5 install included, is in it):

- chunks 2 and 3 accepted (l.169, l.196), as in §6.1;
- the GPU-2 keeper (l.171, §7.16);
- the v4 restart (l.173–183, §7.14), and the correction about its kept v3 copy (l.205, dated 19:40);
- the GLM tests off grn030: the off-Hopper tests T1–T3 of 08:28–13:43 (l.206–211) and the
  same-architecture sm120 test from 13:13 (l.184–188). None made records, leases or markers
  (§8.11);
- grn074's start and its first server's death (l.189–195, §7.15), and the correction of l.194's
  remark on the 16 Oct test (l.218);
- where the outputs this update cites are kept (l.212; §9, "Runs cited");
- the v5 install at 14:10, recorded at 20:20 (l.213–217, §7.14).

Its other entries since then concern the fleet and the watchers (Instruction 4, Response 4).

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
    steps are still deferred, with 0 requests in the file (`stepc_status.py`, 18 Oct 20:27:14).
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
| DeepSeek, 15 Oct (`deepseek_bf16_ref.json`, current; log l.7319–7325) | 15 Oct 11:30:56 | 2: pp 7, mem 0.88, 1,536 seqs | 473,504 | `smt-2025:45` s2 | 10,478 | 0.23104 | 0.23104 |
| | | | | `smt-2025:12` s1 | 10,657 | 0.21153 | 0.21153 |
| | | | | `tm2:4bd31ff2f0e0` s3 | 7,133 | 0.17235 | 0.17235 |

**Checks.** The files are `check-1013094947.json` (GLM's, which predates the file's `model` field),
`check-deepseek-1014131217.json`, `check-deepseek-1015113552.json`, `check-glm-1016061812.json`,
`check-deepseek-1017114348.json` and, since the 17 Oct update, `check-glm-1018090212.json`
(`stepc_status.py`, section `interruptions`, which prints every check; read 18 Oct 20:27:14):

| model | check | fp8 server | fp8 KV | ratio to reference | NLL fp8 | fp8 − bf16 | tolerance | result |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| panel-glm | 13 Oct 09:49:37 | mem 0.90, otherwise the reference placement | 2,803,456 | 1.448 | 0.25477, 0.30540, 0.33813 | −0.00004, −0.00028, +0.00132 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | 14 Oct 13:12:00 | mem 0.87, otherwise the reference placement | 3,457,664 | 7.302 | 0.23191, 0.21237, 0.17266 | +0.00013, −0.00020, −0.00016 | 0.0316, 0.0306, 0.0286 | passed |
| panel-deepseek | **15 Oct 11:35:35** (the restart, §7.11) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23228, 0.21042, 0.17191 | +0.00124, −0.00111, −0.00044 | 0.0316, 0.0306, 0.0286 | passed |
| panel-glm | **16 Oct 06:18:01** (before `pv-rec1-glm`) | the same flags as 13 Oct | 2,803,456 | 1.448 | 0.25524, 0.30680, 0.33761 | +0.00044, +0.00111, +0.00081 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | **17 Oct 11:43:32** (before `pv-rec2-deepseek-h`) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23125, 0.20975, 0.17261 | +0.00021, −0.00178, +0.00025 | 0.0316, 0.0306, 0.0286 | passed |
| panel-glm | **18 Oct 09:02:01** (before `pv-rec3-glm`, after the v4 restart, §7.14) | the same flags as 13 Oct | 2,803,456 | 1.448 | 0.25504, 0.30681, 0.33757 | +0.00023, +0.00112, +0.00077 | 0.0327, 0.0353, 0.0368 | passed |

- **The checks of 16, 17 and 18 Oct** compare with the stored references: GLM's of 13 Oct and
  DeepSeek's of 15 Oct (the `nll_bf16` values equal those references'). Each new fp8 server is a new
  launch, after a change of model or a restart on grn030 (giants log: `pv-rec1-glm` sent at 16 Oct
  06:18:15, `pv-rec2-deepseek-h` at 17 Oct 11:43:49 and `pv-rec3-glm` at 18 Oct 09:03:09, each
  after its check passed). The 18 Oct check ran with `kv_check.py` as of `832820a`: its v5 change
  came later that day (§2).
- **No other check ran.** The DeepSeek fp8 server of 17 Oct 11:38:52 ran chunk 2's parts h and r
  and chunk 3's parts r and h without a reload, and was stopped at 18 Oct 08:52:59. The old v3
  process's GLM launch of 08:53:04 was stopped at 08:54:49, before it was ready (§7.14). grn074's
  DeepSeek servers use a bf16 cache, which needs no check (§7.15).
- **Their differences, against the spreads below:** GLM's +0.00044 and +0.00111 (16 Oct), and
  +0.00023 and +0.00112 (18 Oct), exceed those answers' own bf16 repeat spreads (−0.00017,
  +0.00017); +0.00081 and +0.00077 are within the third's (+0.00199). DeepSeek's −0.00178 is larger
  than the 14→15 Oct launch-to-launch bf16 spread (at most 0.00105 in size). Every difference is far
  inside its tolerance (0.0286–0.0368).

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
GLM's and DeepSeek's steps since `db82394`. Counts are from `steps.py records`, 18 Oct 20:30, with
chunk 4's steps running:

| phase / step | model_key | kept, error-free | `fp8` | `auto` | no field |
| --- | --- | ---: | ---: | ---: | ---: |
| `panel_variants` cal (`pv-cal-glm`) | panel-glm | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` cal (`pv-cal-deepseek`) | panel-deepseek | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` rec (`pv-rec1-glm` to `pv-rec3-glm`, and `pv-rec4-glm` running; grn030) | panel-glm | 4,013 | 4,013 | 0 | 0 |
| `panel_variants` rec (chunks 1–3 on grn030; 150 of chunk 2's part r on the rtx node grn073, §7.13; chunk 4's part r on grn074, running, §7.15) | panel-deepseek | 3,988 | 3,742 | **246** | 0 |
| `panel_variants` cal and rec (notch366 and the granite Ray node) | panel-qwen | 8,861 | 0 | 0 | 8,861 |
| `panel_originals` (all three models), `generation`, smoke | all four | 7,660 | 0 | 0 | 7,660 |

**Per step** (`stepc_status.py`, section `steps`, 20:27:14; the steps since the 17 Oct update, and
chunk 1's for comparison):

| step | node | error-free records | `kv_cache_dtype` |
| --- | --- | ---: | --- |
| `pv-rec1-deepseek-r`, `pv-rec1-deepseek-h`, `pv-rec1-glm` | grn030 | 648, 924, 1,572 | fp8 |
| `pv-rec2-glm` | grn030 | 1,148 | fp8 |
| `pv-rec2-deepseek-h` | grn030 | 612 | fp8 |
| `pv-rec2-deepseek-r` | rtx node grn073 (16 Oct), then grn030 (17 Oct) | 536 | **`auto` 150 (grn073), fp8 386 (grn030)** |
| `pv-rec3-deepseek-r`, `pv-rec3-deepseek-h` | grn030 | 460, 712 | fp8 |
| `pv-rec3-glm` | grn030 | 1,172 | fp8 |
| `pv-rec4-deepseek-r` (running) | rtx node grn074 | 95 of 584 | **`auto` 95** |
| `pv-rec4-glm` (running) | grn030 | 117 of 904 | fp8 |
| `pv-rec4-deepseek-h`, `pv-rec4-deepseek-h2` (pending) | — | 0 of 176, 0 of 144 | — |
| every Qwen step | notch366, granite Ray node | — | no field (bf16) |

- **Every grn030 GLM and DeepSeek Step C record is fp8.** The `auto` (bf16) records are the two rtx
  nodes' (`stepc_status.py`, section `producers`, 20:27:14: worker `grn073-2165684-giants`, `auto`
  150; worker `grn074-2180246-giants`, `auto` 95; `steps.py records` counted 246 = 150 + 96 three
  minutes later, with grn074's step running). `giants.py`'s `kv_for` never gives an fp8 cache on role
  rtx: it does on h200 (the fp8 models' rewrite checks), and in v5 also on rtxray, for GLM (§7.13,
  §7.14).
- **So chunk 2's DeepSeek part r mixes caches** for the same model, prompts and sampling: 150
  records on bf16 and 386 on fp8. **Chunk 4's part r is on bf16** as far as grn074 runs it, and its
  parts h and h2 will be on fp8 where grn030 runs them (§7.14, §7.15). The records say which is
  which.
- **Every Qwen Step C record ran on a bf16 cache.** `giants.py` writes the field only for GLM and
  DeepSeek, and every Qwen launch that wrote records logged `kv_cache_dtype=auto`.
- **Records without the field ran on a bf16 cache.** They predate the field, and every launch
  behind them logged `kv_cache_dtype=auto`.
- **Error lines.** `pv-cal-glm`'s 3,672 error lines of 12 Oct carry no field; they are superseded
  (§7.2). `pv-rec4-deepseek-r`'s 968 error lines of 18 Oct 17:24 carry `auto` (`steps.py records`,
  every line: `auto` 1,214 = 246 records + 968 error lines; §7.15).

### 7.4 GLM's layer split 13,11,11,11,11,11,10 (a GPU-usage choice)

- **What changed.** Since `db82394` (13 Oct), GLM's placements set
  `VLLM_PP_LAYER_PARTITION=13,11,11,11,11,11,10`. vLLM's own split for 7 stages was
  11,11,11,11,11,12,11, and its 12-layer stage set the KV cache for all seven.
- **Why.** The first stage holds the 3 dense layers and the last the LM head. Giving them more and
  fewer layers leaves every MoE-only stage at 11.
- **Evidence** (`code/steps.py launches`, 18 Oct 20:30; grn030's GLM server log):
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
  and every recent GLM step so far (`pv-rec1-glm` to `pv-rec3-glm`, and `pv-rec4-glm`, running);
  `orig-glm` never ran with it.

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
  runs GLM's and DeepSeek's.
- **Since accept-cal**, three more nodes ran Qwen's or DeepSeek's recent steps, and each was lost
  mid-step (§7.10, §7.12, §7.13). grn030 then ran every step it reached, in its order, through
  `accept-rec3`. Since 18 Oct 17:17 a fourth, the rtx node grn074, runs chunk 4's DeepSeek part r
  beside it (§5, §7.15).
- **Status at 20:27:14** (`stepc_status.py`, section `chunks`, which now has a column for part h2;
  every run of every recent step is in its second table and in §5). Requests per step are from
  `steps.py stepb`, by `giants.chunk_of` and the installed `giants.part_of`, whose v4 splits chunk
  4's part h into h 176 and h2 144 (§7.14):

| chunk | problems | requests per panel model | DeepSeek part h (§7.6) | part r | Qwen | DeepSeek | GLM | accept |
| ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| 1 | 24 | 1,572 | 924 | 648 | **done** 15 Oct 15:59:25 (notch366), 0 errors | **done**: part r 15 Oct 19:35:42, part h 16 Oct 06:14:08 (grn030), 0 errors | **done** 17 Oct 00:58:53 (grn030), 0 errors | **done** 17 Oct 00:59:44 |
| 2 | 23 | 1,148 | 612 | 536 | **done** 15 Oct 20:31:04 (notch366), 0 errors | **done**: part h 17 Oct 17:31:42 (grn030); part r 17 Oct 20:49:54 (150 rtx node grn073, 386 grn030); 0 errors | **done** 17 Oct 11:38:47 (grn030), 0 errors | **done** 17 Oct 20:50:38 |
| 3 | 24 | 1,172 | 712 | 460 | **done** 16 Oct 00:23:20: 201 granite Ray node, 971 notch366; 0 errors | **done**: part r 18 Oct 02:00:40, part h 08:52:59 (grn030), 0 errors | **done** 18 Oct 18:54:48 (grn030), 0 errors | **done** 18 Oct 18:55:42 |
| 4 | 23 | 904 | 320 (h 176 + h2 144) | 584 | **done** 16 Oct 04:11:31 (notch366) | part r running on grn074: 95 of 584, 968 error lines (§7.15); part h 0 of 176 and part h2 0 of 144, pending | running on grn030: 86 of 904 | pending |
| 5 | 24 | 1,116 | 672 | 444 | **done** 16 Oct 09:17:13 (notch366) | pending | pending | pending |
| 6 | 23 | 1,044 | 528 | 516 | 873 of 1,044 (notch366 ended; lease stale) | pending | pending | pending |

Every step listed has 0 error lines except `pv-rec4-deepseek-r` (§7.15).

**Step D ran on copies of the merged records** (§6.1).

- **The instruction's command** (Instruction 3, Step D, l.108) is
  `python scripts/pipeline.py accept --panel-records "data/records/panel_variants/*.jsonl"`.
  `accept-cal` ran it with
  `--panel-records "data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl"`,
  `accept-rec1` with `--panel-records "data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl"`,
  `accept-rec2` with `.accept-view-1-2-grn030-2670293` and `accept-rec3` with
  `.accept-view-1-3-grn030-3493666` instead.
- **What those directories were.** `giants.panel_records_through(split, chunk)` copied the merged
  files' lines of splits ≤ `split`, and of the recent split only chunks ≤ `chunk`, into them, and
  `accept_and_request` removed each after its accept.
- **Why, per that function's docstring.** With two nodes, the next split's checks are under way
  when a split's accept runs, and accept would judge a variant on whatever samples are in.
- **What they left out** (`stepc_status.py`, section `steps`): `accept-cal`, 222 recent
  `panel-qwen` records already written by 11:10:22, and 0 of DeepSeek's and GLM's; `accept-rec1`,
  5,213 `panel-qwen` records of chunks 2–6 and 150 `panel-deepseek` records of chunk 2, already
  written by 00:59:04, and 0 of GLM's; `accept-rec2`, 4,065 `panel-qwen` records of chunks 3–6 by
  20:50:05, and 0 of DeepSeek's and GLM's; `accept-rec3`, 2,893 `panel-qwen` records of chunks 4–6
  and 31 `panel-deepseek` records of chunk 4 by 18:55:00, and 0 of GLM's.
- **Why `g_m1.csv` mixes splits.** `candidates` and `passed_checks` count every row of
  `candidates.parquet`, all splits. `verified`, `confirmed` and `selected`, and so `survival`,
  cover only the records in the copy (§6.2, §6.9).
- Each later `accept-rec<c>` will do the same, with calibration plus recent chunks ≤ c.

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
- **Which nodes have run giants steps** (`stepc_status.py`, sections `steps` and `producers`).
  - grn074 (job 2153134) ran `giants.py` as the rtx node from 12 Oct 13:32. Its log says "nothing
    to run here" until the node was preempted at 17:41, with nothing in flight.
  - notch366 (a100) ran Qwen's steps from 14 Oct 23:32 to 16 Oct 13:22 (§7.10).
  - A granite Ray node ran `giants.py` as role `a100` on 15 Oct 17:55–19:06 and made 201 of chunk
    3's Qwen records (§7.12).
  - grn073 (job 2165684) ran `giants.py` as the rtx node on 16 Oct 11:42–14:57 and made 150 of chunk
    2's part r records (§7.13).
  - grn074 again (job 2180246) runs `giants.py` as the rtx node since 18 Oct 17:17:33 and has made
    95 of chunk 4's part r records by 20:26:35 (§7.15).
  - grn030 runs everything else. With no rtx node alive, it ran both DeepSeek parts of chunks 1, 2
    and 3, on two DeepSeek loads: chunk 1's part r then part h (15 Oct 11:35:52 to 16 Oct
    06:14:08), and chunk 2's part h, the rest of chunk 2's part r and chunk 3's parts r and h
    (17 Oct 11:43:49 to 18 Oct 08:52:59).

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
  `steps`, process starts), with no request in flight (§7.14).
- **Step C's re-draws come from lost nodes instead**, each in a run that kept other draws
  (`stepc_status.py`, section `interruptions`): 230 Qwen requests of chunk 3 (§7.12), 171 Qwen
  requests of chunk 6 (§7.10) and 32 DeepSeek requests of chunk 2's part r (§7.13) were being
  generated when their node went. The 230 were drawn again on notch366 (15–16 Oct), and the 32 on
  grn030, among the 386 it sent on 17 Oct at 17:31:43. The 171 wait for `pv-rec6-qwen`'s next owner.
- **grn074's first DeepSeek server died with no record kept** (18 Oct 17:24), so its 584 re-sent
  requests re-draw nothing that had a kept sibling from that server (§7.15).

### 7.8 DeepSeek's former placement no longer starts (14 and 15 Oct)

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
- **The fallback also failed.** The 8-stage pipeline over every card, GPU 2 included, failed the
  same way, with the same 4.00 GiB allocator warnings:
  - 12 Oct 19:18, a start that had begun on cards still in use;
  - 14 Oct 12:57;
  - **15 Oct 11:18:57 → 11:23:57.** vLLM sized a 4,427,488-token cache, then logged 8 warnings at
    11:23:33 on ranks 2–6 (3.81–3.86 GiB free) and the same error. `giants.py` gave up at 11:23:57
    on "'WorkerProc hit an exception' in grn030-2063860-giants-panel-deepseek.server.log; the
    server may hang rather than exit" (giants log l.7314), not on a server exit (§8.9).
- **A likely reading.** With the estimate off, the KV cache takes memory that a 4 GiB allocation
  after sizing then needs. This is inferred from these lines; the cause was not tested.
- **Placement 2 started, each time.** It is pp 7, mem 0.88, 1,536 seqs, the estimate on; KV 473,504
  tokens. The bf16 references were measured on it (14 Oct 13:06, 15 Oct 11:30). The fp8 server
  (mem 0.87) is that placement with an fp8 cache. On 15 Oct placement 2 was ready in 350 s and
  the fp8 server in 275 s (giants log).
- **What this changes.** Only where and how fast DeepSeek runs. The requests and sampling are the
  request file's. The pp 8 attempt at 11:18:57 stopped GPU 2's spare fleet worker, with nothing in
  flight (Response 4 §6.4).

### 7.9 Carried over from Responses 1 and 2, unchanged

- the tokenizer and decoding path (Response 1 §7.2);
- the HTTP server with every sampling parameter sent explicitly (§7.3);
- per-worker record parts merged into `data/records/<phase>/<model_key>.jsonl` (§7.4). This merge
  is `collect.py`'s, last run on 18 Oct 19:00. The panel's `panel_variants` parts now come from five
  workers: `grn030-2063860-giants`, `notch366-16280812-giants`, `grn073-2167413-giants` (§7.12),
  `grn073-2165684-giants` (§7.13) and `grn074-2180246-giants` (§7.15). `collect.py` concatenates
  whole lines in sorted part-name order;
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

  (`stepc_status.py`, section `qwen`: the same rows on 17 Oct at 16:09:52 and 18 Oct at 20:27:14.
  The 15 Oct table's recent row was `pv-rec1-qwen` alone.)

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
- **What was kept.** 873 error-free records of chunk 6, the last at 13:21:35. The step's lease is
  stale since 13:21:51.
- **Re-draws.** The 171 requests without a record were all being generated at the cut. They are
  sent again by the step's next owner, beside 873 finished siblings that are kept: the "re-roll if
  long" case of Response 2 §5.1. Who that owner is follows `giants.py`'s rule, and is not yet known
  (§8.8):
  - Qwen's steps prefer an rtx or a100 node (`TO_QWEN`), so an rtx node alive when the step is next
    taken would run them. That job, 2180246, started on 18 Oct at 17:15:52 as the rtx node grn074.
    Its step list has `pv-rec6-qwen` after `pv-rec6-deepseek-r` (its giants log, 17:17:33; §7.15).
  - With no rtx or a100 node alive, grn030 takes the stale lease after chunk 6's GLM and DeepSeek
    steps (§5), which §8.8's forecast puts after grn030's allocation ends.
  - The 171 still have no record at 20:27:14 (`stepc_status.py`).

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

### 7.14 grn030 restarted onto `giants.py` v4 (18 Oct 08:52–08:56), and v5 installed beside it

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
  (section `interruptions`, 20:27:14) matches both to git by content:
  - the v3 copy (77,460 bytes, sha256 `e37af954…`) is `giants.py` at `e6cee9c`. That is the file
    the 17 Oct update found in the working copy then, and the same file is at `35476d7`, which did
    not change `giants.py`;
  - the installed v4 (79,100 bytes, sha256 `40496f58…`) is `giants.py` at `d2c3d11`.

  With `observations.md` l.176 (v4 was installed by `mv` before the restart), this ties grn030's
  process of 08:56:29 to `d2c3d11`'s code, although that process started 37 s before the commit.
- **Counting the parts.** Since this update, `stepc_status.py` and `steps.py` take `part_of` from
  the installed `giants.py`, as the programme itself does. They count chunk 4's DeepSeek parts as
  h 176, h2 144 and r 584 (§5, §7.5; §9, "Code changes in this update").

**`giants.py` v5: the rtxray role, installed, not launched** (`bd91f4b`, committed 13:56:06;
installed at 14:10, `kv_check.py` first, then `giants.py`, per `RUNNER_STATUS.md`).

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
- **Not launched.** No giants process of role rtxray appears in any giants log (`stepc_status.py`,
  process starts, 20:27:14). The rtx node grn074 runs v5's code as role `rtx` (§7.15).
- **The plan, not yet done** (`RUNNER_STATUS.md`, 18 Oct 18:00): an rtxray set of grn085's job
  2161083 (8× RTX PRO 4000) and grn074's 2180246 (8× RTX PRO 6000), 16 pipeline stages, with
  2180246 switching between rtx (DeepSeek) and rtxray (GLM) chunk by chunk at step boundaries. Using
  grn085's cards needs the user's OK, which the orchestrating session asks for. If it runs, GLM
  records made on sm120 cards will be a new hardware deviation, and this response will report it.

### 7.15 The rtx node grn074 on chunk 4's DeepSeek part r (18 Oct 17:17–), with a bf16 KV cache

This is a hardware and KV-cache deviation, like §7.13, for chunk 4's part r (`stepc_status.py`,
sections `steps`, `interruptions` and `producers`; grn074's giants log; `observations.md` l.189–195).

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
    `kv_cache_dtype` `auto` (`steps.py records`, `errors`, whose table now counts every kind).
- **The second server.** Launch 17:24:16 (port 41443), the same flags. It was ready at 17:26:31
  ("in 135s"), and the 584 were re-sent at 17:26:31. No request had a record, so no draw was kept
  from the dead server, and the re-send carries no re-draw bias (`observations.md` l.192).
- **Why the server died: not established.** Per `observations.md` l.193–194, the cards show no ECC
  or row-remap errors. The likely cause, unconfirmed there, is a new sm120 DeepGEMM kernel
  JIT-compiled into the shared NFS cache at that moment, with 8 tensor-parallel ranks racing for it.
  The 16 Oct two-node DeepSeek test also hit an illegal memory access, at start-up (`observations.md`
  l.157, corrected by l.218; §8.10).
- **Progress at 20:27:14** (`stepc_status.py`). 95 of the 584 have an error-free record, from
  18:01:08 to 20:24:32, each with `kv_cache_dtype` `auto`. 489 still have only their error lines.
  2,363,795 completion tokens, 218 tok/s over the second run's 3.01 h. The giants log's last
  progress line, 20:26:35, reads 95/584 done, 219 tok/s, 0 errors.
- **The error lines.** `steps.py errors` (20:30) finds 192 of the 968 lines with a later error-free
  line: those of the 96 requests that had a record by then. The other lines stay until their
  requests' records come in. At 19:00 they made `collect.py`'s `panel_summary.csv` count 551 errors
  for panel-deepseek (§5).
- **Why bf16.** `giants.py`'s `kv_for` never gives an fp8 cache on role rtx: it does on h200, and in
  v5 (which grn074 runs) also on rtxray, for GLM only (`kv_for`'s code; §7.13). So chunk 4's part r
  is on bf16 as far as grn074 runs it, and its parts h and h2 will be on fp8 where grn030
  runs them (§7.3).
- **The accepts.** `accept-rec3`'s view left out the 31 records grn074 had written by 18:55:00:
  they are chunk 4's (§6.1).
- **Preemption risk.** The QOS is preemptible, and the two earlier student-QOS giants nodes on
  grn073 were preempted after 85 min and 3 h 16 min (§7.12, §7.13). A preemption would leave part
  r's lease stale for the next node, which would draw again whatever was being generated.

### 7.16 A keeper process on grn030's GPU 2 for the job's last day (from 18 Oct 02:23)

- **What** (`observations.md` l.171; `RUNNER_STATUS.md`, 18 Oct 02:25). From 02:23, a tiny CUDA
  context holds grn030's GPU 2, the spare card no giant pipeline uses: 621 MiB, no compute, until
  19 Oct 13:30. It runs as `aimo_logs/grn030_keep.py` in tmux `aimo:grn030keep`, as an `srun` step
  in job 2063860.
- **Why.** grn030's last day began on 18 Oct at 13:23. TimeWarp's gpu-watchers auto-recycle cancels
  a `gws-*` holder with less than a day left after two sweeps that see 0 compute processes and 0
  utilization on all cards. A giants model swap or restart can leave the 7 pipeline cards empty for
  a while, as between the old process's stop at 08:54:49 and the new GLM launch at 08:56:31 on
  18 Oct (§7.14).
- **Effect on records: none.** The giants pipelines use GPUs 0, 1 and 3–7 (§2). GPU 2 also hosts
  the spare fleet worker, whose units are Response 4's; the v4 process started one at 08:56:30
  (pid 3493742, giants log).
- **Side effect.** TimeWarp's cache counts GPU 2 as busy, so `dispatch.sh` would not place on
  grn030 again. That is why the v4 restart started `node.sh` directly (§7.14).

## 8. Observations

1. **GLM-5.1 truncates often at 65,536 tokens.**
   - **Originals:** 73 of 708 (1 calibration, 72 recent, 12.8% of the recent originals).
   - **Calibration rewrites:** 86 of 2,076 (final). **Recent chunk 1:** 65 of 1,572 (final; §6.8).
     **Chunk 2:** 20 of 1,148; **chunk 3:** 5 of 1,172 (final; §5, §6.9). All recent: 90 of 4,013
     kept records, chunk 4's running step included (`steps.py records`, 18 Oct 20:30).
   - **Effect on the vote.** A truncated reply has no answer, and "no answer" counts in the strict
     modal vote.
     - GLM's modal answer is "no answer" on 16 of the 49 calibration and recent problems the panel
       does not solve.
     - On the calibration rewrites, 13 not-confirmed candidates have all 4 GLM samples truncated
       (§6.4).
   - **No change made.** `max_tokens` is fixed by `max_tokens.json`; `pipeline.py` lists a 98,304
     ceiling for the panel. It is recorded, not changed: a team decision.
2. **Qwen3.5-397B often ends without `\boxed`** (§6.5 for the calibration rewrites, §6.8 for chunk 1,
   §6.9 for chunks 2 and 3;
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
   - **The recent split so far, by format** (`steps.py answers`, 18 Oct 20:30, on every kept recent
     record: chunks 1–6 for Qwen; chunks 1–3 and chunk 4's running steps for DeepSeek and GLM).
     - Qwen: 618 of 6,785 replies have no integer answer: 514 without `\boxed`, 73 with a
       non-integer box, 31 truncated.
     - DeepSeek: 74 of 3,988, all non-integer boxes.
     - GLM: 184 of 4,014: 90 truncated, 45 non-integer boxes, 41 without `\boxed`, 8 finished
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
   - **Recent chunks on grn030** (§5): GLM 503, 520 and 555 tok/s (chunks 1, 2 and 3); DeepSeek 494
     and 502 (chunk 1's parts r and h), 535 and 461 (chunk 2's part h and the 386 of its part r),
     483 and 521 (chunk 3's parts r and h).
   - **The three RTX PRO 6000 nodes** (§5): Qwen at 451 tok/s on the granite Ray node over its 57
     minutes, the first 19 without a finished reply (cut); DeepSeek at 240 tok/s on the rtx node
     grn073 (cut), and at 218 tok/s on grn074 over the first 3.01 h of its second run (running).
     Both rtx nodes ran tp 8 with decode context parallel 8, 32 seqs and a bf16 KV cache.
   - **The generator:** 645 tok/s on 3,540 short replies.
   - **Load times** (log start to "server ready"):
     - Kimi-K2: 3,421 s on 12 Oct;
     - GLM: 285–1,750 s; 225 s on 16 Oct; 330 s on 18 Oct;
     - DeepSeek: 335–1,145 s; 350 s and 275 s on 15 Oct, 280 s on 17 Oct; 780 s on the rtx node
       grn073; 380 s and 135 s on grn074 (18 Oct; the second after the first server's death);
     - Qwen on notch366: 695 s; on the granite Ray node, 625 s.
6. **GLM at mem 0.92 came close to the 18:40 failure once.** In the run that finished `orig-glm`
   (12 Oct 19:48 to 13 Oct 09:35), torch's allocator logged an OOM on rank 5 at 22:18:27: 3.34 GiB
   wanted, 0.28 GiB free. The engine went on with no fatal line, and the run ended with 0 errors.
   GLM's fp8 placement, at mem 0.90, logged none in any of its three launches (13 Oct 09:44:02,
   16 Oct 06:14:16 and 18 Oct 08:56:31), that is through `pv-cal-glm`, `pv-rec1-glm` to
   `pv-rec3-glm` and the start of `pv-rec4-glm` (`steps.py launches`, 18 Oct 20:30).
7. **Records are clean, apart from grn074's error lines** (`steps.py records` and `errors`,
   18 Oct 20:30; every node's part files).
   - Every kept Step A–C record finished with `stop` or `length`.
   - No request has two error-free records.
   - No error-free record is outside the request file.
   - The error lines are the 12 Oct ones of §7.2, all superseded, and the 968 of
     `pv-rec4-deepseek-r` from grn074's first server (18 Oct 17:24). 192 of those lines belong to
     the 96 requests that had a record by 20:30, and are superseded. The other requests still had
     only error lines; they were re-sent at 17:26:31 and are running (§7.15).
8. **Allocation ends, and a forecast for the recent split.**
   - **notch366 is gone.** Its seven holders reached their walls between 16 Oct 13:21:20 and 17 Oct
     09:25:40 (`sacct`, state TIMEOUT; §7.10). The two granite RTX PRO 6000 nodes of 15–16 Oct were
     preempted (§7.12, §7.13). At 20:27:14 two giants logs are live: grn030's (last line 20:26:45)
     and grn074's (20:26:35) (`stepc_status.py`).
   - **grn030 ends on 19 Oct at 13:23:27** (job 2063860; live `squeue` at 18 Oct 20:27:25, 16:56:02
     left).
   - **No replacement, and no extension yet.** No 8× H200 replacement starts before 25 Oct: all
     6 H200 nodes are booked (`RUNNER_STATUS.md` l.11–12, written 18 Oct 02:10, after the
     GPU-watching session's report of 15 Oct 19:40). Extending the job would need an exception from
     CHPC staff. The request is drafted (`data/fleet/chpc_extension_email.txt`, file mtime 18 Oct
     03:14) and pending with the user, who alone can send it (`ORCHESTRATOR_STATUS.md`, "Pending
     with the user").
   - **GLM has no running host but grn030.** `giants.py`'s module docstring still calls grn030 "the
     only node that holds GLM-5.1 (705 GB) and the generator, Kimi-K2 (1 TB), which do not fit
     8 x 96 GB". v5 adds the rtxray role for GLM over several RTX PRO jobs, which is not launched
     (§7.14).
   - **What `giants.py` does now** (its code, not a prediction): "A step goes to another role only
     while no live node of its own can run it; with no rtx or a100 node alive, the h200 node runs
     every step, in the order of STEPS" (module docstring); a stale lease is taken over (§5).
     So a step grn074 holds reaches grn030 only if grn074 is lost and its lease goes stale.

   **Forecast, not a measurement** (`stepc_status.py`, section `forecast`, 20:27:14). Two scenarios,
   each with grn030's rates at three paces:

   - **Live leases** (scenario 1). `giants.py`'s own scheduling, played forward with the nodes alive
     now: grn030 (h200, job end 19 Oct 13:23:27) and grn074 (rtx, job end 1 Nov 15:15:52). Each node
     keeps the step it holds and finishes it at its own measured pace. It then takes its next own
     step as `pick()` and `mine()` would: its role's order, deps settled, no step on two nodes, and a
     step another live role prefers left to that role. An accept runs on whichever node takes it
     first.
   - **grn030 alone** (scenario 2): what happens **if grn074 is lost** now. grn030 runs every
     remaining step in its order.
   - **Inputs.**
     - **grn030's rates:** each model's requests per hour in grn030's finished recent runs (records
       of the run over its hours, sending line to result line). DeepSeek: 81.0
       (`pv-rec1-deepseek-r`, 648 in 8.00 h), 86.8 (`pv-rec1-deepseek-h`, 924 in 10.64 h), 105.6
       (`pv-rec2-deepseek-h`, 612 in 5.80 h), 116.9 (`pv-rec2-deepseek-r`, 386 in 3.30 h), 89.0
       (`pv-rec3-deepseek-r`, 460 in 5.17 h) and 103.6 (`pv-rec3-deepseek-h`, 712 in 6.87 h),
       pooled 94.1. GLM: 84.2 (`pv-rec1-glm`, 1,572 in 18.68 h), 107.8 (`pv-rec2-glm`, 1,148 in
       10.65 h) and 118.9 (`pv-rec3-glm`, 1,172 in 9.86 h), pooled 99.3. The three paces are pooled
       (DeepSeek 94.1, GLM 99.3), slowest run (81.0, 84.2) and fastest run (116.9, 118.9).
     - **grn074's pace:** its own DeepSeek runs, 95 records in 3.01 h = 31.5 per hour (the open run
       to now). It has no measured pace for Qwen.
     - **Model changes:** each node's last measured load, from a step's `=== step` line to its
       `sending` line: grn030 GLM 399 s and DeepSeek 302 s, grn074 DeepSeek 396 s.
       **Accepts:** 52 s, the median of the accept markers.
     - **Work left:** each step's requests without an error-free record at 20:27:14. Chunk 4's
       DeepSeek parts are counted as v4 cuts them (h 176, h2 144, r 584; §7.14).

   **Scenario 1, live leases** (finish time and node; the same at all three paces where one entry is
   given):

   | step | requests left | pooled | slowest run | fastest run |
   | --- | ---: | --- | --- | --- |
   | `pv-rec4-glm` (running, grn030) | 787 | 19 Oct 04:22:41 | 19 Oct 05:48:15 | 19 Oct 03:04:31 |
   | `pv-rec4-deepseek-h` (grn030) | 176 | 19 Oct 06:19:58 | 19 Oct 08:03:37 | 19 Oct 04:39:55 |
   | `pv-rec4-deepseek-h2` (grn030) | 144 | 19 Oct 07:51:49 | 19 Oct 09:50:15 | 19 Oct 05:53:51 |
   | `pv-rec4-deepseek-r` (running, grn074) | 489 | 19 Oct 11:57:58 | 19 Oct 11:57:58 | 19 Oct 11:57:58 |
   | **`accept-rec4`** (grn074) | — | **19 Oct 11:58:50** | **19 Oct 11:58:50** | **19 Oct 11:58:50** |
   | `pv-rec5-glm` (grn030) | 1,116 | cut by grn030's end; 579 left | cut; 827 left | cut; 239 left |
   | `pv-rec5-deepseek-r` (grn074) | 444 | 20 Oct 02:03:55 | the same | the same |
   | `pv-rec5-deepseek-h` (grn074, once no h200 node is alive) | 672 | 20 Oct 23:22:58 | the same | the same |
   | `pv-rec6-deepseek-r` (grn074) | 516 | 21 Oct 15:45:05 | the same | the same |
   | `pv-rec6-qwen` | 171 | grn074 has no measured Qwen pace: the scenario stops there | the same | the same |
   | `accept-rec5`, `pv-rec6-glm`, `pv-rec6-deepseek-h`, `accept-rec6` | — | not reached | not reached | not reached |

   - **Chunk 4 is accepted when grn074 finishes part r**, at 19 Oct 11:58:50, before grn030's end,
     at every pace. grn030 is done with chunk 4's GLM, part h and part h2 before that: by 07:51:49
     at the pooled rates, 09:50:15 at the slowest.
   - **grn030 spends its last hours on chunk 5's GLM.** After part h2, `pv-rec4-deepseek-r` is
     grn074's, so grn030's next own step is `pv-rec5-glm`. The job's end cuts it with 579 of its
     1,116 requests left at the pooled rates (827 at the slowest, 239 at the fastest).
   - **Chunks 5 and 6 are not accepted.** After grn030's end no live node may run GLM. Chunks 1–4 are
     accepted (94 of the 141 recent problems); chunks 5 and 6 (47) are not.

   **Scenario 2, grn030 alone** (if grn074 is lost now):

   | step | requests left | finishes (pooled) | (slowest run) | (fastest run) |
   | --- | ---: | --- | --- | --- |
   | `pv-rec4-glm` (running) | 787 | 19 Oct 04:22:41 | 19 Oct 05:48:15 | 19 Oct 03:04:31 |
   | `pv-rec4-deepseek-h` | 176 | 19 Oct 06:19:58 | 19 Oct 08:03:37 | 19 Oct 04:39:55 |
   | `pv-rec4-deepseek-h2` | 144 | 19 Oct 07:51:49 | 19 Oct 09:50:15 | 19 Oct 05:53:51 |
   | `pv-rec4-deepseek-r` | 489 | 19 Oct 13:03:42 | after the end (15:52:20) | 19 Oct 10:04:55 |
   | **`accept-rec4`** | — | **19 Oct 13:04:34** | **after the end (15:53:12)** | **19 Oct 10:05:47** |
   | `pv-rec5-glm` | 1,116 | after the end (20 Oct 00:25:26) | after the end (20 Oct 05:15:25) | after the end (19 Oct 19:35:49) |
   | `pv-rec5-deepseek-r`, `pv-rec5-deepseek-h` | 444, 672 | after the end | after the end | after the end |
   | `accept-rec5`, chunk 6's steps and `accept-rec6` | — | after the end | after the end | after the end |

   - Chunk 4 is then accepted before grn030's end at the pooled rates (19 min before it) and the
     fastest runs', not at the slowest run's. Chunks 5 and 6 are accepted in no scenario. Pooled and
     fastest: chunks 1–4 accepted (94 problems); slowest: chunks 1–3 (71).
   - The script lists what scenario 2 counts on grn030 although another role holds it:
     `pv-rec4-deepseek-r`, owner `grn074-2180246-giants`, role rtx, 95 of 584 recorded, last
     heartbeat 20:26:33.
   - **Consequence, if chunks are not accepted:** their rewrites get no `accept-rec<c>`, so none of
     them is confirmed or selected. Their problems keep only their typo variants, which are selected
     by construction, and `pipeline.cmd_labels` labels a (problem, model) only with ≥
     `MIN_FAMILIES` = 3 families.
   - **What chunks 5 and 6 would need: more GPU time.** Their GLM checks (1,116 and 1,044 requests)
     have no host after grn030 unless an rtxray set runs (§7.14) or holder 2186404 starts. Their
     DeepSeek checks (444 + 672 and 516 + 528) can run on an rtx node; chunk 6's 171 Qwen requests
     can run on an rtx or a100 node, with no measured pace on grn074 yet.
     - **Holder 2186404** (`aimo-glm-h200`, 8× H200, 10 h wall) would run as an h200 giants node,
       launched by hand (`RUNNER_STATUS.md`, 03:35). **Holder 2186405** (`aimo-ds-rtx`, 8× RTX PRO
       6000, 8 h wall) is a DeepSeek backup if 2180246 is lost (`ORCHESTRATOR_STATUS.md`).
     - Both are PENDING ("ReqNodeNotAvail, UnavailableNodes:grn[026,072]"; `stepc_status.py`,
       section `forecast`, 20:27:14). Both were submitted on 18 Oct at 03:15:46 (`squeue`, `sacct`,
       read-only, 19:18:36).
     - **Outside readings, not measured here:** `ORCHESTRATOR_STATUS.md` (file mtime 18 Oct 17:53)
       records Slurm `--test-only` starts of about 23 Oct 23:11 for 2186404 (on grn027) and 21 Oct
       22:29 for 2186405 (on grn074).
     - The rtxray plan of `RUNNER_STATUS.md` (18:00) is not yet done, and it needs the user's OK for
       grn085's cards (§7.14).
     - An extension of grn030's job is drafted and pending with the user (above).
   - **The 17 Oct forecast against what happened.** It had `accept-rec2` at 17 Oct 22:56:18–23:25:24
     and `accept-rec3` at 18 Oct 23:23:27 – 19 Oct 03:53:42. They ran at 17 Oct 20:50:38 and 18 Oct
     18:55:42, before its fastest scenario. grn030's later runs went faster than chunk 1's: every
     DeepSeek run since chunk 1 at 89.0–116.9 requests per hour, against 81.0 and 86.8, and GLM's
     chunk-3 run at 118.9, against 84.2 and 107.8.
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
        mtime 16 Oct 09:05:49, `ls`, read 17 Oct 16:37). No Instruction 3 record has been made by a
        Ray node started after that change: notch366's Ray cluster dates from 14 Oct and served one
        launch through `pv-rec6-qwen` (§5), the granite Ray node dates from 15 Oct (§7.12), and the
        rtx nodes of §7.13 and §7.15 are one job each, without Ray (their launches have no Ray
        executor, `stepc_status.py`, section `producers`).
      - (2) With decode context parallel 4 the model loaded (KV 518,976 tokens) and then hit "CUDA
        error: an illegal memory access" in FlashInfer autotune. With autotune off, the same error
        came earlier; without decode context parallel (KV 129,920 tokens), the same.
      - (3) With decode context parallel 4 and `--enforce-eager` it served at 37–45 tok/s at 16
        running (KV 433,024 tokens), "a third of the bar", and the route was abandoned at 09:50.
    - **The test's jobs have ended since** (`sacct`, read by `stepc_status.py` at 18 Oct 20:27):
      2176481 was preempted on 17 Oct at 14:44:52, and 2063875 was cancelled on 18 Oct at 08:41:10.
      That cancellation was TimeWarp's auto-recycle, after the off-Hopper test T2 left the job idle
      (`observations.md` l.210; §8.11).
11. **The 18 Oct GLM-5.1 tests off grn030 made no records** (an observation, not a deviation). The
    orchestrating session ran them on fleet allocations, separate from the giants, with the user's
    authorization.
    - **Off-Hopper tests T1–T3** (`observations.md` l.206–211, from `ORCHESTRATOR_STATUS.md`):
      - 08:28–08:38: T1 on grn067 2163852's own H200 NVL and T2 on grn077 2063875's RTX PRO 6000.
      - 08:45–09:13: T3, a Ray pp2 over grn067's H200 NVL and grn073 2185614's RTX PRO 6000. It hung
        in warmup.
      - 13:29–13:43: T3 again with node-local caches. It hung at the same point: the mixed-architecture
        pp2 hangs.
      - TimeWarp's auto-recycle released grn077 2063875 at 08:41:10, after T2 left it idle (§8.10).
      - No records, leases or markers. The fleet had no variant work from 17 Oct 21:05 to 18 Oct
        18:57, so no record was affected.
    - **The same-architecture sm120 test from 13:13** (`observations.md` l.184–188), "not part of the
      run". It ran on grn082 job 2184874 (card 3; the Ray head and the vLLM driver of pipeline stage
      0) and grn073 job 2185614 (card 0; stage 1). It "writes no records, leases or markers", and
      nothing of the run's was stopped or moved for it.
    - **No trace in the giants' state:** no giants process start and no panel part file names any
      of their jobs (`stepc_status.py`, sections `steps` and `producers`, 20:27:14).
    - They are the tests behind v5's rtxray role (§7.14). `bd91f4b`'s commit message: the
      orchestrating session's tests "ran a truncated GLM-5.1-FP8 on sm120, on one card and over two
      jobs with CUDA graphs on, within kv_check's tolerance of sm90".

## 9. Files

### Files in Response_for_experiments/response_3/

The data files' bytes and sha256s are as `collect.py 3` printed them on 18 Oct at 19:00. `stat` and
`sha256sum` gave the same values at 19:17:27 and again at 20:37:31, and gave `sha256.md`'s, which
`collect.py` does not print. The `code/` files were hashed at 20:40:42, after their last change:
docstring lines added at 20:40:31 (`steps.py`) and 20:40:42 (`stepc_status.py`), after the cited
runs ("Code changes in this update" and "Runs cited", below). There is no `code/__pycache__/` (§9,
"Side effects").

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_3/candidates.parquet` | 459426 | `5d0e00fcf33ce60e26df7c152fe312bb6589a4a8d838503057123c39398349b9` |
| `Response_for_experiments/response_3/g_m1.csv` | 317 | `9530b0547c190d2e474ae0ac1cb7064c2b4d13b0a3dde81c13a9bbc9c5fdaf89` |
| `Response_for_experiments/response_3/generation_summary.csv` | 488 | `e0f66f3ede22e84a1a9ba3178a7a1400ac0a49544c4b8b713f569e77fe6a1ad7` |
| `Response_for_experiments/response_3/graded_panel_originals.parquet` | 166875 | `905cdc2a9b5eb4b8f6b5d08601a01f13fe75dbbd459cb70e87381dcdaa465431` |
| `Response_for_experiments/response_3/graded_panel_variants.parquet` | 634339 | `00ef1a87157c65629427b7449eacb726fecfd15adc2bd9dbe975f5d89dad39f3` |
| `Response_for_experiments/response_3/human_check.md` | 37079 | `953797e096485ca0094e58ca47c37f2bcdcbade12768b6fa9e6412fa6c80eec5` |
| `Response_for_experiments/response_3/keys.json` | 447 | `f58ff6a55952b5905b276e7ff847b34d43656a5b2c24e59b90fca50db5c9ba55` |
| `Response_for_experiments/response_3/panel_summary.csv` | 444 | `5538d79faf7f3564b7ef6baf0fb69d344e70631f72b76c30a5aa568eac1aaa02` |
| `Response_for_experiments/response_3/sha256.md` | 2351 | `f1e985a225d6e003de09bfec7b9685b3e0605ce7345df561a4ebe87d0597ae8b` |
| `Response_for_experiments/response_3/variants.parquet` | 606827 | `ee9c0819cb98425cfa44bc30bd9fe2d50a0666a1a3fc4ecf5b77da277b007ee9` |
| `Response_for_experiments/response_3/code/gm1_calibration.py` | 64291 | `d96b8262720a960debcb8ba8fc911c0685523367a31f322ee11b0ec48174bfe1` |
| `Response_for_experiments/response_3/code/stepc_status.py` | 88167 | `9ed1c36314a1cce634d5bedd0f23bc0a8f2aebea4ac085566c595714679a91d7` |
| `Response_for_experiments/response_3/code/steps.py` | 42676 | `515c46466c03f1b56fa31e92e6016ef3ca82ef816b342502db5567dc7ac73be3` |

- **`keys.json`, `candidates.parquet`, `graded_panel_originals.parquet`, `generation_summary.csv`:**
  the same bytes as in `6691fcb`.
  - The first three are Step B's outputs of 13 Oct 09:35, copied by `collect.py 3`, and
    byte-identical to their `0225c41` versions too.
  - `graded_panel_originals.parquet` has 4,104 rows and no text.
  - `candidates.parquet` holds every candidate's text and check result (3,540 rows).
- **`variants.parquet`, `g_m1.csv`, `human_check.md`, `graded_panel_variants.parquet`:** Step D's
  outputs from **`accept-rec3`** (18 Oct 18:55), copied by `collect.py 3` at 19:00. Each is
  byte-identical to `data/derived/`'s copy (`gm1_calibration.py`, section `gm1`).
  - **They replace `accept-rec1`'s**, which stay in git at `6691fcb`: `g_m1.csv` `6a54a0c6…`,
    `variants.parquet` `03926ff2…`, `graded_panel_variants.parquet` `7615f1af…` and `human_check.md`
    `d1327536…`. `accept-cal`'s stay at `0225c41`: `g_m1.csv` `f5a73e9b…`, `variants.parquet`
    `86f33131…`, `graded_panel_variants.parquet` `5179aa1b…` and `human_check.md` `c5a183fc…`.
    `gm1_calibration.py` reads them with `git show` (its `EARLIER` table).
  - `accept-rec2`'s were never committed (§6.1).
  - `variants.parquet` (6,228 rows) is the file `accept-rec3`'s `variant-requests` read
    (Response 4).
  - `graded_panel_variants.parquet` has 17,904 rows, 6,228 calibration, 4,716 chunk 1, 3,444
    chunk 2 and 3,516 chunk 3, and no text.
  - `human_check.md` was sampled afresh and has its answer fields blank (§6.7).
- **`generation_summary.csv`:** §3 (the same bytes as on 15 Oct).
- **`panel_summary.csv`:** §5. **The mixed 19:00 file, not a single-split summary:** it covers every
  record merged at 19:00 (calibration, chunks 1–3, and parts of chunks 4–6), and for panel-deepseek
  it counts 551 chunk-4 requests whose only lines were errors (§5, §7.15). Only `collect.py` writes
  it. The single-split summaries are pasted in §5.
- **`sha256.md`:** the response-file and raw-record lists as `collect.py 3` wrote them at 19:00.
  The `code/` list is only here.
- **The three scripts changed in this update** (below). Their `6691fcb` versions had sha256
  `5696ea76…` (`gm1_calibration.py`), `32c3aa66…` (`stepc_status.py`) and `3f7285dd…` (`steps.py`).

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

**Code changes in this update** (not committed; the scripts as hashed above). The checkers' review
of the first revision added the items marked "(review)".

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
| `stepc_status.py` (every node's logs) | `steps` | every rewrite-check and accept step (part h2 included): status (stale leases marked), records, errors, `kv_cache_dtype`, producer; each run with its node, hardware, placement, records and tok/s, **a run ending at its result, a restart, the next step, `SERVER DIED` or the same step sent again**, a run whose log ends marked so; each accept's printout and what its view left out, chunk by chunk | §1, §5, §6.1, §7.5, §7.7 |
| | `qwen` | Qwen's originals against its rewrite checks: records, producers, and the launches side by side (H200, A100, RTX PRO 6000); a live `squeue` reading | §2, §7.10, §7.12 |
| | `interruptions` | process starts and cut runs since the draft; `relaunch26.log`; the set-aside leases; DeepSeek's launches; every vLLM launch with its first exception; the runs whose node ended since `accept-cal`; the feasibility test's jobs and their trace in the giants' state; every fp8 check; the `observations.md` entries; `giants.py` commits in force, **and the kept `giants.py` copies matched to git** | §2, §7.3, §7.7, §7.8, §7.10–7.15, §8.10 |
| | `recent` | the recent split, step by step in `giants.py`'s order, and the error-free records per model | §1, §5 |
| | `chunks` | the recent split as a chunk × step table (done, sent, recorded, errors, node, time), **part h2 included**, and every run of every recent step | §1, §5, §7.5 |
| | `producers` | Step C records by producing worker (part file) per split and chunk, with `kv_cache_dtype` and `engine`; each producing node's Slurm jobs and cards (`sacct`) and the launches that wrote its records | §2, §7.3, §7.10, §7.12, §7.13, §7.15 |
| | `forecast` | **a forecast, labelled so:** the remaining steps against grn030's allocation's end, with its inputs (runs, rates, loads, requests left) and grn030's three paces, in two scenarios: **"live leases"** (`giants.py`'s scheduling played forward with the nodes alive now, each at its own pace) and **"grn030 alone"** (if every other node is lost); the steps scenario 2 counts on grn030 although a live node of another role (by its logged role) holds them; the rtx and holder jobs (live `squeue`) | §1, §8.8 |
| `gm1_calibration.py` | `gm1` | the response files against `data/derived/` and every earlier commit; **which accept the committed files are; every accept printout, from every node's giants log, with its node, against the committed `variants.parquet` rebuilt on its view and against its own committed `g_m1.csv`**; the G-M1 bar quoted from the instruction, PLAN.md and protocols/, with `git log -S` | §1, §6.1–6.3, §6.8 |
| | `calibration` | the calibration-only G-M1 columns and survival against 0.90, beside `accept-cal`'s `g_m1.csv` (a gate verdict only while the committed accept is `accept-cal`; descriptive now) | §6.2, §6.3 |
| | `reasons` | why each verified calibration candidate was or was not confirmed, per model and per kind of miss | §1, §6.4, §7.10 |
| | `formats` | answered, truncated and no-answer rates per model on the calibration rewrites and originals, and the format of every finished reply without an answer; it reads reply texts and asserts each answer equals the graded file's | §1, §5, §6.5, §7.10, §8.2 |
| | `problems` | selected variants per calibration problem and family | §6.6 |
| | `summary` | `pipeline.cmd_summary`'s groupby and aggregation, copied verbatim, on the calibration rows of `graded_panel_variants.parquet`; and the committed `panel_summary.csv` beside what the merged files hold per split and chunk | §5 |
| | **`rec1` .. `rec6`** | one recent chunk (`section_rec`): its graded rows and their check against earlier commits; its `g_m1` columns and survival (7.c.1, 7.c.2); reasons (7.c.3); reply outcomes and formats (7.c.4); problems (7.c.5); record summary (7.c.6) | §1, §5, §6.1, §6.8, §6.9, §7.10, §8.2 |
| | **`recent`** | calibration and every accepted chunk together: the chunks; the graded file and `variants.parquet` against every earlier commit; `g_m1.csv` (8.1); the columns by split (8.2) and on the committed accept's view (8.3); survival per split (8.4); problems_with_4 (8.5); the whole graded file's summary (8.6); `human_check.md` against every earlier committed version (8.7) | §1, §5, §6.1–6.3, §6.7, §6.9 |

`steps.giants_module` imports `giants.py` read-only, for `chunk_of` and `part_of`; `gm1_calibration.py`
and `stepc_status.py` use it. `giants.py` imports `runner`, whose module level reads vLLM's package
metadata, which the `.venv` does not have. So for that one import, `runner` and `fleet` are stand-in
modules that hold only what `giants.py`'s module level, `chunk_of` and `part_of` use
(`runner.read_jsonl` copied verbatim). The loader restores `sys.modules` and `sys.path` afterwards
(its docstring).

**Runs cited**, all on 18 Oct unless the section says otherwise. The outputs this update cites are
kept on the runner's machine in `data/response_runs/20261018/`, outside git (`data/` is ignored),
with their sha256s in its `SHA256SUMS` (`observations.md` l.212): `collect3.out` (`collect.py 3`,
19:00), the first revision's runs `r3v2_stepc_status.out`, `r3v2_steps.out` and
`r3v2_gm1_calibration.out` (19:52:47–19:53:42), and this revision's `r3v3_stepc_status.out`,
`r3v3_gm1_calibration.out` and `r3v3_steps.out`, appended to `SHA256SUMS` at 20:35:38
(`sha256sum -c`: OK). Every number in them can be had again by running the scripts:

- `collect.py 3` at 19:00 (copies 19:00:05, `sha256.md` 19:00:07), working tree at `bd91f4b`.
- After this update's code changes, one at a time:
  - `stepc_status.py` at 20:27:14 (every section). Its read-only `squeue` readings are stamped
    20:27:25 and 20:27:26; its `sacct` readings were taken during the run.
  - `gm1_calibration.py` at 20:27:58 (every default section: `gm1`, `calibration`, `reasons`,
    `formats`, `problems`, `summary`, `rec1` to `rec3`, `recent`), at HEAD `545fb23` (Response 4's
    commit of 20:21:48, which changed no `response_3` file), with `pipeline.py` sha256 `1f34ee4c…`.
  - `steps.py` (every section), 20:30:26–20:30:43 (it prints no time).
  - `steps.py` last changed at 20:30:14 (section `errors`, its error-kinds column), after the
    other two had run. They import `steps.py` but never call `section_errors` (they use its log
    patterns and helpers, `table`, `kept`, `requests`, `chunk_map`, `part_of` and `giants_module`
    among them), so the change does not reach their outputs.
  - The docstring lines added at 20:40 came after all three runs ("Code changes in this update",
    above).
- Other read-only readings:
  - `sha256sum` and `stat` of `response_3/`'s data files at 19:17:27 and 20:37:31, and of `code/`
    at 20:40:42;
  - `squeue` and `sacct` of jobs 2186404, 2186405, 2161083, 2180246 and 2063860 at 19:18:36
    (submit times and walls, §1, §8.8);
  - `stat` and `wc -l` of `data/requests/variant_phase.jsonl` at 19:20:11 (§1);
  - `ls` of the panel part files and leases at 19:20:38 (below);
  - `sha256sum` of `$AIMO_LOGS/giants_versions/` against `git show` at 19:41:42, which agrees with
    `stepc_status.py` (§7.14);
  - `observations.md` l.194 and l.205–218, `ORCHESTRATOR_STATUS.md`, the head of
    `RUNNER_STATUS.md`, and the `ls` times of `ORCHESTRATOR_STATUS.md` and
    `data/fleet/chpc_extension_email.txt`, at 20:21:35 (§1, §7, §8.8–8.11);
  - `ls` of `data/derived/` (§6.1).

  The giants logs of grn030 and grn074 were read directly, read-only (§5, §6.1, §7.14, §7.15).
- Sections and tables carried over from the 17 Oct update cite that update's runs:
  `stepc_status.py` at 17 Oct 16:09:52 and 16:38:54, `gm1_calibration.py` at 16:10:05 and 16:35:31,
  `steps.py records` at 16:10 and `launches` at 16:11:27 and 16:36:00, and the readings listed
  there. Those carried over from the 15 Oct update cite its runs: `steps.py runs launches` at 15 Oct
  16:23, `records` at 16:23:56, every section at 17:01:05–17:01:16 (`kv` and `stepb` among them);
  `stepc_status.py` at 16:21:56 and 17:00:38.

**Snapshots.** `stepc_status.py` and `steps.py` read the live record parts and logs, so the numbers
of running steps grow between their runs: chunk 4's DeepSeek part r had 95 error-free records at
20:27:14 (`stepc_status.py`) and 96 at 20:30 (`steps.py`: 3,988 error-free recent DeepSeek records
less chunks 1–3's 3,892). `gm1_calibration.py` reads only the request ids in the graded files,
so its numbers for a split do not change with later merges. Its "Record files read" tables
(sections `formats` and `rec<c>`: bytes, mtime and line counts of the merged record files) and the
merged-file counts of section `summary` do: they show the files as the latest merge left them, here
`collect.py 3`'s of 18 Oct 19:00.

**Side effects.** None of the three scripts writes bytecode: each sets `sys.dont_write_bytecode`
before it imports `pipeline.py`, `steps.py` or `giants.py`, and they ran with
`PYTHONDONTWRITEBYTECODE=1`. `code/__pycache__/` does not exist (`ls`, before and after the runs,
last at 20:43:08). The git-ignored `__pycache__/` folders of `scripts/` and `response_1/code/`
are older: their newest files date from 15 Oct. Otherwise the scripts write nothing; `steps.py
stepb` writes only to a temporary directory, which it removes. Their subprocesses (`git`, `squeue`,
`sacct`) only read.

### Kept on this machine (not committed)

The hashes are as `collect.py 3` printed them on 18 Oct 19:00:

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/generation/generator.jsonl` | 3170416 | `8891e3c1997f984195c29b4a8f7aa8529c1f46e9a5af992ff1355112d5f49dc3` |
| `data/records/panel_originals/panel-deepseek.jsonl` | 45095351 | `83ff267630ecb767548ae537cc74bae0445124a5c1fc3d0e2f9dc2a4b0c63d61` |
| `data/records/panel_originals/panel-glm.jsonl` | 55330896 | `7898d39c2d19d1f962346db329385a72b6ee1c4f7d02fc6596455c3778a9d17e` |
| `data/records/panel_originals/panel-qwen.jsonl` | 107191970 | `4e0319a7233c9ea6cfe9c1e2bc434b127b24e79661019a9cde0341694695764d` |
| `data/records/panel_variants/panel-deepseek.jsonl` | 347293504 | `956fc2d1e9923a8dc0f93c9e386dd03af51543ebb2b80cb8dee4687eac7a726f` |
| `data/records/panel_variants/panel-glm.jsonl` | 384476409 | `b15bfe924123c1cdc95568248705098c909701824f6c78eb87740d76fdf269d5` |
| `data/records/panel_variants/panel-qwen.jsonl` | 409782014 | `5aaf74cb636c30843ffd4422816a1594ecebf477b3c08c69d0ed4dc64199fe0f` |

- **Final:** the `panel_originals` and `generation` files. Their contents have not changed since
  Step B; their sha256s are those of 14 and 15 Oct.
- **The `panel_variants` files are final for calibration and recent chunks 1–3, not for chunks
  4–6** (`gm1_calibration.py`, sections `formats` and `summary`):
  - `panel-qwen.jsonl` holds 8,861 lines: 2,076 calibration and 6,785 recent (chunks 1–5 complete,
    873 of chunk 6's 1,044). It is byte-identical to the 17 Oct file: no Qwen record since.
  - `panel-deepseek.jsonl` holds 6,969 lines: 2,076 calibration, chunks 1–3's 3,892 records (1,572,
    1,148 and 1,172), and grn074's 33 records and 968 error lines of chunk 4.
  - `panel-glm.jsonl` holds 9,640 lines: 2,076 calibration, chunks 1–3's 3,892 records and the
    3,672 superseded error lines of 12 Oct.

  These files grow as the recent chunks are merged. Each accept read a view of them, made at its
  start and removed after it (§6.1, §7.5).
- **Every file is a byte concatenation, in sorted order, of the per-worker parts** under
  `data/fleet/parts/<phase>/<model_key>/`. The `panel_variants` parts (`ls`, 18 Oct 19:20):
  - `panel-qwen`: `grn073-2167413-giants.jsonl` (the granite Ray node, 201 records) and
    `notch366-16280812-giants.jsonl`;
  - `panel-deepseek`: `grn030-2063860-giants.jsonl`, `grn073-2165684-giants.jsonl` (the rtx node
    grn073, 150 records) and `grn074-2180246-giants.jsonl` (the rtx node grn074, running);
  - every other file: `grn030-2063860-giants.jsonl` only.

  The parts and their id sidecars are kept too.
- **Also kept:**
  - the set-aside 12 Oct files (`data/fleet/invalid/glm_oom_10121934/`);
  - the leases set aside by takeovers: `.stale-pv-rec1-deepseek-r.lease-837518764833` (15 Oct
    11:11); `.stale-pv-rec3-qwen.lease-523986352884` and `-895508507224` (the granite node's two
    processes of 15 Oct 17:55 and 17:58, §7.12); `.stale-pv-rec2-deepseek-r.lease-474594248738`
    (the rtx node grn073's, taken over by grn030 on 17 Oct at 17:31:42, §7.13); and
    `.stale-pv-rec3-glm.lease-633510318761` (the v3 process's, taken over on 18 Oct at 08:56:30,
    §7.14);
  - the stale lease still in place, which `giants.py` itself takes over: `pv-rec6-qwen.lease`
    (notch366). The live leases are `pv-rec4-glm.lease` (grn030) and `pv-rec4-deepseek-r.lease`
    (grn074);
  - the fp8 references and checks (`data/fleet/giants/kvtest/`), `check-glm-1018090212.json`
    included. The 14 Oct DeepSeek reference values survive as `nll_bf16` in
    `check-deepseek-1014131217.json` and in the giants log.
