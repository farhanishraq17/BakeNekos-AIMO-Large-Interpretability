# Response 4 — Variant phase: sample every model on the accepted rewrites, and label (M2) — *updated 23 Oct*

## Update of 23 Oct (read this first)

The rest of this response is the 21 Oct report as run. Where it differs from this section, this
section holds.

On 23 Oct the user asked to "run on all gpus using /gpu_use", with no preference on what. The runner
re-opened chunk 4's last DeepSeek checks and recent chunks 5–6 (Response 3, "Update of 23 Oct"), and
let the fleet run the pool's typo requests again (`fleet.py` SKIPPED emptied, `56dd17d`). At 21:27 the
user stopped all AIMO work.

Sources:
- `labels.parquet`, `graded_variant_phase.parquet` and `variant_summary.csv`, collected by `collect.py 4`
  on 23 Oct (it merges the records and re-runs `pipeline.py labels` and `summary`);
- `data/requests/variant_phase.jsonl`, counted on 23 Oct;
- `observations.md`.

- **hmmt-nov-2025:27 is labelled.**
  - `accept-rec4b` (19:37:48–19:38:35) re-ran Step A: `variant-requests` wrote 99,476 requests, 180 more
    than `accept-rec4`'s 99,296. The 180 are hmmt-nov-2025:27's LLM-family requests: distract 80,
    rephrase 60, rename 40.
  - All 180 were already sampled. Its speculative records, drawn on 14–15 Oct, were promoted at 19:39:45
    (a fleet worker on notch447: "promoted 180 speculative variant records"), byte-identical as §6.2
    requires.
  - Of the problem's 7 cells, 5 have 4 families. 3 are labelled, all robust: gptoss-120b-medium
    (max_drop 0.000), qwen35-4b (0.063) and gptoss-120b-high (0.083). dsr1-qwen3-8b and olmo3-7b-think
    (0.125 each) fall between the cuts. gptoss-120b-low and skywork-7b have no variant requests.
- **Labels now** (`label_official_cuts`):

  | | 21 Oct | 23 Oct |
  | --- | --- | --- |
  | Recent chunk 4 | 58 labelled (45 robust, 13 spurious), 78 with ≥ 3 families | **61 labelled (48 robust, 13 spurious)**, 83 with ≥ 3 families |
  | All five groups | 504 labelled (367 / 137) over 95 problems | **507 labelled (370 robust, 137 spurious) over 96 problems** |

  `RESULTS.md`'s Response 4 section and "Our labels across cells" have the counts per group and cell.
- **Pool typos.**
  - From 16:26 the fleet sampled the pool's typo requests that had no record. At the stop, 524
    dsr1-qwen3-8b pool requests still had none: 7,392 requests, 6,868 records. Every other cell's pool
    typos are complete.
  - The pool has the typos family only, so none of its pairs can be labelled (§6.3).
- **Recent chunks 5–6:** no accept, so no LLM-family requests and no labels, as before.
- **Interruptions** (`observations.md`, 23 Oct):
  - At 20:08 the runner stopped the fleet worker of job 2234431 (grn075, started 19:02), to put its card
    into the GLM Ray set. Its pool unit was released, and its in-flight pool requests are drawn again.
  - The 21:27 stop cut seven dsr1-qwen3-8b pool units in flight.
  - Both touch pool typos only, which feed no label.
- **Files changed by this update** (`collect.py 4`, 23 Oct): `labels.parquet`,
  `graded_variant_phase.parquet`, `variant_summary.csv` and `sha256.md`. §8's table lists their new
  sha256s.

Run on CHPC (University of Utah) granite and notchpeak, 12–21 Oct 2026, by the team's Claude Code
session on the runner's side. Times are MDT (UTC−6).

**This is the final report of Instruction 4 as run. Calibration and recent chunks 1–4 are complete
and labelled for all 7 cells. No variant work is left to run.** Response 3's `stepc_status.py` (read
21 Oct 01:08:49) prints "Nothing is left to run: every rewrite-check and accept step is done or
deferred (giants.py DEFERRED)", and the fleet skips the pool (§6.3). All 13,024 calibration
requests and all requests of recent chunks 1–4 (chunk 1: 9,088, chunk 2: 8,064, chunk 3: 7,904,
chunk 4: 5,680) have an error-free record (`code/checks.py`). Instruction 3 checks and accepts the
recent rewrites in six chunks of the recent problems (`giants.py` `chunk_of`, user decision of
13 Oct). Each `accept-rec<c>` re-runs Step A:

- chunk 1 (24 problems): `accept-rec1`, 17 Oct 00:58:53–00:59:44;
- chunk 2 (23 problems): `accept-rec2`, 17 Oct 20:49:55–20:50:38;
- chunk 3 (24 problems): `accept-rec3`, 18 Oct 18:54:48–18:55:42;
- chunk 4 (23 problems): `accept-rec4`, 21 Oct 00:45:58–00:47:02, on granite2 through the new
  `response_1/code/cpu_step.py`, because no giants node was alive (`observations.md` l.357). By the
  user's decision of 21 Oct ~00:42, it ran without `hmmt-nov-2025:27`, whose DeepSeek rewrite checks
  never finished: that problem is in no accept, so its pairs have typo variants only and cannot be
  labelled (§6.7).

**What was not done, by decision (§1, "Not done, by decision"):**

- **Recent chunks 5 and 6** have their typo requests only. Their rewrite checks and accepts were
  deferred by the user's decision of 19 Oct 22:50 (§6.8).
- **The pool** keeps 8,579 typo requests without a record, by the user's decision of 13 Oct 16:25
  (§6.3).

Step C ran four times: on 15 Oct at 12:01–12:02 (calibration), on 17 Oct at 01:01–01:03
(calibration and chunk 1), on 18 Oct at 18:57–18:59 (calibration and chunks 1–3), and on 21 Oct at
00:49–00:51 (calibration and chunks 1–4). The `code/` scripts were re-run on CPU on 21 Oct, after
`code/` was extended to chunk 4 and to `accept-rec4`'s own log (§8, "Code"): `checks.py` at
01:04:32–01:05:45, `grading_change.py` by 01:06:05, `redraws.py` by 01:07:39 and `sources.py` at
01:09:06–01:09:41. Calibration and chunk 1–3 numbers are unchanged from the 18 Oct version
(`545fb23`), except where this response says otherwise.

## 1. Summary

- **Requests built.** Step A at `accept-rec4` (21 Oct 00:46:49) wrote 99,296 requests: calibration
  13,024, recent chunk 1 9,088, chunk 2 8,064, chunk 3 7,904, chunk 4 5,680, chunks 5–6 4,096 (typos
  only) and pool 51,440. 4,218 of the 4,704 (problem, model) pairs were solved at least once (§3).
  - **Each accept step only added requests, exactly the LLM-family requests of its chunk:**
    `accept-rec1` added 6,768 (83,808 in all), `accept-rec2` 5,872 (89,680), `accept-rec3` 5,792
    (95,472) and `accept-rec4` 3,824 (99,296) (`observations.md` l.166, l.169, l.200, l.358). The
    recent LLM-family requests are 6,768 in chunk 1, 5,872 in chunk 2, 5,792 in chunk 3 and 3,824 in
    chunk 4, and none in chunks 5–6. Without them the file is byte for byte Step A's file of 15 Oct
    11:10:50 (77,040 requests; `code/checks.py`).
  - **`hmmt-nov-2025:27` (chunk 4) has no LLM-family request.** `accept-rec4` left it out of its
    view (user decision of 21 Oct ~00:42), so none of its rewrites was selected and Step A wrote
    only its typo requests (§6.7).
- **Grading change of 14 Oct** (`aab7dac`: 14 Oct 04:44 in the team's time zone, 13 Oct 16:44 MDT).
  It added **0** requests and removed 0 (re-run on the 99,296-request file; §3).
- **Calibration and recent chunks 1–4 are complete in every cell.** Every request below has an
  error-free record (0 missing in every cell), with 0 error lines, 0 duplicates and 0 extra records
  (`code/checks.py`):

  | `model_key` | calibration requests | recent chunk 1 | recent chunk 2 | recent chunk 3 | recent chunk 4 | pairs with requests: calibration / chunk 1 / chunk 2 / chunk 3 / chunk 4 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | qwen35-4b | 1,976 | 1,420 | 1,164 | 1,200 | 912 | 33 / 23 / 20 / 20 / 20 |
  | skywork-7b | 1,636 | 1,016 | 1,096 | 1,036 | 592 | 27 / 16 / 18 / 16 / 11 |
  | olmo3-7b-think | 1,868 | 1,276 | 1,132 | 1,088 | 816 | 31 / 21 / 18 / 18 / 14 |
  | dsr1-qwen3-8b | 1,976 | 1,384 | 1,148 | 1,088 | 864 | 33 / 22 / 19 / 18 / 17 |
  | gptoss-120b-low | 1,616 | 1,152 | 1,164 | 1,060 | 640 | 27 / 17 / 20 / 18 / 12 |
  | gptoss-120b-medium | 1,976 | 1,420 | 1,180 | 1,216 | 928 | 33 / 23 / 21 / 21 / 21 |
  | gptoss-120b-high | 1,976 | 1,420 | 1,180 | 1,216 | 928 | 33 / 23 / 21 / 21 / 21 |
  | **all** | **13,024** | **9,088** | **8,064** | **7,904** | **5,680** | **217 / 145 / 137 / 132 / 116** |

- **Labels** (`label_official_cuts`: robust ≤ 0.10, spurious ≥ 0.25, unlabelled in between; it needs
  ≥ `MIN_FAMILIES` = 3 families):
  - **Calibration (unchanged):** 184 rows have ≥ 3 families. **148 are labelled** (97 robust,
    51 spurious), and 36 fall in between, so the organizers' cuts leave them unlabelled.
  - **Recent chunk 1 (unchanged):** 139 rows have ≥ 3 families. **104 are labelled** (67 robust,
    37 spurious), and 35 fall in between.
  - **Recent chunk 2 (unchanged):** 118 rows have ≥ 3 families. **105 are labelled** (86 robust,
    19 spurious), and 13 fall in between.
  - **Recent chunk 3 (unchanged):** 111 rows have ≥ 3 families. **89 are labelled** (72 robust,
    17 spurious), and 22 fall in between.
  - **Recent chunk 4:** 78 rows have ≥ 3 families. **58 are labelled** (45 robust, 13 spurious),
    and 20 fall in between.
  - **All five groups:** 630 rows with ≥ 3 families, **504 labelled** (367 robust, 137 spurious),
    126 in between (§5).

  | `model_key` | calibration: labelled (robust / spurious) | recent chunk 1 | recent chunk 2 | recent chunk 3 | recent chunk 4 | all five: labelled (robust / spurious) |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | qwen35-4b | 22 (16 / 6) | 19 (16 / 3) | 16 (14 / 2) | 12 (11 / 1) | 11 (11 / 0) | 80 (68 / 12) |
  | skywork-7b | 19 (10 / 9) | 9 (6 / 3) | 14 (12 / 2) | 12 (9 / 3) | 4 (1 / 3) | 58 (38 / 20) |
  | olmo3-7b-think | 18 (13 / 5) | 16 (8 / 8) | 15 (14 / 1) | 12 (9 / 3) | 8 (4 / 4) | 69 (48 / 21) |
  | dsr1-qwen3-8b | 20 (9 / 11) | 16 (9 / 7) | 16 (11 / 5) | 11 (10 / 1) | 11 (9 / 2) | 74 (48 / 26) |
  | gptoss-120b-low | 19 (9 / 10) | 10 (4 / 6) | 14 (11 / 3) | 13 (9 / 4) | 7 (5 / 2) | 63 (38 / 25) |
  | gptoss-120b-medium | 25 (18 / 7) | 14 (8 / 6) | 14 (11 / 3) | 13 (10 / 3) | 8 (6 / 2) | 74 (53 / 21) |
  | gptoss-120b-high | 25 (22 / 3) | 20 (16 / 4) | 16 (13 / 3) | 16 (14 / 2) | 9 (9 / 0) | 86 (74 / 12) |
  | **all** | **148 (97 / 51)** | **104 (67 / 37)** | **105 (86 / 19)** | **89 (72 / 17)** | **58 (45 / 13)** | **504 (367 / 137)** |

  The in-between counts per cell are in §5. `RESULTS.md`'s Response 4 section, generated from the
  committed `labels.parquet`, has the same counts per group and per cell.
- **The printed `labels` table counts more than these five groups in its `labelled` column.** That
  column counts every pair with *any* variant family, so it includes the pairs of recent chunks 5–6
  and pool, which have the typos family only. Its robust and spurious counts are calibration and
  recent chunks 1–4 only (§5).
- **Not done, by decision:**
  - **Recent chunks 5 and 6.** Their typo requests are all recorded: 4,096 of 4,096 (43 problems with
    requests, 256 pairs). Their four LLM families never entered the request file: their rewrite
    checks and `accept-rec5` / `accept-rec6` were deferred by the user's decision of 19 Oct 22:50,
    "Please complete chunk 4. No need to do 5,6. Then end the experiments, and push the changes to
    github in markdown files." (`observations.md` l.321; `giants.py` `a11aad7`). With the typos
    family alone, no pair of chunks 5–6 can be labelled (§6.8).
  - **`hmmt-nov-2025:27` in chunk 4.** Chunk 4's last DeepSeek step, `pv-rec4-deepseek-h2`, stopped
    at 85 of its 144 requests; the other 59, all this problem's, have had no host since 20 Oct 03:00
    (`observations.md` l.343–351). By the user's decision of 21 Oct ~00:42 it is in no accept, so its
    pairs have the typos family only and are not labelled (§6.7). `checks.py` does not print how
    many label rows that is.
  - **Pool.** 42,861 of 51,440 typo requests are recorded. The other 8,579 (olmo3-7b-think 397,
    dsr1-qwen3-8b 1,766, gptoss-120b-high 6,416) are priority-2 requests left without a record on
    purpose, under the user's decision of 13 Oct. Instruction 3's pool rewrites are deferred too, so
    a pool pair has only the typos family and can never be labelled (§6.3).
- **Deviations (§6):**
  - the typo variants started early (user-approved, 12 Oct 19:36);
  - a speculative variant phase ran before the panel's verdicts. Its records were promoted only when
    the request was byte-identical (user decision of 13 Oct, live from 21:37). This happened five
    times: 9,539 calibration records at `accept-cal`, 6,768 chunk-1 records at `accept-rec1`, 5,872
    chunk-2 records at `accept-rec2`, 5,792 chunk-3 records at `accept-rec3` and 3,824 chunk-4
    records at `accept-rec4`;
  - the pool units were skipped (user decision, 13 Oct 16:25);
  - requests in flight at interruptions were drawn again (reconstructed counts):
    - calibration: 657 of 13,024 requests (5.0%; bounds 475–705), all in dsr1-qwen3-8b, qwen35-4b
      and olmo3-7b-think;
    - recent chunk 1: 892 of 9,088 (9.8%; bounds 374–1,065), in dsr1-qwen3-8b, qwen35-4b,
      skywork-7b, olmo3-7b-think and gptoss-120b-high;
    - recent chunk 2: 550 of 8,064 (6.8%; bounds 288–784), in dsr1-qwen3-8b, qwen35-4b,
      olmo3-7b-think and skywork-7b;
    - recent chunk 3: 555 of 7,904 (7.0%; bounds 284–651), in dsr1-qwen3-8b, qwen35-4b, skywork-7b
      and gptoss-120b-high;
    - recent chunk 4: 593 of 5,680 (10.4%; bounds 363–765), in dsr1-qwen3-8b, qwen35-4b,
      gptoss-120b-high, olmo3-7b-think and skywork-7b;
    - the last variant-phase interruption is still that of 15 Oct 14:52 (`redraws.py`, worker
      logs read up to 21 Oct 01:06:03);
  - group workers on 24 GB card pairs. They made no kept calibration record, but they made kept
    dsr1-qwen3-8b records: 217 in chunk 1, 172 in chunk 2 and 62 in chunk 3, all at
    tensor-parallel 2, and 87 in chunk 4, 58 at tensor-parallel 2 and 29 at pipeline-parallel 3
    (§6.5);
  - runner-code changes during the phase (§6.6);
  - chunk 4 accepted without `hmmt-nov-2025:27`, through `cpu_step.py` (user decision of 21 Oct
    ~00:42; §6.7);
  - recent chunks 5 and 6 not accepted (user decision of 19 Oct 22:50; §6.8).

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Working tree:** `299ab81` (15 Oct 04:43:52) through the first Step A and Step C (15 Oct). At `accept-rec1` and the second Step C (17 Oct 00:58–01:03), the last commit was `cef107b` (16 Oct 09:50). In between, only the runner's monitoring code changed (`gpu_watch.sh`, `runner_watch.py`; §6.6), and it writes no request or record. At `accept-rec2` (17 Oct 20:49–20:50) the last commit was `6691fcb` (17 Oct 16:43:59); between `cef107b` and it, only `gpu_watch.sh` (`4d51e10`, monitoring) and the response files (`6691fcb`) changed. At `accept-rec3` and the third Step C (18 Oct 18:54–18:59) it was `bd91f4b` (v5, 18 Oct 13:56:06; STEPS_VERSION stays 4). In between, `gpu_watch.sh` and its test (monitoring), and `giants.py` and `kv_check.py` (step scheduling and a new role) changed (§6.6). At `accept-rec4` and the fourth Step C (21 Oct 00:45–00:51) the last commit was `a11aad7` (19 Oct 22:46:05). In between, `giants.py` changed in `fe21e18`, `225bf63` (with `kv_check.py` and the monitoring `runner_watch.py`), `46ead66`, `d315da3` and `a11aad7` (placements, roles, a Windows import fix and the chunk 5–6 deferral), and `RESULTS.md` and Response 3's files changed (`9819daa`, `f3ccfed`). The working tree also held two uncommitted runner changes for `accept-rec4`: `giants.py`'s `UNCHECKED` and the deferral of `pv-rec4-deepseek-h2`, and the new `cpu_step.py` (§6.6, §6.7). None of these changes alters the form of a variant request or record: the accept steps still run `scripts/pipeline.py`'s `accept` and `variant-requests` (unchanged, below). `UNCHECKED` changes which panel records `accept-rec4` read, and so which chunk-4 rewrites it selected (§6.7). **Instructions:** `instruction_4.md` last changed in `aab7dac`. **`scripts/pipeline.py`:** last changed in `aab7dac` (M3 Amendment 2), sha256 `1f34ee4cb85162855a44f9a764e37dcf35489db31c88b740b91967bf9bc8e507`. It is unchanged on 18 Oct (`git log`; `sha256sum` at 19:24 gives the same hash) and on 21 Oct (Response 3's `gm1_calibration.py`, run 21 Oct 01:07:40 at HEAD `a11aad7`, prints the same sha256). It has been on disk since 13 Oct 21:37:56 (file mtime; `observations.md` l.97), so all five Step A runs and all four Step C runs used it. **Runner** (`Response_for_experiments/response_1/code/`): `runner.py` as of `f8b975b`, unchanged in this phase. `fleet.py`: `f60d078` (pool skip, 13 Oct 16:25), then `f9f7307` (speculative phase, 13 Oct 21:37). `early_typos.py`: `e51b79f`, then `839d770` (`--add-keyed`). `spec_variants.py`: `f9f7307`. `group_worker.py`, `group_node.sh` and the `node.sh` routing: `299ab81` (see §6.5 for the version the first group workers run). `giants.py`: `e6cee9c`, then `d2c3d11` (v4, 18 Oct 08:57), `bd91f4b` (18 Oct 13:56), the five 19 Oct commits above and the uncommitted `UNCHECKED` change (working copy sha256 `437828de…`, file mtime 21 Oct 01:04:24: Response 3's `stepc_status.py`). `accept-rec1` and `accept-rec2` ran in the grn030 giants process that started on 15 Oct 11:13:28 on `e6cee9c`: both accept views end in that process's pid, 2670293 (Response 3's `stepc_status.py` output). `accept-rec3` ran in the process that started on 18 Oct at 08:56:29 on v4 (`d2c3d11`, which `observations.md` l.205 confirms is the file installed; the giants log's last start line, l.11534; view pid 3493666, giants log l.12137 and `observations.md` l.198; the restart: `observations.md` l.173–178). `bd91f4b` was installed at 14:10 for new giants nodes, and grn030's running v4 process does not load it (`RUNNER_STATUS.md`, 18 Oct 14:00). `accept-rec4` ran in no giants process: `cpu_step.py` ran giants' own `accept_and_request(1, chunk=4)` on granite2 under the step's lease (`observations.md` l.357). Its log, `data/fleet/logs/granite2-nojob-giants.log` (a copy of `aimo_logs/accept_rec4_cpu_step.log`), opens with `[10-21 00:45:58] === step accept-rec4 (cpu_step.py, lease granite2-nojob-giants|granite2|4008538|1792565158.192406)` (l.1), and the accept view is `.accept-view-1-4-granite2-4008538` (l.2). `collect.py`: `70b8dd6`. `fleet.py`, `runner.py`, `spec_variants.py`, `early_typos.py` and `collect.py` did not change after 18 Oct (`git log`, `git status`). **Step C and the file hashes:** `collect.py 4`. The checks in this response come from `code/*.py` at the hashes in §8. |
| Engine, every `model_key` | **vLLM 0.30.0**, the same environment as Response 2 §2. Every `vllm serve` launch in the fleet's `-g<i>` server logs uses `aimo_envs/vllm030/bin/vllm`: 719 launches, all phases (Response 2's `code/server_logs.py`, re-run 17 Oct 16:06). `server_logs.py` was not re-run for this update. The group workers' launches in their `-p<i>` server logs use the same binary: 77 of 77 on 21 Oct (`code/sources.py` §3), against 68 on 18 Oct and 45 on 17 Oct. The `engine` field of every kept record is `vllm==0.30.0`: 13,024 of 13,024 calibration records, 9,088 of 9,088 chunk-1 records, 8,064 of 8,064 chunk-2 records, 7,904 of 7,904 chunk-3 records and 5,680 of 5,680 chunk-4 records (`sources.py` §5). |
| Checkpoints | The Instruction 4 §3 revisions. Every launch carries the pinned `--revision` (`server_logs.py`). So does the engine command in force when the request of each kept record of calibration and chunks 1–4 was sent (`sources.py` §3). |
| Precision | **Four dense models:** bf16. **gpt-oss-120b:** MXFP4 weights as released, bf16 activations. Its MXFP4 MoE backend is `MARLIN` on A100 (PCIe and SXM4) and RTX PRO 6000 Blackwell, and `TRITON` on H200 and H200 NVL (`server_logs.py`; §7.2). |
| Serving | Requests were sent through the OpenAI completions endpoint with token-id prompts (Response 1 §7.3). Every kept calibration record was served by one vLLM server per card (tp = 1, pp = 1; `sources.py` §3). So were all kept records of chunks 1–4 except 217 of chunk 1, 172 of chunk 2, 62 of chunk 3 and 87 of chunk 4, all dsr1-qwen3-8b, which came from a group worker's server: over two cards (tp = 2, pp = 1), except 29 of chunk 4, served over three RTX A5500 (tp = 1, pp = 3; §6.5). |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 |
| Dates | **Early typos started:** 12 Oct 19:38. **First record:** calibration 12 Oct 19:41:37, chunk 1 12 Oct 19:50:21 (both gptoss-120b-low), chunk 2 12 Oct 19:50:29 (gptoss-120b-low), chunk 3 12 Oct 19:48:14 (skywork-7b), chunk 4 12 Oct 19:50:36 (gptoss-120b-low) (`sources.py` §6). **Speculative phase from:** 13 Oct 21:37. **Step A at `accept-cal`:** 15 Oct 11:10:50. **First promotion:** 11:11:39–11:11:58. **Last calibration record:** 15 Oct 11:59:14 (dsr1-qwen3-8b). **Step C, first run:** records merged 12:01:26–12:01:36, `labels.parquet` 12:02:19, `variant_summary.csv` 12:02:33, `sha256.md` 12:02:35. **Last chunk-1 record:** 15 Oct 20:19:20 (dsr1-qwen3-8b, speculative, then promoted). **`accept-rec1`:** 17 Oct 00:58:53–00:59:44 (Step A at 00:59:24). **Second promotion:** 00:59:55–01:00:09. **Step C, second run:** variant records merged 01:01:43–01:01:53, base re-merged 01:01:56–01:02:02, `data/derived/labels.parquet` 01:02:38, `variant_summary.csv` 01:02:56, the `response_4/` copies 01:02:57, `sha256.md` 01:02:59. **Last chunk-2 record:** 15 Oct 21:05:43; **last chunk-3 record:** 15 Oct 17:41:01 (both dsr1-qwen3-8b, speculative, then promoted; `sources.py` §6). **`accept-rec2`:** 17 Oct 20:49:55–20:50:38 (Step A at 20:50:20). **Third promotion:** 20:50:51–20:51:19. **`accept-rec3`:** 18 Oct 18:54:48–18:55:42 (Step A at 18:55:24). **Fourth promotion:** 18:56:01–18:56:14 (`promoted.tsv`; the promotion stamp was written at 18:56:45, `observations.md` l.201). **Step C, third run:** variant records merged 18:57:55–18:58:05, base re-merged 18:58:08–18:58:16, `data/derived/labels.parquet` 18:58:54, `variant_summary.csv` 18:59:13, the `response_4/` copies 18:59:14, `sha256.md` 18:59:18. These Step C times are file mtimes. **Last chunk-4 record:** 15 Oct 09:21:17 (dsr1-qwen3-8b, speculative, then promoted; `sources.py` §6). **`accept-rec4`:** 21 Oct 00:45:58–00:47:02 on granite2, through `cpu_step.py` (Step A at 00:46:49; giants log above, l.1–13). **Fifth promotion:** 00:47:12–00:47:31 (`promoted.tsv`; `sources.py`). **Step C, fourth run:** `collect.py 4`, 21 Oct 00:49–00:51 (its output: `data/response_runs/20261021/collect4_rec4.out`). |

**Scope.** The `max_tokens`, engine and hardware tables below cover the kept records of the five
labelled groups: calibration 13,024, recent chunk 1 9,088, chunk 2 8,064, chunk 3 7,904 and chunk 4
5,680. The typo records of chunks 5–6 and pool carry no label, and `sources.py` does not describe
them.

**`max_tokens` per cell.** The values come from `Response_for_experiments/response_1/max_tokens.json`.
Every kept record carries the same value in its producer's id sidecar (column 3). Promoted records
also carry it in the promotion's own sidecar. A record that finished on `length` stops exactly at
`max_tokens` (`sources.py` §4).

| `model_key` | `max_tokens` | calibration: kept records with it (producer's sidecar) | promoted records with it (promotion's sidecar) | finished on `length` | recent chunk 1: kept records with it | promoted records with it | finished on `length` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 98304 | 1,976 | 1,448 | 55 | 1,420 | 1,052 | 68 |
| skywork-7b | 65536 | 1,636 | 1,204 | 12 | 1,016 | 760 | 7 |
| olmo3-7b-think | 61440 | 1,868 | 1,372 | 11 | 1,276 | 940 | 27 |
| dsr1-qwen3-8b | 98304 | 1,976 | 1,435 | 75 | 1,384 | 1,032 | 18 |
| gptoss-120b-low | 65536 | 1,616 | 1,184 | 0 | 1,152 | 880 | 0 |
| gptoss-120b-medium | 65536 | 1,976 | 1,448 | 0 | 1,420 | 1,052 | 0 |
| gptoss-120b-high | 65536 | 1,976 | 1,448 | 7 | 1,420 | 1,052 | 3 |

| `model_key` | `max_tokens` | recent chunk 2: kept records with it (producer's sidecar) | promoted records with it (promotion's sidecar) | finished on `length` | recent chunk 3: kept records with it | promoted records with it | finished on `length` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 98304 | 1,164 | 844 | 12 | 1,200 | 880 | 14 |
| skywork-7b | 65536 | 1,096 | 808 | 12 | 1,036 | 780 | 13 |
| olmo3-7b-think | 61440 | 1,132 | 844 | 8 | 1,088 | 800 | 6 |
| dsr1-qwen3-8b | 98304 | 1,148 | 844 | 13 | 1,088 | 800 | 7 |
| gptoss-120b-low | 65536 | 1,164 | 844 | 0 | 1,060 | 772 | 0 |
| gptoss-120b-medium | 65536 | 1,180 | 844 | 0 | 1,216 | 880 | 0 |
| gptoss-120b-high | 65536 | 1,180 | 844 | 24 | 1,216 | 880 | 1 |

| `model_key` | `max_tokens` | recent chunk 4: kept records with it (producer's sidecar) | promoted records with it (promotion's sidecar) | finished on `length` |
| --- | ---: | ---: | ---: | ---: |
| qwen35-4b | 98304 | 912 | 592 | 17 |
| skywork-7b | 65536 | 592 | 416 | 5 |
| olmo3-7b-think | 61440 | 816 | 592 | 27 |
| dsr1-qwen3-8b | 98304 | 864 | 592 | 21 |
| gptoss-120b-low | 65536 | 640 | 448 | 0 |
| gptoss-120b-medium | 65536 | 928 | 592 | 0 |
| gptoss-120b-high | 65536 | 928 | 592 | 8 |

