# Response 3 — Rewritten problems: generate, verify, accept (experiment M1, gate G-M1) — *partial*

Run on CHPC (University of Utah), 10–17 Oct 2026, by the team's Claude Code session on the runner's
side. Granite node grn030 (8× H200) runs everything except Qwen3.5-397B's rewrite checks. From
14 Oct 23:32 to 16 Oct 13:22 those ran on notchpeak node notch366 (8× A100 80GB), as one pipeline
over a Ray cluster (§7.10). Two granite nodes made Step C records before they were preempted
(about 37 minutes and 2 h 45 min of records): a Ray Qwen node on 7× RTX PRO 6000 (15 Oct 17:55–19:05, §7.12) and an rtx DeepSeek
node on 8× RTX PRO 6000 (16 Oct 11:42–14:57, §7.13). Times are MDT (UTC−6).

**Partial: calibration and recent chunk 1 have been through all four steps, and G-M1's machine part
is reported on both (§6).**

- Steps A and B are complete for the calibration and recent splits. The pool split is deferred
  (§7.1).
- Step C finished its calibration checks on 15 Oct at 11:10:17, and `accept-cal` ran at
  11:10:17–11:11:10.
- The recent split is checked chunk by chunk (§7.5). Chunk 1 finished on 17 Oct at 00:58:53, and
  `accept-rec1` ran at 00:58:53–00:59:44. Chunks 2–6 are running or pending.
- **All four LLM families are below the pre-registered survival bar of 0.90**: on calibration, on
  recent chunk 1, and on both together (§6.3, §6.8).

Snapshots (this update):

- `collect.py 3` merged the records and copied the response files on 17 Oct at 01:03 (the copies'
  mtime is 01:03:29).
- `code/stepc_status.py` ran at 16:09:52, `code/gm1_calibration.py` at 16:10:05,
  `code/steps.py records` at 16:10 and `code/steps.py launches` at 16:11:27. Running steps are
  quoted as of 16:09:52.
- `gm1_calibration.py` gained a section `rec1` (accept-rec1, §6.8); its section `gm1` now checks
  both accepts' files and printouts; and its calibration sections (`calibration`, `reasons`,
  `formats`, `problems`, `summary`) now read only the calibration rows of the committed files.
  Their output is identical, line for line, to the 15 Oct 17:00:33 run, apart from the tables of
  files read (sizes and times), a few headings and source lines, a column now compared with
  `accept-cal`'s `g_m1.csv`, the merged-file counts added to `summary`, and the by-split and
  human-check tables, which moved to `rec1`.
- `stepc_status.py` gained sections `chunks`, `producers` and `forecast` (§9, "Code").

Numbers carried over from the 15 Oct 17:04 update (`0225c41`) are unchanged unless a section says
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
- **Step C, recent** (`stepc_status.py`, section `chunks`, read 17 Oct 16:09:52). Every kept recent
  record is error-free (0 error lines in every recent step):

  | chunk | problems | Qwen | DeepSeek part r | DeepSeek part h | GLM | accept |
  | ---: | ---: | --- | --- | --- | --- | --- |
  | 1 | 24 | done 15 Oct 15:59:25 (notch366) | done 15 Oct 19:35:42 (grn030) | done 16 Oct 06:14:08 (grn030) | done 17 Oct 00:58:53 (grn030) | **done 17 Oct 00:59:44** |
  | 2 | 23 | done 15 Oct 20:31:04 (notch366) | 150 of 536 (rtx node, preempted 16 Oct 14:57; §7.13) | running on grn030: 411 of 612 | done 17 Oct 11:38:47 (grn030) | pending |
  | 3 | 24 | done 16 Oct 00:23:20 (201 granite Ray node, §7.12; 971 notch366) | pending | pending | pending | pending |
  | 4 | 23 | done 16 Oct 04:11:31 (notch366) | pending | pending | pending | pending |
  | 5 | 24 | done 16 Oct 09:17:13 (notch366) | pending | pending | pending | pending |
  | 6 | 23 | 873 of 1,044 (notch366 ended 16 Oct 13:22; §7.10) | pending | pending | pending | pending |

  - Recent requests with an error-free record, out of 6,956 per model, at 16:09:52: panel-qwen
    6,785, panel-deepseek 2,133 and panel-glm 2,720 (`stepc_status.py`, section `recent`).
    `steps.py records` counted panel-deepseek's at 2,134 at 16:10, one more record of the running
    part h (§7.3).
  - The 150 rtx DeepSeek records ran on a bf16 KV cache; every grn030 DeepSeek and GLM record on
    fp8 (§7.3, §7.13).
- **Step D** ran twice, both times on grn030 and on a view of the merged records (§6.1, §7.5):
  - **`accept-cal`** on 15 Oct at 11:10:17–11:11:10, on calibration records only. It then ran
    Instruction 4's `variant-requests`, which wrote 77,040 rows (Response 4).
  - **`accept-rec1`** on 17 Oct at 00:58:53–00:59:44, on calibration + recent chunk 1. Its
    `variant-requests` wrote 83,808 rows.
  - Each wrote `variants.parquet`, `g_m1.csv`, `human_check.md` and `graded_panel_variants.parquet`.
    The committed ones are now `accept-rec1`'s. `accept-cal`'s are in git at `0225c41`.
- **G-M1, machine part: every LLM family is below the bar, on every split.** Survival is confirmed /
  verified. The pre-registered bar is ≥ 0.90 per family (Instruction 3 §4). `g_m1.csv` is
  `accept-rec1`'s, so its survival is the cumulative column (`gm1_calibration.py`, section `rec1`):

  | family | calibration | recent chunk 1 | calibration + chunk 1 (`g_m1.csv`) |
  | --- | --- | --- | --- |
  | rephrase | 120 / 138 = 0.870 | 89 / 110 = 0.809 | 209 / 248 = 0.843 |
  | rename | 101 / 124 = 0.815 | 67 / 90 = 0.744 | 168 / 214 = 0.785 |
  | distract | 109 / 140 = 0.779 | 82 / 110 = 0.745 | 191 / 250 = 0.764 |
  | domain | 77 / 117 = 0.658 | 65 / 83 = 0.783 | 142 / 200 = 0.710 |

  - The calibration column did not move: `accept-rec1`'s calibration rows equal `accept-cal`'s whole
    graded file, column for column (§6.8).
  - Nothing was dropped or patched: that is the team's decision (§6.3).
  - `typos` has no survival, by construction.
- **Selected:** on calibration, rephrase 104, rename 88, domain 75, distract 95 and typos 144; on
  recent chunk 1, rephrase 75, rename 57, domain 61, distract 70 and typos 96.
  - 28 of the 36 calibration problems have a selected variant in at least 3 families, which is
    `pipeline.MIN_FAMILIES` (§6.6).
  - So do 22 of the 24 chunk-1 problems: the 22 the panel solves (§6.8).
- **Why candidates were not confirmed.**
  - **Calibration:** 112 of the 519 verified candidates were not. 45 of them fail only on
    panel-qwen: in 44 its strict modal answer is "no answer" (7) or a tie (37) while DeepSeek's and
    GLM's equal the key; in 1 it is another integer (§6.4).
  - **Recent chunk 1:** 90 of the 393 were not. 23 fail only on panel-qwen: 22 with "no answer" (4)
    or a tie (18), and 1 with another integer. The 22 come from 8 problems, 12 of them from
    `aime-2025:29` (§6.8).
  - **Qwen's reply format** (§6.5, §6.8): on the calibration rewrites, 237 of its 2,076 replies
    finished without an answer, 222 with no `\boxed{}` anywhere. On chunk 1: 114 of 1,572, 102 with
    no `\boxed{}` anywhere.
  - **The same format shows on its H200 originals** (calibration: 123 of 144 answered, 0.854; all 20
    that finished without an answer have no `\boxed{}` anywhere). The records cannot separate
    hardware from input (§6.5).
  - These are facts about the grader in use. Nothing was regraded.
- **Human check:** every accept samples `human_check.md` afresh from all selected variants.
  `accept-rec1`'s file, now committed, shares 35 of its 50 variants with `accept-cal`'s; 15 chunk-1
  rewrites replaced 15 calibration ones. The answer fields are blank. **For the team:** answers
  already written against `accept-cal`'s file (`0225c41`) carry over for the 35 shared variants
  only (§6.7).
- **What this means for Instruction 4.**
  - **Calibration:** its rewrites have been in Instruction 4's request file since 15 Oct 11:11:09
    (the file's mtime then, `stat`, read 15 Oct 17:02). Response 4 has labelled them with all four
    LLM families.
  - **Recent chunk 1:** its rewrites have been in it since `accept-rec1`'s `variant-requests`
    (giants log 00:59:24; `data/requests/variant_phase.jsonl` mtime 00:59:43, `stat`, read
    17 Oct 16:11). Response 4 reports their variant phase.
  - **Recent chunks 2–6:** each waits for its `accept-rec<c>`. Chunk 2 needs the rest of
    `pv-rec2-deepseek-h` and `pv-rec2-deepseek-r`'s 386 requests without a record; chunks 3–6 need
    their GLM and DeepSeek checks, and chunk 6 also 171 Qwen requests.
  - **G-M1's consequence:** PLAN.md pre-registers it as "A family below the bar is dropped from
    M2's labels, not patched". Applying it is the team's step.
- **Allocation ends** (§8.8):
  - notch366's seven holder jobs all reached their walls, 16 Oct 13:21:20 to 17 Oct 09:25:40
    (`sacct`, state TIMEOUT);
  - grn030's job 2063860 ends on **19 Oct at 13:23:27** (`squeue`, 16:09). Per the GPU-watching
    session's report to the runner (received 15 Oct at 19:40 MDT; a message between the two
    sessions, not a repository file), no 8× H200 replacement is expected before 25 Oct, and
    extending the job would need an exception from CHPC staff.
  - **Forecast, not a measurement** (§8.8): at grn030's measured rates, chunks 2 and 3 are
    accepted before that end, and chunks 4–6 (70 of the 141 recent problems) are not, at the
    pooled, slowest and fastest of its runs' rates alike.