**Engine command in force** when the request of each kept record was sent. This is the producer's
last `vllm serve` of the cell's checkpoint before the send time (`sources.py` §3). `max-num-seqs` is
the runner's GPU-usage choice. `max-model-len` is `max_tokens` + 8,192, except for olmo3-7b-think,
which its context caps at 65,536.

Calibration:

| `model_key` | tp | pp | max-num-seqs | max-model-len | revision | records |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| qwen35-4b | 1 | 1 | 128 | 106496 | pinned | 1,976 |
| skywork-7b | 1 | 1 | 128 / 256 | 73728 | pinned | 1,504 / 132 |
| olmo3-7b-think | 1 | 1 | 128 / 256 | 65536 | pinned | 274 / 1,594 |
| dsr1-qwen3-8b | 1 | 1 | 128 / 256 | 106496 | pinned | 718 / 1,258 |
| gptoss-120b-low | 1 | 1 | 256 | 73728 | pinned | 1,616 |
| gptoss-120b-medium | 1 | 1 | 256 | 73728 | pinned | 1,976 |
| gptoss-120b-high | 1 | 1 | 256 | 73728 | pinned | 1,976 |

Recent chunk 1:

| `model_key` | tp | pp | max-num-seqs | max-model-len | revision | records |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| qwen35-4b | 1 | 1 | 128 | 106496 | pinned | 1,420 |
| skywork-7b | 1 | 1 | 128 | 73728 | pinned | 1,016 |
| olmo3-7b-think | 1 | 1 | 128 / 256 | 65536 | pinned | 376 / 900 |
| dsr1-qwen3-8b | 1 | 1 | 128 / 256 | 106496 | pinned | 411 / 756 |
| dsr1-qwen3-8b | 2 | 1 | 128 / 16 | 106496 | pinned | 205 / 12 |
| gptoss-120b-low | 1 | 1 | 256 | 73728 | pinned | 1,152 |
| gptoss-120b-medium | 1 | 1 | 256 | 73728 | pinned | 1,420 |
| gptoss-120b-high | 1 | 1 | 256 | 73728 | pinned | 1,420 |

Recent chunk 2:

| `model_key` | tp | pp | max-num-seqs | max-model-len | revision | records |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| qwen35-4b | 1 | 1 | 128 / 256 | 106496 | pinned | 1,048 / 116 |
| skywork-7b | 1 | 1 | 128 | 73728 | pinned | 1,096 |
| olmo3-7b-think | 1 | 1 | 128 / 256 | 65536 | pinned | 236 / 896 |
| dsr1-qwen3-8b | 1 | 1 | 128 / 256 | 106496 | pinned | 234 / 742 |
| dsr1-qwen3-8b | 2 | 1 | 128 | 106496 | pinned | 172 |
| gptoss-120b-low | 1 | 1 | 256 | 73728 | pinned | 1,164 |
| gptoss-120b-medium | 1 | 1 | 256 | 73728 | pinned | 1,180 |
| gptoss-120b-high | 1 | 1 | 256 | 73728 | pinned | 1,180 |

Recent chunk 3:

| `model_key` | tp | pp | max-num-seqs | max-model-len | revision | records |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| qwen35-4b | 1 | 1 | 128 / 256 | 106496 | pinned | 1,089 / 111 |
| skywork-7b | 1 | 1 | 128 | 73728 | pinned | 1,036 |
| olmo3-7b-think | 1 | 1 | 128 / 256 | 65536 | pinned | 292 / 796 |
| dsr1-qwen3-8b | 1 | 1 | 128 / 256 | 106496 | pinned | 396 / 630 |
| dsr1-qwen3-8b | 2 | 1 | 128 / 16 | 106496 | pinned | 48 / 14 |
| gptoss-120b-low | 1 | 1 | 256 | 73728 | pinned | 1,060 |
| gptoss-120b-medium | 1 | 1 | 256 | 73728 | pinned | 1,216 |
| gptoss-120b-high | 1 | 1 | 256 | 73728 | pinned | 1,216 |

Recent chunk 4:

| `model_key` | tp | pp | max-num-seqs | max-model-len | revision | records |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| qwen35-4b | 1 | 1 | 128 / 256 | 106496 | pinned | 864 / 48 |
| skywork-7b | 1 | 1 | 128 | 73728 | pinned | 592 |
| olmo3-7b-think | 1 | 1 | 128 / 256 | 65536 | pinned | 308 / 508 |
| dsr1-qwen3-8b | 1 | 1 | 128 / 256 | 106496 | pinned | 219 / 558 |
| dsr1-qwen3-8b | 1 | 3 | 128 | 106496 | pinned | 29 |
| dsr1-qwen3-8b | 2 | 1 | 128 | 106496 | pinned | 58 |
| gptoss-120b-low | 1 | 1 | 256 | 73728 | pinned | 640 |
| gptoss-120b-medium | 1 | 1 | 256 | 73728 | pinned | 928 |
| gptoss-120b-high | 1 | 1 | 256 | 73728 | pinned | 928 |

**Hardware.** The kept records were produced by (`sources.py` §2):

- calibration: 51 worker ids on 15 hosts;
- chunk 1: 72 worker ids on 22 hosts;
- chunk 2: 65 worker ids on 19 hosts;
- chunk 3: 66 worker ids on 21 hosts;
- chunk 4: 65 worker ids on 21 hosts.

A worker id is host-job-GPU, or host-job-`p<i>` for a group worker. For a promoted record, the
producer is the worker that wrote the speculative line (`promoted.tsv` column 3). The GPU type of
each host comes from `sources.py`'s host map, which extends Response 2's `code/common.py` map using
read-only `sinfo` GRES. The map agrees with the card memory each producing worker logged at start
(`sources.py` §7):

| Host | GPU | producing workers: calibration | recent chunk 1 | recent chunk 2 | recent chunk 3 | recent chunk 4 | memory logged |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| grn073, grn074 | RTX PRO 6000 Blackwell Max-Q | 3, 4 | 3, 4 | 3, 4 | 3, 4 | 3, 4 | 95 GB |
| notch366 | A100 80GB PCIe | 7 | 8 | 6 | 7 | 7 | 80 GB |
| notch371 | A100-SXM4-80GB | 0 | 4 | 2 | 4 | 3 | 80 GB |
| grn067 | H200 NVL | 2 | 2 | 2 | 2 | 2 | 140 GB |
| grn030 | H200: only GPU 2, the one-card fleet worker beside the giants | 1 | 1 | 1 | 1 | 1 | 140 GB |
| grn082, grn083, grn085, grn086 | RTX PRO 4000 Blackwell | 4, 0, 0, 0 | 4, 1, 5, 1 | 4, 2, 7, 0 | 4, 1, 2, 1 | 3, 1, 6, 0 | 23 GB |
| notch447 | RTX 6000 Ada | 7 | 7 | 7 | 9 | 6 | 47 GB |
| grn022 | RTX 4500 Ada | 0 | 3 | 2 | 3 | 1 | 22 GB |
| notch414 | RTX A5500 | 5 | 6 | 6 | 5 | 6 | 23 GB |
| notch329, notch426, notch472, notch474 | A40 | 2, 1, 2, 4 | 2, 1, 3, 3 | 2, 2, 0, 3 | 1, 1, 1, 4 | 2, 2, 1, 3 | 44 GB |
| grn010 | L40S | 0 | 1 | 2 | 2 | 2 | 44 GB |
| notch368, notch428 | RTX A6000 | 2, 4 | 3, 4 | 3, 3 | 3, 5 | 3, 4 | 44 GB |
| notch328 | GeForce RTX 3090 | 0 | 2 | 0 | 0 | 2 | 24 GB |
| grn023 | A800 40GB | 3 | 4 | 4 | 3 | 3 | 40 GB |

Kept calibration records by the producer's GPU type (`sources.py` §2):

| `model_key` | RTX PRO 6000 Blackwell Max-Q | A100 80GB PCIe | H200 NVL | RTX PRO 4000 Blackwell | RTX 6000 Ada | RTX A5500 | A40 | H200 | RTX A6000 | A800 40GB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 0 | 0 | 0 | 616 | 421 | 604 | 271 | 0 | 32 | 32 |
| skywork-7b | 0 | 0 | 132 | 556 | 288 | 280 | 208 | 0 | 172 | 0 |
| olmo3-7b-think | 672 | 470 | 276 | 0 | 64 | 0 | 128 | 176 | 50 | 32 |
| dsr1-qwen3-8b | 352 | 376 | 503 | 0 | 292 | 0 | 266 | 27 | 88 | 72 |
| gptoss-120b-low | 616 | 784 | 64 | 0 | 0 | 0 | 0 | 152 | 0 | 0 |
| gptoss-120b-medium | 848 | 704 | 392 | 0 | 0 | 0 | 0 | 32 | 0 | 0 |
| gptoss-120b-high | 836 | 560 | 580 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | 3,324 | 2,894 | 1,947 | 1,172 | 1,065 | 884 | 873 | 387 | 342 | 136 |

Kept recent chunk 1 records by the producer's GPU type (`sources.py` §2, as printed):

| model_key | A100 80GB PCIe | RTX PRO 6000 Blackwell Max-Q | RTX PRO 4000 Blackwell | H200 NVL | A100-SXM4-80GB | A40 | RTX A5500 | RTX 6000 Ada | RTX A6000 | A800 40GB | RTX 4500 Ada | H200 | GeForce RTX 3090 | L40S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 0 | 0 | 504 | 0 | 0 | 243 | 355 | 74 | 32 | 112 | 100 | 0 | 0 | 0 |
| skywork-7b | 0 | 0 | 464 | 0 | 0 | 40 | 165 | 104 | 147 | 32 | 64 | 0 | 0 | 0 |
| olmo3-7b-think | 220 | 340 | 0 | 340 | 0 | 144 | 0 | 120 | 0 | 80 | 0 | 0 | 0 | 32 |
| dsr1-qwen3-8b | 139 | 221 | 180 | 312 | 52 | 99 | 0 | 108 | 156 | 48 | 0 | 32 | 37 | 0 |
| gptoss-120b-low | 880 | 144 | 0 | 128 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 836 | 208 | 0 | 144 | 216 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 0 |
| gptoss-120b-high | 663 | 286 | 0 | 128 | 279 | 0 | 0 | 0 | 0 | 0 | 0 | 64 | 0 | 0 |
| **total** | 2738 | 1199 | 1148 | 1052 | 547 | 526 | 520 | 406 | 335 | 272 | 164 | 112 | 37 | 32 |

Kept recent chunk 2 records by the producer's GPU type (`sources.py` §2, as printed):

| model_key | A100 80GB PCIe | H200 NVL | RTX PRO 6000 Blackwell Max-Q | RTX PRO 4000 Blackwell | A100-SXM4-80GB | RTX A5500 | RTX A6000 | A800 40GB | H200 | RTX 6000 Ada | A40 | RTX 4500 Ada | L40S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 0 | 0 | 0 | 321 | 0 | 267 | 32 | 96 | 116 | 168 | 80 | 84 | 0 |
| skywork-7b | 0 | 0 | 0 | 408 | 0 | 149 | 335 | 112 | 0 | 44 | 0 | 48 | 0 |
| olmo3-7b-think | 260 | 292 | 344 | 0 | 0 | 0 | 0 | 90 | 0 | 44 | 80 | 0 | 22 |
| dsr1-qwen3-8b | 194 | 452 | 80 | 172 | 0 | 0 | 48 | 32 | 16 | 46 | 92 | 0 | 16 |
| gptoss-120b-low | 844 | 192 | 128 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 764 | 128 | 192 | 0 | 80 | 0 | 0 | 0 | 16 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 344 | 144 | 176 | 0 | 336 | 0 | 0 | 0 | 180 | 0 | 0 | 0 | 0 |
| **total** | 2406 | 1208 | 920 | 901 | 416 | 416 | 415 | 330 | 328 | 302 | 252 | 132 | 38 |

Kept recent chunk 3 records by the producer's GPU type (`sources.py` §2, as printed):

| model_key | A100 80GB PCIe | H200 NVL | RTX PRO 6000 Blackwell Max-Q | RTX PRO 4000 Blackwell | RTX A6000 | RTX 6000 Ada | A40 | RTX A5500 | A800 40GB | H200 | A100-SXM4-80GB | RTX 4500 Ada | L40S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 0 | 0 | 0 | 208 | 148 | 157 | 152 | 192 | 128 | 111 | 0 | 104 | 0 |
| skywork-7b | 0 | 0 | 0 | 357 | 208 | 40 | 95 | 164 | 112 | 0 | 0 | 60 | 0 |
| olmo3-7b-think | 288 | 180 | 272 | 0 | 0 | 120 | 124 | 0 | 0 | 56 | 0 | 0 | 48 |
| dsr1-qwen3-8b | 82 | 409 | 136 | 62 | 164 | 121 | 31 | 0 | 64 | 0 | 3 | 0 | 16 |
| gptoss-120b-low | 772 | 176 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 0 | 0 | 0 |
| gptoss-120b-medium | 816 | 144 | 176 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 64 | 0 | 0 |
| gptoss-120b-high | 596 | 192 | 159 | 0 | 0 | 0 | 0 | 0 | 0 | 104 | 165 | 0 | 0 |
| **total** | 2554 | 1101 | 839 | 627 | 520 | 438 | 402 | 356 | 304 | 303 | 232 | 164 | 64 |

Kept recent chunk 4 records by the producer's GPU type (`sources.py` §2, as printed):

| model_key | A100 80GB PCIe | RTX PRO 6000 Blackwell Max-Q | H200 NVL | A40 | RTX 6000 Ada | RTX PRO 4000 Blackwell | RTX A5500 | A100-SXM4-80GB | H200 | RTX A6000 | A800 40GB | RTX 4500 Ada | GeForce RTX 3090 | L40S |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 0 | 0 | 0 | 212 | 217 | 138 | 153 | 0 | 48 | 48 | 96 | 0 | 0 | 0 |
| skywork-7b | 0 | 0 | 0 | 61 | 36 | 211 | 136 | 0 | 0 | 60 | 32 | 56 | 0 | 0 |
| olmo3-7b-think | 184 | 172 | 132 | 204 | 88 | 0 | 0 | 0 | 20 | 0 | 0 | 0 | 0 | 16 |
| dsr1-qwen3-8b | 137 | 275 | 130 | 59 | 32 | 20 | 29 | 0 | 16 | 72 | 48 | 0 | 38 | 8 |
| gptoss-120b-low | 448 | 64 | 128 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 592 | 192 | 144 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 315 | 160 | 144 | 0 | 0 | 0 | 0 | 206 | 103 | 0 | 0 | 0 | 0 | 0 |
| **total** | 1676 | 863 | 678 | 536 | 373 | 369 | 318 | 206 | 187 | 180 | 176 | 56 | 38 | 24 |

The 21 Oct run prints the chunk-2 table above with its RTX A5500 and A100-SXM4-80GB columns in the
other order (both total 416); no value changed.

- **No kept calibration record came from a group worker** (`-p<i>`, a vLLM server over 2–3 cards;
  §6.5). **Kept records of chunks 1–4 did:** 217 of chunk 1, 172 of chunk 2, 62 of chunk 3 and 87 of
  chunk 4, all of dsr1-qwen3-8b. All are tensor-parallel 2 except 29 of chunk 4, which are
  pipeline-parallel 3 (§6.5).
- **Who wrote the five promotions** (`sources.py` §3). Each writer only copied finished
  speculative lines and generated nothing. The producers counted above are the workers that wrote
  those lines.
  - group workers: `grn083-2161086-p0` at `accept-cal` (9,539 records) and `grn085-2161083-p2` at
    `accept-rec1` (6,768);
  - `notch366-16325540-g1` (A100 80GB PCIe) at `accept-rec2` (5,872);
  - `grn067-2163852-g0` (H200 NVL) at `accept-rec3` (5,792);
  - `grn074-2195504-g1` (RTX PRO 6000 Blackwell Max-Q) at `accept-rec4` (3,824). It took
    `promote.lock` at 00:47; a promote call from the runner at the same moment found the lock held
    and did nothing (`observations.md` l.359).
- **grn023's A800 40GB cards produced 136 kept calibration, 272 chunk-1, 330 chunk-2, 304 chunk-3
  and 176 chunk-4 records:**
  - calibration: early 12 Oct typos, 32 for qwen35-4b and 32 for olmo3-7b-think; `--add-keyed`
    typos, 72 for dsr1-qwen3-8b, the last at 13 Oct 16:24:04;
  - chunk 1: all early 12 Oct typos, the last at 13 Oct 08:55:08 (dsr1-qwen3-8b);
  - chunk 2: all early 12 Oct typos, the last at 13 Oct 08:43:18 (dsr1-qwen3-8b);
  - chunk 3: all early 12 Oct typos, the last at 13 Oct 06:19:02 (dsr1-qwen3-8b);
  - chunk 4: all early 12 Oct typos, the last at 13 Oct 12:03:20 (dsr1-qwen3-8b).

  All of them were written before the user's 13 Oct 16:26 order to leave grn023 to lab mates
  (`observations.md` l.93). They stay in the records and the labels.
- The per-worker list of producers, with first and last record times, is in `sources.py`'s output
  ("Producers per cell", one table per group).

## 3. Step A

Step A ran five times, each time right after Instruction 3's `accept`. The first four ran inside
`giants.py` on grn030: in `accept-cal` on 15 Oct, in `accept-rec1` and `accept-rec2` on 17 Oct, and in
`accept-rec3` on 18 Oct. The fifth, in `accept-rec4` on 21 Oct, ran in the same giants function,
`accept_and_request(1, chunk=4)`, called by `cpu_step.py` on granite2 (§6.7). It used the same
command as Instruction 4 §3 each time. In `data/fleet/logs/grn030-2063860-giants.log` (and
`granite2-nojob-giants.log` for `accept-rec4`), the first line of each block below is `giants.py`'s
own and the other two are what `variant-requests` printed (Response 3's `stepc_status.py` quotes the
same blocks).

At `accept-cal` (the next step started at 11:11:10):

```
[10-15 11:10:50] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (77040 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 77040 variant-phase requests
```

At `accept-rec1` (the next step started at 00:59:44):

```
[10-17 00:59:24] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (83808 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 83808 variant-phase requests
```

At `accept-rec2` (the next step started at 20:50:38):

```
[10-17 20:50:20] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (89680 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 89680 variant-phase requests
```

At `accept-rec3` (the next step started at 18:55:42):

```
[10-18 18:55:24] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (95472 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 95472 variant-phase requests
```

At `accept-rec4` (`granite2-nojob-giants.log` l.10–12; the step ended at l.13,
`[10-21 00:47:02] accept-rec4 done in 64s`, and no step followed):

```
[10-21 00:46:49] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (99296 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 99296 variant-phase requests
```

- **`data/requests/variant_phase.jsonl`:** 99,296 requests now, sha256
  `d0bddfe2ef96e6b4c0e057781a2b66b406a702407add83d8b47ea7f0ff7cfa17` (`checks.py`). After
  `accept-rec3` it held 95,472, sha256
  `99bbc3078a2aec37b9611634551e2c9e638674b6aa2b4b9f95d2b7c51467b2f3`; that file is kept in
  `data/fleet/before_accept_rec4_20261021/`, whose `SHA256SUMS` lists the same sha256. After
  `accept-rec1` it held 83,808, sha256
  `74d388a2f46ebf867835887f3116a80f15c4f637c97d3a611de006289d81816f`. After `accept-rec2` it held
  89,680; that file was overwritten by `accept-rec3` and its sha256 was never recorded (§6.4 rebuilds
  it by row count). On 15 Oct it held 77,040, sha256
  `1ccfcea95181b216086fa3591e9485f2bda4add8b37e115269c97bb795923eb8`.
- **What `accept-rec2`, `accept-rec3` and `accept-rec4` changed: they only added.**
  - The file without its recent LLM-family requests is 77,040 lines with exactly the 15 Oct sha256
    (`checks.py`, check 1).
  - Its recent LLM-family requests are 6,768 in chunk 1, 5,872 in chunk 2, 5,792 in chunk 3 and
    3,824 in chunk 4 (`checks.py`). The last three are the counts `accept-rec2`, `accept-rec3` and
    `accept-rec4` added (`observations.md` l.169, l.200, l.358).
  - The earlier LLM-family requests did not change either. At `accept-rec4`,
    `spec_variants.py --verify` found all 31,795 promoted records (calibration and chunks 1–4)
    matching the final requests (`observations.md` l.360; §6.2).
  - So no calibration, chunk 1–3 request, and no typo or pool request, changed.