- **Deviations (§7):**
  - pool deferred;
  - GLM's two out-of-memory failures on 12 Oct: a hang at 14:48 and an engine death at 18:40;
  - an fp8 KV cache for GLM's and DeepSeek's rewrite checks on grn030, checked again at each
    start (15, 16 and 17 Oct);
  - GLM's own layer split;
  - the recent split checked chunk by chunk;
  - **Step D on views of the merged records**, not on the instruction's
    `--panel-records "data/records/panel_variants/*.jsonl"`: `accept-cal` on calibration, which left
    out 222 recent `panel-qwen` records already written; `accept-rec1` on calibration + chunk 1,
    which left out 5,213 `panel-qwen` and 150 `panel-deepseek` records of chunks 2–6. It is why
    `g_m1.csv` mixes splits (§6.1, §7.5);
  - DeepSeek's recent checks split between two nodes (§7.6);
  - programme relaunches, including the 15 Oct calibration boundary (§7.11);
  - DeepSeek's former placement no longer starts, which happened again on 15 Oct;
  - **Qwen's rewrite checks on the A100 Ray node, and the end of that node: 171 re-draws in
    chunk 6 (§7.10).**
  - **A granite Ray Qwen node on 7× RTX PRO 6000, preempted after 201 records of chunk 3: 230
    re-draws (§7.12).**
  - **An rtx DeepSeek node on 8× RTX PRO 6000 with a bf16 KV cache, preempted after 150 records of
    chunk 2's part r: 32 re-draws to come (§7.13).**