- **`data/derived/variants.parquet`:** Step A read the selected rewrites from this file, which
  `accept-rec4`'s `accept` wrote (`granite2-nojob-giants.log` l.2–9, 00:46:08–00:46:49). Its sha256
  is now `5e2385f44b02e77b51bddee1eda3c016b798cb33a21076755a797413fa026327` (`checks.py`; the same
  as `response_3/variants.parquet` in `collect.py 3`'s list of 21 Oct). After `accept-rec3` it was
  `ee9c0819cb98425cfa44bc30bd9fe2d50a0666a1a3fc4ecf5b77da277b007ee9` (that file is kept in
  `data/fleet/before_accept_rec4_20261021/`, listed in its `SHA256SUMS`), after `accept-rec1`
  `03926ff212ec46e54f9af2c3cba3d8cf2b864720db5e7b4297974b062011755c`, and on 15 Oct
  `86f33131c3c7ad1ebd2f004d94662676645656f04128dde4b5a53b6725334865`. It holds no selected rewrite
  of an LLM family for `hmmt-nov-2025:27` (Response 3's `gm1_calibration.py` §7.4.5; §6.7).
- **`data/derived/graded_base.parquet`:** rewritten by Step A at `accept-rec4`. It is
  byte-identical to the 15 Oct file and to the copy in `response_4/` (sha256 `98fd9aed…`:
  `collect.py 4`'s list of 21 Oct; the 18 Oct file in `data/fleet/before_accept_rec4_20261021/` has
  the same sha256 in its `SHA256SUMS`).
- **Base records.** Step C's `collect.py 4` re-merged `data/records/base/*.jsonl` on 21 Oct, after
  Step A read them (00:46:49). On 18 Oct the re-merged files were byte-identical to Response 2 §7's
  list (`sha256sum -c` of all 7 files, 18 Oct 19:21–19:22); this update ran no `sha256sum -c` on
  them. What Step A read is shown by its output: the `graded_base.parquet` it wrote at `accept-rec4`
  is byte-identical to the 15 Oct file (bullet above).

Requests per cell and group (`checks.py`, check 1):

| `model_key` | calibration | recent chunk 1 | recent chunk 2 | recent chunk 3 | recent chunk 4 | recent chunks 5–6 | pool | total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,976 | 1,420 | 1,164 | 1,200 | 912 | 640 | 7,568 | 14,880 |
| skywork-7b | 1,636 | 1,016 | 1,096 | 1,036 | 592 | 432 | 6,992 | 12,800 |
| olmo3-7b-think | 1,868 | 1,276 | 1,132 | 1,088 | 816 | 544 | 7,376 | 14,100 |
| dsr1-qwen3-8b | 1,976 | 1,384 | 1,148 | 1,088 | 864 | 608 | 7,392 | 14,460 |
| gptoss-120b-low | 1,616 | 1,152 | 1,164 | 1,060 | 640 | 528 | 6,992 | 13,152 |
| gptoss-120b-medium | 1,976 | 1,420 | 1,180 | 1,216 | 928 | 656 | 7,488 | 14,864 |
| gptoss-120b-high | 1,976 | 1,420 | 1,180 | 1,216 | 928 | 688 | 7,632 | 15,040 |
| **all** | **13,024** | **9,088** | **8,064** | **7,904** | **5,680** | **4,096** | **51,440** | **99,296** |

By family:

- **Calibration:** rephrase 2,740, rename 2,296, domain 1,992, distract 2,524 and typos 3,472.
- **Recent chunk 1:** rephrase 1,932, rename 1,448, domain 1,584, distract 1,804 and typos 2,320.
- **Recent chunk 2:** rephrase 1,720, rename 1,256, domain 1,092, distract 1,804 and typos 2,192.
- **Recent chunk 3:** rephrase 1,688, rename 1,508, domain 952, distract 1,644 and typos 2,112.
- **Recent chunk 4:** rephrase 1,028, rename 824, domain 804, distract 1,168 and typos 1,856.
- **Recent chunks 5–6 and pool:** typos only (4,096 and 51,440).

The requests cover 33 calibration problems (217 pairs), 23 chunk-1 problems (145 pairs), 21 chunk-2
problems (137 pairs), 21 chunk-3 problems (132 pairs), 21 chunk-4 problems (116 pairs), 43 problems
of chunks 5–6 (256 pairs) and 487 pool problems (3,215 pairs) (`checks.py`).

**Requests the grading change of 14 Oct added: 0.** `code/grading_change.py` grades the base
records with `pipeline.grade` twice. It swaps only the answer extractor, comparing the
equation-box reading of M3 Amendment 2 with the earlier one. It then counts the final file's
requests on pairs whose eligibility differs. Re-run on the 99,296-request file on 21 Oct (output
written by 01:06:05), it printed the same as on 15, 17 and 18 Oct:

```
eligible pairs (keyed, solved at least once): new grader 4218, old grader 4218
pairs eligible only under the new grader: 0; only under the old: 0
requests in variant_phase.jsonl on pairs the change added: 0
requests the change removed (pairs eligible only under the old grader): 0
```

The early files agree. When the change was pulled (13 Oct 21:38), rebuilding with it added 0
requests to the early typos (67,488 unchanged) and gave a byte-identical speculative file
(`observations.md` l.97).

## 4. Step B

**The runner.** It is the fleet (`fleet.py` + `runner.py`, Response 1 §7) on
`data/requests/variant_phase.jsonl`. The cells, settings and sampling are those of Instruction 2,
and `max_tokens` is as in §2. The labelled records reached `data/records/variants/` by these routes
(`sources.py` §1). A real-phase record counts under the last accept step whose Step A had started
when its request was sent.

Calibration:

| `model_key` | requests | early typos, 12 Oct file | early typos, 13 Oct `--add-keyed` | promoted from `variants_spec` | real phase after `accept-cal` | after `accept-rec1` | after `accept-rec2` | after `accept-rec3` | after `accept-rec4` | missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,976 | 256 | 272 | 1,448 | 0 | 0 | 0 | 0 | 0 | 0 |
| skywork-7b | 1,636 | 224 | 208 | 1,204 | 0 | 0 | 0 | 0 | 0 | 0 |
| olmo3-7b-think | 1,868 | 240 | 256 | 1,372 | 0 | 0 | 0 | 0 | 0 | 0 |
| dsr1-qwen3-8b | 1,976 | 256 | 272 | 1,435 | 13 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-low | 1,616 | 208 | 224 | 1,184 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 1,976 | 256 | 272 | 1,448 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 1,976 | 256 | 272 | 1,448 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **13,024** | **1,696** | **1,776** | **9,539** | **13** | **0** | **0** | **0** | **0** | **0** |

The 13 real-phase records are the dsr1-qwen3-8b requests that were in flight at the 15 Oct 11:11
boundary (§6.4).

Recent chunk 1:

| `model_key` | requests | early typos, 12 Oct file | early typos, 13 Oct `--add-keyed` | promoted from `variants_spec` | real phase after `accept-cal` | after `accept-rec1` | after `accept-rec2` | after `accept-rec3` | after `accept-rec4` | missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,420 | 368 | 0 | 1,052 | 0 | 0 | 0 | 0 | 0 | 0 |
| skywork-7b | 1,016 | 256 | 0 | 760 | 0 | 0 | 0 | 0 | 0 | 0 |
| olmo3-7b-think | 1,276 | 336 | 0 | 940 | 0 | 0 | 0 | 0 | 0 | 0 |
| dsr1-qwen3-8b | 1,384 | 352 | 0 | 1,032 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-low | 1,152 | 272 | 0 | 880 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 1,420 | 368 | 0 | 1,052 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 1,420 | 368 | 0 | 1,052 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **9,088** | **2,320** | **0** | **6,768** | **0** | **0** | **0** | **0** | **0** | **0** |

Recent chunk 2:

| `model_key` | requests | early typos, 12 Oct file | early typos, 13 Oct `--add-keyed` | promoted from `variants_spec` | real phase after `accept-cal` | after `accept-rec1` | after `accept-rec2` | after `accept-rec3` | after `accept-rec4` | missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,164 | 320 | 0 | 844 | 0 | 0 | 0 | 0 | 0 | 0 |
| skywork-7b | 1,096 | 288 | 0 | 808 | 0 | 0 | 0 | 0 | 0 | 0 |
| olmo3-7b-think | 1,132 | 288 | 0 | 844 | 0 | 0 | 0 | 0 | 0 | 0 |
| dsr1-qwen3-8b | 1,148 | 304 | 0 | 844 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-low | 1,164 | 320 | 0 | 844 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 1,180 | 336 | 0 | 844 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 1,180 | 336 | 0 | 844 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **8,064** | **2,192** | **0** | **5,872** | **0** | **0** | **0** | **0** | **0** | **0** |

Recent chunk 3:

| `model_key` | requests | early typos, 12 Oct file | early typos, 13 Oct `--add-keyed` | promoted from `variants_spec` | real phase after `accept-cal` | after `accept-rec1` | after `accept-rec2` | after `accept-rec3` | after `accept-rec4` | missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,200 | 320 | 0 | 880 | 0 | 0 | 0 | 0 | 0 | 0 |
| skywork-7b | 1,036 | 256 | 0 | 780 | 0 | 0 | 0 | 0 | 0 | 0 |
| olmo3-7b-think | 1,088 | 288 | 0 | 800 | 0 | 0 | 0 | 0 | 0 | 0 |
| dsr1-qwen3-8b | 1,088 | 288 | 0 | 800 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-low | 1,060 | 288 | 0 | 772 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 1,216 | 336 | 0 | 880 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 1,216 | 336 | 0 | 880 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **7,904** | **2,112** | **0** | **5,792** | **0** | **0** | **0** | **0** | **0** | **0** |

Recent chunk 4:

| `model_key` | requests | early typos, 12 Oct file | early typos, 13 Oct `--add-keyed` | promoted from `variants_spec` | real phase after `accept-cal` | after `accept-rec1` | after `accept-rec2` | after `accept-rec3` | after `accept-rec4` | missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 912 | 320 | 0 | 592 | 0 | 0 | 0 | 0 | 0 | 0 |
| skywork-7b | 592 | 176 | 0 | 416 | 0 | 0 | 0 | 0 | 0 | 0 |
| olmo3-7b-think | 816 | 224 | 0 | 592 | 0 | 0 | 0 | 0 | 0 | 0 |
| dsr1-qwen3-8b | 864 | 272 | 0 | 592 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-low | 640 | 192 | 0 | 448 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-medium | 928 | 336 | 0 | 592 | 0 | 0 | 0 | 0 | 0 | 0 |
| gptoss-120b-high | 928 | 336 | 0 | 592 | 0 | 0 | 0 | 0 | 0 | 0 |
| **total** | **5,680** | **1,856** | **0** | **3,824** | **0** | **0** | **0** | **0** | **0** | **0** |

**Chunks 1–4 needed no new sampling.** Every one of their LLM-family requests (chunk 1: 6,768,
chunk 2: 5,872, chunk 3: 5,792, chunk 4: 3,824) had a finished speculative record when its accept
step wrote the file, and all were promoted (§6.2). Their typo requests were recorded on 12–13 Oct
from the early file (§6.1). From `accept-rec3`'s promotion to `accept-rec4`'s, the real-phase part
lines grew only by the 3,824 promoted copies (86,895 lines with 27,971 promoted copies on 18 Oct;
90,719 with 31,795 on 21 Oct), and the speculative part lines stayed at 58,764 (`redraws.py`).

**Variant summary, as printed.** Step C ran
`python scripts/pipeline.py summary --records "data/records/variants/*.jsonl" --out data/derived/variant_summary.csv`
through `Response_for_experiments/response_1/code/collect.py 4` on 21 Oct at 00:49–00:51. It covers
every group recorded, labelled or not:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| variants | dsr1-qwen3-8b | 12694 | 0 | 0.979 | 0.015 | 12694 | 0.885 | 36327.825 |
| variants | gptoss-120b-high | 8624 | 0 | 0.978 | 0.010 | 8624 | 0.954 | 12903.801 |
| variants | gptoss-120b-low | 13152 | 0 | 0.975 | 0.000 | 13152 | 0.780 | 1507.720 |
| variants | gptoss-120b-medium | 14864 | 0 | 0.974 | 0.000 | 14864 | 0.879 | 3925.317 |
| variants | olmo3-7b-think | 13703 | 0 | 0.978 | 0.010 | 13703 | 0.839 | 14425.400 |
| variants | qwen35-4b | 14880 | 0 | 0.972 | 0.021 | 14880 | 0.926 | 27853.589 |
| variants | skywork-7b | 12800 | 0 | 0.977 | 0.012 | 12800 | 0.831 | 10781.621 |

(`collect.py` echoes this table twice, once live and once in its report. It is pasted once here. Its
printout is `data/response_runs/20261021/collect4_rec4.out`, kept on the runner's machine.)

**Checks (Instruction 4 §4)**, from `code/checks.py` (run 21 Oct 01:04:32–01:05:45). The record
files that script read have the sha256s in §8, so the checks describe exactly the snapshot Step C
labelled.

1. **Every request has an error-free record. This holds on calibration and on every recent chunk;
   pool falls short.**

   | group | requests | with an error-free record | missing |
   | --- | ---: | ---: | ---: |
   | calibration | 13,024 | 13,024 | 0 |
   | recent chunk 1 | 9,088 | 9,088 | 0 |
   | recent chunk 2 | 8,064 | 8,064 | 0 |
   | recent chunk 3 | 7,904 | 7,904 | 0 |
   | recent chunk 4 | 5,680 | 5,680 | 0 |
   | recent chunks 5–6 (typos only) | 4,096 | 4,096 | 0 |
   | pool | 51,440 | 42,861 | 8,579 |

   Every group except pool is complete in each of the 7 cells. Pool is short in olmo3-7b-think (397),
   dsr1-qwen3-8b (1,766) and gptoss-120b-high (6,416), because its units are skipped (§6.3).

   The instruction's form of the check (`completions` against requests, all groups):

   | `model_key` | requests (all groups) | completions (`variant_summary.csv`) | requests − completions |
   | --- | ---: | ---: | ---: |
   | qwen35-4b | 14880 | 14880 | 0 |
   | skywork-7b | 12800 | 12800 | 0 |
   | olmo3-7b-think | 14100 | 13703 | 397 |
   | dsr1-qwen3-8b | 14460 | 12694 | 1766 |
   | gptoss-120b-low | 13152 | 13152 | 0 |
   | gptoss-120b-medium | 14864 | 14864 | 0 |
   | gptoss-120b-high | 15040 | 8624 | 6416 |

   - **The shortfall is pool only:** olmo3-7b-think 397, dsr1-qwen3-8b 1,766 and gptoss-120b-high
     6,416. These are units the fleet stopped claiming when the pool was skipped (`fleet.py`:
     `SKIPPED = {("variants", 2)}`; §6.3).
   - **No shortfall in any other group or cell.** No request has only error records, no request has
     two error-free records, no record is extra, and no kept record's request fields differ from
     its request.
   - **The only 2 error lines** are pool typos of gptoss-120b-medium:
     `variants|gptoss-120b-medium|olympiadbench-en:2351|typos|t0|1` and `|2`. Both are
     `ServerDisconnectedError('Server disconnected')` at 13 Oct 15:07:36, each followed by an
     error-free retry at 15:12:38. `pipeline.py` keeps the error-free line.
   - **`graded_variant_phase.parquet` has 90,717 rows,** one per request with an error-free record.

2. **Truncation on rewrites against Instruction 2 (the largest rise over base on the same pairs is
   +3.31 points, olmo3-7b-think in chunk 4).**
   - **Calibration (unchanged):** rewrite truncation is within −0.62 to +0.39 points of base
     truncation on the same pairs. dsr1-qwen3-8b is the highest, at 3.80% against 3.41%, and
     gptoss-120b-high goes from 0 of 264 to 7 of 1,976 (6 typos, 1 distract).
   - **Recent chunk 1 (unchanged):** within −2.68 to +1.53 points. The largest rise is qwen35-4b,
     at 4.79% (68 of 1,420) against 3.26% (6 of 184) on base. Next is olmo3-7b-think, at 2.12%
     against 1.19%.
   - **Recent chunk 2 (unchanged):** within −2.81 to +1.09 points. The only rise is skywork-7b, at
     1.09% (12 of 1,096) against 0 of 144 on base. The highest per-cell family rate is
     gptoss-120b-high's typos, at 5.65% (19 of 336).
   - **Recent chunk 3 (unchanged):** within −2.65 to +0.64 points. The largest rise is dsr1-qwen3-8b,
     at 0.64% (7 of 1,088) against 0 of 144. Next is olmo3-7b-think, at 0.55% against 0.
   - **Recent chunk 4:** within −5.66 to +3.31 points. The only rise is olmo3-7b-think, at 3.31% (27
     of 816) against 0 of 112 on base; its LLM-family rewrites alone are at 3.21% (19 of 592). The
     highest per-cell family rate is olmo3-7b-think's rephrase, at 4.37% (7 of 160).

   `truncated` = `finish_reason` `length`. "Same pairs" = the group's problems the cell has variant
   records on. The calibration table's last column covers all variant records (all groups); the
   recent tables' last column is the chunk's LLM-family rewrites only.

   Calibration:

   | `model_key` | base, all (Response 2) | base, calibration | base, calibration, same pairs | rewrites, calibration | rewrites − base, same pairs (points) | rewrites, all records |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 0.0314 | 0.0278 (8/288) | 0.0303 (8/264) | 0.0278 (55/1976) | −0.25 | 0.0211 (314/14880) |
   | skywork-7b | 0.0180 | 0.0069 (2/288) | 0.0046 (1/216) | 0.0073 (12/1636) | +0.27 | 0.0116 (149/12800) |
   | olmo3-7b-think | 0.0087 | 0.0139 (4/288) | 0.0121 (3/248) | 0.0059 (11/1868) | −0.62 | 0.0097 (133/13703) |
   | dsr1-qwen3-8b | 0.0221 | 0.0312 (9/288) | 0.0341 (9/264) | 0.0380 (75/1976) | +0.39 | 0.0151 (192/12694) |
   | gptoss-120b-low | 0.0000 | 0.0000 (0/288) | 0.0000 (0/216) | 0.0000 (0/1616) | +0.00 | 0.0000 (0/13152) |
   | gptoss-120b-medium | 0.0000 | 0.0000 (0/288) | 0.0000 (0/264) | 0.0000 (0/1976) | +0.00 | 0.0000 (0/14864) |
   | gptoss-120b-high | 0.0260 | 0.0000 (0/288) | 0.0000 (0/264) | 0.0035 (7/1976) | +0.35 | 0.0097 (84/8624) |

   Recent chunk 1:

   | `model_key` | base, all (Response 2) | base, recent chunk 1 | base, chunk 1, same pairs | rewrites, chunk 1 | rewrites − base, same pairs (points) | rewrites, chunk 1, LLM families only |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 0.0314 | 0.0312 (6/192) | 0.0326 (6/184) | 0.0479 (68/1420) | +1.53 | 0.0447 (47/1052) |
   | skywork-7b | 0.0180 | 0.0417 (8/192) | 0.0078 (1/128) | 0.0069 (7/1016) | −0.09 | 0.0039 (3/760) |
   | olmo3-7b-think | 0.0087 | 0.0104 (2/192) | 0.0119 (2/168) | 0.0212 (27/1276) | +0.93 | 0.0245 (23/940) |
   | dsr1-qwen3-8b | 0.0221 | 0.0417 (8/192) | 0.0398 (7/176) | 0.0130 (18/1384) | −2.68 | 0.0048 (5/1032) |
   | gptoss-120b-low | 0.0000 | 0.0000 (0/192) | 0.0000 (0/136) | 0.0000 (0/1152) | +0.00 | 0.0000 (0/880) |
   | gptoss-120b-medium | 0.0000 | 0.0000 (0/192) | 0.0000 (0/184) | 0.0000 (0/1420) | +0.00 | 0.0000 (0/1052) |
   | gptoss-120b-high | 0.0260 | 0.0365 (7/192) | 0.0054 (1/184) | 0.0021 (3/1420) | −0.33 | 0.0019 (2/1052) |

   Recent chunk 2:

   | `model_key` | base, all (Response 2) | base, recent chunk 2 | base, chunk 2, same pairs | rewrites, chunk 2 | rewrites − base, same pairs (points) | rewrites, chunk 2, LLM families only |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 0.0314 | 0.0217 (4/184) | 0.0125 (2/160) | 0.0103 (12/1164) | −0.22 | 0.0059 (5/844) |
   | skywork-7b | 0.0180 | 0.0000 (0/184) | 0.0000 (0/144) | 0.0109 (12/1096) | +1.09 | 0.0087 (7/808) |
   | olmo3-7b-think | 0.0087 | 0.0272 (5/184) | 0.0278 (4/144) | 0.0071 (8/1132) | −2.07 | 0.0083 (7/844) |
   | dsr1-qwen3-8b | 0.0221 | 0.0598 (11/184) | 0.0395 (6/152) | 0.0113 (13/1148) | −2.81 | 0.0047 (4/844) |
   | gptoss-120b-low | 0.0000 | 0.0000 (0/184) | 0.0000 (0/160) | 0.0000 (0/1164) | +0.00 | 0.0000 (0/844) |
   | gptoss-120b-medium | 0.0000 | 0.0000 (0/184) | 0.0000 (0/168) | 0.0000 (0/1180) | +0.00 | 0.0000 (0/844) |
   | gptoss-120b-high | 0.0260 | 0.0435 (8/184) | 0.0476 (8/168) | 0.0203 (24/1180) | −2.73 | 0.0059 (5/844) |

   Recent chunk 3:

   | `model_key` | base, all (Response 2) | base, recent chunk 3 | base, chunk 3, same pairs | rewrites, chunk 3 | rewrites − base, same pairs (points) | rewrites, chunk 3, LLM families only |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 0.0314 | 0.0469 (9/192) | 0.0312 (5/160) | 0.0117 (14/1200) | −1.96 | 0.0045 (4/880) |
   | skywork-7b | 0.0180 | 0.0312 (6/192) | 0.0391 (5/128) | 0.0125 (13/1036) | −2.65 | 0.0128 (10/780) |
   | olmo3-7b-think | 0.0087 | 0.0000 (0/192) | 0.0000 (0/144) | 0.0055 (6/1088) | +0.55 | 0.0063 (5/800) |
   | dsr1-qwen3-8b | 0.0221 | 0.0000 (0/192) | 0.0000 (0/144) | 0.0064 (7/1088) | +0.64 | 0.0037 (3/800) |
   | gptoss-120b-low | 0.0000 | 0.0000 (0/192) | 0.0000 (0/144) | 0.0000 (0/1060) | +0.00 | 0.0000 (0/772) |
   | gptoss-120b-medium | 0.0000 | 0.0000 (0/192) | 0.0000 (0/168) | 0.0000 (0/1216) | +0.00 | 0.0000 (0/880) |
   | gptoss-120b-high | 0.0260 | 0.0521 (10/192) | 0.0000 (0/168) | 0.0008 (1/1216) | +0.08 | 0.0000 (0/880) |

   Recent chunk 4:

   | `model_key` | base, all (Response 2) | base, recent chunk 4 | base, chunk 4, same pairs | rewrites, chunk 4 | rewrites − base, same pairs (points) | rewrites, chunk 4, LLM families only |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 0.0314 | 0.0598 (11/184) | 0.0500 (8/160) | 0.0186 (17/912) | −3.14 | 0.0068 (4/592) |
   | skywork-7b | 0.0180 | 0.0543 (10/184) | 0.0227 (2/88) | 0.0084 (5/592) | −1.43 | 0.0072 (3/416) |
   | olmo3-7b-think | 0.0087 | 0.0217 (4/184) | 0.0000 (0/112) | 0.0331 (27/816) | +3.31 | 0.0321 (19/592) |
   | dsr1-qwen3-8b | 0.0221 | 0.1196 (22/184) | 0.0809 (11/136) | 0.0243 (21/864) | −5.66 | 0.0186 (11/592) |
   | gptoss-120b-low | 0.0000 | 0.0000 (0/184) | 0.0000 (0/96) | 0.0000 (0/640) | +0.00 | 0.0000 (0/448) |
   | gptoss-120b-medium | 0.0000 | 0.0000 (0/184) | 0.0000 (0/168) | 0.0000 (0/928) | +0.00 | 0.0000 (0/592) |
   | gptoss-120b-high | 0.0260 | 0.0598 (11/184) | 0.0238 (4/168) | 0.0086 (8/928) | −1.52 | 0.0017 (1/592) |

   - **Base calibration has 36 problems, 3 of them unkeyed.** The "base, calibration" column
     includes those 3; `labels.parquet` does not. **Base recent chunks 1, 2, 3 and 4 have 24, 23, 24
     and 23 problems, all keyed.**
   - **Base truncation recomputed** from `graded_base.parquet` equals Response 2's
     `base_summary.csv` in every cell.
   - **Rewrites by family** (all cells):

     | family | calibration | recent chunk 1 | recent chunk 2 | recent chunk 3 | recent chunk 4 |
     | --- | ---: | ---: | ---: | ---: | ---: |
     | rephrase | 0.0113 (31/2740) | 0.0145 (28/1932) | 0.0047 (8/1720) | 0.0018 (3/1688) | 0.0126 (13/1028) |
     | rename | 0.0148 (34/2296) | 0.0104 (15/1448) | 0.0024 (3/1256) | 0.0046 (7/1508) | 0.0109 (9/824) |
     | domain | 0.0085 (17/1992) | 0.0133 (21/1584) | 0.0064 (7/1092) | 0.0032 (3/952) | 0.0087 (7/804) |
     | distract | 0.0103 (26/2524) | 0.0089 (16/1804) | 0.0055 (10/1804) | 0.0055 (9/1644) | 0.0077 (9/1168) |
     | typos | 0.0150 (52/3472) | 0.0185 (43/2320) | 0.0187 (41/2192) | 0.0090 (19/2112) | 0.0216 (40/1856) |

     The per-cell split is in `checks.py`'s output.

## 5. Step C

`Response_for_experiments/response_1/code/collect.py 4` merged the per-worker parts into
`data/records/variants/<model_key>.jsonl` (and re-merged base; §3).
It then ran the two commands of Instruction 4 §3, Step C:

```bash
python scripts/pipeline.py labels \
    --base-records "data/records/base/*.jsonl" \
    --variant-records "data/records/variants/*.jsonl"
python scripts/pipeline.py summary --records "data/records/variants/*.jsonl" --out data/derived/variant_summary.csv
```

It ran four times: on 15 Oct at 12:01–12:02, on 17 Oct at 01:01–01:03 after `accept-rec1`, on
18 Oct at 18:57–18:59 after `accept-rec3`, and on 21 Oct at 00:49–00:51 after `accept-rec4`.
`labels.parquet`, `graded_variant_phase.parquet`, `variant_summary.csv` and `sha256.md` in
`response_4/` are from the fourth run.

**The `labels` table, as printed** (21 Oct, `collect4_rec4.out`):

| model_key | pairs | labelled | robust | spurious |
| --- | --- | --- | --- | --- |
| dsr1-qwen3-8b | 669 | 503 | 48 | 26 |
| gptoss-120b-high | 669 | 238 | 74 | 12 |
| gptoss-120b-low | 669 | 564 | 38 | 25 |
| gptoss-120b-medium | 669 | 628 | 53 | 21 |
| olmo3-7b-think | 669 | 573 | 48 | 21 |
| qwen35-4b | 669 | 629 | 68 | 12 |
| skywork-7b | 669 | 552 | 38 | 20 |

(`collect.py` echoes this table twice too. On 15, 17 and 18 Oct it printed the same `pairs` and
`labelled` columns. Its robust and spurious counts were then those of calibration (15 Oct), of
calibration and chunk 1 (17 Oct: 164 robust, 88 spurious in all), and of calibration and chunks 1–3
(18 Oct: 322 robust, 124 spurious).)

**How to read it.**

- **`labelled` here is not a label count.** `pipeline.py`'s `cmd_labels` counts `max_drop` not
  null, which means at least one variant family. A label (`label_official_cuts`: True = robust,
  False = spurious) needs at least `MIN_FAMILIES` = 3 families.
- **The column takes in recent chunks 5–6 and pool.** Their pairs have only the typos family. For
  example, qwen35-4b's 629 = 33 calibration + 23 chunk 1 + 20 chunk 2 + 20 chunk 3 + 20 chunk 4 +
  40 chunks 5–6 + 473 pool. The column did not change with `accept-rec1` … `accept-rec4`, because
  those chunks' pairs already had the typos family.
- **`robust` and `spurious` are calibration and recent chunks 1–4 only.** No pair of chunks 5–6 or
  pool has 3 families.
- `labels.parquet` has 4,683 rows (669 × 7), every split included. Split them with its `split`
  column, and recent by chunk with `giants.py`'s `chunk_of` (`code/chunks.py`).

The printed table broken down by group (`checks.py`). Each group cell reads pairs / ≥ 1 family /
≥ 3 families / robust / spurious:

| `model_key` | pairs | labelled (printed) | calibration | recent chunk 1 | recent chunk 2 | recent chunk 3 | recent chunk 4 | recent chunks 5–6 | pool |
| --- | ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| qwen35-4b | 669 | 629 | 33 / 33 / 28 / 16 / 6 | 24 / 23 / 22 / 16 / 3 | 23 / 20 / 17 / 14 / 2 | 24 / 20 / 17 / 11 / 1 | 23 / 20 / 12 / 11 / 0 | 47 / 40 / 0 / 0 / 0 | 495 / 473 / 0 / 0 / 0 |
| skywork-7b | 669 | 552 | 33 / 27 / 23 / 10 / 9 | 24 / 16 / 15 / 6 / 3 | 23 / 18 / 16 / 12 / 2 | 24 / 16 / 15 / 9 / 3 | 23 / 11 / 9 / 1 / 3 | 47 / 27 / 0 / 0 / 0 | 495 / 437 / 0 / 0 / 0 |
| olmo3-7b-think | 669 | 573 | 33 / 31 / 26 / 13 / 5 | 24 / 21 / 20 / 8 / 8 | 23 / 18 / 17 / 14 / 1 | 24 / 18 / 15 / 9 / 3 | 23 / 14 / 12 / 4 / 4 | 47 / 34 / 0 / 0 / 0 | 495 / 437 / 0 / 0 / 0 |
| dsr1-qwen3-8b | 669 | 503 | 33 / 33 / 28 / 9 / 11 | 24 / 22 / 21 / 9 / 7 | 23 / 19 / 17 / 11 / 5 | 24 / 18 / 15 / 10 / 1 | 23 / 17 / 12 / 9 / 2 | 47 / 38 / 0 / 0 / 0 | 495 / 356 / 0 / 0 / 0 |
| gptoss-120b-low | 669 | 564 | 33 / 27 / 23 / 9 / 10 | 24 / 17 / 17 / 4 / 6 | 23 / 20 / 17 / 11 / 3 | 24 / 18 / 15 / 9 / 4 | 23 / 12 / 9 / 5 / 2 | 47 / 33 / 0 / 0 / 0 | 495 / 437 / 0 / 0 / 0 |
| gptoss-120b-medium | 669 | 628 | 33 / 33 / 28 / 18 / 7 | 24 / 23 / 22 / 8 / 6 | 23 / 21 / 17 / 11 / 3 | 24 / 21 / 17 / 10 / 3 | 23 / 21 / 12 / 6 / 2 | 47 / 41 / 0 / 0 / 0 | 495 / 468 / 0 / 0 / 0 |
| gptoss-120b-high | 669 | 238 | 33 / 33 / 28 / 22 / 3 | 24 / 23 / 22 / 16 / 4 | 23 / 21 / 17 / 13 / 3 | 24 / 21 / 17 / 14 / 2 | 23 / 21 / 12 / 9 / 0 | 47 / 43 / 0 / 0 / 0 | 495 / 76 / 0 / 0 / 0 |

The 3,794 rows outside calibration and chunks 1–4 have 0 rows with ≥ 3 families, so 0 robust and 0
spurious (`checks.py`).

**Calibration only** (`label_official_cuts`: robust ≤ 0.10, spurious ≥ 0.25; `checks.py`):

| `model_key` | pairs | ≥ 1 family (counted as `labelled`) | ≥ 3 families | robust | spurious | in between | ≥ 3 families, `max_drop` null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 33 | 33 | 28 | 16 | 6 | 6 | 0 |
| skywork-7b | 33 | 27 | 23 | 10 | 9 | 4 | 0 |
| olmo3-7b-think | 33 | 31 | 26 | 13 | 5 | 8 | 0 |
| dsr1-qwen3-8b | 33 | 33 | 28 | 9 | 11 | 8 | 0 |
| gptoss-120b-low | 33 | 27 | 23 | 9 | 10 | 4 | 0 |
| gptoss-120b-medium | 33 | 33 | 28 | 18 | 7 | 3 | 0 |
| gptoss-120b-high | 33 | 33 | 28 | 22 | 3 | 3 | 0 |
| **all cells** | **231** | **217** | **184** | **97** | **51** | **36** | **0** |

**Recent chunk 1 only** (same rule; `checks.py`):

| `model_key` | pairs | ≥ 1 family (counted as `labelled`) | ≥ 3 families | robust | spurious | in between | ≥ 3 families, `max_drop` null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 24 | 23 | 22 | 16 | 3 | 3 | 0 |
| skywork-7b | 24 | 16 | 15 | 6 | 3 | 6 | 0 |
| olmo3-7b-think | 24 | 21 | 20 | 8 | 8 | 4 | 0 |
| dsr1-qwen3-8b | 24 | 22 | 21 | 9 | 7 | 5 | 0 |
| gptoss-120b-low | 24 | 17 | 17 | 4 | 6 | 7 | 0 |
| gptoss-120b-medium | 24 | 23 | 22 | 8 | 6 | 8 | 0 |
| gptoss-120b-high | 24 | 23 | 22 | 16 | 4 | 2 | 0 |
| **all cells** | **168** | **145** | **139** | **67** | **37** | **35** | **0** |

**Recent chunk 2 only** (same rule; `checks.py`):

| `model_key` | pairs | ≥ 1 family (counted as `labelled`) | ≥ 3 families | robust | spurious | in between | ≥ 3 families, `max_drop` null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 23 | 20 | 17 | 14 | 2 | 1 | 0 |
| skywork-7b | 23 | 18 | 16 | 12 | 2 | 2 | 0 |
| olmo3-7b-think | 23 | 18 | 17 | 14 | 1 | 2 | 0 |
| dsr1-qwen3-8b | 23 | 19 | 17 | 11 | 5 | 1 | 0 |
| gptoss-120b-low | 23 | 20 | 17 | 11 | 3 | 3 | 0 |
| gptoss-120b-medium | 23 | 21 | 17 | 11 | 3 | 3 | 0 |
| gptoss-120b-high | 23 | 21 | 17 | 13 | 3 | 1 | 0 |
| **all cells** | **161** | **137** | **118** | **86** | **19** | **13** | **0** |

**Recent chunk 3 only** (same rule; `checks.py`):

| `model_key` | pairs | ≥ 1 family (counted as `labelled`) | ≥ 3 families | robust | spurious | in between | ≥ 3 families, `max_drop` null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 24 | 20 | 17 | 11 | 1 | 5 | 0 |
| skywork-7b | 24 | 16 | 15 | 9 | 3 | 3 | 0 |
| olmo3-7b-think | 24 | 18 | 15 | 9 | 3 | 3 | 0 |
| dsr1-qwen3-8b | 24 | 18 | 15 | 10 | 1 | 4 | 0 |
| gptoss-120b-low | 24 | 18 | 15 | 9 | 4 | 2 | 0 |
| gptoss-120b-medium | 24 | 21 | 17 | 10 | 3 | 4 | 0 |
| gptoss-120b-high | 24 | 21 | 17 | 14 | 2 | 1 | 0 |
| **all cells** | **168** | **132** | **111** | **72** | **17** | **22** | **0** |

**Recent chunk 4 only** (same rule; `checks.py`):

| `model_key` | pairs | ≥ 1 family (counted as `labelled`) | ≥ 3 families | robust | spurious | in between | ≥ 3 families, `max_drop` null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 23 | 20 | 12 | 11 | 0 | 1 | 0 |
| skywork-7b | 23 | 11 | 9 | 1 | 3 | 5 | 0 |
| olmo3-7b-think | 23 | 14 | 12 | 4 | 4 | 4 | 0 |
| dsr1-qwen3-8b | 23 | 17 | 12 | 9 | 2 | 1 | 0 |
| gptoss-120b-low | 23 | 12 | 9 | 5 | 2 | 2 | 0 |
| gptoss-120b-medium | 23 | 21 | 12 | 6 | 2 | 4 | 0 |
| gptoss-120b-high | 23 | 21 | 12 | 9 | 0 | 3 | 0 |
| **all cells** | **161** | **116** | **78** | **45** | **13** | **20** | **0** |

**Calibration and recent chunks 1–4 together** (same rule; `checks.py`):

| `model_key` | pairs | ≥ 1 family (counted as `labelled`) | ≥ 3 families | robust | spurious | in between | ≥ 3 families, `max_drop` null |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 127 | 116 | 96 | 68 | 12 | 16 | 0 |
| skywork-7b | 127 | 88 | 78 | 38 | 20 | 20 | 0 |
| olmo3-7b-think | 127 | 102 | 90 | 48 | 21 | 21 | 0 |
| dsr1-qwen3-8b | 127 | 109 | 93 | 48 | 26 | 19 | 0 |
| gptoss-120b-low | 127 | 94 | 81 | 38 | 25 | 18 | 0 |
| gptoss-120b-medium | 127 | 119 | 96 | 53 | 21 | 22 | 0 |
| gptoss-120b-high | 127 | 119 | 96 | 74 | 12 | 10 | 0 |
| **all cells** | **889** | **747** | **630** | **367** | **137** | **126** | **0** |

Its robust and spurious columns equal the printed `labels` table's, cell by cell.

**`families_present` (§4.3)** (`checks.py`, check 3).
Calibration rows:

| `model_key` | rows | 0 | 1 (typos only) | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 33 | 0 | 5 | 0 | 1 | 6 | 21 |
| skywork-7b | 33 | 6 | 4 | 0 | 0 | 6 | 17 |
| olmo3-7b-think | 33 | 2 | 5 | 0 | 0 | 6 | 20 |
| dsr1-qwen3-8b | 33 | 0 | 5 | 0 | 1 | 6 | 21 |
| gptoss-120b-low | 33 | 6 | 4 | 0 | 1 | 6 | 16 |
| gptoss-120b-medium | 33 | 0 | 5 | 0 | 1 | 6 | 21 |
| gptoss-120b-high | 33 | 0 | 5 | 0 | 1 | 6 | 21 |
| **all cells** | **231** | **14** | **33** | **0** | **5** | **42** | **137** |

Recent chunk 1 rows:

| `model_key` | rows | 0 | 1 (typos only) | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 24 | 1 | 1 | 0 | 2 | 5 | 15 |
| skywork-7b | 24 | 8 | 1 | 0 | 1 | 4 | 10 |
| olmo3-7b-think | 24 | 3 | 1 | 0 | 2 | 5 | 13 |
| dsr1-qwen3-8b | 24 | 2 | 1 | 0 | 2 | 5 | 14 |
| gptoss-120b-low | 24 | 7 | 0 | 0 | 1 | 4 | 12 |
| gptoss-120b-medium | 24 | 1 | 1 | 0 | 2 | 5 | 15 |
| gptoss-120b-high | 24 | 1 | 1 | 0 | 2 | 5 | 15 |
| **all cells** | **168** | **23** | **6** | **0** | **12** | **33** | **94** |

Recent chunk 2 rows:

| `model_key` | rows | 0 | 1 (typos only) | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 23 | 3 | 3 | 0 | 1 | 9 | 7 |
| skywork-7b | 23 | 5 | 2 | 0 | 1 | 8 | 7 |
| olmo3-7b-think | 23 | 5 | 1 | 0 | 1 | 9 | 7 |
| dsr1-qwen3-8b | 23 | 4 | 2 | 0 | 1 | 9 | 7 |
| gptoss-120b-low | 23 | 3 | 3 | 0 | 1 | 9 | 7 |
| gptoss-120b-medium | 23 | 2 | 4 | 0 | 1 | 9 | 7 |
| gptoss-120b-high | 23 | 2 | 4 | 0 | 1 | 9 | 7 |
| **all cells** | **161** | **24** | **19** | **0** | **7** | **62** | **49** |

Recent chunk 3 rows:

| `model_key` | rows | 0 | 1 (typos only) | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 24 | 4 | 3 | 0 | 2 | 3 | 12 |
| skywork-7b | 24 | 8 | 1 | 0 | 2 | 2 | 11 |
| olmo3-7b-think | 24 | 6 | 3 | 0 | 2 | 2 | 11 |
| dsr1-qwen3-8b | 24 | 6 | 3 | 0 | 2 | 2 | 11 |
| gptoss-120b-low | 24 | 6 | 3 | 0 | 2 | 3 | 10 |
| gptoss-120b-medium | 24 | 3 | 4 | 0 | 2 | 3 | 12 |
| gptoss-120b-high | 24 | 3 | 4 | 0 | 2 | 3 | 12 |
| **all cells** | **168** | **36** | **21** | **0** | **14** | **18** | **79** |

Recent chunk 4 rows:

| `model_key` | rows | 0 | 1 (typos only) | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 23 | 3 | 8 | 0 | 1 | 3 | 8 |
| skywork-7b | 23 | 12 | 2 | 0 | 1 | 3 | 5 |
| olmo3-7b-think | 23 | 9 | 2 | 0 | 1 | 3 | 8 |
| dsr1-qwen3-8b | 23 | 6 | 5 | 0 | 1 | 3 | 8 |
| gptoss-120b-low | 23 | 11 | 3 | 0 | 0 | 3 | 6 |
| gptoss-120b-medium | 23 | 2 | 9 | 0 | 1 | 3 | 8 |
| gptoss-120b-high | 23 | 2 | 9 | 0 | 1 | 3 | 8 |
| **all cells** | **161** | **45** | **38** | **0** | **6** | **21** | **51** |

No row of any of the five groups has a single family other than typos. Of the rows with ≥ 3
families, all 5 are present in 137 of 184 calibration rows, 94 of 139 chunk-1 rows, 49 of 118
chunk-2 rows, 79 of 111 chunk-3 rows and 51 of 78 chunk-4 rows.

**Recent chunks 5–6 and pool** (`checks.py`, check 3, all label rows by group):

- **Typos only:** 256 rows of chunks 5–6 and 2,684 pool rows have `families_present` = 1.
- **No family:** 73 rows of chunks 5–6 and 781 pool rows.
  - The 73 and 250 of the 781 are pairs not solved at least once, which have no request.
  - The other 531 pool rows are solved pairs whose typo requests are among the 8,579 never run
    (§6.3). The 15 Oct version of this response called all 781 unsolved; that was wrong.

These rows lack the four LLM families because no such request exists, not because rewrites failed
verification: chunks 5–6's rewrites were never accepted (§6.8), and the pool's rewrites are deferred
and its units skipped (§6.3).

- **The rows with 0 families** (calibration 14, chunk 1 23, chunk 2 24, chunk 3 36, chunk 4 45) are pairs not
  solved at least once in Instruction 2 (`base_correct` = 0). Step A made no requests for them, and
  the request file holds 0 on these pairs:
  - calibration: skywork-7b 6, gptoss-120b-low 6, olmo3-7b-think 2;
  - chunk 1: skywork-7b 8, gptoss-120b-low 7, olmo3-7b-think 3, dsr1-qwen3-8b 2, and 1 each for
    qwen35-4b, gptoss-120b-medium and gptoss-120b-high;
  - chunk 2: skywork-7b 5, olmo3-7b-think 5, dsr1-qwen3-8b 4, qwen35-4b 3, gptoss-120b-low 3,
    gptoss-120b-medium 2 and gptoss-120b-high 2;
  - chunk 3: skywork-7b 8, olmo3-7b-think 6, dsr1-qwen3-8b 6, gptoss-120b-low 6, qwen35-4b 4,
    gptoss-120b-medium 3 and gptoss-120b-high 3;
  - chunk 4: skywork-7b 12, gptoss-120b-low 11, olmo3-7b-think 9, dsr1-qwen3-8b 6, qwen35-4b 3,
    gptoss-120b-medium 2 and gptoss-120b-high 2.

  Some problems have no request in any cell: 1 of the 24 chunk-1 problems, 2 of the 23 chunk-2
  problems and 3 of the 24 chunk-3 problems. The requests cover 23, 21 and 21 of them, and 21 of the
  23 chunk-4 problems (§3). All are keyed, so no cell solved the others at least once.
- **The rows with 1–4 families:**
  - calibration 80: 33 typos-only rows and 47 with 3 or 4 families;
  - chunk 1 51: 6 typos-only rows and 45 with 3 or 4 families;
  - chunk 2 88: 19 typos-only rows and 69 with 3 or 4 families;
  - chunk 3 53: 21 typos-only rows and 32 with 3 or 4 families;
  - chunk 4 65: 38 typos-only rows and 27 with 3 or 4 families.
- **Every missing family is a family with no selected rewrite** for that problem in
  `variants.parquet`. For every problem but one, no candidate of that family passed the checks and
  the panel. The exception is chunk 4's `hmmt-nov-2025:27`: its rewrites passed the checks
  (rephrase 5, rename 5, domain 1, distract 5) but were never judged, because `accept-rec4` left
  the problem out of its view (Response 3's `gm1_calibration.py` §7.4; §6.7). None is a sampling
  gap: "selected, no records" = 0 for every family in all five groups.
- **Every (pair, rewrite) request group has exactly 4 samples:** 3,256 in calibration, 2,272 in
  chunk 1, 2,016 in chunk 2, 1,976 in chunk 3 and 1,420 in chunk 4.

Missing families, counted per row:

| rows | rephrase | rename | domain | distract | typos |
| --- | ---: | ---: | ---: | ---: | ---: |
| calibration, typos-only rows (33) | 33 | 33 | 33 | 33 | 0 |
| calibration, rows with 3–4 families (47) | 0 | 35 | 5 | 12 | 0 |
| recent chunk 1, typos-only rows (6) | 6 | 6 | 6 | 6 | 0 |
| recent chunk 1, rows with 3–4 families (45) | 7 | 33 | 12 | 5 | 0 |
| recent chunk 2, typos-only rows (19) | 19 | 19 | 19 | 19 | 0 |
| recent chunk 2, rows with 3–4 families (69) | 7 | 35 | 34 | 0 | 0 |
| recent chunk 3, typos-only rows (21) | 21 | 21 | 21 | 21 | 0 |
| recent chunk 3, rows with 3–4 families (32) | 0 | 14 | 32 | 0 | 0 |
| recent chunk 4, typos-only rows (38) | 38 | 38 | 38 | 38 | 0 |
| recent chunk 4, rows with 3–4 families (27) | 7 | 20 | 6 | 0 | 0 |

The same by cell (rows with 1–4 families):

| `model_key` | group | rows with 1–4 | typos only | no rephrase | no rename | no domain | no distract | no typos |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | calibration | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| skywork-7b | calibration | 10 | 4 | 4 | 9 | 4 | 5 | 0 |
| olmo3-7b-think | calibration | 11 | 5 | 5 | 10 | 5 | 6 | 0 |
| dsr1-qwen3-8b | calibration | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| gptoss-120b-low | calibration | 11 | 4 | 4 | 9 | 5 | 6 | 0 |
| gptoss-120b-medium | calibration | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| gptoss-120b-high | calibration | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| qwen35-4b | recent chunk 1 | 8 | 1 | 2 | 6 | 3 | 2 | 0 |
| skywork-7b | recent chunk 1 | 6 | 1 | 2 | 5 | 2 | 1 | 0 |
| olmo3-7b-think | recent chunk 1 | 8 | 1 | 2 | 6 | 3 | 2 | 0 |
| dsr1-qwen3-8b | recent chunk 1 | 8 | 1 | 2 | 6 | 3 | 2 | 0 |
| gptoss-120b-low | recent chunk 1 | 5 | 0 | 1 | 4 | 1 | 0 | 0 |
| gptoss-120b-medium | recent chunk 1 | 8 | 1 | 2 | 6 | 3 | 2 | 0 |
| gptoss-120b-high | recent chunk 1 | 8 | 1 | 2 | 6 | 3 | 2 | 0 |
| qwen35-4b | recent chunk 2 | 13 | 3 | 4 | 8 | 8 | 3 | 0 |
| skywork-7b | recent chunk 2 | 11 | 2 | 3 | 7 | 6 | 2 | 0 |
| olmo3-7b-think | recent chunk 2 | 11 | 1 | 2 | 6 | 6 | 1 | 0 |
| dsr1-qwen3-8b | recent chunk 2 | 12 | 2 | 3 | 7 | 7 | 2 | 0 |
| gptoss-120b-low | recent chunk 2 | 13 | 3 | 4 | 8 | 8 | 3 | 0 |
| gptoss-120b-medium | recent chunk 2 | 14 | 4 | 5 | 9 | 9 | 4 | 0 |
| gptoss-120b-high | recent chunk 2 | 14 | 4 | 5 | 9 | 9 | 4 | 0 |
| qwen35-4b | recent chunk 3 | 8 | 3 | 3 | 5 | 8 | 3 | 0 |
| skywork-7b | recent chunk 3 | 5 | 1 | 1 | 3 | 5 | 1 | 0 |
| olmo3-7b-think | recent chunk 3 | 7 | 3 | 3 | 5 | 7 | 3 | 0 |
| dsr1-qwen3-8b | recent chunk 3 | 7 | 3 | 3 | 5 | 7 | 3 | 0 |
| gptoss-120b-low | recent chunk 3 | 8 | 3 | 3 | 5 | 8 | 3 | 0 |
| gptoss-120b-medium | recent chunk 3 | 9 | 4 | 4 | 6 | 9 | 4 | 0 |
| gptoss-120b-high | recent chunk 3 | 9 | 4 | 4 | 6 | 9 | 4 | 0 |
| qwen35-4b | recent chunk 4 | 12 | 8 | 9 | 11 | 9 | 8 | 0 |
| skywork-7b | recent chunk 4 | 6 | 2 | 3 | 5 | 3 | 2 | 0 |
| olmo3-7b-think | recent chunk 4 | 6 | 2 | 3 | 5 | 3 | 2 | 0 |
| dsr1-qwen3-8b | recent chunk 4 | 9 | 5 | 6 | 8 | 6 | 5 | 0 |
| gptoss-120b-low | recent chunk 4 | 6 | 3 | 4 | 5 | 3 | 3 | 0 |
| gptoss-120b-medium | recent chunk 4 | 13 | 9 | 10 | 12 | 10 | 9 | 0 |
| gptoss-120b-high | recent chunk 4 | 13 | 9 | 10 | 12 | 10 | 9 | 0 |

**Which families failed most, per problem.** Of the 33 keyed calibration problems and the 24, 23,
24 and 23 problems of chunks 1, 2, 3 and 4, these have a selected rewrite of each family:

| family | calibration: with a selected rewrite | without | recent chunk 1: with | without | recent chunk 2: with | without | recent chunk 3: with | without | recent chunk 4: with | without |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rephrase | 28 | 5 | 21 | 3 | 16 | 7 | 17 | 7 | 11 | 12 |
| rename | 23 | 10 | 17 | 7 | 12 | 11 | 15 | 9 | 9 | 14 |
| domain | 27 | 6 | 20 | 4 | 12 | 11 | 12 | 12 | 11 | 12 |
| distract | 26 | 7 | 21 | 3 | 17 | 6 | 17 | 7 | 12 | 11 |
| typos | 33 | 0 | 24 | 0 | 23 | 0 | 24 | 0 | 23 | 0 |

By number of families with a selected rewrite:

- **Calibration:** 21 problems have 5, 6 have 4, 1 has 3 and 5 have 1 (typos). The 5 problems
  without a selected rephrase have no selected rewrite of any LLM family. That is why rephrase is
  missing only on typos-only rows.
- **Recent chunk 1:** 15 problems have 5, 5 have 4, 2 have 3 and 2 have 1 (typos). Of the 3
  problems without a selected rephrase, 2 have no selected LLM rewrite at all; the third has others.
  That third problem accounts for the 7 rows with 3–4 families that lack rephrase.
- **Recent chunk 2:** 7 problems have 5, 9 have 4, 1 has 3 and 6 have 1 (typos). Of the 7 problems
  without a selected rephrase, 6 have no selected LLM rewrite at all; the seventh has others. That
  problem accounts for the 7 rows with 3–4 families that lack rephrase.
- **Recent chunk 3:** 12 problems have 5, 3 have 4, 2 have 3 and 7 have 1 (typos). The 7 problems
  without a selected rephrase have no selected rewrite of any LLM family, so rephrase is missing
  only on typos-only rows.
- **Recent chunk 4:** 8 problems have 5, 3 have 4, 1 has 3 and 11 have 1 (typos). One of the 11 is
  `hmmt-nov-2025:27` (above). Of the 12 problems without a selected rephrase, 11 have no selected
  LLM rewrite at all; the twelfth has others. That problem accounts for the 7 rows with 3–4 families
  that lack rephrase.

## 6. Deviations

### 6.1 The typo variants started early (approved by the user, 12 Oct 19:36)

- **What ran.** `early_typos.py` (Response 1 code) ran `pipeline.py`'s own `cmd_variant_requests`
  on a typos-only variants table, using `accept`'s selection rule. It started at 12 Oct 19:38,
  before Instruction 3 had keyed the unkeyed problems. So it covered only the 652 officially
  answered problems:
  - 65,712 requests on 4,107 pairs;
  - sha256 `00e55b3dc495f95ed5d356cd7793d78b46f60f124a2e9f6d1314df73dbefbecb`;
  - source: `observations.md` l.49. The count and sha256 were re-read by `sources.py`.
- **`--add-keyed` (13 Oct 09:40).** Once Step B of Instruction 3 had written `keys.json` (17
  consensus answers), the same build was run grading base with those keys, as Step A does:
  - it held all 65,712 requests byte for byte and added **1,776** (calibration only, all 7
    cells);
  - 67,488 requests, sha256 `c1aa8bc2b4750d64cba4e1dc0a92808af7f37fe6b86fefbc3336bb35f0f8143e`;
  - source: `observations.md` l.60. `sources.py` confirms the count, the sha256 and that the keyed
    file holds every 12 Oct request.
- **Evidence that the early requests are the real ones.** `early_typos.py --verify` printed this
  after `accept-rec1` (`observations.md` l.166) and again when re-run on 17 Oct 16:07:

  ```
  early 67488; missing from the final file 0; different there 0
  ```

  After `accept-rec2`, `accept-rec3` and `accept-rec4` it printed the same counts: 67,488, 0
  missing, 0 different (`observations.md` l.169, l.202, l.360).

  - **The early set is exactly Step A's typos.** The final file has 67,488 typos requests
    (3,472 + 2,320 + 2,192 + 2,112 + 1,856 + 4,096 + 51,440: calibration, chunks 1, 2, 3, 4,
    chunks 5–6 and pool; `checks.py`). So its typos requests are exactly the early ones, messages
    included.
  - **The early files were built with the previous `pipeline.py`** (`9684ac7`). The rebuild with
    `aab7dac` at 13 Oct 21:38 added 0 (§3).
- **Consequence.** All typos records of the five labelled groups are early records, and each
  request is identical, messages included, in the final file (`sources.py`):
  - calibration, 3,472: 1,696 from the 12 Oct file and 1,776 from `--add-keyed`, sent no later
    than 13 Oct 17:00:09, recorded no later than 17:42:02;
  - recent chunk 1, 2,320, all from the 12 Oct file: sent 12 Oct 19:44:44 to 13 Oct 14:16:00,
    recorded 12 Oct 19:50:21 to 13 Oct 23:32:27;
  - recent chunk 2, 2,192, all from the 12 Oct file: sent 12 Oct 19:44:32 to 13 Oct 14:15:50,
    recorded 12 Oct 19:50:29 to 13 Oct 22:22:39;
  - recent chunk 3, 2,112, all from the 12 Oct file: sent 12 Oct 19:44:29 to 13 Oct 07:26:05,
    recorded 12 Oct 19:48:14 to 13 Oct 09:59:33;
  - recent chunk 4, 1,856, all from the 12 Oct file: sent 12 Oct 19:44:37 to 13 Oct 14:15:30,
    recorded 12 Oct 19:50:36 to 13 Oct 19:04:33.

  The recent and pool typos ran while the calibration rewrites were still being checked. So the
  runner contract's calibration → recent → pool order held within each file version, not across
  the whole phase.

### 6.2 Speculative variant phase, promoted only when byte-identical (user decision of 13 Oct; live from 21:37, logged in `observations.md` as 21:40)

- **What ran.** `spec_variants.py` built `data/fleet/spec/variant_spec.jsonl` with `pipeline.py`'s
  own `variant-requests`, on every calibration and recent rewrite that passed the mechanical
  checks, before the panel's verdicts:
  - 58,764 requests, sha256 `f5da7fa6ac576fd833e91036c103bc927645d45e809565e9252fc88561995f00`
    (`observations.md` l.96; `spec/summary.json`);
  - calibration 13,612 of them (the `|0` rows of `summary.json`'s `per_cell_split`), recent
    45,152.
- **How it ran.** The fleet ran it as phase `variants_spec`:
  - its records go to `data/fleet/parts/variants_spec/`, never to `data/records/variants/`;
  - it ranks below every real unit;
  - it skips any request already in the real file.
- **Promotion.** `fleet.promote_spec` runs once per version of `variant_phase.jsonl`, before any
  real variants unit can be claimed. It copies a finished speculative record into the real phase
  only if all of these hold:
  - the request is in the real file;
  - it has no real record;
  - the speculative request equals the real one, messages included;
  - the record carries the request's fields.

  It keeps the last error-free speculative line, which is `load_records`' rule. The criterion is
  the request's identity, never the content of the record. A rewrite no accept selected never
  leaves the phase: one the panel rejected, one of chunks 5–6 (never accepted, §6.8), or one of
  `hmmt-nov-2025:27` (left out of `accept-rec4`, §6.7). Any speculative record of such a rewrite
  stays in `parts/variants_spec`.
- **Five promotions** (`promoted.tsv`, 31,795 rows; `sources.py`):

  | promotion | worker (copy only, §2) | records | group | made between (record `utc`) |
  | --- | --- | ---: | --- | --- |
  | 15 Oct 11:11:39–11:11:58, at `accept-cal` | `grn083-2161086-p0` | 9,539 | calibration | 13 Oct 21:38:19 – 15 Oct 10:20:37 |
  | 17 Oct 00:59:55–01:00:09, at `accept-rec1` | `grn085-2161083-p2` | 6,768 | recent chunk 1 | 13 Oct 23:43:34 – 15 Oct 20:19:20 |
  | 17 Oct 20:50:51–20:51:19, at `accept-rec2` | `notch366-16325540-g1` | 5,872 | recent chunk 2 | 13 Oct 23:45:05 – 15 Oct 21:05:43 |
  | 18 Oct 18:56:01–18:56:14, at `accept-rec3` | `grn067-2163852-g0` | 5,792 | recent chunk 3 | 13 Oct 23:41:09 – 15 Oct 17:41:01 |
  | 21 Oct 00:47:12–00:47:31, at `accept-rec4` | `grn074-2195504-g1` | 3,824 | recent chunk 4 | 13 Oct 23:42:39 – 15 Oct 09:21:17 |

  - **At `accept-cal`.** Together with the 13 real-phase records (§6.4), the 9,539 cover the final
    file's 9,552 LLM-family calibration requests. Each of those 9,552 was a speculative request:
    the 13 had been in flight in a speculative unit.
  - **At `accept-rec1`.** The 6,768 are exactly the requests `accept-rec1` added (§3). Every
    LLM-family request of chunk 1 already had a finished speculative record, so none went to the
    real phase.
  - **At `accept-rec2`, `accept-rec3` and `accept-rec4`.** The 5,872, the 5,792 and the 3,824 are
    again exactly the requests each step added: `promoted.tsv` went from 16,307 to 22,179 rows,
    then to 27,971 and to 31,795 (`observations.md` l.169, l.201, l.359). So none of chunk 2's, 3's
    or 4's requests went to the real phase either.
- **Verify.** `spec_variants.py --verify` printed this after `accept-rec1` (`observations.md`
  l.166) and again when re-run on 17 Oct 16:07:

  ```
  promoted records 16307; not matching the final requests 0
  ```

  After `accept-rec2` it found 22,179 promoted records, 0 not matching. After `accept-rec3` it found
  27,971, and after `accept-rec4` 31,795, 0 not matching (`observations.md` l.169, l.202, l.360).

  `sources.py` checks the promoted records again, independently, per group:
  - all 9,539, 6,768, 5,872, 5,792 and 3,824 are in `promoted.tsv` with the same cell and `utc`,
    each in the promotion of its own accept step;
  - all are byte-identical to their source line in `parts/variants_spec`;
  - no request has a second error-free speculative line by its promotion, and none has one
    written after it;
  - by family, calibration: rephrase 2,727, rename 2,296, domain 1,992, distract 2,524;
  - by family, chunk 1: rephrase 1,932, rename 1,448, domain 1,584, distract 1,804;
  - by family, chunk 2: rephrase 1,720, rename 1,256, domain 1,092, distract 1,804;
  - by family, chunk 3: rephrase 1,688, rename 1,508, domain 952, distract 1,644;
  - by family, chunk 4: rephrase 1,028, rename 824, domain 804, distract 1,168.
- **Timing.** A promoted record keeps its speculative `utc` (`sources.py` §6). The promoted records
  were sent:
  - chunk 1: 13 Oct 23:41:32 to 15 Oct 15:15:11;
  - chunk 2: 13 Oct 23:43:42 to 15 Oct 11:21:35;
  - chunk 3: 13 Oct 23:40:52 to 15 Oct 16:32:19;
  - chunk 4: 13 Oct 23:41:07 to 15 Oct 08:06:21.

### 6.3 Pool variant units not run (user decision, 13 Oct 16:25)

- **Why.** Instruction 3's pool rewrites are deferred (`giants.py` `MAX_SPLIT`), so a pool pair
  can only ever have the typos family. `pipeline.py` labels a pair only from 3 families. The user
  decided not to run the pool's typo requests. This is Instruction 4's "Partial completion"
  priority: calibration, then recent, then pool.
- **How.** `fleet.py`: `SKIPPED = {("variants", 2)}` (commit `f60d078`). No pool variant unit is
  claimed or helped after the change. Units already running finished, and the request file is
  unchanged.
- **When.** The change was live from 13 Oct 16:25:
  - the commit time is 16:25:34;
  - fleet workers logged `code changed, exiting for a restart` from 16:25:31;
  - `observations.md` l.88 also dates the decision 16:25.

  The comment above `SKIPPED` in `fleet.py` says "13 Oct 16:40". That does not match the commit
  or the logs, and 16:25 is the time to use.
- **Effect at the end.** 8,579 pool typo requests have no record (§4, check 1), the same as on 15,
  17 and 18 Oct. They are the only variant requests without one: after `accept-rec4`, "Every
  calibration and recent variant request has a record. Only the pool split (deferred) has 8,579
  without one (dsr1 1,766, gptoss-high 6,416, olmo3 397)" (`observations.md` l.361). They were
  never run: the experiments ended with the user's decision of 19 Oct 22:50 (§6.8). At the
  decision of 13 Oct, `observations.md` l.88 estimated 10,746 left unrun. The difference is most likely
  the pool units that were running at 16:25 and finished afterwards, but no script reconciles the
  two numbers.
- **grn023's pool units.** The three pool units killed by the grn023 cancellation (13 Oct 16:26,
  §6.4) were not resumed, because the pool was already skipped.

### 6.4 Requests in flight at an interruption were drawn again

A request in flight when its worker, server or allocation stops leaves no record. The fleet resumes
by `request_id`, so the request is sent again later.

- **Same seed, new draw.** The resend uses the same seed, but same-seed reruns are not bitwise
  identical (Response 1, Observation 3). So the kept record is a fresh draw.
- **Where the bias comes from.** A first draw that was being generated at the cut in a run that kept
  other draws was a long one; the short ones had finished. Replacing it keeps short first draws and
  re-rolls long ones, so kept lengths and truncation lean short.
- **Where there is none.** Requests still queued in the engine had generated nothing, so they select
  nothing.

**What can be known** (`code/redraws.py --sacct`, run 17 Oct 16:19; re-run without `--sacct` on
18 Oct after its extension to chunks 2 and 3, output written at 19:38, and on 21 Oct after its
extension to chunk 4, output written by 01:07:39. Each re-run printed the same 69 events and the
same tables for the groups before it, and adds the new chunks. On 21 Oct, only the per-run columns
that split a run's candidates into "other final ids" and "not in the final file" moved, because
chunk 4's LLM-family requests are now in the final file; no lower bound, re-drawn count or check of
calibration or chunks 1–3 changed):

- **The records cannot show an interrupted attempt.** A request killed in flight leaves no line.
  Calibration and chunks 1–4 have 0 error lines and 0 earlier finished draws that were not kept.
- **The logs do not name the requests in flight.** vLLM logs no request ids, and the worker logs
  give only a per-run count, "k in flight". So the per-id answer is a reconstruction:
  - the owner sends its to-do list in file order;
  - the lost set is the sent prefix minus the run's records.
- **Request file versions.** A run's unit is rebuilt from the file as it stood at its start: the
  12 Oct and 13 Oct early typo files, `accept-cal`'s file from 15 Oct 11:10:50, `accept-rec1`'s from
  17 Oct 00:59:24, `accept-rec2`'s from 17 Oct 20:50:20, `accept-rec3`'s from 18 Oct 18:55:24 and
  `accept-rec4`'s from 21 Oct 00:46:49.
  - Only the last is on disk as `data/requests/variant_phase.jsonl` (`accept-rec3`'s is kept in
    `data/fleet/before_accept_rec4_20261021/`).
  - `redraws.py` rebuilds each earlier one as the final file less the LLM-family requests of the
    chunks accepted after it. Step A adds a chunk's LLM-family requests and changes nothing else
    (§3).
  - The rebuilt `accept-cal` file is byte-identical to the 15 Oct file (`True`).
  - The rebuilt files of `accept-rec1`, `accept-rec2` and `accept-rec3` have 83,808, 89,680 and
    95,472 requests, the counts their Step A logged (§3).
- **A recent unit mixes chunks.** So a run counts for chunk c when its to-do list at the start held
  a chunk-c request of the final file. The lower bound also subtracts the run's candidates outside
  chunk c.
- **Checks of the reconstruction:** inside, open, count, skipped = 0, and alone (no helper on the
  unit).
  - **Calibration:** all 15 runs pass every check.
  - **Chunk 1:** 41 of 46 runs pass every check.
    - **Two helper runs fail every check:** `grn082-2161084-g1` on `help variants_spec__qwen35-4b__rec__b31`
      (14 Oct 22:06) and `notch474-15869045-g0` on `help variants_spec__dsr1-qwen3-8b__rec__b08`
      (15 Oct 10:41). Neither re-draws a chunk-1 id in the reconstruction. The 22 chunk-1 ids that
      the reconstruction places in flight although their kept record was sent before the cut all
      come from the first of them.
    - **Three owner runs fail only `alone`** (a helper shared the unit):
      - `grn082-2161084-g3` (qwen35-4b rec b25): 48 chunk-1 ids re-drawn, lower bound 30;
      - `notch366-16280812-g0` (dsr1-qwen3-8b rec b09): 0;
      - `notch428-16203944-g1` (dsr1-qwen3-8b rec b08, the new 15 Oct 14:52 event): 12, lower
        bound 0.

      These 60 ids are the least certain part of the reconstruction. The bounds assume no sending
      order.
  - **Chunk 2:** 32 of 34 runs pass every check. Two owner runs fail only `alone`:
    - `grn082-2161084-g3` (qwen35-4b rec b25): 16 chunk-2 ids re-drawn, lower bound 12;
    - `notch366-16280812-g0` (dsr1-qwen3-8b rec b09): 0.
  - **Chunk 3:** 36 of 39 runs pass every check.
    - **One helper run fails every check:** `notch474-15869045-g0` on
      `help variants_spec__dsr1-qwen3-8b__rec__b08` (15 Oct 10:41). It re-draws no chunk-3 id in
      the reconstruction.
    - **Two owner runs fail only `alone`:**
      - `notch366-16280812-g0` (dsr1-qwen3-8b rec b09): 0;
      - `notch428-16203944-g1` (dsr1-qwen3-8b rec b08, 15 Oct 14:52): 2, lower bound 0.
  - **Chunk 4:** 27 of 28 runs pass every check. One owner run fails only `alone`:
    `notch366-16280812-g0` (dsr1-qwen3-8b rec b09, 14 Oct 23:29): 43 chunk-4 ids re-drawn, lower
    bound 0. These 43 ids are the least certain part of chunk 4's reconstruction.
- **Bounds.**
  - **Upper:** timing only. It counts ids open at the run's last log line whose kept record was sent
    after it.
  - **Lower:** `k` minus the records after the reading, minus candidates that are rejected rewrites,
    of a chunk not accepted at the run, or of another chunk. Per unit it is summed only over
    runs whose candidate sets are disjoint. It is pessimistic on speculative units, where
    rejected-rewrite candidates are subtracted in full.
- **Checks against the record side.** `redraws.py` also finds the kept record equal to Step C's
  graded row for every row of the five groups: 13,024 calibration, 9,088 chunk-1, 8,064 chunk-2,
  7,904 chunk-3 and 5,680 chunk-4 rows. No calibration, chunk-2, chunk-3 or chunk-4 id that the
  reconstruction places in flight has its kept record sent before the cut (0). For chunk 1 there
  are the 22 above.

**Calibration, per cell** (unchanged since 15 Oct):

| `model_key` | calibration requests | interrupted runs on its units | in flight at those cuts (sum) | re-drawn: lower bound | re-drawn: reconstructed | re-drawn: upper bound | first draw being generated at the cut | pairs with a re-drawn sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,976 | 1 | 56 | 39 | 39 | 39 | 39 | 1 of 33 |
| skywork-7b | 1,636 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 27 |
| olmo3-7b-think | 1,868 | 1 | 46 | 46 | 46 | 46 | 7 | 3 of 31 |
| dsr1-qwen3-8b | 1,976 | 13 | 1,135 | 390 | 572 | 620 | 16–105 | 17 of 33 |
| gptoss-120b-low | 1,616 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 27 |
| gptoss-120b-medium | 1,976 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 33 |
| gptoss-120b-high | 1,976 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 33 |
| **total** | **13,024** | **15** | **1,237** | **475** | **657** | **705** | **62–151** | **21 of 217** |

- **Distinct ids: 657 of 13,024 (5.0%), reconstructed.**
  - **137 were interrupted more than once:** 101 twice and 36 three times. The response of
    15 Oct said "137 were interrupted twice"; "more than once" is correct.
  - By family: typos 116, the LLM families 541.
  - Where the kept record was made: 129 in the real phase (the early typos and the 13 at the
    boundary), and 528 were promoted from `variants_spec`.
- **The "re-roll if long" case.** A first draw being generated at the cut, in a run that had
  recorded other draws of the unit, applies to **62–116** of the 657. The rest were queued in the
  engine, or in runs that had recorded nothing. dsr1-qwen3-8b on 44–48 GB cards runs only a few
  sequences at a time and queues the rest; for example, the engine showed 3 running and 59 waiting
  at the 13 Oct 12:00 cut (`redraws.py` §2).
- **The re-draws are concentrated.** They fall in contiguous file-order blocks. 21 of the 217
  calibration pairs are touched, and 11 have at least half their samples re-drawn. Per pair
  (cell, problem, re-drawn/samples):
  - dsr1-qwen3-8b:
    - tm2:b93905359e1a 56/72, tm2:e0b8b1fb3c23 56/72, tm2:4fb5cc7c784b 52/72;
    - tm2:79f835e18839 40/56, tm2:fc29846ba06d 48/68, tm2:49981d06f65d 56/80;
    - tm2:8f5e41086452 28/44, tm2:8dee9d730b71 48/80, tm2:5cfc6d72f8ab 20/36;
    - tm2:37fec9bd6af3 42/76, tm2:de9f9b5f7e8e 24/60, tm2:f952eeb78b2a 20/60;
    - tm2:4b85dfb90ce0 16/56, tm2:4640f89c3952 20/72, tm2:d451c87d7da2 16/68;
    - tm2:d746bbceaacc 16/80, tm2:173dbff58807 14/76;
  - qwen35-4b: tm2:e0b8b1fb3c23 39/72;
  - olmo3-7b-think: tm2:fc29846ba06d 16/68, tm2:ca873e52fbda 16/80, tm2:5a88a6bf5f62 14/72.

**Recent chunk 1, per cell** (`redraws.py` §3):

| `model_key` | chunk-1 requests | interrupted runs on its units | in flight at those cuts (sum) | re-drawn: lower bound | re-drawn: reconstructed | re-drawn: upper bound | first draw being generated at the cut | pairs with a re-drawn sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,420 | 11 | 917 | 51 | 238 | 362 | 65–175 | 9 of 23 |
| skywork-7b | 1,016 | 3 | 263 | 98 | 121 | 121 | 32–90 | 3 of 16 |
| olmo3-7b-think | 1,276 | 3 | 276 | 32 | 70 | 80 | 0–29 | 2 of 21 |
| dsr1-qwen3-8b | 1,384 | 25 | 2,416 | 191 | 414 | 453 | 10–139 | 12 of 22 |
| gptoss-120b-low | 1,152 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 17 |
| gptoss-120b-medium | 1,420 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 23 |
| gptoss-120b-high | 1,420 | 4 | 340 | 2 | 49 | 49 | 15–49 | 3 of 23 |
| **total** | **9,088** | **46** | **4,212** | **374** | **892** | **1,065** | **122–482** | **29 of 145** |

- **Distinct ids: 892 of 9,088 (9.8%), reconstructed.**
  - 135 were interrupted more than once: 113 twice and 22 three times.
  - By family: typos 109, the LLM families 783.
  - Where the kept record was made: 109 in the real phase (all early typos), and 783 were promoted
    from `variants_spec`.
- **The "re-roll if long" case** (first draw being generated at the cut, in a run that had recorded
  other draws of the unit) applies to **74–420** of the 892.
- **Chunk 1's share is about twice calibration's** (9.8% against 5.0%), and it is concentrated
  too. 29 of the 145 chunk-1 pairs are touched, and 14 have at least half their samples re-drawn.
  Per pair (cell, problem, re-drawn/samples):
  - dsr1-qwen3-8b:
    - hmmt-feb-2026:19 28/28, smt-2025:12 76/76, brumo-2025:10 78/80;
    - smt-2025:13 52/68, smt-2025:16 48/72, hmmt-nov-2025:15 37/68;
    - smt-2025:23 16/32, brumo-2025:15 16/44, cmimc-2025:3 16/56;
    - cmimc-2025:14 16/80, smt-2025:49 16/80, smt-2025:15 15/80;
  - qwen35-4b:
    - aime-2025:26 64/80, cmimc-2025:3 40/56, smt-2025:15 53/80;
    - hmmt-nov-2025:15 30/68, smt-2025:16 26/72, brumo-2025:15 12/44;
    - aime-2025:13 8/36, hmmt-feb-2026:19 4/28, brumo-2025:24 1/80;
  - skywork-7b: smt-2025:16 56/72, hmmt-nov-2025:15 45/68, brumo-2025:10 20/80;
  - olmo3-7b-think: smt-2025:15 64/80, smt-2025:23 6/32;
  - gptoss-120b-high: smt-2025:16 46/72, aime-2025:29 1/36, smt-2025:15 2/80.
- **No later duplicates.** No chunk-1 id has a finished draw after its kept one (0).

**Recent chunk 2, per cell** (`redraws.py` §3):

| `model_key` | chunk-2 requests | interrupted runs on its units | in flight at those cuts (sum) | re-drawn: lower bound | re-drawn: reconstructed | re-drawn: upper bound | first draw being generated at the cut | pairs with a re-drawn sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,164 | 7 | 669 | 12 | 88 | 286 | 0–29 | 3 of 20 |
| skywork-7b | 1,096 | 1 | 139 | 0 | 1 | 1 | 0–1 | 1 of 18 |
| olmo3-7b-think | 1,132 | 2 | 157 | 34 | 34 | 42 | 0–8 | 3 of 18 |
| dsr1-qwen3-8b | 1,148 | 23 | 2,008 | 242 | 427 | 455 | 43–128 | 12 of 19 |
| gptoss-120b-low | 1,164 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 20 |
| gptoss-120b-medium | 1,180 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 21 |
| gptoss-120b-high | 1,180 | 1 | 74 | 0 | 0 | 0 | 0 | 0 of 21 |
| **total** | **8,064** | **34** | **3,047** | **288** | **550** | **784** | **43–166** | **19 of 137** |

- **Distinct ids: 550 of 8,064 (6.8%), reconstructed.**
  - 36 were interrupted twice.
  - By family: typos 139, the LLM families 411.
  - Where the kept record was made: 139 in the real phase (all early typos), and 411 were promoted
    from `variants_spec`.
- **The "re-roll if long" case** (first draw being generated at the cut, in a run that had recorded
  other draws of the unit) applies to **7–130** of the 550.
- **The re-draws are concentrated.** 19 of the 137 chunk-2 pairs are touched, and 9 have at least
  half their samples re-drawn. Per pair (cell, problem, re-drawn/samples):
  - dsr1-qwen3-8b:
    - smt-2025:21 52/52, brumo-2025:26 49/60, smt-2025:48 60/76;
    - smt-2025:14 47/60, hmmt-nov-2025:13 48/64, hmmt-nov-2025:11 56/76;
    - cmimc-2025:5 9/16, hmmt-feb-2026:21 28/56, brumo-2025:19 30/64;
    - smt-2025:47 16/64, smt-2025:46 16/68, smt-2025:31 16/76;
  - qwen35-4b: hmmt-nov-2025:11 56/76, hmmt-feb-2026:21 16/56, smt-2025:31 16/76;
  - olmo3-7b-think: aime-2025:23 10/48, brumo-2025:8 16/80, smt-2025:21 8/52;
  - skywork-7b: hmmt-feb-2026:21 1/56.
- **gptoss-120b-high:** 1 interrupted run with 74 in flight, and 0 chunk-2 ids re-drawn.
- **No later duplicates.** No chunk-2 id has a finished draw after its kept one (0).

**Recent chunk 3, per cell** (`redraws.py` §3):

| `model_key` | chunk-3 requests | interrupted runs on its units | in flight at those cuts (sum) | re-drawn: lower bound | re-drawn: reconstructed | re-drawn: upper bound | first draw being generated at the cut | pairs with a re-drawn sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,200 | 7 | 600 | 18 | 109 | 153 | 45–93 | 4 of 20 |
| skywork-7b | 1,036 | 3 | 188 | 63 | 77 | 117 | 1–29 | 3 of 16 |
| olmo3-7b-think | 1,088 | 4 | 374 | 0 | 0 | 0 | 0 | 0 of 18 |
| dsr1-qwen3-8b | 1,088 | 22 | 1,889 | 160 | 306 | 318 | 0–76 | 7 of 18 |
| gptoss-120b-low | 1,060 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 18 |
| gptoss-120b-medium | 1,216 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 21 |
| gptoss-120b-high | 1,216 | 3 | 268 | 43 | 63 | 63 | 0–17 | 2 of 21 |
| **total** | **7,904** | **39** | **3,319** | **284** | **555** | **651** | **46–215** | **16 of 132** |

- **Distinct ids: 555 of 7,904 (7.0%), reconstructed.**
  - 5 were interrupted twice.
  - By family: typos 80, the LLM families 475.
  - Where the kept record was made: 80 in the real phase (all early typos), and 475 were promoted
    from `variants_spec`.
- **The "re-roll if long" case** applies to **6–159** of the 555.
- **The re-draws are concentrated.** 16 of the 132 chunk-3 pairs are touched, and 10 have at least
  half their samples re-drawn. Per pair (cell, problem, re-drawn/samples):
  - dsr1-qwen3-8b:
    - hmmt-feb-2025:15 16/16, hmmt-feb-2025:2 80/80, hmmt-nov-2025:24 64/76;
    - cmimc-2025:33 49/80, brumo-2025:20 47/80, aime-2025:4 34/72, smt-2025:11 16/80;
  - qwen35-4b: cmimc-2025:4 56/72, aime-2025:12 35/60, hmmt-feb-2025:16 12/80, smt-2025:22 6/52;
  - skywork-7b: cmimc-2025:33 52/80, hmmt-feb-2025:2 24/80, cmimc-2025:31 1/48;
  - gptoss-120b-high: cmimc-2025:31 32/48, smt-2025:22 31/52.
- **olmo3-7b-think:** 4 interrupted runs with 374 in flight, and 0 chunk-3 ids re-drawn.
- **No later duplicates.** No chunk-3 id has a finished draw after its kept one (0).

**Recent chunk 4, per cell** (`redraws.py` §3, 21 Oct):

| `model_key` | chunk-4 requests | interrupted runs on its units | in flight at those cuts (sum) | re-drawn: lower bound | re-drawn: reconstructed | re-drawn: upper bound | first draw being generated at the cut | pairs with a re-drawn sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 912 | 6 | 628 | 32 | 149 | 227 | 68–149 | 5 of 20 |
| skywork-7b | 592 | 1 | 5 | 3 | 3 | 3 | 3 | 1 of 11 |
| olmo3-7b-think | 816 | 2 | 235 | 68 | 76 | 100 | 0–23 | 2 of 14 |
| dsr1-qwen3-8b | 864 | 16 | 1,370 | 166 | 267 | 321 | 7–85 | 12 of 17 |
| gptoss-120b-low | 640 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 12 |
| gptoss-120b-medium | 928 | 0 | 0 | 0 | 0 | 0 | 0 | 0 of 21 |
| gptoss-120b-high | 928 | 3 | 266 | 94 | 98 | 114 | 43–98 | 2 of 21 |
| **total** | **5,680** | **28** | **2,504** | **363** | **593** | **765** | **121–358** | **22 of 116** |

- **Distinct ids: 593 of 5,680 (10.4%), reconstructed.**
  - 119 were interrupted more than once: 87 twice and 32 three times.
  - By family: typos 133, the LLM families 460.
  - Where the kept record was made: 133 in the real phase (all early typos), and 460 were promoted
    from `variants_spec`.
- **The "re-roll if long" case** applies to **53–265** of the 593.
- **Chunk 4 has the largest share of any group** (10.4%), and it is concentrated too. 22 of the 116
  chunk-4 pairs are touched, and 12 have at least half their samples re-drawn. Per pair (cell,
  problem, re-drawn/samples):
  - dsr1-qwen3-8b:
    - hmmt-nov-2025:7 16/16, hmmt-nov-2025:27 16/16, smt-2025:19 16/16;
    - hmmt-nov-2025:14 48/52, hmmt-nov-2025:5 59/68, brumo-2025:21 44/60;
    - hmmt-nov-2025:22 7/16, hmmt-nov-2025:1 13/56, aime-2025:21 11/52;
    - smt-2025:40 15/72, smt-2025:45 16/80, hmmt-feb-2026:5 6/72;
  - qwen35-4b: hmmt-feb-2026:5 56/72, cmimc-2025:37 44/72, aime-2025:20 15/40, hmmt-nov-2025:14
    16/52, smt-2025:45 18/80;
  - gptoss-120b-high: smt-2025:45 50/80, smt-2025:1 48/80;
  - olmo3-7b-think: hmmt-feb-2026:5 36/72, smt-2025:45 40/80;
  - skywork-7b: smt-2025:1 3/80.

  dsr1-qwen3-8b's `hmmt-nov-2025:27` pair (16 of 16 re-drawn) has typo records only (§6.7) and no
  label.
- **No later duplicates.** No chunk-4 id has a finished draw after its kept one (0).

The 15 calibration runs that were cut. Every allocation end matches `sacct`, and the cause is
matched to `observations.md`. "In flight" includes rejected rewrites in speculative units:

| cut | worker (GPU) | unit | cause | in flight | final calibration ids re-drawn |
| --- | --- | --- | --- | ---: | ---: |
| 13 Oct 12:00 | notch474-15869045-g0 (A40) | `variants__dsr1-qwen3-8b__cal__b00` | allocation preempted (sacct 12:00:40) [l.68] | 62 | 62 |
| 13 Oct 13:29 | notch428-16203944-g1 (RTX A6000) | `variants__olmo3-7b-think__cal__b03` | allocation preempted (13:29:35) [l.73] | 46 | 46 |
| 13 Oct 16:25 | grn023-2163856-g0 (A800 40GB) | `variants__dsr1-qwen3-8b__cal__b02` | user's order of 13 Oct 16:26: grn023 holds cancelled (16:26:06) [l.93] | 8 | 8 |
| 14 Oct 02:06 | notch447-16203519-g4 (RTX 6000 Ada) | `variants_spec__dsr1-qwen3-8b__cal__b02` | allocation time limit (02:07:32) [l.98] | 51 | 36 |
| 14 Oct 02:07 | notch447-16203519-g5 | `variants_spec__qwen35-4b__cal__b00` | same | 56 | 39 |
| 14 Oct 02:07 | notch447-16203519-g6 | `variants_spec__dsr1-qwen3-8b__cal__b07` | same | 122 | 98 |
| 14 Oct 02:07 | notch447-16203519-g3 | `variants_spec__dsr1-qwen3-8b__cal__b01` | same | 108 | 60 |
| 14 Oct 07:31 | notch428-16253116-g1 (RTX A6000) | `variants_spec__dsr1-qwen3-8b__cal__b00` | allocation time limit (07:32:27) [l.100] | 60 | 48 |
| 14 Oct 08:29 | notch501-16066363-g0 (H100 NVL) | `variants_spec__dsr1-qwen3-8b__cal__b00` | allocation preempted (08:30:03) [l.102] | 204 | 132 |
| 14 Oct 09:16 | notch426-16193485-g1 (A40) | `variants_spec__dsr1-qwen3-8b__cal__b05` | allocation preempted (09:16:55) [l.104] | 81 | 36 |
| 14 Oct 11:09 | notch426-16204573-g1 (A40) | `variants_spec__dsr1-qwen3-8b__cal__b05` | allocation preempted (11:09:37) [l.108] | 141 | 76 |
| 14 Oct 12:54 | notch474-15867108-g0 (A40) | `variants_spec__dsr1-qwen3-8b__cal__b05` | allocation preempted (12:54:46) [l.116] | 141 | 76 |
| 14 Oct 14:12 | notch447-16277571-g1 (RTX 6000 Ada) | `variants_spec__dsr1-qwen3-8b__cal__b07` | allocation time limit (14:13:03) [l.122] | 96 | 68 |
| 14 Oct 23:29 | notch366-16253090-g0 (A100 80GB PCIe) | `variants_spec__dsr1-qwen3-8b__cal__b07` | runner's action carrying out the user's 14 Oct ~22:55 "use the idle cards; keep the 7 holders": notch366 holders taken off the fleet for Qwen's checks (`node.sh` TERM) [l.135] | 43 | 32 |
| 15 Oct 11:11 | grn030-2063860-g2 (H200) | `variants_spec__dsr1-qwen3-8b__cal__b07` | grn030's giants programme restarted (relaunch26); GPU 2's spare worker stopped [l.144] | 18 | 13 |

The last column sums to 830 over runs, and 657 distinct ids. `[l.n]` is the line in
`data/fleet/observations.md`.

The 46 runs whose to-do list held a chunk-1 request (`redraws.py` §2, condensed: `spec` =
`variants_spec`, otherwise the real phase `variants`; "candidates: chunk-1 ids" are chunk-1 ids open
at the run's last line whose kept record was sent after it; "engine run/wait" is vLLM's last
`Running` / `Waiting` reading). The cause of each cut is in the event table below:

| cut (MDT) | worker | unit | in flight (reading) | engine run/wait | candidates: chunk-1 ids | lower bound | chunk-1 ids re-drawn | checks hold |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 12 Oct 23:31 | grn010-2161088-g0 | dsr1-qwen3-8b__rec__b09 | 141 | 7/133 | 48 | 0 | 18 | yes |
| 13 Oct 02:58 | grn074-2163343-g2 | dsr1-qwen3-8b__rec__b04 | 37 | 19/18 | 15 | 15 | 15 | yes |
| 13 Oct 02:58 | grn074-2163343-g1 | dsr1-qwen3-8b__rec__b07 | 73 | 7/66 | 0 | 0 | 0 | yes |
| 13 Oct 06:56 | notch368-16196028-g1 | dsr1-qwen3-8b__rec__b08 | 94 | 11/83 | 14 | 0 | 14 | yes |
| 13 Oct 06:56 | notch368-16196028-g3 | dsr1-qwen3-8b__rec__b00 | 64 | 3/61 | 32 | 32 | 32 | yes |
| 13 Oct 06:57 | notch368-16196028-g0 | dsr1-qwen3-8b__rec__b09 | 68 | 3/65 | 32 | 0 | 5 | yes |
| 13 Oct 09:36 | grn030-2063860-g2 | dsr1-qwen3-8b__rec__b00 | 37 | 27/10 | 20 | 20 | 20 | yes |
| 13 Oct 13:29 | notch428-16203944-g0 | dsr1-qwen3-8b__rec__b08 | 48 | 2/46 | 0 | 0 | 0 | yes |
| 13 Oct 13:52 | notch472-15874517-g0 | dsr1-qwen3-8b__rec__b09 | 131 | 2/129 | 32 | 32 | 32 | yes |
| 14 Oct 02:06 | notch447-16203519-g1 | spec skywork-7b__rec__b08 | 119 | 33/84 | 20 | 0 | 20 | yes |
| 14 Oct 02:06 | notch447-16203519-g0 | spec qwen35-4b__rec__b03 | 144 | 128/16 | 64 | 8 | 64 | yes |
| 14 Oct 07:32 | notch428-16253116-g0 | spec skywork-7b__rec__b18 | 139 | 70/69 | 101 | 98 | 101 | yes |
| 14 Oct 09:16 | notch426-16193485-g0 | spec skywork-7b__rec__b19 | 5 | 5/0 | 0 | 0 | 0 | yes |
| 14 Oct 11:07 | notch472-15863607-g0 | spec qwen35-4b__rec__b12 | 31 | 25/6 | 1 | 1 | 1 | yes |
| 14 Oct 11:09 | notch426-16204573-g0 | spec qwen35-4b__rec__b20 | 144 | 128/16 | 64 | 0 | 0 | yes |
| 14 Oct 11:20 | grn022-2161094-g0 | spec qwen35-4b__rec__b00 | 47 | 7/40 | 64 | 0 | 4 | yes |
| 14 Oct 11:20 | grn022-2161094-g1 | spec qwen35-4b__rec__b18 | 105 | 21/84 | 108 | 0 | 0 | yes |
| 14 Oct 11:57 | notch371-16187196-g0 | spec gptoss-120b-high__rec__b19 | 118 | 9/109 | 1 | 0 | 1 | yes |
| 14 Oct 11:57 | notch371-16187196-g1 | spec gptoss-120b-high__rec__b20 | 82 | 55/17 | 2 | 2 | 2 | yes |
| 14 Oct 11:57 | notch371-16185263-g0 | spec gptoss-120b-high__rec__b18 | 74 | 52/33 | 46 | 0 | 46 | yes |
| 14 Oct 12:39 | grn030-2063860-g2 | spec olmo3-7b-think__rec__b20 | 176 | 23/153 | 64 | 32 | 64 | yes |
| 14 Oct 12:51 | grn030-2063860-g2 | spec gptoss-120b-high__rec__b20 | 66 | 62/0 | 2 | 2 | 2 | yes |
| 14 Oct 14:12 | notch447-16277571-g5 | spec olmo3-7b-think__rec__b09 | 59 | 7/52 | 16 | 0 | 6 | yes |
| 14 Oct 14:12 | notch447-16277571-g0 | spec qwen35-4b__rec__b18 | 81 | 33/48 | 86 | 0 | 56 | yes |
| 14 Oct 14:12 | notch447-16277571-g3 | spec qwen35-4b__rec__b09 | 69 | 66/3 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g2 | spec dsr1-qwen3-8b__rec__b00 | 69 | 4/65 | 72 | 0 | 12 | yes |
| 14 Oct 14:12 | notch447-16277571-g6 | spec dsr1-qwen3-8b__rec__b02 | 62 | 4/58 | 16 | 0 | 16 | yes |
| 14 Oct 14:12 | notch447-16277571-g4 | spec olmo3-7b-think__rec__b08 | 41 | 7/34 | 0 | 0 | 0 | yes |
| 14 Oct 14:49 | notch428-16203944-g1 | spec dsr1-qwen3-8b__rec__b09 | 139 | 5/134 | 16 | 0 | 0 | yes |
| 14 Oct 15:37 | notch447-16283156-g5 | spec qwen35-4b__rec__b23 | 92 | 27/64 | 12 | 12 | 12 | yes |
| 14 Oct 15:38 | notch447-16283156-g6 | spec dsr1-qwen3-8b__rec__b18 | 132 | 4/128 | 108 | 0 | 0 | yes |
| 14 Oct 16:06 | notch474-15863336-g0 | spec qwen35-4b__rec__b20 | 107 | 63/44 | 53 | 0 | 53 | yes |
| 14 Oct 19:06 | notch368-16279754-g0 | spec dsr1-qwen3-8b__rec__b08 | 58 | 3/55 | 64 | 0 | 8 | yes |
| 14 Oct 22:05 | grn082-2161084-g3 | spec qwen35-4b__rec__b25 | 96 | 8/88 | 48 | 30 | 48 | NO: alone |
| 14 Oct 22:06 | grn082-2161084-g1 | help spec qwen35-4b__rec__b31 | 1 | 1/0 | 1 | 0 | 0 | NO: inside,open,count,skipped,alone |
| 14 Oct 23:02 | notch366-16252881-g0 | spec dsr1-qwen3-8b__rec__b18 | 113 | 19/94 | 93 | 1 | 85 | yes |
| 14 Oct 23:29 | notch366-16253188-g0 | spec dsr1-qwen3-8b__rec__b23 | 104 | 8/96 | 16 | 16 | 16 | yes |
| 14 Oct 23:29 | notch366-16280812-g0 | spec dsr1-qwen3-8b__rec__b09 | 100 | 19/81 | 16 | 0 | 0 | NO: alone |
| 14 Oct 23:29 | notch366-16253090-g1 | spec dsr1-qwen3-8b__rec__b08 | 231 | 13/218 | 64 | 0 | 64 | yes |
| 14 Oct 23:30 | notch366-16256359-g0 | spec dsr1-qwen3-8b__rec__b00 | 180 | 10/170 | 60 | 43 | 60 | yes |
| 14 Oct 23:30 | notch366-16264413-g0 | spec dsr1-qwen3-8b__rec__b02 | 84 | 14/69 | 0 | 0 | 0 | yes |
| 15 Oct 02:10 | notch472-15874517-g0 | spec dsr1-qwen3-8b__rec__b26 | 129 | 5/124 | 52 | 40 | 44 | yes |
| 15 Oct 02:31 | notch474-15863705-g0 | spec dsr1-qwen3-8b__rec__b08 | 141 | 5/136 | 64 | 0 | 64 | yes |
| 15 Oct 10:41 | notch474-15869045-g0 | help spec dsr1-qwen3-8b__rec__b08 | 20 | 2/18 | 12 | 0 | 0 | NO: inside,open,count,skipped,alone |
| 15 Oct 14:52 | notch428-16203944-g1 | spec dsr1-qwen3-8b__rec__b08 | 74 | 3/71 | 12 | 0 | 12 | NO: alone |
| 15 Oct 14:52 | notch428-16203944-g0 | spec dsr1-qwen3-8b__rec__b26 | 87 | 4/83 | 52 | 52 | 52 | yes |

The `chunk-1 ids re-drawn` column sums to 1,049 over runs, and 892 distinct ids.

The 34 runs whose to-do list held a chunk-2 request (`redraws.py` §2, condensed the same way):

| cut (MDT) | worker | unit | in flight (reading) | engine run/wait | candidates: chunk-2 ids | lower bound | chunk-2 ids re-drawn | checks hold |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 12 Oct 23:31 | grn010-2161088-g0 | dsr1-qwen3-8b__rec__b09 | 141 | 7/133 | 32 | 0 | 16 | yes |
| 12 Oct 23:31 | grn010-2161088-g1 | olmo3-7b-think__rec__b11 | 98 | 8/90 | 42 | 34 | 34 | yes |
| 13 Oct 02:58 | grn074-2163343-g1 | dsr1-qwen3-8b__rec__b07 | 73 | 7/66 | 9 | 9 | 9 | yes |
| 13 Oct 06:56 | notch368-16196028-g1 | dsr1-qwen3-8b__rec__b08 | 94 | 11/83 | 32 | 0 | 0 | yes |
| 13 Oct 06:56 | notch368-16196028-g2 | dsr1-qwen3-8b__rec__b01 | 23 | 2/21 | 0 | 0 | 0 | yes |
| 13 Oct 06:56 | notch368-16196028-g3 | dsr1-qwen3-8b__rec__b00 | 64 | 3/61 | 16 | 16 | 16 | yes |
| 13 Oct 06:57 | notch368-16196028-g0 | dsr1-qwen3-8b__rec__b09 | 68 | 3/65 | 16 | 0 | 0 | yes |
| 13 Oct 08:58 | grn010-2161088-g1 | dsr1-qwen3-8b__rec__b13 | 49 | 2/47 | 0 | 0 | 0 | yes |
| 13 Oct 09:36 | grn030-2063860-g2 | dsr1-qwen3-8b__rec__b00 | 37 | 27/10 | 16 | 16 | 16 | yes |
| 13 Oct 10:39 | notch474-15867108-g0 | dsr1-qwen3-8b__rec__b11 | 24 | 9/15 | 16 | 16 | 16 | yes |
| 13 Oct 13:29 | notch428-16203944-g0 | dsr1-qwen3-8b__rec__b08 | 48 | 2/46 | 32 | 32 | 32 | yes |
| 13 Oct 13:52 | notch472-15874517-g0 | dsr1-qwen3-8b__rec__b09 | 131 | 2/129 | 16 | 16 | 16 | yes |
| 14 Oct 02:06 | notch447-16203519-g0 | spec qwen35-4b__rec__b03 | 144 | 128/16 | 36 | 0 | 0 | yes |
| 14 Oct 07:32 | notch428-16253116-g0 | spec skywork-7b__rec__b18 | 139 | 70/69 | 1 | 0 | 1 | yes |
| 14 Oct 11:20 | grn022-2161094-g0 | spec qwen35-4b__rec__b00 | 47 | 7/40 | 44 | 0 | 0 | yes |
| 14 Oct 11:20 | grn022-2161094-g1 | spec qwen35-4b__rec__b18 | 105 | 21/84 | 76 | 0 | 72 | yes |
| 14 Oct 11:57 | notch371-16185263-g0 | spec gptoss-120b-high__rec__b18 | 74 | 52/33 | 0 | 0 | 0 | yes |
| 14 Oct 14:02 | notch472-15866952-g0 | spec dsr1-qwen3-8b__rec__b06 | 73 | 3/70 | 48 | 0 | 20 | yes |
| 14 Oct 14:12 | notch447-16277571-g5 | spec olmo3-7b-think__rec__b09 | 59 | 7/52 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g0 | spec qwen35-4b__rec__b18 | 81 | 33/48 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g3 | spec qwen35-4b__rec__b09 | 69 | 66/3 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g2 | spec dsr1-qwen3-8b__rec__b00 | 69 | 4/65 | 44 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g6 | spec dsr1-qwen3-8b__rec__b02 | 62 | 4/58 | 60 | 0 | 0 | yes |
| 14 Oct 14:49 | notch428-16203944-g1 | spec dsr1-qwen3-8b__rec__b09 | 139 | 5/134 | 44 | 0 | 33 | yes |
| 14 Oct 15:38 | notch447-16283156-g1 | spec qwen35-4b__rec__b24 | 127 | 19/108 | 100 | 0 | 0 | yes |
| 14 Oct 15:38 | notch447-16283156-g4 | spec dsr1-qwen3-8b__rec__b06 | 142 | 3/139 | 48 | 0 | 48 | yes |
| 14 Oct 15:38 | notch447-16283156-g6 | spec dsr1-qwen3-8b__rec__b18 | 132 | 4/128 | 88 | 0 | 84 | yes |
| 14 Oct 15:38 | notch447-16283156-g0 | spec dsr1-qwen3-8b__rec__b17 | 86 | 7/79 | 30 | 30 | 30 | yes |
| 14 Oct 22:05 | grn082-2161084-g3 | spec qwen35-4b__rec__b25 | 96 | 8/88 | 30 | 12 | 16 | NO: alone |
| 14 Oct 23:02 | notch366-16252881-g0 | spec dsr1-qwen3-8b__rec__b18 | 113 | 19/94 | 0 | 0 | 0 | yes |
| 14 Oct 23:02 | notch366-16252725-g0 | spec dsr1-qwen3-8b__rec__b27 | 76 | 76/0 | 36 | 36 | 36 | yes |
| 14 Oct 23:29 | notch366-16280812-g0 | spec dsr1-qwen3-8b__rec__b09 | 100 | 19/81 | 0 | 0 | 0 | NO: alone |
| 14 Oct 23:30 | notch366-16256359-g0 | spec dsr1-qwen3-8b__rec__b00 | 180 | 10/170 | 44 | 27 | 31 | yes |
| 14 Oct 23:30 | notch366-16264413-g0 | spec dsr1-qwen3-8b__rec__b02 | 84 | 14/69 | 60 | 60 | 60 | yes |

The `chunk-2 ids re-drawn` column sums to 586 over runs, and 550 distinct ids.

The 39 runs whose to-do list held a chunk-3 request (`redraws.py` §2, condensed the same way):

| cut (MDT) | worker | unit | in flight (reading) | engine run/wait | candidates: chunk-3 ids | lower bound | chunk-3 ids re-drawn | checks hold |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 12 Oct 23:31 | grn010-2161088-g0 | dsr1-qwen3-8b__rec__b09 | 141 | 7/133 | 16 | 0 | 16 | yes |
| 12 Oct 23:31 | grn010-2161088-g1 | olmo3-7b-think__rec__b11 | 98 | 8/90 | 0 | 0 | 0 | yes |
| 13 Oct 02:58 | grn074-2163343-g2 | dsr1-qwen3-8b__rec__b04 | 37 | 19/18 | 0 | 0 | 0 | yes |
| 13 Oct 02:58 | grn074-2163343-g1 | dsr1-qwen3-8b__rec__b07 | 73 | 7/66 | 32 | 32 | 32 | yes |
| 13 Oct 06:56 | notch368-16196028-g1 | dsr1-qwen3-8b__rec__b08 | 94 | 11/83 | 16 | 0 | 16 | yes |
| 13 Oct 06:56 | notch368-16196028-g2 | dsr1-qwen3-8b__rec__b01 | 23 | 2/21 | 16 | 16 | 16 | yes |
| 13 Oct 06:56 | notch368-16196028-g3 | dsr1-qwen3-8b__rec__b00 | 64 | 3/61 | 0 | 0 | 0 | yes |
| 13 Oct 06:57 | notch368-16196028-g0 | dsr1-qwen3-8b__rec__b09 | 68 | 3/65 | 0 | 0 | 0 | yes |
| 13 Oct 08:58 | grn010-2161088-g1 | dsr1-qwen3-8b__rec__b13 | 49 | 2/47 | 0 | 0 | 0 | yes |
| 13 Oct 10:39 | notch474-15867108-g0 | dsr1-qwen3-8b__rec__b11 | 24 | 9/15 | 0 | 0 | 0 | yes |
| 13 Oct 13:29 | notch428-16203944-g0 | dsr1-qwen3-8b__rec__b08 | 48 | 2/46 | 0 | 0 | 0 | yes |
| 14 Oct 02:06 | notch447-16203519-g1 | spec skywork-7b__rec__b08 | 119 | 33/84 | 64 | 10 | 24 | yes |
| 14 Oct 09:16 | notch426-16193485-g0 | spec skywork-7b__rec__b19 | 5 | 5/0 | 1 | 1 | 1 | yes |
| 14 Oct 11:09 | notch426-16204573-g0 | spec qwen35-4b__rec__b20 | 144 | 128/16 | 56 | 0 | 56 | yes |
| 14 Oct 11:20 | grn022-2161094-g3 | spec skywork-7b__rec__b26 | 64 | 4/60 | 52 | 52 | 52 | yes |
| 14 Oct 11:20 | grn022-2161094-g0 | spec qwen35-4b__rec__b00 | 47 | 7/40 | 0 | 0 | 0 | yes |
| 14 Oct 11:57 | notch371-16187196-g0 | spec gptoss-120b-high__rec__b19 | 118 | 9/109 | 32 | 12 | 32 | yes |
| 14 Oct 11:57 | notch371-16187196-g1 | spec gptoss-120b-high__rec__b20 | 82 | 55/17 | 0 | 0 | 0 | yes |
| 14 Oct 11:57 | notch371-16185263-g1 | spec gptoss-120b-high__rec__b21 | 68 | 8/59 | 31 | 31 | 31 | yes |
| 14 Oct 12:39 | grn030-2063860-g2 | spec olmo3-7b-think__rec__b20 | 176 | 23/153 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g5 | spec olmo3-7b-think__rec__b09 | 59 | 7/52 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g3 | spec qwen35-4b__rec__b09 | 69 | 66/3 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g2 | spec dsr1-qwen3-8b__rec__b00 | 69 | 4/65 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g4 | spec olmo3-7b-think__rec__b08 | 41 | 7/34 | 0 | 0 | 0 | yes |
| 14 Oct 14:49 | notch428-16203944-g1 | spec dsr1-qwen3-8b__rec__b09 | 139 | 5/134 | 18 | 0 | 18 | yes |
| 14 Oct 14:49 | notch428-16203944-g0 | spec qwen35-4b__rec__b14 | 96 | 35/61 | 12 | 12 | 12 | yes |
| 14 Oct 15:38 | notch447-16283156-g1 | spec qwen35-4b__rec__b24 | 127 | 19/108 | 79 | 0 | 35 | yes |
| 14 Oct 15:38 | notch447-16283156-g2 | spec dsr1-qwen3-8b__rec__b16 | 123 | 13/110 | 47 | 31 | 47 | yes |
| 14 Oct 16:06 | notch474-15863336-g0 | spec qwen35-4b__rec__b20 | 107 | 63/44 | 0 | 0 | 0 | yes |
| 14 Oct 19:06 | notch368-16279754-g0 | spec dsr1-qwen3-8b__rec__b08 | 58 | 3/55 | 64 | 0 | 0 | yes |
| 14 Oct 19:06 | notch368-16279754-g1 | spec dsr1-qwen3-8b__rec__b07 | 97 | 8/89 | 60 | 44 | 48 | yes |
| 14 Oct 22:06 | grn082-2161084-g0 | spec qwen35-4b__rec__b21 | 10 | 9/1 | 6 | 6 | 6 | yes |
| 14 Oct 23:29 | notch366-16280812-g0 | spec dsr1-qwen3-8b__rec__b09 | 100 | 19/81 | 0 | 0 | 0 | NO: alone |
| 14 Oct 23:29 | notch366-16253090-g1 | spec dsr1-qwen3-8b__rec__b08 | 231 | 13/218 | 64 | 0 | 64 | yes |
| 15 Oct 02:10 | notch472-15874517-g0 | spec dsr1-qwen3-8b__rec__b26 | 129 | 5/124 | 49 | 37 | 49 | yes |
| 15 Oct 02:31 | notch474-15863705-g0 | spec dsr1-qwen3-8b__rec__b08 | 141 | 5/136 | 64 | 0 | 0 | yes |
| 15 Oct 10:41 | notch474-15869045-g0 | help spec dsr1-qwen3-8b__rec__b08 | 20 | 2/18 | 14 | 0 | 0 | NO: inside,open,count,skipped,alone |
| 15 Oct 14:52 | notch428-16203944-g1 | spec dsr1-qwen3-8b__rec__b08 | 74 | 3/71 | 14 | 0 | 2 | NO: alone |
| 15 Oct 14:52 | notch428-16203944-g0 | spec dsr1-qwen3-8b__rec__b26 | 87 | 4/83 | 3 | 3 | 3 | yes |

The `chunk-3 ids re-drawn` column sums to 560 over runs, and 555 distinct ids.

The 28 runs whose to-do list held a chunk-4 request (`redraws.py` §2, 21 Oct, condensed the same way):

| cut (MDT) | worker | unit | in flight (reading) | engine run/wait | candidates: chunk-4 ids | lower bound | chunk-4 ids re-drawn | checks hold |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 12 Oct 23:31 | grn010-2161088-g0 | dsr1-qwen3-8b__rec__b09 | 141 | 7/133 | 43 | 0 | 43 | yes |
| 13 Oct 02:58 | grn074-2163343-g2 | dsr1-qwen3-8b__rec__b04 | 37 | 19/18 | 22 | 22 | 22 | yes |
| 13 Oct 06:56 | notch368-16196028-g2 | dsr1-qwen3-8b__rec__b01 | 23 | 2/21 | 7 | 7 | 7 | yes |
| 13 Oct 06:56 | notch368-16196028-g3 | dsr1-qwen3-8b__rec__b00 | 64 | 3/61 | 16 | 16 | 16 | yes |
| 13 Oct 06:57 | notch368-16196028-g0 | dsr1-qwen3-8b__rec__b09 | 68 | 3/65 | 32 | 0 | 32 | yes |
| 13 Oct 08:58 | grn010-2161088-g1 | dsr1-qwen3-8b__rec__b13 | 49 | 2/47 | 45 | 45 | 45 | yes |
| 13 Oct 09:36 | grn030-2063860-g2 | dsr1-qwen3-8b__rec__b00 | 37 | 27/10 | 1 | 1 | 1 | yes |
| 13 Oct 12:00 | notch474-15869045-g1 | dsr1-qwen3-8b__rec__b13 | 31 | 3/28 | 31 | 31 | 31 | yes |
| 13 Oct 13:52 | notch472-15874517-g0 | dsr1-qwen3-8b__rec__b09 | 131 | 2/129 | 32 | 32 | 32 | yes |
| 14 Oct 02:06 | notch447-16203519-g0 | spec qwen35-4b__rec__b03 | 144 | 128/16 | 56 | 0 | 44 | yes |
| 14 Oct 09:16 | notch426-16193485-g0 | spec skywork-7b__rec__b19 | 5 | 5/0 | 3 | 3 | 3 | yes |
| 14 Oct 11:09 | notch426-16204573-g0 | spec qwen35-4b__rec__b20 | 144 | 128/16 | 120 | 0 | 56 | yes |
| 14 Oct 11:20 | grn022-2161094-g0 | spec qwen35-4b__rec__b00 | 47 | 7/40 | 36 | 0 | 16 | yes |
| 14 Oct 11:57 | notch371-16187196-g0 | spec gptoss-120b-high__rec__b19 | 118 | 9/109 | 64 | 44 | 48 | yes |
| 14 Oct 11:57 | notch371-16187196-g1 | spec gptoss-120b-high__rec__b20 | 82 | 55/17 | 50 | 50 | 50 | yes |
| 14 Oct 12:39 | grn030-2063860-g2 | spec olmo3-7b-think__rec__b20 | 176 | 23/153 | 100 | 68 | 76 | yes |
| 14 Oct 12:51 | grn030-2063860-g2 | spec gptoss-120b-high__rec__b20 | 66 | 62/0 | 43 | 43 | 43 | yes |
| 14 Oct 14:02 | notch472-15866952-g0 | spec dsr1-qwen3-8b__rec__b06 | 73 | 3/70 | 56 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g5 | spec olmo3-7b-think__rec__b09 | 59 | 7/52 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g3 | spec qwen35-4b__rec__b09 | 69 | 66/3 | 0 | 0 | 0 | yes |
| 14 Oct 14:12 | notch447-16277571-g2 | spec dsr1-qwen3-8b__rec__b00 | 69 | 4/65 | 36 | 0 | 16 | yes |
| 14 Oct 14:49 | notch428-16203944-g1 | spec dsr1-qwen3-8b__rec__b09 | 139 | 5/134 | 52 | 0 | 0 | yes |
| 14 Oct 15:37 | notch447-16283156-g3 | spec qwen35-4b__rec__b22 | 117 | 18/99 | 15 | 15 | 15 | yes |
| 14 Oct 15:38 | notch447-16283156-g4 | spec dsr1-qwen3-8b__rec__b06 | 142 | 3/139 | 56 | 0 | 15 | yes |
| 14 Oct 15:38 | notch447-16283156-g0 | spec dsr1-qwen3-8b__rec__b17 | 86 | 7/79 | 44 | 44 | 44 | yes |
| 14 Oct 16:06 | notch474-15863336-g0 | spec qwen35-4b__rec__b20 | 107 | 63/44 | 76 | 17 | 30 | yes |
| 14 Oct 23:29 | notch366-16280812-g0 | spec dsr1-qwen3-8b__rec__b09 | 100 | 19/81 | 43 | 0 | 43 | NO: alone |
| 14 Oct 23:30 | notch366-16256359-g0 | spec dsr1-qwen3-8b__rec__b00 | 180 | 10/170 | 16 | 0 | 16 | yes |

The `chunk-4 ids re-drawn` column sums to 744 over runs, and 593 distinct ids.

**The 15 Oct 11:10–11:11 boundary** (`observations.md` l.144; `redraws.py`; `sources.py` §1):

- **What was in flight.** `relaunch26` stopped grn030's programme at about 11:11:10 to restart
  `giants.py` on `e6cee9c`. GPU 2's spare fleet worker, `grn030-2063860-g2`, stopped with 18
  requests of `variants_spec__dsr1-qwen3-8b__cal__b07` in flight (25 of 43 done):
  - **13 are final calibration requests:** the rephrase items `c0`, `c1`, `c2` and `c4` of
    `tm2:fc29846ba06d`, including `observations.md`'s example
    `variants|dsr1-qwen3-8b|tm2:fc29846ba06d|rephrase|c0|0`;
  - **5 are rejected rewrites** (speculative only).
- **Where they were drawn again.** The 13 were in flight on grn030's GPU 2 when it stopped. They
  were drawn again, not on grn030, but in the real phase by `grn067-2163852-g0` (H200 NVL), unit
  `variants__dsr1-qwen3-8b__cal__b03`. The worker log reads:

  ```
  [10-15 11:15:40] variants__dsr1-qwen3-8b__cal__b03: sending 13 requests (longest prompt 235 tokens)
  [10-15 11:59:14] done variants__dsr1-qwen3-8b__cal__b03: {'sent': 13, 'retried': 0, 'errors': 0, 'skipped': 0}
  ```

  - sent 11:15:39–11:15:40, records 11:37:43–11:59:14;
  - these are the only calibration records made in the real phase after `accept-cal`;
  - 12 of the 18 were being generated at the cut (engine 12 running / 6 waiting).
- **The second stop.** At 11:18:57 the giants' pp8 placement attempt stopped GPU 2's spare worker
  again, with nothing in flight: it had only stamped `variants__skywork-7b__cal__b02` done, with 0
  sent (`observations.md` l.145).

**The 17 Oct 00:59 boundary (`accept-rec1`): nothing was drawn again.** Every chunk-1 LLM-family
request had a finished speculative record before the promotion. No chunk-1 id has a speculative line
written after its promotion, and 0 chunk-1 records were made in the real phase after `accept-rec1`
(`sources.py`).

**The `accept-rec2` and `accept-rec3` boundaries (17 Oct 20:50, 18 Oct 18:56): nothing was drawn
again.** Every chunk-2 and chunk-3 LLM-family request had a finished speculative record before its
promotion. No chunk-2 or chunk-3 id has a speculative line written after its promotion, and 0
records of either chunk were made in the real phase after `accept-rec2` or `accept-rec3`
(`sources.py`).

**The `accept-rec4` boundary (21 Oct 00:47): nothing was drawn again.** Every chunk-4 LLM-family
request had a finished speculative record before its promotion. No chunk-4 id has a speculative line
written after its promotion, and 0 records of any group were made in the real phase after
`accept-rec4` (`sources.py`).

- **Fleet events after the promotion** (`observations.md` l.362–365). From 00:50 to 01:02, fleet
  workers reopened chunk-4 units, because `accept-rec4` had rewritten `variant_phase.jsonl`, and
  found every request recorded (`done ...: {'sent': 0, 'errors': 0}`). The servers of two workers
  failed to start on such units before anything was sent:
  - `grn067-2163852-g0` (gpt-oss-120b on an H200 NVL), three times, 00:50:03–00:52:34: "Free memory
    on device cuda:0 (89.0/139.8 GiB) on startup is less than desired GPU memory utilization (0.92,
    128.62 GiB)";
  - `grn086-2201267-p0` (two RTX PRO 4000, tp 2), to 00:58:41: "NCCL error: unhandled cuda error".
    `observations.md` l.364 names olmo3-7b-think. The worker log
    (`data/fleet/logs/grn086-2201267-p0.worker.log`) shows six failed starts: three on
    `variants__dsr1-qwen3-8b__rec__b01` (00:49:08–00:53:54, l.2–7), then three on
    `variants__olmo3-7b-think__rec__b01` (00:54:25–00:58:41, l.8–13), each ending in
    `SERVER DIED ... server exited rc=1`. `sources.py` §3 lists the same six server starts.
- **No request was sent and no record written.** `checks.py` (01:04:32–01:05:45) reads 0 error
  lines and 0 missing in calibration and recent chunks 1–4, and `redraws.py` (worker logs read up to
  21 Oct 01:06:03) finds no interrupted run after 15 Oct 14:52 and no run in progress.

**All variant-phase interruptions, by cause.** This covers the real and speculative phases, all
splits (`redraws.py` §1). Ids of the labelled groups are summed over events:

| cause | when | events | runs | in flight: cal | rec | pool | calibration ids re-drawn | recent chunk 1 ids re-drawn | recent chunk 2 ids re-drawn | recent chunk 3 ids re-drawn | recent chunk 4 ids re-drawn |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| allocation ended (preempted, requeued, time limit or unreachable) | 12 Oct 23:31 – 15 Oct 14:52 | 54 | 107 | 1,168 | 4,389 | 3,778 | 777 | 738 | 443 | 496 | 565 |
| runner's action carrying out the user's 14 Oct ~22:55 "use the idle cards; keep the 7 holders": notch366 holders taken off the fleet for Qwen's checks (`node.sh` TERM) | 14 Oct 23:02–23:30 | 7 | 8 | 43 | 888 | 0 | 32 | 225 | 127 | 64 | 59 |
| user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) | 13 Oct 16:25 | 4 | 4 | 8 | 0 | 270 | 8 | 0 | 0 | 0 | 0 |
| grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) | 13 Oct 09:36; 14 Oct 12:39, 12:51; 15 Oct 11:11 | 4 | 4 | 18 | 279 | 0 | 13 | 86 | 16 | 0 | 120 |
| **total** | | **69** | **123** | | | | **830** | **1,049** | **586** | **560** | **744** |

- **In total:** 10,841 requests in flight at the cuts (summed over runs) and 2,220 engine-running.
- **`sacct` per event:** PREEMPTED 45, TIMEOUT 9, CANCELLED 4 (grn023, the user's order), and 11
  with no Slurm end. Those 11 are the runner's own TERMs: grn030 ×4 and notch366 ×7. Each
  allocation end is 0–10 min after the cut.
- **One new event since the 15 Oct response** (its `redraws.py` ran at 13:05), and none since 15 Oct
  14:52: the 21 Oct run read the worker logs up to 21 Oct 01:06:03 and found no run still in
  progress (the 18 Oct run, up to 18 Oct 19:11:05, found the same). The grn030 restart of 18 Oct
  08:54 stopped its spare fleet worker with nothing in flight (`observations.md` l.175, l.179).
  Fleet workers stopped later for the rtxray sets held no unit: grn085 2161083's group workers on
  19 Oct 07:43 (l.246), grn075 2185808's `node.sh` at 10:05 (l.259), and grn083 2191864's
  `group_node.sh` and grn075 2191583's `node.sh` on 20 Oct 01:10 (l.326). From `accept-rec3`'s
  promotion to `accept-rec4`'s, no variant request outside the skipped pool was open (§4). On 15 Oct 14:52, notch428 job 16203944 (2× RTX A6000)
  reached its time limit (`sacct` TIMEOUT 14:53:00;
  `observations.md` l.148). Two speculative recent units were in flight on it:
  - `variants_spec__dsr1-qwen3-8b__rec__b08` (74);
  - `variants_spec__dsr1-qwen3-8b__rec__b26` (87).

  Those 161 in flight cost 64 chunk-1 ids and 5 chunk-3 ids a re-draw, and no calibration or
  chunk-2 id.
- **`observations.md` agrees.** `redraws.py` (21 Oct run, as on 18 Oct) finds 93 entries that name
  a variant unit and an interruption, 10 of them written after 15 Oct 13:05. They describe fewer losses: by l.172
  (a), lines with the same text within 30 min are one loss (two watchers ran from 13 Oct 19:04 until
  the runner's copy stopped on 18 Oct 02:18). 10 have no interrupted run:
  - l.53 and l.87: announcements of grn030 stops that happened later (l.58, l.118);
  - l.154–155 (notch329, job 16183837, 16 Oct 03:54), l.158–159 (notch472, 15863330, 16 Oct 10:06),
    l.160–161 (notch474, 15864180, 16 Oct 10:12) and l.167–168 (notch474, 15864180 again, 17 Oct
    18:11). gpu_watch.sh found these jobs "gone while holding" the pool units
    `variants__dsr1-qwen3-8b__pool__b38`, `__b35` and `__b34` (twice). The last worker-log line on
    each of those units is from 13 Oct 15:28, 15:32 and 15:33. Those runs were counted at their own
    cuts (l.81–83), and the pool has been skipped since 13 Oct 16:25. So nothing was in flight on
    them on 16 or 17 Oct (`redraws.py` §1). Each of these entries is written twice in
    `observations.md`.
  - The GPU watching session's correction of 18 Oct 03:15 (l.172) lists the same four losses as
    false lines (8 lines with their second copies): no request was in flight or re-drawn.
- **Outside calibration and chunks 1–4, counts only.** Chunks 5–6 (typos only) and pool carry no
  label, so `redraws.py` reconstructs no ids for them; they appear only in the `in flight` columns.


**Every interruption event** (`redraws.py --sacct` §1, run 17 Oct 16:19. The 18 Oct and 21 Oct runs
printed the same 69 events without the `sacct` column; the chunk 2 and chunk 3 columns come from the
18 Oct run and the chunk 4 column from the 21 Oct run, which repeats the other columns unchanged.
The `when` ranges above come from this table). An event is one host-job within 10 minutes. `in flight`
sums the runs' last "k in flight" readings. `engine running` is vLLM's last `Running:` reading. `[l.n]` is the line in
`data/fleet/observations.md`:

| first cut (MDT) | host-job | GPU | units (phase, cell, split, bucket): in flight | cause [observations.md line] | in flight | engine running | calibration ids re-drawn (reconstructed) | recent chunk 1 ids re-drawn (reconstructed) | recent chunk 2 ids re-drawn (reconstructed) | recent chunk 3 ids re-drawn (reconstructed) | recent chunk 4 ids re-drawn (reconstructed) | sacct: state, end (MDT) |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 12 Oct 23:31 | grn010-2161088 | L40S | dsr1-qwen3-8b__rec__b09: 141; olmo3-7b-think__rec__b11: 98 | allocation ended (preempted, requeued, time limit or unreachable) [l.50] | 239 | 15 | 0 | 18 | 50 | 16 | 43 | PREEMPTED 23:32:09 |
| 13 Oct 02:58 | grn074-2163343 | RTX PRO 6000 Blackwell Max-Q | dsr1-qwen3-8b__pool__b03: 15; dsr1-qwen3-8b__rec__b04: 37; dsr1-qwen3-8b__rec__b07: 73; olmo3-7b-think__pool__b06: 179 | allocation ended (preempted, requeued, time limit or unreachable) [l.54] | 304 | 57 | 0 | 15 | 9 | 32 | 22 | PREEMPTED 02:58:47 |
| 13 Oct 05:44 | notch428-16213687 | RTX A6000 | qwen35-4b__pool__b16: 57; qwen35-4b__pool__b17: 69 | allocation ended (preempted, requeued, time limit or unreachable) [l.55] | 126 | 89 | 0 | 0 | 0 | 0 | 0 | TIMEOUT 05:44:52 |
| 13 Oct 06:56 | notch368-16196028 | RTX A6000 | dsr1-qwen3-8b__rec__b00: 64; dsr1-qwen3-8b__rec__b01: 23; dsr1-qwen3-8b__rec__b08: 94; dsr1-qwen3-8b__rec__b09: 68 | allocation ended (preempted, requeued, time limit or unreachable) [l.56] | 249 | 19 | 0 | 51 | 16 | 32 | 55 | TIMEOUT 06:57:24 |
| 13 Oct 08:57 | grn010-2161088 | L40S | dsr1-qwen3-8b__rec__b13: 49; olmo3-7b-think__pool__b29: 104 | allocation ended (preempted, requeued, time limit or unreachable) [l.57] | 153 | 17 | 0 | 0 | 0 | 0 | 45 | PREEMPTED 08:58:45 |
| 13 Oct 09:36 | grn030-2063860 | H200 | dsr1-qwen3-8b__rec__b00: 37 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.58] | 37 | 27 | 0 | 20 | 16 | 0 | 1 | no end in 0-10 min |
| 13 Oct 09:36 | notch472-15863330 | A40 | skywork-7b__pool__b44: 96 | allocation ended (preempted, requeued, time limit or unreachable) [l.59] | 96 | 29 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 09:36:20 |
| 13 Oct 09:46 | grn076-2161091 | L40S | dsr1-qwen3-8b__pool__b21: 135; qwen35-4b__pool__b31: 90 | allocation ended (preempted, requeued, time limit or unreachable) [l.61] | 225 | 74 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 09:46:59 |
| 13 Oct 10:13 | notch474-15863336 | A40 | olmo3-7b-think__pool__b28: 64 | allocation ended (preempted, requeued, time limit or unreachable) [l.63] | 64 | 6 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 10:13:23 |
| 13 Oct 10:39 | notch474-15863705 | A40 | olmo3-7b-think__pool__b22: 73 | allocation ended (preempted, requeued, time limit or unreachable) [l.64] | 73 | 6 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 10:39:49 |
| 13 Oct 10:39 | notch474-15867108 | A40 | dsr1-qwen3-8b__rec__b11: 24 | allocation ended (preempted, requeued, time limit or unreachable) [l.64] | 24 | 9 | 0 | 0 | 16 | 0 | 0 | PREEMPTED 10:39:49 |
| 13 Oct 10:42 | notch472-15863607 | A40 | skywork-7b__pool__b44: 70 | allocation ended (preempted, requeued, time limit or unreachable) [l.65] | 70 | 65 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 10:42:56 |
| 13 Oct 10:57 | notch472-15862632 | A40 | dsr1-qwen3-8b__pool__b23: 144 | allocation ended (preempted, requeued, time limit or unreachable) [l.66] | 144 | 74 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 10:58:10 |
| 13 Oct 11:53 | notch472-15866952 | A40 | skywork-7b__pool__b44: 11 | allocation ended (preempted, requeued, time limit or unreachable) [l.67] | 11 | 11 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 11:54:20 |
| 13 Oct 11:59 | notch472-15868222 | A40 | olmo3-7b-think__pool__b22: 48 | allocation ended (preempted, requeued, time limit or unreachable) [l.69] | 48 | 9 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 12:00:31 |
| 13 Oct 12:00 | notch474-15869045 | A40 | dsr1-qwen3-8b__cal__b00: 62; dsr1-qwen3-8b__rec__b13: 31 | allocation ended (preempted, requeued, time limit or unreachable) [l.68] | 93 | 6 | 62 | 0 | 0 | 0 | 31 | PREEMPTED 12:00:40 |
| 13 Oct 13:00 | grn013-2161093 | RTX 6000 Ada | dsr1-qwen3-8b__pool__b27: 144; skywork-7b__pool__b44: 9 | allocation ended (preempted, requeued, time limit or unreachable) [l.70] | 153 | 15 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:00:51 |
| 13 Oct 13:15 | notch447-16203519 | RTX 6000 Ada | dsr1-qwen3-8b__pool__b17: 49; dsr1-qwen3-8b__pool__b18: 65; dsr1-qwen3-8b__pool__b29: 144; olmo3-7b-think__pool__b36: 80; olmo3-7b-think__pool__b40: 116; olmo3-7b-think__pool__b42: 123; qwen35-4b__pool__b44: 73 | allocation ended (preempted, requeued, time limit or unreachable) [l.72] | 650 | 115 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:16:22 |
| 13 Oct 13:15 | notch472-15862632 | A40 | olmo3-7b-think__pool__b37: 120 | allocation ended (preempted, requeued, time limit or unreachable) [l.71] | 120 | 7 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:15:58 |
| 13 Oct 13:29 | notch428-16203944 | RTX A6000 | dsr1-qwen3-8b__rec__b08: 48; olmo3-7b-think__cal__b03: 46 | allocation ended (preempted, requeued, time limit or unreachable) [l.73] | 94 | 9 | 46 | 0 | 32 | 0 | 0 | PREEMPTED 13:29:35 |
| 13 Oct 13:52 | notch472-15874517 | A40 | dsr1-qwen3-8b__rec__b09: 131 | allocation ended (preempted, requeued, time limit or unreachable) [l.79] | 131 | 2 | 0 | 32 | 16 | 0 | 32 | PREEMPTED 13:53:02 |
| 13 Oct 13:52 | notch472-15863330 | A40 | dsr1-qwen3-8b__pool__b32: 81 | allocation ended (preempted, requeued, time limit or unreachable) [l.75] | 81 | 11 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:52 | notch472-15863607 | A40 | dsr1-qwen3-8b__pool__b26: 90 | allocation ended (preempted, requeued, time limit or unreachable) [l.77] | 90 | 3 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:53 | notch472-15866952 | A40 | dsr1-qwen3-8b__pool__b31: 138 | allocation ended (preempted, requeued, time limit or unreachable) [l.78] | 138 | 5 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:53 | notch474-15863705 | A40 | dsr1-qwen3-8b__pool__b30: 122 | allocation ended (preempted, requeued, time limit or unreachable) [l.76] | 122 | 9 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:53:32 |
| 13 Oct 13:53 | notch474-15863336 | A40 | olmo3-7b-think__pool__b41: 119 | allocation ended (preempted, requeued, time limit or unreachable) [l.74] | 119 | 9 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 13:53:32 |
| 13 Oct 15:00 | notch329-16183837 | A40 | dsr1-qwen3-8b__pool__b01: 102; olmo3-7b-think__pool__b39: 61 | allocation ended (preempted, requeued, time limit or unreachable) [l.80] | 163 | 18 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:00:53 |
| 13 Oct 15:28 | notch329-16183837 | A40 | dsr1-qwen3-8b__pool__b01: 102; dsr1-qwen3-8b__pool__b38: 144 | allocation ended (preempted, requeued, time limit or unreachable) [l.81] | 246 | 80 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:29:13 |
| 13 Oct 15:32 | notch472-15863330 | A40 | dsr1-qwen3-8b__pool__b35: 130 | allocation ended (preempted, requeued, time limit or unreachable) [l.82] | 130 | 4 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:33:28 |
| 13 Oct 15:32 | notch472-15862632 | A40 | olmo3-7b-think__pool__b43: 80 | allocation ended (preempted, requeued, time limit or unreachable) [l.84] | 80 | 7 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:33:28 |
| 13 Oct 15:33 | notch474-15864180 | A40 | dsr1-qwen3-8b__pool__b34: 87 | allocation ended (preempted, requeued, time limit or unreachable) [l.83] | 87 | 17 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:33:35 |
| 13 Oct 15:38 | notch474-15866737 | A40 | dsr1-qwen3-8b__pool__b33: 112 | allocation ended (preempted, requeued, time limit or unreachable) [l.85] | 112 | 4 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:38:12 |
| 13 Oct 15:45 | notch472-15868222 | A40 | olmo3-7b-think__pool__b42: 98 | allocation ended (preempted, requeued, time limit or unreachable) [l.86] | 98 | 23 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 15:45:51 |
| 13 Oct 16:25 | grn023-2163856 | A800 40GB | dsr1-qwen3-8b__cal__b02: 8 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 8 | 6 | 8 | 0 | 0 | 0 | 0 | CANCELLED 16:26:06 |
| 13 Oct 16:25 | grn023-2163855 | A800 40GB | dsr1-qwen3-8b__pool__b24: 116 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 116 | 15 | 0 | 0 | 0 | 0 | 0 | CANCELLED 16:26:06 |
| 13 Oct 16:25 | grn023-2163854 | A800 40GB | olmo3-7b-think__pool__b37: 29 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 29 | 8 | 0 | 0 | 0 | 0 | 0 | CANCELLED 16:26:06 |
| 13 Oct 16:25 | grn023-2163857 | A800 40GB | dsr1-qwen3-8b__pool__b41: 125 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 125 | 3 | 0 | 0 | 0 | 0 | 0 | CANCELLED 16:26:06 |
| 13 Oct 19:01 | notch368-16241352 | RTX A6000 | dsr1-qwen3-8b__pool__b31: 86; dsr1-qwen3-8b__pool__b39: 69 | allocation ended (preempted, requeued, time limit or unreachable) [l.94] | 155 | 21 | 0 | 0 | 0 | 0 | 0 | TIMEOUT 19:01:52 |
| 14 Oct 02:06 | notch447-16203519 | RTX 6000 Ada | dsr1-qwen3-8b__pool__b40: 79; spec dsr1-qwen3-8b__cal__b01: 108; spec dsr1-qwen3-8b__cal__b02: 51; spec dsr1-qwen3-8b__cal__b07: 122; spec qwen35-4b__cal__b00: 56; spec qwen35-4b__rec__b03: 144; spec skywork-7b__rec__b08: 119 | allocation ended (preempted, requeued, time limit or unreachable) [l.98] | 679 | 251 | 233 | 84 | 0 | 24 | 44 | TIMEOUT 02:07:32 |
| 14 Oct 07:31 | notch428-16253116 | RTX A6000 | spec dsr1-qwen3-8b__cal__b00: 60; spec skywork-7b__rec__b18: 139 | allocation ended (preempted, requeued, time limit or unreachable) [l.100] | 199 | 73 | 48 | 101 | 1 | 0 | 0 | TIMEOUT 07:32:27 |
| 14 Oct 08:29 | notch501-16066363 | H100 NVL | spec dsr1-qwen3-8b__cal__b00: 204 | allocation ended (preempted, requeued, time limit or unreachable) [l.102] | 204 | 30 | 132 | 0 | 0 | 0 | 0 | PREEMPTED 08:30:03 |
| 14 Oct 09:16 | notch426-16193485 | A40 | spec dsr1-qwen3-8b__cal__b05: 81; spec skywork-7b__rec__b19: 5 | allocation ended (preempted, requeued, time limit or unreachable) [l.104] | 86 | 8 | 36 | 0 | 0 | 1 | 3 | PREEMPTED 09:16:55 |
| 14 Oct 11:07 | notch472-15863607 | A40 | spec qwen35-4b__rec__b12: 31 | allocation ended (preempted, requeued, time limit or unreachable) [l.106] | 31 | 25 | 0 | 1 | 0 | 0 | 0 | PREEMPTED 11:07:53 |
| 14 Oct 11:09 | notch426-16204573 | A40 | spec dsr1-qwen3-8b__cal__b05: 141; spec qwen35-4b__rec__b20: 144 | allocation ended (preempted, requeued, time limit or unreachable) [l.108] | 285 | 130 | 76 | 0 | 0 | 56 | 56 | PREEMPTED 11:09:37 |
| 14 Oct 11:20 | grn022-2161094 | RTX 4500 Ada | spec qwen35-4b__rec__b00: 47; spec qwen35-4b__rec__b18: 105; spec skywork-7b__rec__b23: 40; spec skywork-7b__rec__b26: 64 | allocation ended (preempted, requeued, time limit or unreachable) [l.110] | 256 | 37 | 0 | 4 | 72 | 52 | 16 | PREEMPTED 11:21:03 |
| 14 Oct 11:57 | notch371-16187196 | A100-SXM4-80GB | spec gptoss-120b-high__rec__b19: 118; spec gptoss-120b-high__rec__b20: 82 | allocation ended (preempted, requeued, time limit or unreachable) [l.113] | 200 | 64 | 0 | 3 | 0 | 32 | 98 | PREEMPTED 11:57:59 |
| 14 Oct 11:57 | notch371-16185263 | A100-SXM4-80GB | spec gptoss-120b-high__rec__b18: 74; spec gptoss-120b-high__rec__b21: 68 | allocation ended (preempted, requeued, time limit or unreachable) [l.112] | 142 | 60 | 0 | 46 | 0 | 31 | 0 | PREEMPTED 11:57:51 |
| 14 Oct 12:39 | grn030-2063860 | H200 | spec olmo3-7b-think__rec__b20: 176 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.118] | 176 | 23 | 0 | 64 | 0 | 0 | 76 | no end in 0-10 min |
| 14 Oct 12:51 | grn030-2063860 | H200 | spec gptoss-120b-high__rec__b20: 66 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.119] | 66 | 62 | 0 | 2 | 0 | 0 | 43 | no end in 0-10 min |
| 14 Oct 12:54 | notch474-15867108 | A40 | spec dsr1-qwen3-8b__cal__b05: 141 | allocation ended (preempted, requeued, time limit or unreachable) [l.116] | 141 | 3 | 76 | 0 | 0 | 0 | 0 | PREEMPTED 12:54:46 |
| 14 Oct 14:02 | notch472-15866952 | A40 | spec dsr1-qwen3-8b__rec__b06: 73 | allocation ended (preempted, requeued, time limit or unreachable) [l.120] | 73 | 3 | 0 | 0 | 20 | 0 | 0 | PREEMPTED 14:02:53 |
| 14 Oct 14:12 | notch447-16277571 | RTX 6000 Ada | spec dsr1-qwen3-8b__cal__b07: 96; spec dsr1-qwen3-8b__rec__b00: 69; spec dsr1-qwen3-8b__rec__b02: 62; spec olmo3-7b-think__rec__b08: 41; spec olmo3-7b-think__rec__b09: 59; spec qwen35-4b__rec__b09: 69; spec qwen35-4b__rec__b18: 81 | allocation ended (preempted, requeued, time limit or unreachable) [l.122] | 477 | 125 | 68 | 90 | 0 | 0 | 16 | TIMEOUT 14:13:03 |
| 14 Oct 14:49 | notch428-16203944 | RTX A6000 | spec dsr1-qwen3-8b__rec__b09: 139; spec qwen35-4b__rec__b14: 96 | allocation ended (preempted, requeued, time limit or unreachable) [l.124] | 235 | 40 | 0 | 0 | 33 | 30 | 0 | PREEMPTED 14:50:02 |
| 14 Oct 15:37 | notch447-16283156 | RTX 6000 Ada | spec dsr1-qwen3-8b__rec__b06: 142; spec dsr1-qwen3-8b__rec__b16: 123; spec dsr1-qwen3-8b__rec__b17: 86; spec dsr1-qwen3-8b__rec__b18: 132; spec qwen35-4b__rec__b22: 117; spec qwen35-4b__rec__b23: 92; spec qwen35-4b__rec__b24: 127 | allocation ended (preempted, requeued, time limit or unreachable) [l.126] | 819 | 91 | 0 | 12 | 162 | 82 | 74 | PREEMPTED 15:38:56 |
| 14 Oct 16:06 | notch474-15863336 | A40 | spec qwen35-4b__rec__b20: 107 | allocation ended (preempted, requeued, time limit or unreachable) [l.128] | 107 | 63 | 0 | 53 | 0 | 0 | 30 | PREEMPTED 16:06:58 |
| 14 Oct 19:06 | notch368-16279754 | RTX A6000 | spec dsr1-qwen3-8b__rec__b07: 97; spec dsr1-qwen3-8b__rec__b08: 58 | allocation ended (preempted, requeued, time limit or unreachable) [l.130] | 155 | 11 | 0 | 8 | 0 | 48 | 0 | TIMEOUT 19:07:25 |
| 14 Oct 22:05 | grn082-2161084 | RTX PRO 4000 Blackwell | spec qwen35-4b__rec__b21: 10; spec qwen35-4b__rec__b25: 96; help spec qwen35-4b__rec__b31: 1 | allocation ended (preempted, requeued, time limit or unreachable) [l.132] | 107 | 18 | 0 | 48 | 16 | 6 | 0 | TIMEOUT 22:06:14 |
| 14 Oct 23:02 | notch366-16252881 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b18: 113 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 113 | 19 | 0 | 85 | 0 | 0 | 0 | no end in 0-10 min |
| 14 Oct 23:02 | notch366-16252725 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b27: 76 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 76 | 76 | 0 | 0 | 36 | 0 | 0 | no end in 0-10 min |
| 14 Oct 23:29 | notch366-16253188 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b23: 104 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 104 | 8 | 0 | 16 | 0 | 0 | 0 | no end in 0-10 min |
| 14 Oct 23:29 | notch366-16280812 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b09: 100 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 100 | 19 | 0 | 0 | 0 | 0 | 43 | no end in 0-10 min |
| 14 Oct 23:29 | notch366-16253090 | A100 80GB PCIe | spec dsr1-qwen3-8b__cal__b07: 43; spec dsr1-qwen3-8b__rec__b08: 231 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 274 | 22 | 32 | 64 | 0 | 64 | 0 | no end in 0-10 min |
| 14 Oct 23:30 | notch366-16256359 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b00: 180 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 180 | 10 | 0 | 60 | 31 | 0 | 16 | no end in 0-10 min |
| 14 Oct 23:30 | notch366-16264413 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b02: 84 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 84 | 14 | 0 | 0 | 60 | 0 | 0 | no end in 0-10 min |
| 15 Oct 02:10 | notch472-15874517 | A40 | spec dsr1-qwen3-8b__rec__b26: 129 | allocation ended (preempted, requeued, time limit or unreachable) [l.136] | 129 | 5 | 0 | 44 | 0 | 49 | 0 | PREEMPTED 02:10:38 |
| 15 Oct 02:31 | notch474-15863705 | A40 | spec dsr1-qwen3-8b__rec__b08: 141 | allocation ended (preempted, requeued, time limit or unreachable) [l.138] | 141 | 5 | 0 | 64 | 0 | 0 | 0 | PREEMPTED 02:31:32 |
| 15 Oct 10:41 | notch474-15869045 | A40 | help spec dsr1-qwen3-8b__rec__b08: 20 | allocation ended (preempted, requeued, time limit or unreachable) [l.142] | 20 | 2 | 0 | 0 | 0 | 0 | 0 | PREEMPTED 10:42:03 |
| 15 Oct 11:11 | grn030-2063860 | H200 | spec dsr1-qwen3-8b__cal__b07: 18 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.144] | 18 | 12 | 13 | 0 | 0 | 0 | 0 | no end in 0-10 min |
| 15 Oct 14:52 | notch428-16203944 | RTX A6000 | spec dsr1-qwen3-8b__rec__b08: 74; spec dsr1-qwen3-8b__rec__b26: 87 | allocation ended (preempted, requeued, time limit or unreachable) [l.148] | 161 | 7 | 0 | 64 | 0 | 5 | 0 | TIMEOUT 14:53:00 |

### 6.5 Group workers on 24 GB card pairs (from 15 Oct 03:20, after the user asked at about 03:00 to "orchestrate for maximum GPU usage"), and their `max-num-seqs`

- **What changed.** From about 02:00 on 15 Oct, the fleet's only open work was dsr1-qwen3-8b's
  speculative phase. A single 24 GB card cannot start it, so 23 such cards sat idle. From 03:20
  they run `group_node.sh` → `group_worker.py`: one fleet worker per card group (slots `p<i>`),
  serving a single vLLM server over the group (`observations.md` l.140–141):
  - **tensor-parallel 2** on card pairs: grn083 (RTX PRO 4000 Blackwell), grn085 (same) and
    notch328 (GeForce RTX 3090);
  - **pipeline-parallel 3** on notch414's three RTX A5500.
- **Automatic routing.** From 04:45 `node.sh` hands any new multi-card allocation of 19–31 GiB
  cards to `group_node.sh` (`observations.md` l.141 (f)). Group workers on RTX PRO 4000 Blackwell
  pairs started later in five jobs (`sources.py` §3): grn086-2174000 on 15 Oct at 09:25,
  grn086-2175462 at 21:26, grn082-2184874 on 17 Oct at 17:23, grn086-2185969 on 18 Oct at 14:57
  and grn086-2201267 on 20 Oct at 15:01. The last made no kept record: its server starts of 21 Oct
  00:49–00:58 all failed before a request was sent (§6.4, the `accept-rec4` boundary).