- **Step B is unchanged by the new grader.** Re-run in a temporary directory under the current
  `pipeline.py` (`aab7dac`, M3 Amendment 2), it gives byte-identical outputs (§4). Both accepts ran
  with that `pipeline.py`.

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Instruction:** `instruction_3.md` last changed in `659d06e`. **Runner:** `Response_for_experiments/response_1/code/`. `runner.py` last changed in `f8b975b` (12 Oct 00:51, scheduling only: Response 2 §5.3). `kv_check.py`: `832820a`. **`giants.py`**, the last commit before each process start (`stepc_status.py`): the grn030 process of 14 Oct 12:41:07 (it ran `pv-cal-deepseek` and `accept-cal`) at `832820a`; the notch366 process of 14 Oct 23:32:46, the grn030 process of 15 Oct 11:13:28 (it ran everything on grn030 since, `accept-rec1` included), the granite Ray Qwen processes of 15 Oct 17:55:20 and 17:58:25 and the rtx process of 16 Oct 11:42:53 at `e6cee9c` (14 Oct 23:28:59, the a100 role). The working copy is identical to `e6cee9c` (sha256 `e37af954…`). That the running code matched these commits rests on `observations.md` l.135, l.145, l.150 and l.162. **`scripts/pipeline.py`:** Step B ran at `9684ac7` (sha256 `1a86902906c3f28bb007c7032cc3d6b6b6825d0a3e8736d0ad20f8816d968d19`). `accept-cal`, `accept-rec1` and `collect.py 3`'s summaries ran with `aab7dac`'s file (sha256 `1f34ee4cb85162855a44f9a764e37dcf35489db31c88b740b91967bf9bc8e507`; file mtime 13 Oct 21:37:56, unchanged in git since). **Collected:** `collect.py 3` (`70b8dd6`) on 15 Oct 16:04 (working tree at `94b4d6b`) and on 17 Oct 01:03 (working tree at `cef107b`; `collect.py` unchanged since `70b8dd6`). |
| Engine, every `model_key` | **vLLM 0.30.0.** Every Step A–C record line has `engine` = `vllm==0.30.0`, the records of notch366 and of both granite RTX PRO 6000 nodes included (`code/steps.py records`, run 17 Oct 16:10; per producing worker, `stepc_status.py`, section `producers`). Qwen's launches on all three of its nodes start the same executable, `aimo_envs/vllm030/bin/vllm`, and log engine v0.30.0 (`stepc_status.py`, section `qwen`). The Ray nodes add Ray 2.59.0 from an overlay (`observations.md` l.135, l.150). Environment as in Response 1 §2. |
| Precision | **Weights:** FP8 as released. Every launch that got as far as initializing an engine logged `quantization=fp8`, `dtype=torch.bfloat16`, notch366's included. **Arithmetic:** on notch366's A100s, which have no FP8 arithmetic, vLLM served Qwen's FP8 weights through Marlin: weight-only FP8, bf16 compute. Qwen's originals on H200 ran with vLLM's FP8 kernels (§7.10), and so did Qwen's 201 chunk-3 records on the granite RTX PRO 6000 (Blackwell) Ray node: `CutlassFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM`, no "no native support for FP8 computation" line (§7.12). The rtx node's 150 DeepSeek records (8× RTX PRO 6000, Blackwell) also ran with FP8 arithmetic, through other kernels than grn030's DeepSeek launches: `DeepGemmFp8BlockScaledMMKernel`, MoE backend `DEEPGEMM` and attention `TRITON_MLA` there, against `FlashInferFp8DeepGEMMDynamicBlockScaledKernel`, MoE backend `TRITON` and attention `FLASHMLA` in grn030's three fp8-cache DeepSeek launches (the two nodes' DeepSeek server logs, read 17 Oct 16:38; §7.13). **KV cache:** bf16 (`kv_cache_dtype=auto`) for the originals, the generator, Qwen's rewrite checks on every node, and the 150 DeepSeek records of the rtx node (§7.13). **fp8** for GLM's and DeepSeek's rewrite checks on grn030 (§7.3). |
| `max_tokens` | 65,536 for the three panel models and 4,096 for the generator, from `response_1/max_tokens.json`. Every id-sidecar line of every Step A–C record carries that value, every node's included (`steps.py records`, 17 Oct 16:10). |
| Hardware | **grn030** (Slurm job 2063860): 8× NVIDIA H200 141 GB, capped by the site at 200 W per card. **GPU 2 runs hottest.** Qwen and DeepSeek always ran over the other 7. GLM's first `orig-glm` run used all 8, and no panel step has run on GPU 2 since. The 8-card fallback was tried for DeepSeek on 12, 14 and 15 Oct and did not start (§7.8). The generator is tensor-parallel over all 8 cards. **notch366** (from 14 Oct 23:32): 8× NVIDIA A100 80GB PCIe, held as seven Slurm jobs. Their GRES is `a100_80gb_pcie`, 1+1+2+1+1+1+1 cards: 16252725, 16252881, 16253090, 16253188, 16256359, 16264413 and 16280812 (`squeue`, 15 Oct 16:22:02). The jobs are joined into one Ray cluster with a node per job, NCCL over InfiniBand and one NCCL host id per job (`observations.md` l.135). `giants.py` ran in job 16280812 as role `a100`, and ran only Qwen's calibration and recent rewrite checks (§7.10). The jobs reached their walls 16 Oct 13:21:20 to 17 Oct 09:25:40 (`sacct`); the first one broke the pipeline, and the runner stopped `giants.py` there at 13:22 (§7.10). **Granite Ray Qwen node** (15 Oct 17:55–19:05): jobs 2167413 (grn073, 4 cards; the head, running `giants.py` as role `a100`), 2174611 and 2174750 (grn075, 1 + 2 cards), 7× RTX PRO 6000 Blackwell (`sacct` GRES `rtxpr6000bl`), a 7-stage pipeline over Ray; preempted with its head job at 19:05:23 (§7.12). **rtx node grn073** (job 2165684, 8× RTX PRO 6000 Blackwell in one job): `giants.py` as role `rtx`, DeepSeek at tp 8 with decode context parallel 8, 16 Oct 11:42:53 until its preemption at 14:57:50 (§7.13). **grn074** (job 2153134, 8× RTX PRO 6000) ran `giants.py` from 12 Oct 13:32 until its preemption at 17:41. It never ran a step (§7.6). |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 |
| Dates | **Step A:** first server launch 10 Oct 17:59:41; first send 18:54:51 (the smoke requests; the originals at 19:01:43); last record 13 Oct 09:35:38. **Step B:** 13 Oct 09:35:38–09:35:51. **Step C, calibration:** first send from the valid 27,096-row request file 13 Oct 09:35:52 (`pv-cal-glm` to the bf16 server, cut by relaunch23, §7.7; giants log l.4301); the kept run from 09:49:48; last calibration record 15 Oct 11:10:17. The 12 Oct sends (18:48:33, 19:27:17) were from the set-aside 12,924-row file (§7.2). **Step C, recent:** from 15 Oct 09:16:22 (`pv-rec1-qwen`'s send), running; chunk 1's last record 17 Oct 00:58:53. **Step D:** `accept-cal` 15 Oct 11:10:17–11:11:10; `accept-rec1` 17 Oct 00:58:53–00:59:44. |

## 3. Step A

`pipeline.py summary --records "data/records/panel_originals/*.jsonl" "data/records/generation/*.jsonl"`,
run by `Response_for_experiments/response_1/code/collect.py 3` with
`--out data/derived/generation_summary.csv`. It ran on 14 Oct 22:57, 15 Oct 16:04 and 17 Oct 01:03,
and printed the same table each time:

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

So the amendment changes nothing in Step B. Both accepts, `accept-cal` and `accept-rec1`, ran with
it (§2).

## 5. Step C

`pipeline.py summary --records "data/records/panel_variants/*.jsonl"`, run by `collect.py 3` on
17 Oct 01:03 with `--out data/derived/panel_summary.csv`. `collect.py` echoes the table twice; it
is pasted once here, as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 3798 | 0 | 0.982 | 0.004 | 3798 | 0.879 | 21234.199 |
| panel_variants | panel-glm | 3648 | 0 | 0.938 | 0.041 | 3648 | 0.899 | 22452.179 |
| panel_variants | panel-qwen | 8861 | 0 | 0.901 | 0.006 | 8861 | 0.846 | 18830.407 |

**This table mixes splits and chunks.** The merged files at 01:03 hold these kept error-free
records (`gm1_calibration.py`, section `summary`, which reads the merged files):

| model | completions in the table | calibration | rec chunk 1 | chunk 2 | chunk 3 | chunk 4 | chunk 5 | chunk 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| panel-qwen | 8,861 | 2,076 | 1,572 | 1,148 | 1,172 | 904 | 1,116 | 873 |
| panel-deepseek | 3,798 | 2,076 | 1,572 | 150 | 0 | 0 | 0 | 0 |
| panel-glm | 3,648 | 2,076 | 1,572 | 0 | 0 | 0 | 0 | 0 |

- `panel-qwen`'s chunks 2–6 and `panel-deepseek`'s 150 chunk-2 records are outside the view
  `accept-rec1` judged (§6.1). Chunk 6's 873 are of 1,044.
- `panel-glm`'s merged file has 7,320 lines: these 3,648 records and the 3,672 superseded error
  lines of 12 Oct (§7.2), which `summary` does not count (`gm1_calibration.py`, "Record files read").
- **The committed `panel_summary.csv` is this mixed 01:03 file.** Only `collect.py` writes it
  (`pipeline.py summary` over the merged files, then a copy into `response_3/`). It replaces the
  mixed 15 Oct 16:04 file. The summaries of single splits follow.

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

**Recent chunk 1 only** (`gm1_calibration.py`, section `rec1`, the same code on the chunk-1 rows):

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| panel_variants | panel-deepseek | 1572 | 0 | 0.978 | 0.000 | 1572 | 0.871 | 21276.282 |
| panel_variants | panel-glm | 1572 | 0 | 0.927 | 0.041 | 1572 | 0.880 | 21506.940 |
| panel_variants | panel-qwen | 1572 | 0 | 0.926 | 0.002 | 1572 | 0.872 | 19192.506 |

- These tables are printed, not saved as files. `panel_summary.csv` stays `collect.py`'s.
- `panel-glm`'s row of the mixed table equals the whole `accept-rec1` graded file's (calibration +
  chunk 1; `rec1`, §7.11 of its output), because its merged file holds no later record.

`accuracy` is the share of single completions whose answer equals the original problem's key. It
is not survival. Survival needs every panel model's strict modal answer over its 4 samples, and
comes from `accept` (§6).

**By reply outcome** (`gm1_calibration.py`, sections `formats` and `rec1`; every answer re-derived
from the reply text and asserted equal to the graded file's):

| split | model | replies | answered | truncated (finish `length`) | finished without an answer |
| --- | --- | ---: | --- | --- | --- |
| calibration | panel-qwen | 2,076 | 1,817 (0.875) | 22 (0.011) | 237 (0.114) |
| calibration | panel-deepseek | 2,076 | 2,040 (0.983) | 14 (0.007) | 22 (0.011) |
| calibration | panel-glm | 2,076 | 1,964 (0.946) | 86 (0.041) | 26 (0.013) |
| recent chunk 1 | panel-qwen | 1,572 | 1,455 (0.926) | 3 (0.002) | 114 (0.073) |
| recent chunk 1 | panel-deepseek | 1,572 | 1,538 (0.978) | 0 (0.000) | 34 (0.022) |
| recent chunk 1 | panel-glm | 1,572 | 1,457 (0.927) | 65 (0.041) | 50 (0.032) |

No truncated reply has an answer. Why replies finish without one is in §6.5 and §6.8.

**Per step** (`stepc_status.py`, run 17 Oct 16:09:52, for every node; vLLM medians from
`steps.py launches`, 16:11:27, which reads only grn030's logs and gives one median per launch).
Columns as in §3. "log ends": the node was lost mid-run, and its log stops (§7.10, §7.12, §7.13):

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
| `pv-rec2-deepseek-h` | grn030 | 17 Oct 11:43:49 → running | as part r of chunk 1 (a new launch); **fp8 KV cache** | 2,996,928 | 411 of 612 at 16:09:52, 0 errors | 6,673,511 (at 16:09:52) | 418 | 448, 169 (max 612), 178 (running) |

- **The step markers' durations.** `pv-cal-deepseek`'s marker (80,950 s) counts from its `=== step`
  line at 14 Oct 12:41:07, placement attempts included. `pv-cal-qwen`'s (35,015 s) counts from
  23:32:46. That includes the 695 s load (`server ready … in 695s` at 23:44:22, notch366's giants
  log).
- **First records.** `pv-cal-qwen`'s first record came at 15 Oct 00:01:51. `pv-rec1-qwen`'s came at
  09:59:57 and `pv-rec1-deepseek-r`'s at 12:41:57 (`stepc_status.py`).
- **"tok/s" of a run that ends with its log** counts only the replies that finished before the node
  was lost.

**Still to run, in `giants.py`'s order** (`stepc_status.py`, 16:09:52). No giants log but grn030's has
a line after 16 Oct 14:57:19 (the rtx node's last), and the rtx and a100 nodes' leases are stale, so,
while no other node comes up, grn030 runs every step left (`giants.py` module docstring: "with no rtx
or a100 node alive, the h200 node runs every step, in the order of STEPS"). A new rtx node would
take the steps that prefer it (§8.8):

1. the rest of `pv-rec2-deepseek-h` (running; 201 requests without a record);
2. `pv-rec2-deepseek-r`'s 386 requests without a record. Its lease is stale: its holder was the rtx
   node, whose last lease heartbeat was at 16 Oct 14:56:54; that node's giants log ends at 14:57:19,
   and its job was preempted at 14:57:50 (§7.13);
3. `accept-rec2`;
4. chunks 3–6's GLM and DeepSeek steps, each chunk followed by its `accept-rec<c>`;
5. `pv-rec6-qwen`'s 171 requests without a record (its lease is stale: notch366, since 16 Oct
   13:21:51). It comes after chunk 6's DeepSeek steps, before `accept-rec6`.

**Deferred:** `pv-pool-*` (`giants.py` `DEFERRED`). `accept-final` is pending. Whether grn030 gets
that far before its allocation ends is §8.8. Requests per chunk are in §7.5.

## 6. Step D / G-M1

### 6.1 What ran

`giants.py` ran Step D twice, both times on grn030: `accept-cal` once `pv-cal-glm`, `pv-cal-qwen`
(notch366) and `pv-cal-deepseek` were done, and `accept-rec1` once chunk 1's four steps were done
(`pv-rec1-qwen` on notch366; `pv-rec1-deepseek-r`, `pv-rec1-deepseek-h` and `pv-rec1-glm` on
grn030). Each accept:

1. merged the record parts into `data/records/panel_variants/`;
2. ran Step D on a view of those records (`giants.panel_records_through`, which copies the merged
   files' lines of the accept's splits into a directory that `accept_and_request` removes after the
   accept; a deviation, §7.5):

   ```bash
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl"   # accept-cal: priority <= 0
   python scripts/pipeline.py accept --panel-records "data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl"      # accept-rec1: calibration and recent chunk 1
   ```

   This is the instruction's command, `--panel-records "data/records/panel_variants/*.jsonl"`,
   restricted to the accept's records. What each view left out, of the error-free records already
   in the parts when its `cpu: accept` line was logged (`stepc_status.py`, section `steps`):
   - `accept-cal` (11:10:22): 222 recent `panel-qwen` records (all chunk 1); 0 of DeepSeek and 0 of
     GLM.
   - `accept-rec1` (00:59:04): 5,213 `panel-qwen` records of chunks 2–6 (1,148, 1,172, 904, 1,116
     and 873) and 150 `panel-deepseek` records of chunk 2; 0 of GLM. Inside the view: 3,648 records
     per model, calibration and chunk 1 complete.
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

- The repository path in the `cpu: accept` lines is shortened to `/…/`.
- `accept-cal` was marked done at 11:11:10, 53 s in the step. The pid in its view's name, 2402561,
  is the `giants.py` process that `relaunch26` stopped right after (§7.11). `accept-cal` had
  finished before the stop.
- `accept-rec1` was marked done at 00:59:44, 51 s in the step. The pid in its view's name, 2670293,
  is the grn030 process started on 15 Oct at 11:13:28, which holds `pv-rec2-deepseek-h`'s lease now
  (`stepc_status.py`).

**Checks** (`gm1_calibration.py`, sections `gm1`, `calibration` and `rec1`):

- All 7 Step B and Step D files in `response_3/` are byte-identical to `data/derived/`'s.
  `keys.json`, `candidates.parquet` and `graded_panel_originals.parquet` are also identical to
  their `0225c41` versions; the four Step D files are not (they are `accept-rec1`'s).
- `accept-cal`'s printout is identical, line for line, to `pipeline.markdown` of `g_m1.csv` at
  `0225c41`; `accept-rec1`'s to the committed `g_m1.csv`'s.
- `cmd_accept`'s aggregation, re-run on `variants.parquet`, gives `g_m1.csv` again; on `0225c41`'s
  `variants.parquet` it gives `0225c41`'s `g_m1.csv`.
- `pipeline.panel_confirms`, re-applied to `graded_panel_variants.parquet`, agrees with
  `variants.parquet`'s `confirmed` for 519 of 519 calibration and 393 of 393 chunk-1 candidates.
- The graded file's keys equal `pipeline.gold_answers()` for all 28 calibration and all 22 chunk-1
  problems with candidates.
- **`graded_panel_variants.parquet`** (`accept-rec1`'s): 10,944 rows, 0 errors. Calibration: 6,228
  rows, 519 candidates; recent chunk 1: 4,716 rows, 393 candidates. Each candidate has 4 samples of
  each of the 3 panel models.
- **Its calibration rows equal `accept-cal`'s whole graded file** (`0225c41`, 6,228 rows), column for
  column.
- **`variants.parquet`:** 6,228 rows = 3,540 candidates + 2,688 typos. Its candidate rows and check
  results equal `candidates.parquet`'s. Against `0225c41`'s, only chunk-1 rows differ: 393, in
  `verified` (393), `confirmed` (303) and `selected` (263).
- `giants.chunk_of`, imported from `giants.py` (§9, "Code"), agrees with Response 3's copy of it
  (`steps.chunk_map`) for 141 of 141 recent problems: chunks of 24, 23, 24, 23, 24 and 23 problems.

### 6.2 `g_m1.csv`, and how to read it

**The committed `g_m1.csv` is `accept-rec1`'s**, on calibration + recent chunk 1. As printed
(`gm1_calibration.py`, sections `gm1` and `rec1`: `pipeline.markdown` of the committed file, which
is identical to `accept-rec1`'s printout in §6.1):

| family | candidates | passed_checks | verified | confirmed | selected | survival | problems_with_4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| distract | 885 | 625 | 250 | 191 | 165 | 0.764 | 35 |
| domain | 885 | 463 | 200 | 142 | 136 | 0.710 | 19 |
| rename | 885 | 557 | 214 | 168 | 145 | 0.785 | 34 |
| rephrase | 885 | 613 | 248 | 209 | 179 | 0.843 | 41 |
| typos | 2688 | 2688 | 0 | 2688 | 2688 | nan | 672 |

**The earlier version, `accept-cal`'s** (`g_m1.csv` at `0225c41`), is on calibration only. It is
`accept-cal`'s printout in §6.1:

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
  `accept-cal`, calibration + recent chunk 1 for `accept-rec1`.
- `survival` = confirmed / verified is therefore a calibration number in `accept-cal`'s file, and a
  calibration + chunk-1 number in `accept-rec1`'s.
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
checks has all 12 panel completions. The same holds on chunk 1 (§6.8). The columns per split and
chunk are in §6.8.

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

**Survival per family, confirmed / verified** (`gm1_calibration.py`, section `rec1`, its verdict
table per family and split). The first column is the committed `g_m1.csv`'s survival (calibration +
chunk 1). The calibration column equals the survival of `accept-cal`'s `g_m1.csv` (`0225c41`) for
every family (section `calibration`):

| family | `g_m1.csv`: calibration + chunk 1 | survival | calibration (`accept-cal`'s `g_m1.csv`) | survival | recent chunk 1 | survival | bar | verdict |
| --- | --- | ---: | --- | ---: | --- | ---: | --- | --- |
| rephrase | 209 / 248 | 0.843 | 120 / 138 | 0.870 | 89 / 110 | 0.809 | ≥ 0.90 | **below the bar on all three** |
| rename | 168 / 214 | 0.785 | 101 / 124 | 0.815 | 67 / 90 | 0.744 | ≥ 0.90 | **below the bar on all three** |
| distract | 191 / 250 | 0.764 | 109 / 140 | 0.779 | 82 / 110 | 0.745 | ≥ 0.90 | **below the bar on all three** |
| domain | 142 / 200 | 0.710 | 77 / 117 | 0.658 | 65 / 83 | 0.783 | ≥ 0.90 | **below the bar on all three** |
| all four (not a gate quantity) | 710 / 912 | 0.779 | 407 / 519 | 0.784 | 303 / 393 | 0.771 | — | — |

- **All four LLM families are below the pre-registered bar**, in the committed `g_m1.csv` and on
  each split alone.
- **Nothing was dropped or patched.**
  - `variants.parquet` keeps every family.
  - Instruction 4's calibration requests hold all four LLM families: rephrase 2,740, rename 2,296,
    domain 1,992 and distract 2,524 requests (Response 4 §3).
  - Response 4's calibration labels use them.
  - `accept-rec1`'s `variant-requests` again took every family's selected variants (83,808 rows).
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
was part of the panel grader both accepts used (`accept-cal` and `accept-rec1`, §2). A reply that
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
previous file. So the committed file is now `accept-rec1`'s; `accept-cal`'s is in git at `0225c41`
(`gm1_calibration.py`, section `rec1`):

| version | sha256 | variants | answer lines left blank | all selected | the sample rule, re-applied to that accept's `variants.parquet`, gives the file's list | by split |
| --- | --- | ---: | --- | --- | --- | --- |
| `accept-rec1` (committed) | `d132753602bcfe15…` | 50 | 50 of 50 | yes | yes | calibration 25, chunk 1 16, chunk 3 2, pool 7 |
| `accept-cal` (`0225c41`) | `c5a183fc66a3839a…` | 50 | 50 of 50 | yes | yes | calibration 40, chunk 1 1, chunk 3 2, pool 7 |

| family | in both files | new in the committed file | dropped from `accept-cal`'s |
| --- | ---: | --- | --- |
| rephrase | 8 | 2 (chunk 1) | 2 (calibration) |
| rename | 5 | 5 (chunk 1) | 5 (calibration) |
| domain | 6 | 4 (chunk 1) | 4 (calibration) |
| distract | 6 | 4 (chunk 1) | 4 (calibration) |
| typos | 10 | — | — |

- **35 of the 50 variants are in both files.** The 15 new ones are chunk-1 rewrites, and each
  replaced a calibration rewrite of its family.
- **For the team:** answers already written against `accept-cal`'s file carry over to the 35 shared
  variants only. Each later `accept-rec<c>` will sample the file again, and this response will say
  what changed.
- All 50 answer lines read "Answer-preserving: `yes / no` — reason:", with nothing filled in, and
  all 50 variants are in the committed `variants.parquet`.
- The human part of G-M1 (≥ 45 of 50 answer-preserving) is the team's.

### 6.8 `accept-rec1`: G-M1 on calibration + recent chunk 1

All tables here are from `gm1_calibration.py`, section `rec1` (run 17 Oct 16:10:05), on the
committed files, which are `accept-rec1`'s. The graded file's calibration rows equal `accept-cal`'s
graded file, so every calibration number in §6.2–§6.6 still holds.

**By split** (`cmd_accept`'s columns per split; `g_m1.csv` sums the rows of each family):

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
| rec chunks 2–6 | distract | 117 | 585 | 375 | 0 | 0 | 0 | nan | 0 |
| rec chunks 2–6 | domain | 117 | 585 | 263 | 0 | 0 | 0 | nan | 0 |
| rec chunks 2–6 | rename | 117 | 585 | 343 | 0 | 0 | 0 | nan | 0 |
| rec chunks 2–6 | rephrase | 117 | 585 | 365 | 0 | 0 | 0 | nan | 0 |
| rec chunks 2–6 | typos | 117 | 468 | 468 | 0 | 468 | 468 | nan | 117 |
| pool | typos | 495 | 1980 | 1980 | 0 | 1980 | 1980 | nan | 495 |

- On chunk 1, as on calibration, `verified` equals `passed_checks` in every family.
- **The `g_m1` columns on calibration + chunk 1 alone** (the records `accept-rec1` saw) give
  verified, confirmed, selected and problems_with_4 equal to `g_m1.csv`'s for the four LLM families:
  rephrase 248, 209, 179, 41; rename 214, 168, 145, 34; domain 200, 142, 136, 19; distract 250, 191,
  165, 35. `g_m1.csv`'s `candidates`, `passed_checks` and `typos` row count every split.

**The verdict per family and split**, against the pre-registered bar of ≥ 0.90, is §6.3's table
(section `rec1`'s verdict table, with the committed `g_m1.csv`'s column first). Every family is
below the bar on calibration, on chunk 1 and on both.

- `domain` is the only family whose chunk-1 survival is above its calibration survival; it is
  still below the bar.
- Nothing was dropped or patched (§6.3).

**problems_with_4 per split** (`cmd_accept`'s column on each split's rows):

| split | problems | rephrase | rename | domain | distract | typos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cal | 36 | 24 | 21 | 8 | 21 | 36 |
| rec chunk 1 | 24 | 17 | 13 | 11 | 14 | 24 |
| cal + chunk 1 | 60 | 41 | 34 | 19 | 35 | 60 |
| rec chunks 2–6 | 117 | 0 | 0 | 0 | 0 | 117 |
| pool | 495 | 0 | 0 | 0 | 0 | 495 |
| all (`g_m1.csv`) | 672 | 41 | 34 | 19 | 35 | 672 |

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

## 7. Deviations

Every one is in `data/fleet/observations.md` with its time. The counts are from `code/steps.py`,
`code/stepc_status.py` and `code/gm1_calibration.py`.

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
    steps are still deferred, with 0 requests in the file (`stepc_status.py`, 17 Oct 16:09:52).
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
`check-deepseek-1014131217.json`, `check-deepseek-1015113552.json`, and, since the 15 Oct update,
`check-glm-1016061812.json` and `check-deepseek-1017114348.json` (`stepc_status.py`, section
`interruptions`, which prints every check):

| model | check | fp8 server | fp8 KV | ratio to reference | NLL fp8 | fp8 − bf16 | tolerance | result |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| panel-glm | 13 Oct 09:49:37 | mem 0.90, otherwise the reference placement | 2,803,456 | 1.448 | 0.25477, 0.30540, 0.33813 | −0.00004, −0.00028, +0.00132 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | 14 Oct 13:12:00 | mem 0.87, otherwise the reference placement | 3,457,664 | 7.302 | 0.23191, 0.21237, 0.17266 | +0.00013, −0.00020, −0.00016 | 0.0316, 0.0306, 0.0286 | passed |
| panel-deepseek | **15 Oct 11:35:35** (the restart, §7.11) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23228, 0.21042, 0.17191 | +0.00124, −0.00111, −0.00044 | 0.0316, 0.0306, 0.0286 | passed |
| panel-glm | **16 Oct 06:18:01** (before `pv-rec1-glm`) | the same flags as 13 Oct | 2,803,456 | 1.448 | 0.25524, 0.30680, 0.33761 | +0.00044, +0.00111, +0.00081 | 0.0327, 0.0353, 0.0368 | passed |
| panel-deepseek | **17 Oct 11:43:32** (before `pv-rec2-deepseek-h`) | the same flags as 14 Oct | 2,996,928 | 6.329 | 0.23125, 0.20975, 0.17261 | +0.00021, −0.00178, +0.00025 | 0.0316, 0.0306, 0.0286 | passed |

- **The two new checks** compare with the stored references: GLM's of 13 Oct and DeepSeek's of
  15 Oct (the `nll_bf16` values equal those references'). Each new fp8 server is a new launch,
  after a change of model on grn030 (giants log: `pv-rec1-glm` sent at 16 Oct 06:18:15 and
  `pv-rec2-deepseek-h` at 17 Oct 11:43:49, each right after its check passed).
- **Their differences, against the spreads below:** GLM's +0.00044 and +0.00111 exceed those
  answers' own bf16 repeat spreads (−0.00017, +0.00017); +0.00081 is within the third's (+0.00199).
  DeepSeek's −0.00178 is larger than the 14→15 Oct launch-to-launch bf16 spread (at most 0.00105 in
  size). Every difference is far inside its tolerance (0.0286–0.0368).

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
GLM's and DeepSeek's steps since `db82394`. Counts are from `steps.py records`, 17 Oct 16:10:

| phase / step | model_key | kept, error-free | `fp8` | `auto` | no field |
| --- | --- | ---: | ---: | ---: | ---: |
| `panel_variants` cal (`pv-cal-glm`) | panel-glm | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` cal (`pv-cal-deepseek`) | panel-deepseek | 2,076 | 2,076 | 0 | 0 |
| `panel_variants` rec (`pv-rec1-glm`, `pv-rec2-glm`; grn030) | panel-glm | 2,720 | 2,720 | 0 | 0 |
| `panel_variants` rec (chunk 1 and chunk 2's part h on grn030; chunk 2's part r on the rtx node, §7.13) | panel-deepseek | 2,134 at 16:10 (part h running; `stepc_status.py` counted 2,133 at 16:09:52, §1) | 1,984 | **150** | 0 |
| `panel_variants` cal and rec (notch366 and the granite Ray node) | panel-qwen | 8,861 | 0 | 0 | 8,861 |
| `panel_originals` (all three models), `generation`, smoke | all four | 7,660 | 0 | 0 | 7,660 |

- **Every grn030 GLM and DeepSeek Step C record is fp8.** The 150 `auto` (bf16) records are the rtx
  node's (`stepc_status.py`, section `producers`: worker `grn073-2165684-giants`, `auto` 150).
- **Every Qwen Step C record ran on a bf16 cache.** `giants.py` writes the field only for GLM and
  DeepSeek, and every Qwen launch that wrote records logged `kv_cache_dtype=auto`.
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
- **Evidence** (`code/steps.py launches`; grn030's GLM server log, last written 17 Oct 11:38:47):
  - The three GLM launches since then log no partition line of vLLM's own: 13 Oct 09:38:12 (the
    bf16 reference), 13 Oct 09:44:02 (`pv-cal-glm`) and 16 Oct 06:14:16 (`pv-rec1-glm` and
    `pv-rec2-glm`, on one load). Every other pipelined launch in grn030's logs that loaded weights
    does.
  - Their per-stage weights are 95.42, 101.67 ×5 and 94.21 GiB in the bf16 reference launch, and
    95.96, 102.2 ×5 and 94.74 GiB in both fp8 launches. vLLM's split gave 76.95, 101.67 ×4, 110.90
    and 103.44.
  - The KV cache was 1,935,872 tokens against 1,130,880 at the same mem 0.92 and 2,048-token
    chunks.
- **No numbers change.** Each layer still runs whole on one card. The split decides which card
  computes which layers, not what is computed. It was in force for the bf16 reference, `pv-cal-glm`
  and both recent GLM steps so far (`pv-rec1-glm`, `pv-rec2-glm`); `orig-glm` never ran with it.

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
  mid-step (§7.10, §7.12, §7.13). With no other giants node left, grn030 now runs every step left,
  in its order (§5).
- **Status at 16:09:52** (`stepc_status.py`, section `chunks`; every run of every recent step is in
  its second table and in §5):

| chunk | problems | requests per panel model | DeepSeek part h (§7.6) | part r | Qwen | DeepSeek | GLM | accept |
| ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| 1 | 24 | 1,572 | 924 | 648 | **done** 15 Oct 15:59:25 (notch366), 0 errors | **done**: part r 15 Oct 19:35:42, part h 16 Oct 06:14:08 (grn030), 0 errors | **done** 17 Oct 00:58:53 (grn030), 0 errors | **done** 17 Oct 00:59:44 |
| 2 | 23 | 1,148 | 612 | 536 | **done** 15 Oct 20:31:04 (notch366) | part h running on grn030: 411 of 612; part r 150 of 536 (rtx node; lease stale) | **done** 17 Oct 11:38:47 (grn030) | pending |
| 3 | 24 | 1,172 | 712 | 460 | **done** 16 Oct 00:23:20: 201 granite Ray node, 971 notch366 | pending | pending | pending |
| 4 | 23 | 904 | 320 | 584 | **done** 16 Oct 04:11:31 (notch366) | pending | pending | pending |
| 5 | 24 | 1,116 | 672 | 444 | **done** 16 Oct 09:17:13 (notch366) | pending | pending | pending |
| 6 | 23 | 1,044 | 528 | 516 | 873 of 1,044 (notch366 ended; lease stale) | pending | pending | pending |

Every step listed has 0 error lines.

**Step D ran on copies of the merged records** (§6.1).

- **The instruction's command** (Instruction 3, Step D, l.108) is
  `python scripts/pipeline.py accept --panel-records "data/records/panel_variants/*.jsonl"`.
  `accept-cal` ran it with
  `--panel-records "data/fleet/giants/.accept-view-0-None-grn030-2402561/*.jsonl"` and
  `accept-rec1` with `--panel-records "data/fleet/giants/.accept-view-1-1-grn030-2670293/*.jsonl"`
  instead.
- **What those directories were.** `giants.panel_records_through(split, chunk)` copied the merged
  files' lines of splits ≤ `split`, and of the recent split only chunks ≤ `chunk`, into them, and
  `accept_and_request` removed each after its accept.
- **Why, per that function's docstring.** With two nodes, the next split's checks are under way
  when a split's accept runs, and accept would judge a variant on whatever samples are in.
- **What they left out** (`stepc_status.py`, section `steps`): `accept-cal`, 222 recent
  `panel-qwen` records already written by 11:10:22, and 0 of DeepSeek's and GLM's; `accept-rec1`,
  5,213 `panel-qwen` records of chunks 2–6 and 150 `panel-deepseek` records of chunk 2, already
  written by 00:59:04, and 0 of GLM's.
- **Why `g_m1.csv` mixes splits.** `candidates` and `passed_checks` count every row of
  `candidates.parquet`, all splits. `verified`, `confirmed` and `selected`, and so `survival`,
  cover only the records in the copy (§6.2, §6.8).
- Each later `accept-rec<c>` will do the same, with calibration plus recent chunks ≤ c.

### 7.6 DeepSeek's recent checks split 60/40 between nodes, and the panel across nodes

- **The split.** Since `43d3b67` (12 Oct 16:48), `giants.py` splits DeepSeek's recent checks by
  `sha1(problem_id) % 100 < 60`:
  - **part h** goes to grn030, 3,768 of the 6,956 requests;
  - **part r** goes to an RTX PRO 6000 node, 3,188 requests.
- **The second node.** `c350c5c` and `8ecc0ad` (12 Oct) let a second node run Qwen's and part r's
  checks. `e6cee9c` (14 Oct 23:28) adds the a100 role, which runs Qwen's calibration and recent
  checks only (§7.10).
- **Which nodes have run giants steps** (`stepc_status.py`, sections `steps` and `producers`).
  - grn074 (job 2153134) ran `giants.py` as the rtx node from 12 Oct 13:32. Its log says "nothing
    to run here" until the node was preempted at 17:41, with nothing in flight.
  - notch366 (a100) ran Qwen's steps from 14 Oct 23:32 to 16 Oct 13:22 (§7.10).
  - A granite Ray node ran `giants.py` as role `a100` on 15 Oct 17:55–19:06 and made 201 of chunk
    3's Qwen records (§7.12).
  - grn073 (job 2165684) ran `giants.py` as the rtx node on 16 Oct 11:42–14:57 and made 150 of chunk
    2's part r records (§7.13).
  - grn030 runs everything else. With no rtx node alive, it ran both DeepSeek parts of chunk 1 back
    to back on one DeepSeek load (part r from 15 Oct 11:35:52, part h from 19:35:43). Unless an
    rtx node comes up first, it will run the rest of chunk 2's part r after part h (§5, §7.13).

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
  grn030's programme has not been restarted since 15 Oct 11:13:28 (section `steps`, process
  starts).
- **Step C's re-draws come from lost nodes instead**, each in a run that kept other draws
  (`stepc_status.py`, section `interruptions`): 230 Qwen requests of chunk 3 (§7.12), 171 Qwen
  requests of chunk 6 (§7.10) and 32 DeepSeek requests of chunk 2's part r (§7.13) were being
  generated when their node went. The first 230 were drawn again on notch366; the other 203 wait
  for the step's next owner.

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
  is `collect.py`'s, last run on 17 Oct 01:03. The panel's `panel_variants` parts now come from four
  workers: `grn030-2063860-giants`, `notch366-16280812-giants`, `grn073-2167413-giants` (§7.12) and
  `grn073-2165684-giants` (§7.13). `collect.py` concatenates whole lines in sorted part-name order;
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

  (`stepc_status.py`, section `qwen`, 16:09:52. The 15 Oct table's recent row was `pv-rec1-qwen`
  alone.)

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
    taken would run them. An 8× RTX PRO 6000 job that would be placed as one, 2180246, was pending
    at 16:09 (§8.8).
  - With no rtx or a100 node alive, grn030 takes the stale lease after chunk 6's GLM and DeepSeek
    steps (§5), which §8.8's forecast puts after grn030's allocation ends.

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
- **What the script assumed.** `/scratch/general/vast/u1592009/aimo_logs/relaunch_giants_at_pv_cal_deepseek.sh`
  (mtime 14 Oct 23:34:19; read 15 Oct 16:59), l.4–5 and l.9–10:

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
    '/scratch/local/u1592009/2167413'` at 17:56:59. `giants.py` logged "server failed to start …
    server exited rc=1" at 17:57:06 and started its second placement.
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
- **The other two jobs.** 2174611 was preempted on 17 Oct at 15:02:55; 2174750 is still running
  (`sacct`, 16:09). Both went back to the fleet at 19:12 on 15 Oct (`observations.md` l.153).

### 7.13 An rtx DeepSeek node with a bf16 KV cache (16 Oct 11:42–14:57)

This is a hardware and KV-cache deviation for 150 records of chunk 2's DeepSeek part r. grn030's
DeepSeek records all use an fp8 KV cache (§7.3); these use bf16.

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
- **What is left.** 386 requests without a record. The step's lease is stale since 14:56:54, its
  last heartbeat. The 32 that were being generated are the "re-roll if long" case beside 150 kept
  siblings. Who sends the 386 follows `giants.py`'s rule (§8.8):
  - part r prefers an rtx node (`TO_RTX`), so an rtx node alive when the step is next taken would
    run it, on a bf16 cache (`kv_for`);
  - with none alive, grn030 takes the stale lease after `pv-rec2-deepseek-h`, on its fp8 cache (§5).
    §8.8's forecast, not a measurement, has grn030 finish the 386 on 17 Oct by 23:24:32 in every
    scenario, before Slurm's start estimate for the pending rtx job 2180246 (18 Oct 14:44:53).
- **So chunk 2's part r mixes KV caches only if grn030 runs the 386:** 150 records on bf16 (rtx)
  and up to 386 on fp8 (grn030), for the same model, prompts and sampling. If a new rtx node runs
  them, all 536 are on bf16. The records say which is which (`kv_cache_dtype`).
- **Throughput.** 240 tok/s on its records over the run (§5), against 494–502 for grn030's fp8
  DeepSeek runs of chunk 1.

## 8. Observations

1. **GLM-5.1 truncates often at 65,536 tokens.**
   - **Originals:** 73 of 708 (1 calibration, 72 recent, 12.8% of the recent originals).
   - **Calibration rewrites:** 86 of 2,076 (final). **Recent chunk 1:** 65 of 1,572 (final; §6.8).
   - **Effect on the vote.** A truncated reply has no answer, and "no answer" counts in the strict
     modal vote.
     - GLM's modal answer is "no answer" on 16 of the 49 calibration and recent problems the panel
       does not solve.
     - On the calibration rewrites, 13 not-confirmed candidates have all 4 GLM samples truncated
       (§6.4).
   - **No change made.** `max_tokens` is fixed by `max_tokens.json`; `pipeline.py` lists a 98,304
     ceiling for the panel. It is recorded, not changed: a team decision.
2. **Qwen3.5-397B often ends without `\boxed`** (§6.5 for the calibration rewrites, §6.8 for chunk 1;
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
   - **Recent chunks on grn030** (§5): GLM 503 and 520 tok/s (chunks 1 and 2); DeepSeek 494 and 502
     (chunk 1's parts r and h).
   - **The two RTX PRO 6000 nodes** (§5; both runs cut): Qwen at 451 tok/s on the granite Ray node
     over its 57 minutes, the first 19 without a finished reply; DeepSeek at 240 tok/s on the rtx
     node (tp 8 with decode context parallel 8, 32 seqs, bf16 KV cache).
   - **The generator:** 645 tok/s on 3,540 short replies.
   - **Load times** (log start to "server ready"):
     - Kimi-K2: 3,421 s on 12 Oct;
     - GLM: 285–1,750 s; 225 s on 16 Oct;
     - DeepSeek: 335–1,145 s; 350 s and 275 s on 15 Oct, 280 s on 17 Oct; 780 s on the rtx node;
     - Qwen on notch366: 695 s; on the granite Ray node, 625 s.
6. **GLM at mem 0.92 came close to the 18:40 failure once.** In the run that finished `orig-glm`
   (12 Oct 19:48 to 13 Oct 09:35), torch's allocator logged an OOM on rank 5 at 22:18:27: 3.34 GiB
   wanted, 0.28 GiB free. The engine went on with no fatal line, and the run ended with 0 errors.
   GLM's fp8 placement, at mem 0.90, logged none in either of its launches (13 Oct 09:44:02 and
   16 Oct 06:14:16), that is through `pv-cal-glm`, `pv-rec1-glm` and `pv-rec2-glm` (`steps.py
   launches`; the GLM server log was last written at 17 Oct 11:38:47).
7. **Records are clean** (`steps.py records`, 17 Oct 16:10; every node's part files).
   - Every Step A–C record finished with `stop` or `length`.
   - No request has two error-free records.
   - No error-free record is outside the request file.
   - The only error lines are the 12 Oct ones of §7.2, all superseded.
8. **Allocation ends, and a forecast for the recent split.**
   - **notch366 is gone.** Its seven holders reached their walls between 16 Oct 13:21:20 and 17 Oct
     09:25:40 (`sacct`, state TIMEOUT; §7.10). The two granite RTX PRO 6000 nodes were preempted
     (§7.12, §7.13). No giants log but grn030's has a line after 16 Oct 14:57:19
     (`stepc_status.py`, 16:09:52).
   - **grn030 ends on 19 Oct at 13:23:27** (job 2063860; live `squeue` at 16:09, 45.2 h ahead).
   - **No replacement.** Per the GPU-watching session (its report to the runner, received on 15 Oct
     at 19:40 MDT; a message between the two sessions, not a repository file), no 8× H200
     replacement is expected before 25 Oct, and extending the job would need an exception from CHPC
     staff.
   - **GLM fits no other node here.** `giants.py`'s module docstring: grn030 is "the only node that
     holds GLM-5.1 (705 GB) and the generator, Kimi-K2 (1 TB), which do not fit 8 x 96 GB".
   - **What `giants.py` does now** (its code, not a prediction): "with no rtx or a100 node alive, the
     h200 node runs every step, in the order of STEPS" (module docstring); a stale lease is taken
     over (§5).

   **Forecast, not a measurement** (`stepc_status.py`, section `forecast`, 16:09:52). It assumes
   that grn030 alone runs every remaining step, in its order. Its inputs:

   - **Rates:** each model's requests per hour in grn030's finished recent runs (records of the run
     over its hours, sending line to result line). DeepSeek: 81.0 (`pv-rec1-deepseek-r`, 648 in
     8.00 h) and 86.8 (`pv-rec1-deepseek-h`, 924 in 10.64 h), pooled 84.3. GLM: 84.2 (`pv-rec1-glm`,
     1,572 in 18.68 h) and 107.8 (`pv-rec2-glm`, 1,148 in 10.65 h), pooled 92.7. Three scenarios:
     pooled, slowest run and fastest run.
   - **Model changes:** the last measured load on grn030, from a step's `=== step` line to its
     `sending` line: GLM 247 s, DeepSeek 302 s. **Accepts:** 52 s, the median of the accept markers.
   - **Work left:** each step's requests without an error-free record at 16:09:52. grn030 has no
     rate for Qwen's rewrite checks (it never ran them); `pv-rec6-qwen`'s 171 come after chunk 6's
     DeepSeek steps, so they fall after the end in every scenario.

   | step | requests left | finishes (pooled) | (slowest run) | (fastest run) |
   | --- | ---: | --- | --- | --- |
   | `pv-rec2-deepseek-h` (running) | 201 | 17 Oct 18:32:51 | 17 Oct 18:38:42 | 17 Oct 18:28:44 |
   | `pv-rec2-deepseek-r` | 386 | 17 Oct 23:07:26 | 17 Oct 23:24:32 | 17 Oct 22:55:26 |
   | **`accept-rec2`** | — | **17 Oct 23:08:18** | **17 Oct 23:25:24** | **17 Oct 22:56:18** |
   | `pv-rec3-deepseek-r` | 460 | 18 Oct 04:35:31 | 18 Oct 05:06:01 | 18 Oct 04:14:08 |
   | `pv-rec3-deepseek-h` | 712 | 18 Oct 13:02:00 | 18 Oct 13:53:14 | 18 Oct 12:26:04 |
   | `pv-rec3-glm` | 1,172 | 19 Oct 01:44:20 | 19 Oct 03:52:50 | 18 Oct 23:22:35 |
   | **`accept-rec3`** | — | **19 Oct 01:45:12** | **19 Oct 03:53:42** | **18 Oct 23:23:27** |
   | `pv-rec4-glm` | 904 | 19 Oct 11:30:02 | after the end (14:38:09) | 19 Oct 07:46:39 |
   | `pv-rec4-deepseek-h` | 320 | after the end (15:22:42) | after the end | 19 Oct 11:32:47 |
   | `pv-rec4-deepseek-r` | 584 | after the end | after the end | after the end (18:16:17) |
   | `accept-rec4` and every later step | — | after the end | after the end | after the end |

   - **In every scenario, chunks 2 and 3 are accepted before grn030's end, and chunks 4–6 are not.**
     Chunks 1–3 hold 71 of the 141 recent problems; chunks 4–6 hold the other 70 (23 + 24 + 23).
   - **Consequence, if the forecast holds:** chunks 4–6's rewrites get no `accept-rec<c>`, so none of
     them is confirmed or selected. Their problems keep only their typo variants, which are selected
     by construction, and `pipeline.cmd_labels` labels a (problem, model) only with ≥
     `MIN_FAMILIES` = 3 families. Their GLM and DeepSeek checks would need another node that holds
     those models, and chunk 6 also needs 171 Qwen requests.
   - **Not counted:** a node of another role taking steps off grn030. An 8× RTX PRO 6000 job queued
     as the rtx node's replacement, 2180246, is PENDING (Resources), with Slurm's start estimate at
     18 Oct 14:44:53 (live `squeue`, 16:09). If it starts and dispatch21 places `giants.py` on it, it
     takes the steps that prefer rtx, DeepSeek's part r and Qwen's (`giants.py` `TO_RTX`, `TO_QWEN`;
     §7.6), with a bf16 KV cache (`kv_for`, §7.13). The two grn073 student-QOS jobs before it were
     preempted after 85 min and 3 h 16 min.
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
        rtx node of §7.13 was one job without Ray (its launch line has no Ray executor).
      - (2) With decode context parallel 4 the model loaded (KV 518,976 tokens) and then hit "CUDA
        error: an illegal memory access" in FlashInfer autotune. With autotune off, the same error
        came earlier; without decode context parallel (KV 129,920 tokens), the same.
      - (3) With decode context parallel 4 and `--enforce-eager` it served at 37–45 tok/s at 16
        running (KV 433,024 tokens), "a third of the bar", and the route was abandoned at 09:50.

## 9. Files

### Files in Response_for_experiments/response_3/

Computed on 17 Oct at 16:11:35 (data files) and 16:20:15 (`code/`), with `stat` and `sha256sum`,
after this update's script changes. There is no `code/__pycache__/` (§9, "Side effects").

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_3/candidates.parquet` | 459426 | `5d0e00fcf33ce60e26df7c152fe312bb6589a4a8d838503057123c39398349b9` |
| `Response_for_experiments/response_3/g_m1.csv` | 290 | `6a54a0c67e71eabc505878f7b3fc58df6a2270a2f76017c9a97ae31c0d1faae5` |
| `Response_for_experiments/response_3/generation_summary.csv` | 488 | `e0f66f3ede22e84a1a9ba3178a7a1400ac0a49544c4b8b713f569e77fe6a1ad7` |
| `Response_for_experiments/response_3/graded_panel_originals.parquet` | 166875 | `905cdc2a9b5eb4b8f6b5d08601a01f13fe75dbbd459cb70e87381dcdaa465431` |
| `Response_for_experiments/response_3/graded_panel_variants.parquet` | 386043 | `7615f1afc1604a4054b586a47ab60e0adc1f27ce636f688dbe0fad06ef9d03eb` |
| `Response_for_experiments/response_3/human_check.md` | 40877 | `d132753602bcfe1506826f958e5228b8e22bf69fac9fb2c6b8db54798951fa1d` |
| `Response_for_experiments/response_3/keys.json` | 447 | `f58ff6a55952b5905b276e7ff847b34d43656a5b2c24e59b90fca50db5c9ba55` |
| `Response_for_experiments/response_3/panel_summary.csv` | 441 | `b37e755aa37974ec513e5885bc2415a4a3305e66046e9d66dbeac955c6f4d78a` |
| `Response_for_experiments/response_3/sha256.md` | 2351 | `03eed906dd4d9ff2853ac6a1b1941b250a4113f02a53fec8a781df469c79a59d` |
| `Response_for_experiments/response_3/variants.parquet` | 606451 | `03926ff212ec46e54f9af2c3cba3d8cf2b864720db5e7b4297974b062011755c` |
| `Response_for_experiments/response_3/code/gm1_calibration.py` | 55661 | `5696ea76355f297f6e67c4daa7d4fc3b9fc5ee4967aecd627259aa2309c2cd43` |
| `Response_for_experiments/response_3/code/stepc_status.py` | 71733 | `32c3aa66c3bf6d3a408a3110c28cee24b9313813758145f9902543dc76c053ad` |
| `Response_for_experiments/response_3/code/steps.py` | 38319 | `3f7285dd75080703bb45d3f910d8102e8f317f957afb9f11f1d06d2746a0e048` |

- **`keys.json`, `candidates.parquet`, `graded_panel_originals.parquet`:** Step B's outputs of
  13 Oct 09:35, copied by `collect.py 3`. Byte-identical to their `0225c41` versions.
  - `graded_panel_originals.parquet` has 4,104 rows and no text.
  - `candidates.parquet` holds every candidate's text and check result (3,540 rows).
- **`variants.parquet`, `g_m1.csv`, `human_check.md`, `graded_panel_variants.parquet`:** Step D's
  outputs from **`accept-rec1`** (17 Oct 00:59), copied by `collect.py 3` at 01:03. Each is
  byte-identical to `data/derived/`'s copy (`gm1_calibration.py`, section `gm1`).
  - **They replace `accept-cal`'s**, which stay in git at `0225c41`: `g_m1.csv` `f5a73e9b…`,
    `variants.parquet` `86f33131…`, `graded_panel_variants.parquet` `5179aa1b…` and `human_check.md`
    `c5a183fc…` (the 15 Oct table; `gm1_calibration.py` reads them with `git show`).
  - `variants.parquet` (6,228 rows) is the file `accept-rec1`'s `variant-requests` read
    (Response 4).
  - `graded_panel_variants.parquet` has 10,944 rows, 6,228 calibration and 4,716 chunk 1, and no
    text.
  - `human_check.md` was sampled afresh and has its answer fields blank (§6.7).
- **`generation_summary.csv`:** §3 (the same bytes as on 15 Oct).
- **`panel_summary.csv`:** §5. **The mixed 01:03 file, not a single-split summary:** it covers every
  record merged at 01:03 (calibration, chunk 1, and parts of chunks 2–6), and only `collect.py`
  writes it. The single-split summaries are printed by `gm1_calibration.py` and pasted in §5.
- **`sha256.md`:** the response-file and raw-record lists as `collect.py 3` wrote them at 01:03.
  The `code/` list is only here.

### Code (`Response_for_experiments/response_3/code/`)

The three scripts are read-only and run on CPU with the repository's `.venv`, from any working
directory: they resolve `ROOT = Path(__file__).resolve().parents[3]`. They never read official
labels (nothing under `data/hf/` or `data/official_check/`). Each states in its docstring why it
exists.

```bash
.venv/bin/python Response_for_experiments/response_3/code/steps.py [records errors runs launches kv stepb answers]
.venv/bin/python Response_for_experiments/response_3/code/stepc_status.py [steps qwen interruptions recent chunks producers forecast]
.venv/bin/python Response_for_experiments/response_3/code/gm1_calibration.py [gm1 calibration reasons formats problems summary rec1]
```

| Script | Section | What it prints | Used in |
| --- | --- | --- | --- |
| `steps.py` (grn030's logs only; record files of every node) | `records` | records per phase, model and split; `kv_cache_dtype` counts; `engine`; `max_tokens` from the id sidecars | §2, §3, §7.3, §7.12, §8.7 |
| | `errors` | the error lines and their later error-free lines; the set-aside files with sha256s; the step markers | §7.2 |
| | `runs` | each send in the giants' log, with its placement, records, tok/s, what was open at a cut, and vLLM's last busy reading | §3, §7.7 |
| | `launches` | every vLLM launch's flags, layer split, per-stage GiB, KV cache, kernels, stats medians, fatal lines and torch allocator OOM warnings | §3, §5, §7.2, §7.4, §7.8, §8.6 |
| | `kv` | the fp8 references and checks | §7.3 |
| | `stepb` | the solve count by split, the checks by split, the requests by chunk and part, the unsolved breakdown, and Step B re-run under the current `pipeline.py` in a temporary directory | §4, §7.5, §7.6, §8.3, §8.4 |
| | `answers` | why replies have no integer answer. It reads reply texts, and only counts them. | §8.1, §8.2 |
| `stepc_status.py` (every node's logs) | `steps` | every rewrite-check and accept step: status (stale leases marked), records, errors, `kv_cache_dtype`, producer; each run with its node, hardware, placement, records and tok/s, a run whose log ends marked so; each accept's printout and what its view left out, chunk by chunk | §1, §5, §6.1, §7.5, §7.7 |
| | `qwen` | Qwen's originals against its rewrite checks: records, producers, and the launches side by side (H200, A100, RTX PRO 6000); a live `squeue` reading | §2, §7.10, §7.12 |
| | `interruptions` | process starts and cut runs since the draft; `relaunch26.log`; the set-aside leases; DeepSeek's launches; every vLLM launch with its first exception; **the runs whose node ended since `accept-cal`: what each kept, vLLM's last reading, the node's Slurm jobs (`sacct`), and who sent the rest again; the feasibility test's jobs and their trace in the giants' state**; every fp8 check; the `observations.md` entries; `giants.py` commits in force | §2, §7.3, §7.7, §7.8, §7.10–7.13, §8.10 |
| | `recent` | the recent split, step by step in `giants.py`'s order | §1, §5 |
| | **`chunks`** | the recent split as a chunk × step table (done, sent, recorded, errors, node, time), and every run of every recent step | §1, §5, §7.5 |
| | **`producers`** | Step C records by producing worker (part file) per split and chunk, with `kv_cache_dtype` and `engine`; each producing node's Slurm jobs and cards (`sacct`) and the launches that wrote its records | §2, §7.3, §7.10, §7.12, §7.13 |
| | **`forecast`** | **a forecast, labelled so:** grn030's remaining steps against its allocation's end, with its inputs (runs, rates, loads, requests left) and three rate scenarios; the pending rtx job | §1, §8.8 |
| `gm1_calibration.py` | `gm1` | the response files against `data/derived/` and against `0225c41`; every accept printout in the giants log against the committed and the `0225c41` `g_m1.csv`; the G-M1 bar quoted from the instruction, PLAN.md and protocols/, with `git log -S` | §6.1–6.3 |
| | `calibration` | the calibration-only G-M1 columns and the verdict, against `accept-cal`'s `g_m1.csv` | §6.2, §6.3 |
| | `reasons` | why each verified calibration candidate was or was not confirmed, per model and per kind of miss | §1, §6.4, §7.10 |
| | `formats` | answered, truncated and no-answer rates per model on the calibration rewrites and originals, and the format of every finished reply without an answer; it reads reply texts and asserts each answer equals the graded file's | §1, §5, §6.5, §7.10, §8.2 |
| | `problems` | selected variants per calibration problem and family | §6.6 |
| | `summary` | `pipeline.cmd_summary`'s groupby and aggregation, copied verbatim, on the calibration rows of `graded_panel_variants.parquet`; and the committed `panel_summary.csv` beside what the merged files hold per split and chunk | §5 |
| | **`rec1`** | `accept-rec1`: the chunks (`giants.chunk_of` against `steps.chunk_map`); the graded file by split and its calibration rows against `0225c41`'s; `variants.parquet` against `0225c41`'s; `g_m1.csv`; the columns by split, on calibration, on chunk 1 and on both; the verdict per family and split; chunk 1's reasons, formats and problems (the calibration code, on chunk 1); problems_with_4 per split; the chunk-1 record summary; `human_check.md` against `0225c41`'s | §1, §5, §6.1, §6.7, §6.8, §7.10 |

`gm1_calibration.py` imports `giants.py` for its own `chunk_of`, read-only. `giants.py` imports
`runner`, whose module level reads vLLM's package metadata, which the `.venv` does not have; so for
that one import, `runner` and `fleet` are stand-in modules that hold only what `giants.py`'s
module level and `chunk_of` use (`runner.read_jsonl` copied verbatim). The script restores
`sys.modules` and `sys.path` afterwards (`giants_module` docstring).

**Runs cited**, all on 17 Oct unless the section says otherwise:

- `stepc_status.py` at 16:09:52 (16:09:52–16:10:05 by the shell's `date`). Its read-only `squeue`
  readings are stamped 16:09:59 and 16:10:00; its `sacct` readings were taken during the run.
- `gm1_calibration.py` at 16:10:05, at HEAD `4d51e10` (a `gpu_watch.sh` commit after `0225c41`),
  with `pipeline.py` sha256 `1f34ee4c…`.
- `steps.py records` at 16:10 and `steps.py launches` at 16:11:27.
- Readings for this revision's corrections, all read-only: `gm1_calibration.py gm1 calibration
  rec1` at 16:35:31 (its tables equal those pasted in §6.2, §6.3 and §6.8), `steps.py launches` at
  16:36:00 (GLM's launches, §7.4 and §8.6, from a server log last written at 11:38:47),
  `stepc_status.py` at 16:38:54 (the rtx node's lease heartbeat, log end and preemption, §5;
  `giants.py`'s rules are read from its source, §7.10, §7.13), `ls` of `aimo_logs/ray_node.sh` at
  16:37:13 (§8.10), `sacct -M notchpeak` of notch366's seven holders at 16:37:25 (§8.9), and the
  two nodes' DeepSeek server logs at 16:38 (§2, §7.13). Running steps are still quoted as of
  16:09:52.
- Sections and tables carried over from the 15 Oct update cite that update's runs: `steps.py runs
  launches` at 15 Oct 16:23, `records` at 16:23:56, every section at 17:01:05–17:01:16
  (`kv` and `stepb` among them); `stepc_status.py` at 16:21:56 and 17:00:38.

**Snapshots.** `stepc_status.py` and `steps.py` read the live record parts and logs, so the numbers
of running steps grow. `gm1_calibration.py` reads only the request ids in the graded files, so its
numbers for a split do not change with later merges. Its "Record files read" tables (sections
`formats` and `rec1`: bytes, mtime and line counts of the merged record files) and the merged-file
counts of section `summary` do: they show the files as the latest merge left them, here
`collect.py 3`'s of 17 Oct 01:03.

**Side effects.** None of the three scripts writes bytecode: each sets `sys.dont_write_bytecode`
before it imports `pipeline.py`, `steps.py` or `giants.py`. `code/__pycache__/` does not exist, and
the listing of `Response_for_experiments/response_1/code/__pycache__/` was the same before and after
this update's runs. Otherwise the scripts write nothing; `steps.py stepb` writes only to a temporary
directory, which it removes. Their subprocesses (`git`, `squeue`, `sacct`) only read.

### Kept on this machine (not committed)

The hashes are as `collect.py 3` printed them on 17 Oct 01:03. `sha256sum` at 16:11:35 gave the same
values:

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/generation/generator.jsonl` | 3170416 | `8891e3c1997f984195c29b4a8f7aa8529c1f46e9a5af992ff1355112d5f49dc3` |
| `data/records/panel_originals/panel-deepseek.jsonl` | 45095351 | `83ff267630ecb767548ae537cc74bae0445124a5c1fc3d0e2f9dc2a4b0c63d61` |
| `data/records/panel_originals/panel-glm.jsonl` | 55330896 | `7898d39c2d19d1f962346db329385a72b6ee1c4f7d02fc6596455c3778a9d17e` |
| `data/records/panel_originals/panel-qwen.jsonl` | 107191970 | `4e0319a7233c9ea6cfe9c1e2bc434b127b24e79661019a9cde0341694695764d` |
| `data/records/panel_variants/panel-deepseek.jsonl` | 232546211 | `3b519abbe0a0e43d1575923eafb4d583e9bc3b3778f6174a0d79159b6eff459d` |
| `data/records/panel_variants/panel-glm.jsonl` | 258751755 | `a55d7c02d7916c5222ccd4d8f01b79406c79d3bd0e37e781b0d6ab4187a420fe` |
| `data/records/panel_variants/panel-qwen.jsonl` | 409782014 | `5aaf74cb636c30843ffd4422816a1594ecebf477b3c08c69d0ed4dc64199fe0f` |

- **Final:** the `panel_originals` and `generation` files. Their contents have not changed since
  Step B; their sha256s are those of 14 and 15 Oct.
- **The `panel_variants` files are final for calibration and recent chunk 1, not for chunks 2–6**
  (`gm1_calibration.py`, sections `formats` and `summary`):
  - `panel-qwen.jsonl` holds 8,861 lines: 2,076 calibration and 6,785 recent (chunks 1–5 complete,
    873 of chunk 6's 1,044).
  - `panel-deepseek.jsonl` holds 3,798 lines: 2,076 calibration, chunk 1's 1,572 and the rtx node's
    150 of chunk 2.
  - `panel-glm.jsonl` holds 7,320 lines: 2,076 calibration, chunk 1's 1,572 and the 3,672
    superseded error lines of 12 Oct.

  These files grow as the recent chunks are merged. Each accept read a view of them, made at its
  start and removed after it (§6.1, §7.5).
- **Every file is a byte concatenation, in sorted order, of the per-worker parts** under
  `data/fleet/parts/<phase>/<model_key>/`. Two `panel_variants` files now have two parts each
  (`ls`, 17 Oct 16:11):
  - `panel-qwen`: `grn073-2167413-giants.jsonl` (the granite Ray node, 201 records) and
    `notch366-16280812-giants.jsonl`;
  - `panel-deepseek`: `grn030-2063860-giants.jsonl` and `grn073-2165684-giants.jsonl` (the rtx
    node, 150 records);
  - every other file: `grn030-2063860-giants.jsonl` only.

  The parts and their id sidecars are kept too.
- **Also kept:**
  - the set-aside 12 Oct files (`data/fleet/invalid/glm_oom_10121934/`);
  - the leases set aside by takeovers: `.stale-pv-rec1-deepseek-r.lease-837518764833` (15 Oct
    11:11), and `.stale-pv-rec3-qwen.lease-523986352884` and `-895508507224` (the granite node's two
    processes of 15 Oct 17:55 and 17:58, §7.12);
  - the stale leases still in place, which `giants.py` itself takes over:
    `pv-rec2-deepseek-r.lease` (the rtx node) and `pv-rec6-qwen.lease` (notch366);
  - the fp8 references and checks (`data/fleet/giants/kvtest/`), the two new checks included. The
    14 Oct DeepSeek reference values survive as `nll_bf16` in `check-deepseek-1014131217.json` and
    in the giants log.