- **What is unchanged.** Units, leases, helpers, records, model, revision, bf16 weights, prompts,
  seeds and sampling are all the fleet's own. Only the engine's parallelism differs, which is GPU
  usage. Every group worker launch uses the same vLLM binary, `aimo_envs/vllm030/bin/vllm` (77 of 77
  on 21 Oct, 68 of 68 on 18 Oct, 45 of 45 on 17 Oct; `sources.py` §3).
- **Effect on this response.**
  - **Calibration: none.** 0 kept calibration records were made by a group worker.
  - **Recent chunk 1: 217 kept records**, all dsr1-qwen3-8b (of 1,384) and all promoted, were made
    by group workers at tensor-parallel 2 (`sources.py` §3):

    | worker | cards | records | max-num-seqs of the server in force |
    | --- | --- | ---: | ---: |
    | `grn085-2161083-p3` | 2× RTX PRO 4000 Blackwell | 104 | 128 |
    | `grn083-2161086-p1` | 2× RTX PRO 4000 Blackwell | 64 | 128 |
    | `notch328-16189193-p1` | 2× GeForce RTX 3090 | 19 | 128 |
    | `notch328-16189193-p3` | 2× GeForce RTX 3090 | 18 | 128 |
    | `grn086-2174000-p1` | 2× RTX PRO 4000 Blackwell | 12 | 16 |

  - **Recent chunk 2: 172 kept records**, all dsr1-qwen3-8b (of 1,148) and all promoted, at
    tensor-parallel 2 (`sources.py` §3):

    | worker | cards | records | max-num-seqs of the server in force |
    | --- | --- | ---: | ---: |
    | `grn083-2161086-p0` | 2× RTX PRO 4000 Blackwell | 64 | 128 |
    | `grn083-2161086-p1` | 2× RTX PRO 4000 Blackwell | 64 | 128 |
    | `grn085-2161083-p3` | 2× RTX PRO 4000 Blackwell | 44 | 128 |

  - **Recent chunk 3: 62 kept records**, all dsr1-qwen3-8b (of 1,088) and all promoted, at
    tensor-parallel 2 (`sources.py` §3):

    | worker | cards | records | max-num-seqs of the server in force |
    | --- | --- | ---: | ---: |
    | `grn083-2161086-p0` | 2× RTX PRO 4000 Blackwell | 48 | 128 |
    | `grn086-2174000-p1` | 2× RTX PRO 4000 Blackwell | 14 | 16 |

  - **Recent chunk 4: 87 kept records**, all dsr1-qwen3-8b (of 864) and all promoted: 58 at
    tensor-parallel 2 and 29 at pipeline-parallel 3 (`sources.py` §3):

    | worker | cards | records | max-num-seqs of the server in force |
    | --- | --- | ---: | ---: |
    | `notch414-16274447-p0` | 3× RTX A5500 (pp 3) | 29 | 128 |
    | `notch328-16189193-p0` | 2× GeForce RTX 3090 | 21 | 128 |
    | `notch328-16189193-p2` | 2× GeForce RTX 3090 | 17 | 128 |
    | `grn085-2161083-p1` | 2× RTX PRO 4000 Blackwell | 15 | 128 |
    | `grn085-2161083-p2` | 2× RTX PRO 4000 Blackwell | 4 | 128 |
    | `grn083-2161086-p1` | 2× RTX PRO 4000 Blackwell | 1 | 128 |

  No kept record of calibration or chunks 1–3 came from the pipeline-parallel-3 worker on notch414;
  29 of chunk 4 did, recorded 15 Oct 04:11:38 to 06:53:08 (`sources.py` §2).
- **GPU claim files deleted during the rollout** (`observations.md` l.141 (e)). The idle
  `node.sh` of each of the four jobs was stopped before it had exited, and its late cleanup deleted
  the claim files `group_node.sh` had just written at the same paths (03:20–03:28). All 46 were
  rewritten by hand at 04:29. `group_node.sh` now rewrites its claims every minute, and the launch
  loop waits for `node.sh` to exit. These files only tell other sessions the cards are in use: no
  unit, request or record was affected.
- **Not checked.** The records do not carry the tp or pp degree, and no separate numerical check of
  tp = 2 or pp = 3 against tp = 1 was run (`observations.md` l.141 (d)). This concerns 217 chunk-1,
  172 chunk-2, 62 chunk-3 and 87 chunk-4 records of dsr1-qwen3-8b.
- **Correction to `observations.md` l.141 (f)** (also logged there as l.147 on 15 Oct 13:10). That
  entry says that group servers of DeepSeek-R1-0528-Qwen3-8B and Olmo-3-7B-Think started from 04:45
  use `--max-num-seqs 16`. The server logs disagree (`sources.py` §3, every group worker's engine
  commands):
  - **8 such starts came after 04:45 by 15 Oct 11:15, and 7 of them used 128:**

    | worker | model | start | max-num-seqs |
    | --- | --- | --- | ---: |
    | grn085-2161083-p1 | dsr1 | 10:55:48 | 128 |
    | grn085-2161083-p1 | dsr1 | 11:11:17 | 128 |
    | grn085-2161083-p2 | dsr1 | 11:13:30 | 128 |
    | grn083-2161086-p0 | dsr1 | 11:14:03 | 128 |
    | notch414-16274447-p0 (pp3) | dsr1 | 11:13:38 | 128 |
    | grn085-2161083-p0 | olmo | 11:13:05 | 128 |
    | notch328-16189193-p1 | olmo | 11:12:50 | 128 |
    | grn086-2174000-p1 | olmo | 11:12:01 | 16 |

  - **Why.** `group_worker.py` is not one of `fleet.CODE_FILES` (its docstring says so). Editing
    it restarts no worker, and a worker process imports it once:
    - its `KV_HEAVY_SEQS = 16` is in the file modified at 04:36:44 (committed in `299ab81` at
      04:43);
    - the grn083, grn085, notch328 and notch414 group processes started at 03:20–03:27 and have
      not restarted (one `vram=` line each), so they still run the earlier file;
    - the processes started later run the new one: grn086 (15 Oct 09:25 and 21:26, 18 Oct 14:57)
      and grn082-2184874 (17 Oct 17:23). All 10 of their dsr1 and olmo server starts use 16. Their
      Qwen and Skywork starts use 128, as the cap is for the two models of l.141 (f) only. The dsr1
      and olmo starts of grn086-2201267 (process start 20 Oct 15:01:55) on 21 Oct 00:49–00:57, which
      all failed, use 16 too;
    - the earlier processes' later dsr1 and olmo starts, up to 18 Oct 18:57:58, still use 128.
  - **Effect.** This is engine scheduling only (GPU usage). It touches no kept calibration record.
    Of the group-worker records, 12 of chunk 1 and 14 of chunk 3 were served under 16. The others
    were served under 128: 205 of chunk 1, all 172 of chunk 2, 48 of chunk 3 and all 87 of
    chunk 4.

### 6.6 Runner code changes during the phase

`runner.py` is unchanged since `f8b975b` (Response 2 §5.3). So the request payload, sampling body,
endpoint and record fields are as in Response 2. The runner-side commits in this phase are:

- `e51b79f` (12 Oct 19:42): the first `early_typos.py` (§6.1), with a `giants.py` fix;
- `381265b` (13 Oct 01:35) and `70b8dd6` (13 Oct 01:51): `collect.py`, which ran Step C;
- `f60d078`: the pool skip (§6.3);
- `f9f7307`: the speculative phase and `promote_spec` (§6.2);
- `839d770`: `early_typos.py --add-keyed` (§6.1);
- `299ab81`: group workers (§6.5);
- `db82394`, `832820a` and `e6cee9c`: `giants.py` (Instruction 3). These touch no variant
  request or record. grn030's giants restarts and two placement attempts that took GPU 2 stopped
  its GPU 2 spare fleet worker: 13 Oct 09:36, 14 Oct 12:39 and 12:51 (placement attempt), 15 Oct
  11:11, and 15 Oct 11:18:57 (placement attempt, nothing in flight) (§6.4);
- since the chunk-1 update (`6691fcb`, 17 Oct 16:43), two more `giants.py` commits (Instruction 3).
  They touch no variant request or record:
  - **`d2c3d11` (18 Oct 08:57): giants v4, scheduling only.** Chunk 4's DeepSeek part h2 (144 requests) can
    run on an h200 or an rtx node, and GLM runs first in chunk 5 on h200. Its commit message reports Instruction 3's
    32,776 requests byte-identical to v3.
    - grn030 was restarted onto it at 08:54:49–08:56:15 (`observations.md` l.173–183).
    - The restart stopped grn030's GPU 2 spare fleet worker with nothing in flight (l.175, l.179).
    - `accept-rec3` ran in this process.
  - **`bd91f4b` (18 Oct 13:56): a new role, rtxray (GLM-5.1 over a Ray cluster of sm120 cards),
    with a `kv_check.py` change.** No step name or request partition changes.
    - It (v5) was installed at 14:10 for new giants nodes. The rtx node grn074 2180246 has run it
      since 17:17 (`observations.md` l.189); grn030's running v4 process does not load it
      (`RUNNER_STATUS.md`, 18 Oct 14:00 update, 14:10 entry).
    - In the `giants.py` diff since `6691fcb`, the `accept-rec<c>` steps still call
      `accept_and_request(1, chunk=c)`; only their roles changed.
- since the chunk-3 update (`545fb23`, 18 Oct 20:21), five more `giants.py` commits (Instruction 3),
  all scheduling, placement or hardware. None changes a step name, a request set or STEPS_VERSION 4:
  - `fe21e18` (19 Oct 01:03): rtxray GLM placement sized for 8× RTX PRO 4000 + 8× RTX PRO 6000;
  - `225bf63` (19 Oct 01:24, v5.1): DeepSeek on the rtx role gets a checked fp8 KV cache at 40
    sequences; also `kv_check.py`, and `runner_watch.py` (monitoring);
  - `46ead66` (19 Oct 16:11, v5.3): rtxray may run DeepSeek's recent checks; its commit message
    reports the request sets (32,776) byte-identical;
  - `d315da3` (19 Oct 21:37): `giants.py` imports on Windows too (the response scripts import it
    for `chunk_of`); on Linux the values are unchanged;
  - `a11aad7` (19 Oct 22:46): defers `pv-rec5/6-*`, `accept-rec5`, `accept-rec6` and
    `accept-final` (user decision of 19 Oct 22:50; §6.8).
- not committed at this update (made on 21 Oct for `accept-rec4`; §6.7):
  - `giants.py`: `DEFERRED` gains `pv-rec4-deepseek-h2`; `UNCHECKED = frozenset({"hmmt-nov-2025:27"})`;
    `panel_records_through` skips the records of `UNCHECKED` problems, so no accept view holds
    them. Response 3's `stepc_status.py` prints the working copy's sha256 as `437828de…`, modified
    21 Oct 01:04:24, which is after `accept-rec4` (00:45:58–00:47:02).
  - `cpu_step.py` (new): runs one of giants' CPU steps on its own, under the step's lease, and
    writes its done marker. It refuses while a giants node is alive, a dependency is unsettled, the
    step is done or deferred, or another holds the lease. It runs the step's own function, so the
    accept, its view and `variant-requests` are giants.py's (its docstring).
- monitoring and dispatch only, writing no request or record:
  - `e53d56c` and `fd50f87` (`gpu_watch.sh`), `98cae3d` (`status.py`), `7d6a1b8` (a dispatcher
    task list);
  - `94b4d6b` (this response's first commit: `runner_watch.py`);
  - since then: `3db70e2` (15 Oct 16:50), `27c9ee4` (16 Oct 00:21; with `runner_watch.py`),
    `cef107b` (16 Oct 09:50), `4d51e10` (17 Oct 15:51) and `35476d7` (18 Oct 08:26, with its test
    `test_gpu_watch.sh`), all `gpu_watch.sh`;
  - not in a commit:
    - the runner's own `gpu_watch.sh` copy was stopped on 18 Oct at 02:18;
    - a small CUDA context holds grn030's GPU 2 from 02:23 until its job ends, so that TimeWarp's
      auto-recycle never sees all 8 cards empty (`observations.md` l.171);
    - 18 Oct 08:28–13:43, GLM-5.1 off-Hopper tests by the orchestrating session (user-authorized):
      T1–T3 on grn067 2163852's own H200 NVL cards, grn077 2063875's and grn073 2185614's RTX PRO
      6000s; TimeWarp's auto-recycle released grn077 2063875 at 08:41:10 after T2 left it idle
      (`observations.md` l.206–211, from `data/fleet/ORCHESTRATOR_STATUS.md`);
    - 18 Oct from 13:13 (user-authorized): the orchestrating session's same-architecture sm120 Ray
      test of a truncated GLM-5.1-FP8 on card 3 of grn082 job 2184874 (group pair `p1`, §6.5) and
      card 0 of grn073 job 2185614 (`grn073-2185614-g0`) (`observations.md` l.184–188).
    - None of these tests wrote a record, lease or marker, and nothing of the run was stopped or
      moved for them. The fleet had no variant work from 17 Oct 21:05 to 18 Oct 18:57, and none of
      these jobs made a kept record of calibration or chunks 1–3.
    - 19 Oct 15:11–15:43: the orchestrating session's DeepSeek tests T5 and T6 on grn073's RTX PRO
      6000 and card 3 of grn082 2184874 (Response 3 cites them: `response_3/code/offhopper/`). No
      test touched a giants lease, marker or record, and no request of the experiment was answered
      by their servers (its README). The fleet had no open variant work then (§6.4).

No runner change between the five Step A runs alters the form of a variant request or record.
`giants.py` changed only in step order, roles, placements and, at `accept-rec4`, which panel
records an accept reads (`UNCHECKED`, §6.7). The `accept` and `variant-requests` commands its accept
steps run are `scripts/pipeline.py`'s (unchanged, §2), and `cpu_step.py` runs the same giants
function. `fleet.py`, `runner.py`, `spec_variants.py`, `early_typos.py` and `collect.py` are as
above.

### 6.7 Recent chunk 4 accepted without `hmmt-nov-2025:27`, through `cpu_step.py` (user decision, 21 Oct ~00:42)

- **Why chunk 4 could not be completed as planned** (Instruction 3; Response 3 has the detail).
  Chunk 4's DeepSeek part h2 (`pv-rec4-deepseek-h2`, 144 requests on `hmmt-nov-2025:27` and
  `hmmt-nov-2025:5`) had 85 of 144 recorded when grn030's job 2063860 reached its wall on 19 Oct at
  13:23:27 (`observations.md` l.294–295). A 16-stage rtxray set sent the 59 open requests on 20 Oct
  at 01:34:40. One of its jobs, grn075 2185808, was preempted at 02:57:35, and the runner stopped the
  set at 03:00:38 with 0 of 59 recorded (l.332–347). The 59 are all `hmmt-nov-2025:27`'s;
  `hmmt-nov-2025:5` is complete (l.348). No allocation held since could host DeepSeek (l.349, l.351).
- **The decision.** On 21 Oct at about 00:42, in the runner session, the user chose the option
  "Close chunk 4 now (Recommended)" (`observations.md` l.350), worded as: "Count
  hmmt-nov-2025:27's chunk-4 rewrites as unconfirmed (no DeepSeek check) and report that as a
  deviation. Then run accept-rec4. Its variants are already done, so Responses 3/4 and RESULTS.md
  can be updated and pushed today." (`data/response_runs/20261021/BRIEF.md`).
- **How it was carried out** (`observations.md` l.352–361):
  - `pipeline.panel_confirms` needs all three panel models and takes each one's modal answer over
    the samples present; five of the problem's 16 chunk-4 rewrites had one DeepSeek sample of 4
    (l.352). So `giants.py` now leaves `UNCHECKED = {hmmt-nov-2025:27}` out of every accept view,
    and defers `pv-rec4-deepseek-h2` (§6.6). Left out of `accept-rec4`'s view: that problem's 64
    GLM, 64 Qwen and 5 DeepSeek records, all error-free and kept in the part files (l.356; Response
    3's `stepc_status.py` prints the same 64, 5 and 64).
  - The check before it (00:44): of chunk 4's 904 panel requests per model, GLM and Qwen had 904
    error-free records and DeepSeek 845; the 59 missing were all `hmmt-nov-2025:27`'s (l.355).
  - No giants node was alive, so `cpu_step.py` ran `accept-rec4` on granite2 under the step's lease:
    giants' own `accept_and_request(1, chunk=4)`, 00:45:58–00:47:02 (64 s; marker `accept-rec4.done`
    "granite2-nojob-giants"). Its log, `aimo_logs/accept_rec4_cpu_step.log`, is copied unchanged to
    `data/fleet/logs/granite2-nojob-giants.log` (§3 quotes it). The derived files and
    `variant_phase.jsonl` from before it are copied to `data/fleet/before_accept_rec4_20261021/`,
    with `SHA256SUMS` (l.357).
  - The promotion that followed was written by the fleet worker `grn074-2195504-g1` (3,824
    records), and `spec_variants.py --verify` and `early_typos.py --verify` found 0 not matching,
    0 missing and 0 different (l.359–360; §6.1, §6.2).
- **Effect on Instruction 4.**
  - `hmmt-nov-2025:27` has no selected rewrite of an LLM family: its rewrites passed the checks
    (rephrase 5, rename 5, domain 1, distract 5) and none was confirmed or selected (Response 3's
    `gm1_calibration.py` §7.4). So Step A wrote no LLM-family request for it. Its typo requests are
    in the file, as for every problem on the pairs solved at least once, and all have records (§4,
    check 1).
  - Any speculative record of those rewrites stays in `parts/variants_spec`, never promoted, since
    their requests are not in the real file (§6.2).
  - Every label row of `hmmt-nov-2025:27` has at most the typos family, so none is labelled. Those
    rows are among chunk 4's 38 typos-only and 45 no-family rows (§5); `checks.py` does not print
    their number.
  - No other chunk-4 request, record or label depends on the decision: every other chunk-4
    problem's rewrites had all their panel records when `accept-rec4` ran (l.355), and Step A only
    added requests (§3).

### 6.8 Recent chunks 5 and 6 not accepted (user decision, 19 Oct 22:50)

- **The decision**, relayed verbatim by the GPU watching orchestration session: "Please complete
  chunk 4. No need to do 5,6. Then end the experiments, and push the changes to github in markdown
  files." (`observations.md` l.321).
- **How.** `giants.py` `a11aad7` defers `pv-rec5-*`, `pv-rec6-*`, `accept-rec5`, `accept-rec6` and
  `accept-final` (§6.6). Panel records already made stay as they are: `pv-rec5-glm` 171 of 1,116,
  and `pv-rec5-qwen` and `pv-rec6-qwen` complete (l.322). They are in the part files and in no
  accept view (Response 3).
- **Effect on Instruction 4.** No LLM-family request of chunks 5–6 entered the request file. Their
  4,096 typo requests (43 problems, 256 pairs) are among the early ones (§6.1) and all have an
  error-free record (§4, check 1). In `labels.parquet`, chunks 5–6 have 256 typos-only rows and 73
  rows with no family (pairs not solved at least once), so none of their pairs is labelled (§5).
  Any speculative record of their rewrites stays in `parts/variants_spec`, never promoted (§6.2).
- **With the pool (§6.3) and `hmmt-nov-2025:27` (§6.7), this is all that was not done.** The recent
  split is labelled for chunks 1–4 of 6, and the experiments ended with this decision: no variant
  work is left to run.

### 6.9 Carried over from Responses 1 and 2, unchanged

- The tokenizer and decoding path, and the HTTP server with every sampling parameter sent
  explicitly (Response 1 §7.2–7.3).
- Per-worker record parts are merged by `collect.py` into
  `data/records/variants/<model_key>.jsonl`. It concatenates whole lines in sorted part-name order,
  and `pipeline.load_records` keeps the last error-free line per `request_id`.

## 7. Observations

1. **Duplicate speculative draws after `accept-cal`** (not acted on).
   - **What happened.** `grn085-2161083-p1` (two RTX PRO 4000) took
     `variants_spec__dsr1-qwen3-8b__cal__b07` at about 11:11:17 and sent 18 requests at 11:12:42.
     That list matches the file *before* `accept-cal`: the 13 final calibration ids plus the 5
     rejected rewrites. Under `accept-cal`'s file only the 5 were open, because the speculative
     phase skips requests already in the real file (`fleet.units`).
   - **What it produced.** The run finished at 15:08:50. `data/fleet/logs/grn085-2161083-p1.worker.log`
     (l.611, read 17 Oct 16:23) has
     `done variants_spec__dsr1-qwen3-8b__cal__b07: {'sent': 18, 'retried': 0, 'errors': 0, 'skipped': 0}`.
     It wrote all 18 speculative lines (`sources.py` §3: 18 calibration lines by group workers, 13
     of them in the final file):
     - 13 are duplicates of final calibration ids already kept from `grn067-2163852-g0`
       (`redraws.py`: 13 calibration ids with a finished draw after the kept one, all by this
       worker);
     - 5 are rejected rewrites, for example `...|rename|c4|3`.
   - **Why it cannot change a label.** `promote_spec` copies only a request with no real record,
     and Step C reads only `data/records/variants/`. The cost is GPU time.
   - **Cause: not verified.** One possibility is a stale view of `variant_phase.jsonl` on that
     node. The file was rewritten at 11:11:09, about 8 s before the list was built.
   - **Not repeated at `accept-rec1` … `accept-rec4`.** No chunk-1, chunk-2, chunk-3 or chunk-4 id
     has a speculative line written after its promotion, and none has a finished draw after its
     kept one (`sources.py`, `redraws.py`).
2. **gpt-oss-120b's MXFP4 backend differs by card type** (`server_logs.py`, all phases):
   - RTX PRO 6000 Blackwell: `FLASHINFER` attention, `MARLIN` MoE;
   - A100, PCIe and SXM4: `TRITON_ATTN`, `MARLIN`;
   - H200 and H200 NVL: `FLASH_ATTN`, `TRITON`.

   Base records came only from RTX PRO 6000 and A100 (Response 2 §4). Kept rewrite records came
   from all four types (§2). The H200 / H200 NVL share (`sources.py` §2):
   - calibration: low 216, medium 424 and high 580 records (64 + 152, 392 + 32, 580 + 0);
   - chunk 1: low 128, medium 160 and high 192 (128 + 0, 144 + 16, 128 + 64);
   - chunk 2: low 192, medium 144 and high 324 (192 + 0, 128 + 16, 144 + 180);
   - chunk 3: low 192, medium 160 and high 296 (176 + 16, 144 + 16, 192 + 104);
   - chunk 4 (H200 NVL + H200): low 128 + 0, medium 144 + 0 and high 144 + 103.

   Draws are not bitwise reproducible across kernels in any case (Response 2, Observation 3).
3. **`max_drop_family` takes the first family on a tie.** `pipeline.py` uses
   `max(drops, key=drops.get)`, so ties go in the order rephrase, rename, domain, distract, typos.
   Among rows with ≥ 3 families (`checks.py`):
   - calibration: 63 of the 97 robust rows are ties; 57 of the 64 robust rows recorded as
     `rephrase` are ties; 6 of 51 spurious and 9 of 36 in-between rows are ties;
   - recent chunk 1: 43 of the 67 robust rows are ties; 38 of the 39 robust rows recorded as
     `rephrase` are ties; 4 of 37 spurious and 10 of 35 in-between rows are ties;
   - recent chunk 2: 57 of the 86 robust rows are ties; 48 of the 52 robust rows recorded as
     `rephrase` are ties; 0 of 19 spurious and 0 of 13 in-between rows are ties;
   - recent chunk 3: 57 of the 72 robust rows are ties; 52 of the 56 robust rows recorded as
     `rephrase` are ties; 3 of 17 spurious and 5 of 22 in-between rows are ties;
   - recent chunk 4: 20 of the 45 robust rows are ties; 17 of the 22 robust rows recorded as
     `rephrase` are ties; 1 of 13 spurious and 6 of 20 in-between rows are ties.

   Read the column with the tie in mind. `checks.py` prints the full tables.
4. **`observations.md` items this response corrects:**
   - l.141 (f), on `max-num-seqs` (§6.5);
   - l.144's "now the only 13 ... without a record". That was true at 11:11; all 13 have records
     since 11:59:14 (§6.4);
   - the 16:40 in `fleet.py`'s `SKIPPED` comment (§6.3);
   - l.364 names only olmo3-7b-think for `grn086-2201267-p0`'s failed starts of 21 Oct. Its worker
     log shows three failed starts on a dsr1-qwen3-8b unit first, then three on an olmo3-7b-think
     unit (§6.4, the `accept-rec4` boundary). Nothing was sent in either case.
5. **`keyed` equals `completions` in the variant summary.** Step A makes requests only on keyed
   pairs, so every variant record is graded.

## 8. Files

### Files in Response_for_experiments/response_4/

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_4/graded_base.parquet` | 1191261 | `98fd9aed59103783edca81484c223975cf32ffb09fc02d24fde974893f84f729` |
| `Response_for_experiments/response_4/graded_variant_phase.parquet` | 2820563 | `025380cf0b4363f77e5f734cf0283107815a186a368481761f8b07a5265aa230` |
| `Response_for_experiments/response_4/labels.parquet` | 57086 | `a532ca4250af74ab7d33fa17127e4ebaa6b2925b019a82d1288f39b5e1ec84f0` |
| `Response_for_experiments/response_4/sha256.md` | 1658 | `10cdd258b64680ce418fc867dc11c34ba1a89029305ac68c0e23f0541ffa2568` |
| `Response_for_experiments/response_4/variant_summary.csv` | 831 | `337d8c52e981533ae2ca32caed4ee57094df567c5d159fc3acd237c413d153b4` |

The other four rows are `collect.py 4`'s list of 21 Oct (`collect4_rec4.out`, and
`response_4/sha256.md`, which it wrote). `sha256.md` cannot list itself, so its row is `sha256sum`,
run for this update on 21 Oct. `graded_base.parquet` is unchanged since 15 Oct; the other three
changed with `accept-rec4` and the fourth Step C.

- **`labels.parquet`:** 4,683 rows, one per keyed (problem, model) pair, all splits. Columns:
  - base: `base_n`, `base_correct`, `base_acc`, `base_truncated`;
  - per family: `<family>_variants`, `_n`, `_acc`;
  - `families_present`, `max_drop`, `max_drop_family`;
  - `label_official_cuts`: True = robust, False = spurious, null when `max_drop` is in between or
    the pair has fewer than 3 families;
  - `split` and `template_overlaps_calibration` (for grouping and filtering). A recent row's
    chunk is `giants.py`'s `chunk_of(problem_id)` (`code/chunks.py`). Labels exist only in
    calibration and recent chunks 1–4; `hmmt-nov-2025:27`'s rows are unlabelled (§6.7).
- **`graded_variant_phase.parquet`:** 90,717 rows, one per request with an error-free record, all
  splits. It holds request fields, `finish_reason`, token counts, `engine`, `seconds`, `utc`,
  `answer`, `gold`, `answered`, `truncated` and `correct`, and no text.
- **`graded_base.parquet`:** 37,632 rows, base graded with the final keys, written by Step A. Same
  columns. It is unchanged since 15 Oct.
- **`variant_summary.csv`:** the table in §4.
- **`sha256.md`:** `collect.py 4`'s lists, the response files and the raw records below. The
  `code/` list is only here.

### Code (`Response_for_experiments/response_4/code/`)

These scripts are read-only, run on CPU with the repository's `.venv`, resolve their own paths
(any working directory) and never read official labels. `sources.py` and `redraws.py` import
Response 2's `code/common.py`, which provides the kept-record rule, the time helpers and the
host → GPU map that they extend. The variant summary, the labels table and the file hashes come from
`Response_for_experiments/response_1/code/collect.py 4`.

- **`chunks.py`:** the group of a request or label row: calibration, recent chunks 1, 2, 3 and 4
  (each accepted chunk a group of its own), recent chunks 5–6, and pool. It imports `chunk_of`
  read-only from the runner's `giants.py`; `checks.py`, `sources.py` and `redraws.py` use it.
  `giants.py` imports `runner.py`, which reads vLLM's version at import. The CPU `.venv` has no vLLM,
  so only that one lookup is answered with a placeholder during the import. Each script sets
  `sys.dont_write_bytecode` before importing `chunks.py` or `pipeline.py`, so no bytecode is written
  next to them.
- **`grading_change.py`:** §3, how many requests the grading change of 14 Oct added.
- **`checks.py`:**
  - §1, §3, §4 and §5: the request file by group and what the accept steps added, and Instruction 4
    §4 checks 1–3 per group;
  - the record files and the four snapshot copies against their listed sha256s (§8);
  - the label tables of calibration and recent chunks 1, 2, 3 and 4, and of the five together;
  - the reconciliation of the printed `labelled` column by group;
  - the `max_drop_family` ties (§7.3).
- **`sources.py`:**
  - §2: hardware, `max_tokens`, engine field, engine commands, dates;
  - §4: records by route;
  - §6.2: the five promotions and their checks;
  - §6.5: group workers, their engine commands and binaries;
  - §7.1–7.2.
- **`redraws.py`:** §6.4, the interrupted runs, the reconstruction and its checks, per cell and per
  cause, for calibration and recent chunks 1, 2, 3 and 4. With `--sacct` it also matches each
  allocation end in `sacct` (read-only).

**Changed on 18 Oct for chunks 2 and 3** (file mtimes 19:36–19:37, before that day's runs):

- **`chunks.py`:**
  - `ACCEPTED_CHUNKS = (1, 2, 3)`, and each accepted chunk is now a group of its own ("recent
    chunk 1", "recent chunk 2", "recent chunk 3"); the rest of recent is "recent chunks 4-6";
  - a new `ACCEPTS` lists the accept steps whose Step A rewrote the request file: `accept-cal`,
    `accept-rec1`, `accept-rec2`, `accept-rec3`.
- **`sources.py`:**
  - one "real phase after <accept>" route per accept step;
  - a promotion batch is the last accept step at or before it.
- **`redraws.py`:**
  - a run's unit membership uses each `accept-rec<c>`'s file, rebuilt as the final file less the
    LLM-family requests of the chunks accepted after it;
  - it prints each rebuilt file's row count: 83,808 at `accept-rec1`, 89,680 at `accept-rec2` and
    95,472 at `accept-rec3`, the counts Step A logged.
- **`checks.py`:**
  - the 17 Oct snapshot copy is checked against `6691fcb`'s `sha256.md`;
  - the 18 Oct copy is checked against the working tree's `sha256.md`.

**Changed on 21 Oct for chunk 4** (`git diff` against `545fb23`):

- **`chunks.py`:**
  - `ACCEPTED_CHUNKS = (1, 2, 3, 4)`, so "recent chunk 4" is a group of its own and the rest of
    recent is "recent chunks 5-6"; `ACCEPTS` gains `accept-rec4`;
  - `ACCEPT_LOGS`, `accept_log` and `step_of`: each accept is read from its own giants log, which is
    `data/fleet/logs/granite2-nojob-giants.log` for `accept-rec4` (written through `cpu_step.py`)
    and `grn030-2063860-giants.log` for the others. `accept-rec4`'s step line ends with a
    "(cpu_step.py, lease ...)" suffix, which `step_of` accepts.
- **`sources.py` and `redraws.py`:** read each accept step's time from its own log through
  `accept_log` and `step_of`, instead of grn030's log alone. `sources.py`'s heading no longer says
  "partial response"; `accept-rec4` has no next step, so its "next step at" reads "-".
- **`checks.py`:** `SNAPSHOTS` gains `variants_snapshot_20261021_0055`, checked against the working
  tree's `sha256.md`; the 18 Oct copy is now checked against `545fb23`'s. Its docstring no longer
  says "partial".

The response cites these runs, all on 21 Oct unless marked. Their outputs are kept on the runner's
machine in `data/response_runs/20261021/` (`SHA256SUMS` inside; not committed):

- `collect.py 4` (`collect4_rec4.out`, 00:49–00:51), the fourth Step C;
- `checks.py` (01:04:32–01:05:45), `grading_change.py` (output written by 01:06:05; the script did
  not change), `redraws.py` without `--sacct` (by 01:07:39) and `sources.py` (01:09:06–01:09:41),
  each after the changes above;
- Response 3's `gm1_calibration.py` (run 21 Oct 01:07:40) and `stepc_status.py`, for the
  `scripts/pipeline.py` and `giants.py` hashes and the `accept-rec4` view (§2, §6.6, §6.7);
- `sha256sum` of `response_4/sha256.md` and of the `code/` files below, for this update;
- from 18 Oct (`data/response_runs/20261018/`, `observations.md` l.212): `sha256sum -c` at
  19:21–19:22 on the base records against Response 2 §7 and on `graded_base.parquet`, and
  `sha256sum` of `scripts/pipeline.py` at 19:24;
- from 17 Oct, not re-run:
  - Response 2's `code/server_logs.py` at 16:06;
  - `spec_variants.py --verify` and `early_typos.py --verify` at 16:07. Their values after
    `accept-rec2`, `accept-rec3` and `accept-rec4` are the runner's, logged in `observations.md`
    (l.169, l.202, l.360);
  - `redraws.py --sacct` at 16:19, for the `sacct` column of §6.4.

The 15 Oct runs are in this response's first version (`94b4d6b`), the 17 Oct runs in `6691fcb`,
and the 18 Oct runs in `545fb23`.

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_4/code/checks.py` | 31796 | `c86b97f041281d590d2d87038d5928c4453fb98cc39a580510e430d8d5be0f33` |
| `Response_for_experiments/response_4/code/chunks.py` | 4060 | `13c28c637f8a1b3192dbe6f7cd2b751b4090274e5dcc43c2c294cafaa9c7fc73` |
| `Response_for_experiments/response_4/code/grading_change.py` | 2840 | `e5566352cc273d5298e364e039c09e441f38fc8b1025392b296a9870767978f0` |
| `Response_for_experiments/response_4/code/redraws.py` | 55251 | `ccb6591b7f0d08815ca38e416c786ffe89f3dd724583e3020e3646c552f113ef` |
| `Response_for_experiments/response_4/code/sources.py` | 39386 | `63497514f08a0ba504a93b8a4fb9d877f16fab1761ed8f37c36a497a7bf74611` |

The runner code this response cites, as of this update (`sha256sum`, 21 Oct):
`Response_for_experiments/response_1/code/giants.py` `437828de61fecfcde0cd62bf3dd6bb12e5548bbbf8de610c19cf8882b8ef6588`
(the same as Response 3's `stepc_status.py` prints) and `Response_for_experiments/response_1/code/cpu_step.py`
`39920dfdb24c592d69c40db705fe7392d546ed1e6c0a18b21f66c5b0779e6e55` (new, not yet committed).

### Kept on this machine (not committed)

The hashes are as `collect.py 4` printed them on 21 Oct (`collect4_rec4.out`; the same in
`response_4/sha256.md`). They describe the snapshot Step C labelled:

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/variants/dsr1-qwen3-8b.jsonl` | 1251437919 | `7dee10e252cc5c68c424029c869b7ea86673fe34fd82e353ae74992ddbe5f704` |
| `data/records/variants/gptoss-120b-high.jsonl` | 361976000 | `6d417ae839fd502d85204fc923726b2cd91cb314b1830fe5d4aa1a9e753613fb` |
| `data/records/variants/gptoss-120b-low.jsonl` | 61785774 | `b25ff413a1ea9e05716e6039db3de09b5e366f9ddfbf906ab78cde388e535f1b` |
| `data/records/variants/gptoss-120b-medium.jsonl` | 186203470 | `1ec6b914738a46547a2717629c3308e1b8a12cb2b154061cc26a5d3c8b2a0eb1` |
| `data/records/variants/olmo3-7b-think.jsonl` | 615911734 | `5780438a1ac2f6f18fdd765952deaf8852902e3309b58fce4af4ddd02a1c06cb` |
| `data/records/variants/qwen35-4b.jsonl` | 1137019520 | `d8b9eae83d8548c8af17ffdf5cc9c8d2980d03cb4db2636b1140075dc546df2e` |
| `data/records/variants/skywork-7b.jsonl` | 383110263 | `7d271390beb6275198934c15a1d4d93194012c014a54a4a02c8faf8152d0e57e` |

- **Copies of all four labelled snapshots are kept.** `checks.py` hashed all four on 21 Oct
  (01:04:32–01:05:45):
  - **`data/records/variants_snapshot_20261021_0055/`:** the files above, copied after the fourth
    Step C. All 7 copies have the sha256s of this table, and its `SHA256SUMS` lists the same
    sha256s.
  - **`data/records/variants_snapshot_20261018_1900/`:** the files of the third Step C. All 7 copies
    have the sha256s of that response version's `sha256.md` (`545fb23`).
  - **`data/records/variants_snapshot_20261017_0105/`:** the files of the second Step C. All 7
    copies have the sha256s of `6691fcb`'s `sha256.md`.
  - **`data/records/variants_snapshot_20261015_1201/`:** the files of the first Step C. All 7
    copies have the sha256s of `94b4d6b`'s `sha256.md`.

  So every labelled version stays reproducible.
- **The merged files.** Each is the byte concatenation, in sorted order, of the per-worker parts
  under `data/fleet/parts/variants/<model_key>/`, rewritten by each `collect.py 4`. On 21 Oct
  `checks.py` re-hashed the files on disk and they matched this table. No variant work is left to
  run (§1), so no part is expected to grow; the snapshot copy holds these bytes in any case.
- **Also kept, not merged:**
  - the speculative parts (`data/fleet/parts/variants_spec/`), with every speculative record that
    was not promoted (§6.2);
  - the id sidecars (`data/fleet/ids/`);
  - `data/fleet/spec/promoted.tsv` (31,795 rows);
  - the early typo files (`data/fleet/early_typos/`);
  - `data/fleet/before_accept_rec4_20261021/`: the derived files and `variant_phase.jsonl` as they
    stood before `accept-rec4`, with `SHA256SUMS` (§6.7).
- **The base records** Step A and Step C read are Response 2 §7's files: byte-identical on 18 Oct
  (`sha256sum -c`), and Step A's `graded_base.parquet` of 21 Oct is unchanged (§3).
