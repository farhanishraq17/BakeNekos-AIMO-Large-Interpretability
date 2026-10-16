# Response 4 — Variant phase: sample every model on the accepted rewrites, and label (M2) — *partial*

Run on CHPC (University of Utah) granite and notchpeak, 12–15 Oct 2026, by the team's Claude Code
session on the runner's side. Times are MDT (UTC−6).

**Partial: calibration is complete and labelled for all 7 cells.** All 13,024 calibration requests
have an error-free record. Recent has only its typo requests so far, because its rewrites enter the
request file at Instruction 3's `accept-rec` chunks. Pool variant units are skipped by the user's
decision (13 Oct 16:25; §6.3). Step C ran on 15 Oct at 12:01–12:02. The checks in this response were
re-run on CPU at 12:35–12:39, and `redraws.py --sacct` again at 13:05 after its cause labels were
reworded (§6.4).

## 1. Summary

- **Requests built.** Step A (15 Oct 11:10:50) wrote 77,040 requests: calibration 13,024, recent
  12,576 and pool 51,440. 4,218 of the 4,704 (problem, model) pairs were solved at least once (§3).
- **Grading change of 14 Oct** (`aab7dac`: 14 Oct 04:44 in the team's time zone, 13 Oct 16:44 MDT).
  It added **0** requests and removed 0 (§3).
- **Calibration is complete in every cell**, with 0 error lines, 0 duplicates and 0 extra records
  (`code/checks.py`):

  | `model_key` | calibration requests | with an error-free record | calibration pairs with requests |
  | --- | ---: | ---: | ---: |
  | qwen35-4b | 1,976 | 1,976 | 33 |
  | skywork-7b | 1,636 | 1,636 | 27 |
  | olmo3-7b-think | 1,868 | 1,868 | 31 |
  | dsr1-qwen3-8b | 1,976 | 1,976 | 33 |
  | gptoss-120b-low | 1,616 | 1,616 | 27 |
  | gptoss-120b-medium | 1,976 | 1,976 | 33 |
  | gptoss-120b-high | 1,976 | 1,976 | 33 |
  | **all** | **13,024** | **13,024** | **217** |

- **Calibration labels** (`label_official_cuts`, which needs ≥ 3 families). 184 calibration rows
  have ≥ 3 families: **148 are labelled** (97 robust, 51 spurious) and 36 fall in between, which
  leaves them unlabelled under the organizers' cuts (§5).

  | `model_key` | pairs | ≥ 3 families | labelled (robust + spurious) | robust | spurious | in between |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | qwen35-4b | 33 | 28 | 22 | 16 | 6 | 6 |
  | skywork-7b | 33 | 23 | 19 | 10 | 9 | 4 |
  | olmo3-7b-think | 33 | 26 | 18 | 13 | 5 | 8 |
  | dsr1-qwen3-8b | 33 | 28 | 20 | 9 | 11 | 8 |
  | gptoss-120b-low | 33 | 23 | 19 | 9 | 10 | 4 |
  | gptoss-120b-medium | 33 | 28 | 25 | 18 | 7 | 3 |
  | gptoss-120b-high | 33 | 28 | 25 | 22 | 3 | 3 |
  | **all** | **231** | **184** | **148** | **97** | **51** | **36** |

- **The printed `labels` table must not be read as calibration-only.** Its `labelled` column counts
  every pair with *any* variant family, so it includes recent and pool pairs that so far have the
  typos family only. All of its robust and spurious counts are calibration (§5).
- **Still incomplete:**
  - **Recent.** The typo requests are all recorded: 12,576 of 12,576. The four LLM families are not
    in the request file yet. Their speculative records wait to be promoted at `accept-rec` (§6.2).
  - **Pool.** 42,861 of 51,440 typo requests are recorded. The other 8,579 (olmo3-7b-think 397,
    dsr1-qwen3-8b 1,766, gptoss-120b-high 6,416) will not run under the current decision. A pool
    pair has only the typos family, so it can never be labelled (§6.3).
- **Deviations (§6):**
  - the typo variants started early (user-approved, 12 Oct 19:36);
  - a speculative variant phase ran before the panel's verdicts, and its records were promoted
    only when the request was byte-identical (user decision of 13 Oct, live from 21:37);
  - the pool units were skipped (user decision, 13 Oct 16:25);
  - requests in flight at interruptions were drawn again. 657 of the 13,024 calibration requests
    were affected (5.0%, reconstructed; bounds 475–705), all in dsr1-qwen3-8b, qwen35-4b and
    olmo3-7b-think;
  - group workers on 24 GB card pairs. They made no kept calibration record;
  - runner-code changes during the phase.

## 2. Environment

| | |
| --- | --- |
| Repository commit | **Working tree:** `299ab81` (15 Oct 04:43:52) through Step A and Step C. `runner_watch.py` (the runner's status watcher, which writes no request or record) changed after `299ab81` and is committed with this response. **Instructions:** `instruction_4.md` last changed in `aab7dac`. **`scripts/pipeline.py`:** last changed in `aab7dac` (M3 Amendment 2), sha256 `1f34ee4cb85162855a44f9a764e37dcf35489db31c88b740b91967bf9bc8e507`. It has been on disk since 13 Oct 21:37:56 (file mtime; `observations.md` l.97), so Step A and Step C both used it. **Runner** (`Response_for_experiments/response_1/code/`): `runner.py` as of `f8b975b`, unchanged in this phase. `fleet.py`: `f60d078` (pool skip, 13 Oct 16:25), then `f9f7307` (speculative phase, 13 Oct 21:37). `early_typos.py`: `e51b79f`, then `839d770` (`--add-keyed`). `spec_variants.py`: `f9f7307`. `group_worker.py`, `group_node.sh` and the `node.sh` routing: `299ab81` (see §6.5 for the version the first group workers run). `collect.py`: `70b8dd6`. **Step C and the file hashes:** `collect.py 4`. The checks in this response come from `code/*.py` at the hashes in §8. |
| Engine, every `model_key` | **vLLM 0.30.0**, the same environment as Response 2 §2. Every `vllm serve` launch in the fleet's `-g<i>` server logs (697 launches, all phases) uses `aimo_envs/vllm030/bin/vllm` (Response 2's `code/server_logs.py`, re-run 15 Oct 12:36). The `engine` field of every kept calibration record is `vllm==0.30.0`: 13,024 of 13,024 (`code/sources.py` §5). |
| Checkpoints | The Instruction 4 §3 revisions. Every launch carries the pinned `--revision` (`server_logs.py`), and so does the engine command in force when each kept calibration record's request was sent (`sources.py` §3). |
| Precision | **Four dense models:** bf16. **gpt-oss-120b:** MXFP4 weights as released, bf16 activations. Its MXFP4 MoE backend is `MARLIN` on A100 and RTX PRO 6000 Blackwell and `TRITON` on H200 and H200 NVL (`server_logs.py`; §7.2). |
| Serving | Every kept calibration record was served by one vLLM server per card (tp = 1, pp = 1; `sources.py` §3), through the OpenAI completions endpoint with token-id prompts (Response 1 §7.3). |
| CPU side | `.venv`, Python 3.13.16, pandas 3.0.3, pyarrow 25.0.0 |
| Dates | **Early typos started:** 12 Oct 19:38. **First calibration record:** 12 Oct 19:41:37 (gptoss-120b-low). **Speculative phase from:** 13 Oct 21:37. **Step A:** 15 Oct 11:10:50. **Promotion:** 11:11:39–11:11:58. **Last calibration record:** 15 Oct 11:59:14 (dsr1-qwen3-8b). **Step C:** records merged 12:01:26–12:01:36, `labels.parquet` 12:02:19, `variant_summary.csv` 12:02:33, `sha256.md` 12:02:35 (file mtimes). |

**Scope.** The `max_tokens`, engine and hardware tables below cover the 13,024 kept calibration
records. The recent and pool records will be described the same way in the final response.

**`max_tokens` per cell.** The values come from `Response_for_experiments/response_1/max_tokens.json`.
Every kept calibration record carries the same value in its producer's id sidecar (column 3), and
promoted records also carry it in the promotion's own sidecar. A record that finished on `length`
stops exactly at `max_tokens` (`sources.py` §4).

| `model_key` | `max_tokens` | kept calibration records with it (producer's sidecar) | promoted records with it (promotion's sidecar) | finished on `length` |
| --- | ---: | ---: | ---: | ---: |
| qwen35-4b | 98304 | 1,976 | 1,448 | 55 |
| skywork-7b | 65536 | 1,636 | 1,204 | 12 |
| olmo3-7b-think | 61440 | 1,868 | 1,372 | 11 |
| dsr1-qwen3-8b | 98304 | 1,976 | 1,435 | 75 |
| gptoss-120b-low | 65536 | 1,616 | 1,184 | 0 |
| gptoss-120b-medium | 65536 | 1,976 | 1,448 | 0 |
| gptoss-120b-high | 65536 | 1,976 | 1,448 | 7 |

**Engine command in force** when each kept calibration record's request was sent. This is the
producer's last `vllm serve` of the cell's checkpoint before the send time (`sources.py` §3).
`max-num-seqs` is the runner's GPU-usage choice. `max-model-len` is `max_tokens` + 8,192, except for
olmo3-7b-think, which its context caps at 65,536.

| `model_key` | tp | pp | max-num-seqs | max-model-len | revision | records |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| qwen35-4b | 1 | 1 | 128 | 106496 | pinned | 1,976 |
| skywork-7b | 1 | 1 | 128 / 256 | 73728 | pinned | 1,504 / 132 |
| olmo3-7b-think | 1 | 1 | 128 / 256 | 65536 | pinned | 274 / 1,594 |
| dsr1-qwen3-8b | 1 | 1 | 128 / 256 | 106496 | pinned | 718 / 1,258 |
| gptoss-120b-low | 1 | 1 | 256 | 73728 | pinned | 1,616 |
| gptoss-120b-medium | 1 | 1 | 256 | 73728 | pinned | 1,976 |
| gptoss-120b-high | 1 | 1 | 256 | 73728 | pinned | 1,976 |

**Hardware.** 51 worker ids on 15 hosts produced the kept calibration records. A worker id is
host-job-GPU. For a promoted record, the producer is the worker that wrote the speculative line
(`promoted.tsv` column 3). The GPU type of each host comes from `sources.py`'s host map, which
extends Response 2's `code/common.py` map using read-only `sinfo` GRES. The map agrees with the card
memory each producing worker logged at start (`sources.py` §7):

| Host | GPU | producing workers | memory logged |
| --- | --- | ---: | ---: |
| grn073, grn074 | RTX PRO 6000 Blackwell Max-Q | 3, 4 | 95 GB |
| notch366 | A100 80GB PCIe | 7 | 80 GB |
| grn067 | H200 NVL | 2 | 140 GB |
| grn030 | H200: only GPU 2, the one-card fleet worker beside the giants | 1 | 140 GB |
| grn082 | RTX PRO 4000 Blackwell | 4 | 23 GB |
| notch447 | RTX 6000 Ada | 7 | 47 GB |
| notch414 | RTX A5500 | 5 | 23 GB |
| notch329, notch426, notch472, notch474 | A40 | 2, 1, 2, 4 | 44 GB |
| notch368, notch428 | RTX A6000 | 2, 4 | 44 GB |
| grn023 | A800 40GB | 3 | 40 GB |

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

- **No kept calibration record came from a group worker** (`-p<i>`, a vLLM server over 2–3 cards;
  §6.5). The promotion was written by the group worker `grn083-2161086-p0`, but it only copied
  finished speculative lines and generated nothing. The producers counted above are the ones that
  wrote those lines (`sources.py` §3).
- **grn023's A800 40GB cards produced 136 kept calibration records:**
  - early 12 Oct typos: 32 for qwen35-4b and 32 for olmo3-7b-think, on 12 Oct;
  - `--add-keyed` typos: 72 for dsr1-qwen3-8b, the last at 13 Oct 16:24:04.

  All of them were written before the user's 13 Oct 16:26 order to leave grn023 to lab mates
  (`observations.md` l.93). They stay in the records and the labels.
- The per-worker list of producers, with first and last record times, is in `sources.py`'s output
  ("Producers per cell").

## 3. Step A

Step A ran inside `giants.py`'s `accept-cal` step on grn030, right after Instruction 3's `accept`.
It used the same command as Instruction 4 §3. In `data/fleet/logs/grn030-2063860-giants.log`, the
first line below is `giants.py`'s own and the other two are what `variant-requests` printed:

```
[10-15 11:10:50] cpu: variant-requests --base-records data/records/base/*.jsonl
wrote data/requests/variant_phase.jsonl (77040 rows)
4218 of 4704 (problem, model) pairs solved at least once; wrote 77040 variant-phase requests
```

The next step started at 11:11:10.

- **`data/requests/variant_phase.jsonl`:** 77,040 requests, sha256
  `1ccfcea95181b216086fa3591e9485f2bda4add8b37e115269c97bb795923eb8`.
- **`data/derived/variants.parquet`:** Step A read the selected rewrites from this file, which
  `accept` wrote at 11:10:32. Its sha256 is
  `86f33131c3c7ad1ebd2f004d94662676645656f04128dde4b5a53b6725334865` (`checks.py`).
- **`data/derived/graded_base.parquet`:** written by Step A at 11:11:04. The copy in `response_4/`
  is byte-identical.
- **Base records.** The base records Step A read are byte-identical to Response 2 §7's list:
  `sha256sum` of all 7 files on 15 Oct 12:39 matches it.

Requests per cell and split (`checks.py`, check 1):

| `model_key` | calibration | recent | pool | total |
| --- | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,976 | 1,968 | 7,568 | 11,512 |
| skywork-7b | 1,636 | 1,408 | 6,992 | 10,036 |
| olmo3-7b-think | 1,868 | 1,680 | 7,376 | 10,924 |
| dsr1-qwen3-8b | 1,976 | 1,824 | 7,392 | 11,192 |
| gptoss-120b-low | 1,616 | 1,600 | 6,992 | 10,208 |
| gptoss-120b-medium | 1,976 | 2,032 | 7,488 | 11,496 |
| gptoss-120b-high | 1,976 | 2,064 | 7,632 | 11,672 |
| **all** | **13,024** | **12,576** | **51,440** | **77,040** |

By family, calibration has rephrase 2,740, rename 2,296, domain 1,992, distract 2,524 and typos
3,472. Recent and pool have typos only (12,576 and 51,440).

**Requests the grading change of 14 Oct added: 0.** `code/grading_change.py` grades the base
records with `pipeline.grade` twice. It swaps only the answer extractor, comparing the
equation-box reading of M3 Amendment 2 with the earlier one. It then counts the final file's
requests on pairs whose eligibility differs. Run on 15 Oct 12:35, it printed:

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
and `max_tokens` is as in §2. The calibration records reached `data/records/variants/` by three
routes (`sources.py` §1):

| `model_key` | requests | early typos, 12 Oct file | early typos, 13 Oct `--add-keyed` | promoted from `variants_spec` | real phase after `accept-cal` | missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 1,976 | 256 | 272 | 1,448 | 0 | 0 |
| skywork-7b | 1,636 | 224 | 208 | 1,204 | 0 | 0 |
| olmo3-7b-think | 1,868 | 240 | 256 | 1,372 | 0 | 0 |
| dsr1-qwen3-8b | 1,976 | 256 | 272 | 1,435 | 13 | 0 |
| gptoss-120b-low | 1,616 | 208 | 224 | 1,184 | 0 | 0 |
| gptoss-120b-medium | 1,976 | 256 | 272 | 1,448 | 0 | 0 |
| gptoss-120b-high | 1,976 | 256 | 272 | 1,448 | 0 | 0 |
| **total** | **13,024** | **1,696** | **1,776** | **9,539** | **13** | **0** |

The 13 real-phase records are the dsr1-qwen3-8b requests that were in flight at the 15 Oct 11:11
boundary (§6.4).

**Variant summary, as printed.** Step C ran
`python scripts/pipeline.py summary --records "data/records/variants/*.jsonl" --out data/derived/variant_summary.csv`
through `Response_for_experiments/response_1/code/collect.py 4` on 15 Oct at 12:02. It covers
every split recorded so far:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| variants | dsr1-qwen3-8b | 9426 | 0 | 0.975 | 0.018 | 9426 | 0.883 | 35504.968 |
| variants | gptoss-120b-high | 5256 | 0 | 0.974 | 0.014 | 5256 | 0.948 | 13757.240 |
| variants | gptoss-120b-low | 10208 | 0 | 0.975 | 0.000 | 10208 | 0.801 | 1416.766 |
| variants | gptoss-120b-medium | 11496 | 0 | 0.973 | 0.000 | 11496 | 0.879 | 3798.953 |
| variants | olmo3-7b-think | 10527 | 0 | 0.981 | 0.008 | 10527 | 0.853 | 13520.993 |
| variants | qwen35-4b | 11512 | 0 | 0.970 | 0.022 | 11512 | 0.922 | 27058.086 |
| variants | skywork-7b | 10036 | 0 | 0.977 | 0.013 | 10036 | 0.848 | 10329.136 |

(`collect.py` echoes this table twice, once live and once in its report. It is pasted once here.)

**Checks (Instruction 4 §4)**, from `code/checks.py` (run 15 Oct 12:37). The record files that
script read have the sha256s in §8, so the checks describe exactly the snapshot Step C labelled.

1. **Every request has an error-free record. This holds on calibration and recent; pool falls
   short.**

   | split | requests | with an error-free record | missing |
   | --- | ---: | ---: | ---: |
   | calibration | 13,024 | 13,024 | 0 |
   | recent | 12,576 | 12,576 | 0 |
   | pool | 51,440 | 42,861 | 8,579 |

   The instruction's form of the check (`completions` against requests, all splits):

   | `model_key` | requests (all splits) | completions (`variant_summary.csv`) | requests − completions |
   | --- | ---: | ---: | ---: |
   | qwen35-4b | 11512 | 11512 | 0 |
   | skywork-7b | 10036 | 10036 | 0 |
   | olmo3-7b-think | 10924 | 10527 | 397 |
   | dsr1-qwen3-8b | 11192 | 9426 | 1766 |
   | gptoss-120b-low | 10208 | 10208 | 0 |
   | gptoss-120b-medium | 11496 | 11496 | 0 |
   | gptoss-120b-high | 11672 | 5256 | 6416 |

   - **The shortfall is pool only:** olmo3-7b-think 397, dsr1-qwen3-8b 1,766 and gptoss-120b-high
     6,416. These are units the fleet stopped claiming when the pool was skipped (`fleet.py`:
     `SKIPPED = {("variants", 2)}`; §6.3).
   - **No calibration or recent shortfall in any cell.** No request has only error records,
     no request has two error-free records, no record is extra, and no kept record's request fields
     differ from its request.
   - **The only 2 error lines** are pool typos of gptoss-120b-medium:
     `variants|gptoss-120b-medium|olympiadbench-en:2351|typos|t0|1` and `|2`. Both are
     `ServerDisconnectedError('Server disconnected')` at 13 Oct 15:07:36, each followed by an
     error-free retry at 15:12:38. `pipeline.py` keeps the error-free line.
   - **`graded_variant_phase.parquet` has 68,461 rows,** one per request with an error-free record.

2. **Truncation on rewrites against Instruction 2 (no big rise).** On calibration, rewrite
   truncation is within −0.62 to +0.39 points of base truncation on the same pairs:
   - dsr1-qwen3-8b is the highest, at 3.80% against 3.41%;
   - gptoss-120b-high goes from 0 of 264 to 7 of 1,976 (6 typos, 1 distract).

   `truncated` = `finish_reason` `length`; "same pairs" = the calibration problems the cell has
   variant records on.

   | `model_key` | base, all (Response 2) | base, calibration | base, calibration, same pairs | rewrites, calibration | rewrites − base, same pairs (points) | rewrites, all records so far |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | 0.0314 | 0.0278 (8/288) | 0.0303 (8/264) | 0.0278 (55/1976) | −0.25 | 0.0221 (254/11512) |
   | skywork-7b | 0.0180 | 0.0069 (2/288) | 0.0046 (1/216) | 0.0073 (12/1636) | +0.27 | 0.0126 (126/10036) |
   | olmo3-7b-think | 0.0087 | 0.0139 (4/288) | 0.0121 (3/248) | 0.0059 (11/1868) | −0.62 | 0.0075 (79/10527) |
   | dsr1-qwen3-8b | 0.0221 | 0.0312 (9/288) | 0.0341 (9/264) | 0.0380 (75/1976) | +0.39 | 0.0179 (169/9426) |
   | gptoss-120b-low | 0.0000 | 0.0000 (0/288) | 0.0000 (0/216) | 0.0000 (0/1616) | +0.00 | 0.0000 (0/10208) |
   | gptoss-120b-medium | 0.0000 | 0.0000 (0/288) | 0.0000 (0/264) | 0.0000 (0/1976) | +0.00 | 0.0000 (0/11496) |
   | gptoss-120b-high | 0.0260 | 0.0000 (0/288) | 0.0000 (0/264) | 0.0035 (7/1976) | +0.35 | 0.0145 (76/5256) |

   - **Base calibration has 36 problems, 3 of them unkeyed.** The "base, calibration" column
     includes those 3; `labels.parquet` does not.
   - **Base truncation recomputed** from `graded_base.parquet` equals Response 2's
     `base_summary.csv` in every cell.
   - **Calibration rewrites by family** (all cells):
     - rephrase 0.0113 (31/2740);
     - rename 0.0148 (34/2296);
     - domain 0.0085 (17/1992);
     - distract 0.0103 (26/2524);
     - typos 0.0150 (52/3472).

     The per-cell split is in `checks.py`'s output.

## 5. Step C

`Response_for_experiments/response_1/code/collect.py 4` merged the per-worker parts into
`data/records/variants/<model_key>.jsonl` (and re-merged base, which came out byte-identical; §3).
It then ran the two commands of Instruction 4 §3, Step C:

```bash
python scripts/pipeline.py labels \
    --base-records "data/records/base/*.jsonl" \
    --variant-records "data/records/variants/*.jsonl"
python scripts/pipeline.py summary --records "data/records/variants/*.jsonl" --out data/derived/variant_summary.csv
```

**The `labels` table, as printed** (15 Oct 12:02):

| model_key | pairs | labelled | robust | spurious |
| --- | --- | --- | --- | --- |
| dsr1-qwen3-8b | 669 | 503 | 9 | 11 |
| gptoss-120b-high | 669 | 238 | 22 | 3 |
| gptoss-120b-low | 669 | 564 | 9 | 10 |
| gptoss-120b-medium | 669 | 628 | 18 | 7 |
| olmo3-7b-think | 669 | 573 | 13 | 5 |
| qwen35-4b | 669 | 629 | 16 | 6 |
| skywork-7b | 669 | 552 | 10 | 9 |

**How to read it.**

- **`labelled` here is not a label count.** `pipeline.py`'s `cmd_labels` counts `max_drop` not
  null, which means at least one variant family. A label (`label_official_cuts`: True = robust,
  False = spurious) needs at least `MIN_FAMILIES` = 3 families.
- **The column takes in recent and pool.** Their pairs have only the typos family so far, so for
  example qwen35-4b's 629 = 33 calibration + 123 recent + 473 pool.
- **`robust` and `spurious` are calibration only.** No recent or pool pair has 3 families yet.
- `labels.parquet` has 4,683 rows (669 × 7), every split included. Split them with its `split`
  column.

The printed table broken down by split (`checks.py`). Each split cell reads pairs / ≥ 1 family /
≥ 3 families / robust / spurious:

| `model_key` | pairs | labelled (printed) | calibration | recent | pool |
| --- | ---: | ---: | --- | --- | --- |
| qwen35-4b | 669 | 629 | 33 / 33 / 28 / 16 / 6 | 141 / 123 / 0 / 0 / 0 | 495 / 473 / 0 / 0 / 0 |
| skywork-7b | 669 | 552 | 33 / 27 / 23 / 10 / 9 | 141 / 88 / 0 / 0 / 0 | 495 / 437 / 0 / 0 / 0 |
| olmo3-7b-think | 669 | 573 | 33 / 31 / 26 / 13 / 5 | 141 / 105 / 0 / 0 / 0 | 495 / 437 / 0 / 0 / 0 |
| dsr1-qwen3-8b | 669 | 503 | 33 / 33 / 28 / 9 / 11 | 141 / 114 / 0 / 0 / 0 | 495 / 356 / 0 / 0 / 0 |
| gptoss-120b-low | 669 | 564 | 33 / 27 / 23 / 9 / 10 | 141 / 100 / 0 / 0 / 0 | 495 / 437 / 0 / 0 / 0 |
| gptoss-120b-medium | 669 | 628 | 33 / 33 / 28 / 18 / 7 | 141 / 127 / 0 / 0 / 0 | 495 / 468 / 0 / 0 / 0 |
| gptoss-120b-high | 669 | 238 | 33 / 33 / 28 / 22 / 3 | 141 / 129 / 0 / 0 / 0 | 495 / 76 / 0 / 0 / 0 |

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

**`families_present` on calibration rows (§4.3)** (`checks.py`, check 3):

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

No calibration row has a single family other than typos. Of the 184 calibration rows with ≥ 3
families, 137 have all 5.

**Recent and pool rows** (the split table above): 786 recent and 2,684 pool rows have
`families_present` = 1 (typos only), and 201 and 781 rows have 0 (pairs not solved at least once).
They lack the four LLM families because no such request exists yet, not because rewrites failed
verification: recent's enter the request file at each `accept-rec` chunk, and the pool's rewrites
are deferred and its units skipped (§6.3).

- **The 14 rows with 0 families** are pairs not solved at least once in Instruction 2
  (`base_correct` = 0): skywork-7b 6, gptoss-120b-low 6, olmo3-7b-think 2. Step A made no
  requests for them, and the request file holds 0 on these pairs.
- **The 80 rows with 1–4 families** are 33 typos-only rows and 47 with 3 or 4 families.
- **Every missing family is a family with no selected rewrite** for that problem in
  `variants.parquet`. No candidate of that family passed the checks and the panel. None is a
  sampling gap: "selected, no records" = 0 for every family.
- **All 3,256 calibration (pair, rewrite) request groups have exactly 4 samples.**

Missing families, counted per row:

| rows | rephrase | rename | domain | distract | typos |
| --- | ---: | ---: | ---: | ---: | ---: |
| typos-only rows (33) | 33 | 33 | 33 | 33 | 0 |
| rows with 3–4 families (47) | 0 | 35 | 5 | 12 | 0 |

The same by cell (rows with 1–4 families):

| `model_key` | rows with 1–4 | typos only | no rephrase | no rename | no domain | no distract | no typos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| skywork-7b | 10 | 4 | 4 | 9 | 4 | 5 | 0 |
| olmo3-7b-think | 11 | 5 | 5 | 10 | 5 | 6 | 0 |
| dsr1-qwen3-8b | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| gptoss-120b-low | 11 | 4 | 4 | 9 | 5 | 6 | 0 |
| gptoss-120b-medium | 12 | 5 | 5 | 10 | 6 | 7 | 0 |
| gptoss-120b-high | 12 | 5 | 5 | 10 | 6 | 7 | 0 |

**Which families failed most, per problem.** Of the 33 keyed calibration problems, these have a
selected rewrite of each family:

| family | problems with a selected rewrite | without |
| --- | ---: | ---: |
| rephrase | 28 | 5 |
| rename | 23 | 10 |
| domain | 27 | 6 |
| distract | 26 | 7 |
| typos | 33 | 0 |

By number of families with a selected rewrite: 21 problems have 5, 6 have 4, 1 has 3 and 5 have
1 (typos). The 5 problems without a selected rephrase have no selected rewrite of any LLM family.
That is why rephrase is missing only on typos-only rows.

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
- **Evidence that the early requests are the real ones.** `early_typos.py --verify`, re-run 15 Oct
  12:35, printed:

  ```
  early 67488; missing from the final file 0; different there 0
  ```

  - **The early set is exactly Step A's typos.** The final file has 67,488 typos requests
    (3,472 + 12,576 + 51,440; `checks.py`). So its typos requests are exactly the early ones,
    messages included.
  - **The early files were built with the previous `pipeline.py`** (`9684ac7`). The rebuild with
    `aab7dac` at 13 Oct 21:38 added 0 (§3).
- **Consequence.** All 3,472 calibration typos records are early records (`sources.py` §1):
  - 1,696 from the 12 Oct file;
  - 1,776 from `--add-keyed`;
  - sent no later than 13 Oct 17:00:09, recorded no later than 17:42:02.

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
  the request's identity, never the content of the record. A rewrite the panel rejected never
  leaves the phase.
- **At the calibration boundary.** On 15 Oct 11:11:39–11:11:58, worker `grn083-2161086-p0` (a
  copy only, §2) promoted 9,539 records, all calibration, logged in `spec/promoted.tsv`. Together
  with the 13 real-phase records (§6.4), they cover the final file's 9,552 LLM-family calibration
  requests. Each of those 9,552 was a speculative request: the 13 had been in flight in a
  speculative unit.
- **Verify.** `spec_variants.py --verify`, re-run 15 Oct 12:35, printed:

  ```
  promoted records 9539; not matching the final requests 0
  ```

  `sources.py` checks the promoted records again, independently:
  - all 9,539 are in `promoted.tsv` with the same cell and `utc`;
  - all are byte-identical to their source line in `parts/variants_spec`;
  - no request has a second error-free speculative line;
  - by family: rephrase 2,727, rename 2,296, domain 1,992, distract 2,524.
- **Timing.** A promoted record keeps its speculative `utc`. The promoted calibration records were
  made between 13 Oct 21:38:19 and 15 Oct 10:20:37 (`sources.py` §6).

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
- **Effect now.** 8,579 pool typo requests have no record (§4, check 1). At the decision,
  `observations.md` l.88 estimated 10,746 left unrun. The difference is most likely the pool units
  that were running at 16:25 and finished afterwards, but no script reconciles the two numbers.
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

**What can be known** (`code/redraws.py --sacct`, run 15 Oct 12:38):

- **The records cannot show an interrupted attempt.** A request killed in flight leaves no line.
  Calibration has 0 error lines and 0 earlier finished draws that were not kept.
- **The logs do not name the requests in flight.** vLLM logs no request ids, and the worker logs
  give only a per-run count, "k in flight". So the per-id answer is a reconstruction:
  - the owner sends its to-do list in file order;
  - the lost set is the sent prefix minus the run's records.
- **All 15 calibration runs pass every check** of the reconstruction: inside, open, count,
  skipped = 0, and alone (no helper on any calibration unit).
- **Bounds.**
  - **Upper (705):** timing only. It counts ids open at the run's last log line whose kept record
    was sent after it.
  - **Lower (475):** `k` minus the records after the reading, minus candidates that are rejected
    rewrites. Per unit it is summed only over runs whose candidate sets are disjoint. It is
    pessimistic on speculative units, where rejected-rewrite candidates are subtracted in full.
- **Checks against the record side.** `redraws.py` also finds the kept record equal to Step C's
  graded row for 13,024 of 13,024 calibration rows. No re-drawn id has its kept record sent before
  the cut (0).

**Calibration, per cell:**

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
  - 137 were interrupted twice.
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

**All variant-phase interruptions, by cause.** This covers the real and speculative phases, all
splits (`redraws.py` §1). Calibration ids are summed over events:

| cause | when | events | runs | in flight: cal | rec | pool | calibration ids re-drawn |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| allocation ended (preempted, requeued, time limit or unreachable) | 12 Oct 23:31 – 15 Oct 10:41 | 53 | 105 | 1,168 | 4,228 | 3,778 | 777 |
| runner's action carrying out the user's 14 Oct ~22:55 "use the idle cards; keep the 7 holders": notch366 holders taken off the fleet for Qwen's checks (`node.sh` TERM) | 14 Oct 23:02–23:30 | 7 | 8 | 43 | 888 | 0 | 32 |
| user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) | 13 Oct 16:25 | 4 | 4 | 8 | 0 | 270 | 8 |
| grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) | 13 Oct 09:36; 14 Oct 12:39, 12:51; 15 Oct 11:11 | 4 | 4 | 18 | 279 | 0 | 13 |
| **total** | | **68** | **121** | | | | **830** |

- **In total:** 10,680 requests in flight at the cuts (summed over runs) and 2,213 engine-running.
- **`sacct` per event:** PREEMPTED 45, TIMEOUT 8, CANCELLED 4 (grn023, the user's order), and 11
  with no Slurm end. Those 11 are the runner's own TERMs: grn030 ×4 and notch366 ×7. Each
  allocation end is 0–10 min after the cut.
- **`observations.md` agrees.** 83 of its entries name a variant unit and an interruption. Only 2
  have no interrupted run: l.53 and l.87, both announcements of grn030 stops that happened later
  (l.58, l.118).
- **Outside calibration, counts only.** Recent's LLM-family ids enter the request file only at
  `accept-rec`, so per-id numbers for recent are not meaningful yet. They will change as recent
  and pool progress.


**Every interruption event** (`redraws.py --sacct` §1, re-run 15 Oct 13:05; the `when` ranges above
come from this table). An event is one host-job within 10 minutes; `in flight` sums the runs' last
"k in flight" readings, `engine running` is vLLM's last `Running:` reading, and `[l.n]` is the line in
`data/fleet/observations.md`:

| first cut (MDT) | host-job | GPU | units (phase, cell, split, bucket): in flight | cause [observations.md line] | in flight | engine running | calibration ids re-drawn (reconstructed) | sacct: state, end (MDT) |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- |
| 12 Oct 23:31 | grn010-2161088 | L40S | dsr1-qwen3-8b__rec__b09: 141; olmo3-7b-think__rec__b11: 98 | allocation ended (preempted, requeued, time limit or unreachable) [l.50] | 239 | 15 | 0 | PREEMPTED 23:32:09 |
| 13 Oct 02:58 | grn074-2163343 | RTX PRO 6000 Blackwell | dsr1-qwen3-8b__pool__b03: 15; dsr1-qwen3-8b__rec__b04: 37; dsr1-qwen3-8b__rec__b07: 73; olmo3-7b-think__pool__b06: 179 | allocation ended (preempted, requeued, time limit or unreachable) [l.54] | 304 | 57 | 0 | PREEMPTED 02:58:47 |
| 13 Oct 05:44 | notch428-16213687 | RTX A6000 | qwen35-4b__pool__b16: 57; qwen35-4b__pool__b17: 69 | allocation ended (preempted, requeued, time limit or unreachable) [l.55] | 126 | 89 | 0 | TIMEOUT 05:44:52 |
| 13 Oct 06:56 | notch368-16196028 | RTX A6000 | dsr1-qwen3-8b__rec__b00: 64; dsr1-qwen3-8b__rec__b01: 23; dsr1-qwen3-8b__rec__b08: 94; dsr1-qwen3-8b__rec__b09: 68 | allocation ended (preempted, requeued, time limit or unreachable) [l.56] | 249 | 19 | 0 | TIMEOUT 06:57:24 |
| 13 Oct 08:57 | grn010-2161088 | L40S | dsr1-qwen3-8b__rec__b13: 49; olmo3-7b-think__pool__b29: 104 | allocation ended (preempted, requeued, time limit or unreachable) [l.57] | 153 | 17 | 0 | PREEMPTED 08:58:45 |
| 13 Oct 09:36 | grn030-2063860 | H200 | dsr1-qwen3-8b__rec__b00: 37 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.58] | 37 | 27 | 0 | no end in 0-10 min |
| 13 Oct 09:36 | notch472-15863330 | A40 | skywork-7b__pool__b44: 96 | allocation ended (preempted, requeued, time limit or unreachable) [l.59] | 96 | 29 | 0 | PREEMPTED 09:36:20 |
| 13 Oct 09:46 | grn076-2161091 | L40S | dsr1-qwen3-8b__pool__b21: 135; qwen35-4b__pool__b31: 90 | allocation ended (preempted, requeued, time limit or unreachable) [l.61] | 225 | 74 | 0 | PREEMPTED 09:46:59 |
| 13 Oct 10:13 | notch474-15863336 | A40 | olmo3-7b-think__pool__b28: 64 | allocation ended (preempted, requeued, time limit or unreachable) [l.63] | 64 | 6 | 0 | PREEMPTED 10:13:23 |
| 13 Oct 10:39 | notch474-15863705 | A40 | olmo3-7b-think__pool__b22: 73 | allocation ended (preempted, requeued, time limit or unreachable) [l.64] | 73 | 6 | 0 | PREEMPTED 10:39:49 |
| 13 Oct 10:39 | notch474-15867108 | A40 | dsr1-qwen3-8b__rec__b11: 24 | allocation ended (preempted, requeued, time limit or unreachable) [l.64] | 24 | 9 | 0 | PREEMPTED 10:39:49 |
| 13 Oct 10:42 | notch472-15863607 | A40 | skywork-7b__pool__b44: 70 | allocation ended (preempted, requeued, time limit or unreachable) [l.65] | 70 | 65 | 0 | PREEMPTED 10:42:56 |
| 13 Oct 10:57 | notch472-15862632 | A40 | dsr1-qwen3-8b__pool__b23: 144 | allocation ended (preempted, requeued, time limit or unreachable) [l.66] | 144 | 74 | 0 | PREEMPTED 10:58:10 |
| 13 Oct 11:53 | notch472-15866952 | A40 | skywork-7b__pool__b44: 11 | allocation ended (preempted, requeued, time limit or unreachable) [l.67] | 11 | 11 | 0 | PREEMPTED 11:54:20 |
| 13 Oct 11:59 | notch472-15868222 | A40 | olmo3-7b-think__pool__b22: 48 | allocation ended (preempted, requeued, time limit or unreachable) [l.69] | 48 | 9 | 0 | PREEMPTED 12:00:31 |
| 13 Oct 12:00 | notch474-15869045 | A40 | dsr1-qwen3-8b__cal__b00: 62; dsr1-qwen3-8b__rec__b13: 31 | allocation ended (preempted, requeued, time limit or unreachable) [l.68] | 93 | 6 | 62 | PREEMPTED 12:00:40 |
| 13 Oct 13:00 | grn013-2161093 | RTX 6000 Ada | dsr1-qwen3-8b__pool__b27: 144; skywork-7b__pool__b44: 9 | allocation ended (preempted, requeued, time limit or unreachable) [l.70] | 153 | 15 | 0 | PREEMPTED 13:00:51 |
| 13 Oct 13:15 | notch447-16203519 | RTX 6000 Ada | dsr1-qwen3-8b__pool__b17: 49; dsr1-qwen3-8b__pool__b18: 65; dsr1-qwen3-8b__pool__b29: 144; olmo3-7b-think__pool__b36: 80; olmo3-7b-think__pool__b40: 116; olmo3-7b-think__pool__b42: 123; qwen35-4b__pool__b44: 73 | allocation ended (preempted, requeued, time limit or unreachable) [l.72] | 650 | 115 | 0 | PREEMPTED 13:16:22 |
| 13 Oct 13:15 | notch472-15862632 | A40 | olmo3-7b-think__pool__b37: 120 | allocation ended (preempted, requeued, time limit or unreachable) [l.71] | 120 | 7 | 0 | PREEMPTED 13:15:58 |
| 13 Oct 13:29 | notch428-16203944 | RTX A6000 | dsr1-qwen3-8b__rec__b08: 48; olmo3-7b-think__cal__b03: 46 | allocation ended (preempted, requeued, time limit or unreachable) [l.73] | 94 | 9 | 46 | PREEMPTED 13:29:35 |
| 13 Oct 13:52 | notch472-15874517 | A40 | dsr1-qwen3-8b__rec__b09: 131 | allocation ended (preempted, requeued, time limit or unreachable) [l.79] | 131 | 2 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:52 | notch472-15863330 | A40 | dsr1-qwen3-8b__pool__b32: 81 | allocation ended (preempted, requeued, time limit or unreachable) [l.75] | 81 | 11 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:52 | notch472-15863607 | A40 | dsr1-qwen3-8b__pool__b26: 90 | allocation ended (preempted, requeued, time limit or unreachable) [l.77] | 90 | 3 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:53 | notch472-15866952 | A40 | dsr1-qwen3-8b__pool__b31: 138 | allocation ended (preempted, requeued, time limit or unreachable) [l.78] | 138 | 5 | 0 | PREEMPTED 13:53:02 |
| 13 Oct 13:53 | notch474-15863705 | A40 | dsr1-qwen3-8b__pool__b30: 122 | allocation ended (preempted, requeued, time limit or unreachable) [l.76] | 122 | 9 | 0 | PREEMPTED 13:53:32 |
| 13 Oct 13:53 | notch474-15863336 | A40 | olmo3-7b-think__pool__b41: 119 | allocation ended (preempted, requeued, time limit or unreachable) [l.74] | 119 | 9 | 0 | PREEMPTED 13:53:32 |
| 13 Oct 15:00 | notch329-16183837 | A40 | dsr1-qwen3-8b__pool__b01: 102; olmo3-7b-think__pool__b39: 61 | allocation ended (preempted, requeued, time limit or unreachable) [l.80] | 163 | 18 | 0 | PREEMPTED 15:00:53 |
| 13 Oct 15:28 | notch329-16183837 | A40 | dsr1-qwen3-8b__pool__b01: 102; dsr1-qwen3-8b__pool__b38: 144 | allocation ended (preempted, requeued, time limit or unreachable) [l.81] | 246 | 80 | 0 | PREEMPTED 15:29:13 |
| 13 Oct 15:32 | notch472-15863330 | A40 | dsr1-qwen3-8b__pool__b35: 130 | allocation ended (preempted, requeued, time limit or unreachable) [l.82] | 130 | 4 | 0 | PREEMPTED 15:33:28 |
| 13 Oct 15:32 | notch472-15862632 | A40 | olmo3-7b-think__pool__b43: 80 | allocation ended (preempted, requeued, time limit or unreachable) [l.84] | 80 | 7 | 0 | PREEMPTED 15:33:28 |
| 13 Oct 15:33 | notch474-15864180 | A40 | dsr1-qwen3-8b__pool__b34: 87 | allocation ended (preempted, requeued, time limit or unreachable) [l.83] | 87 | 17 | 0 | PREEMPTED 15:33:35 |
| 13 Oct 15:38 | notch474-15866737 | A40 | dsr1-qwen3-8b__pool__b33: 112 | allocation ended (preempted, requeued, time limit or unreachable) [l.85] | 112 | 4 | 0 | PREEMPTED 15:38:12 |
| 13 Oct 15:45 | notch472-15868222 | A40 | olmo3-7b-think__pool__b42: 98 | allocation ended (preempted, requeued, time limit or unreachable) [l.86] | 98 | 23 | 0 | PREEMPTED 15:45:51 |
| 13 Oct 16:25 | grn023-2163856 | A800 40GB | dsr1-qwen3-8b__cal__b02: 8 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 8 | 6 | 8 | CANCELLED 16:26:06 |
| 13 Oct 16:25 | grn023-2163855 | A800 40GB | dsr1-qwen3-8b__pool__b24: 116 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 116 | 15 | 0 | CANCELLED 16:26:06 |
| 13 Oct 16:25 | grn023-2163854 | A800 40GB | olmo3-7b-think__pool__b37: 29 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 29 | 8 | 0 | CANCELLED 16:26:06 |
| 13 Oct 16:25 | grn023-2163857 | A800 40GB | dsr1-qwen3-8b__pool__b41: 125 | user's order of 13 Oct 16:26: grn023 A800 holds cancelled (lab mates' node) [l.93] | 125 | 3 | 0 | CANCELLED 16:26:06 |
| 13 Oct 19:01 | notch368-16241352 | RTX A6000 | dsr1-qwen3-8b__pool__b31: 86; dsr1-qwen3-8b__pool__b39: 69 | allocation ended (preempted, requeued, time limit or unreachable) [l.94] | 155 | 21 | 0 | TIMEOUT 19:01:52 |
| 14 Oct 02:06 | notch447-16203519 | RTX 6000 Ada | dsr1-qwen3-8b__pool__b40: 79; spec dsr1-qwen3-8b__cal__b01: 108; spec dsr1-qwen3-8b__cal__b02: 51; spec dsr1-qwen3-8b__cal__b07: 122; spec qwen35-4b__cal__b00: 56; spec qwen35-4b__rec__b03: 144; spec skywork-7b__rec__b08: 119 | allocation ended (preempted, requeued, time limit or unreachable) [l.98] | 679 | 251 | 233 | TIMEOUT 02:07:32 |
| 14 Oct 07:31 | notch428-16253116 | RTX A6000 | spec dsr1-qwen3-8b__cal__b00: 60; spec skywork-7b__rec__b18: 139 | allocation ended (preempted, requeued, time limit or unreachable) [l.100] | 199 | 73 | 48 | TIMEOUT 07:32:27 |
| 14 Oct 08:29 | notch501-16066363 | H100 NVL | spec dsr1-qwen3-8b__cal__b00: 204 | allocation ended (preempted, requeued, time limit or unreachable) [l.102] | 204 | 30 | 132 | PREEMPTED 08:30:03 |
| 14 Oct 09:16 | notch426-16193485 | A40 | spec dsr1-qwen3-8b__cal__b05: 81; spec skywork-7b__rec__b19: 5 | allocation ended (preempted, requeued, time limit or unreachable) [l.104] | 86 | 8 | 36 | PREEMPTED 09:16:55 |
| 14 Oct 11:07 | notch472-15863607 | A40 | spec qwen35-4b__rec__b12: 31 | allocation ended (preempted, requeued, time limit or unreachable) [l.106] | 31 | 25 | 0 | PREEMPTED 11:07:53 |
| 14 Oct 11:09 | notch426-16204573 | A40 | spec dsr1-qwen3-8b__cal__b05: 141; spec qwen35-4b__rec__b20: 144 | allocation ended (preempted, requeued, time limit or unreachable) [l.108] | 285 | 130 | 76 | PREEMPTED 11:09:37 |
| 14 Oct 11:20 | grn022-2161094 | RTX 4500 Ada | spec qwen35-4b__rec__b00: 47; spec qwen35-4b__rec__b18: 105; spec skywork-7b__rec__b23: 40; spec skywork-7b__rec__b26: 64 | allocation ended (preempted, requeued, time limit or unreachable) [l.110] | 256 | 37 | 0 | PREEMPTED 11:21:03 |
| 14 Oct 11:57 | notch371-16187196 | A100-SXM4-80GB | spec gptoss-120b-high__rec__b19: 118; spec gptoss-120b-high__rec__b20: 82 | allocation ended (preempted, requeued, time limit or unreachable) [l.113] | 200 | 64 | 0 | PREEMPTED 11:57:59 |
| 14 Oct 11:57 | notch371-16185263 | A100-SXM4-80GB | spec gptoss-120b-high__rec__b18: 74; spec gptoss-120b-high__rec__b21: 68 | allocation ended (preempted, requeued, time limit or unreachable) [l.112] | 142 | 60 | 0 | PREEMPTED 11:57:51 |
| 14 Oct 12:39 | grn030-2063860 | H200 | spec olmo3-7b-think__rec__b20: 176 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.118] | 176 | 23 | 0 | no end in 0-10 min |
| 14 Oct 12:51 | grn030-2063860 | H200 | spec gptoss-120b-high__rec__b20: 66 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.119] | 66 | 62 | 0 | no end in 0-10 min |
| 14 Oct 12:54 | notch474-15867108 | A40 | spec dsr1-qwen3-8b__cal__b05: 141 | allocation ended (preempted, requeued, time limit or unreachable) [l.116] | 141 | 3 | 76 | PREEMPTED 12:54:46 |
| 14 Oct 14:02 | notch472-15866952 | A40 | spec dsr1-qwen3-8b__rec__b06: 73 | allocation ended (preempted, requeued, time limit or unreachable) [l.120] | 73 | 3 | 0 | PREEMPTED 14:02:53 |
| 14 Oct 14:12 | notch447-16277571 | RTX 6000 Ada | spec dsr1-qwen3-8b__cal__b07: 96; spec dsr1-qwen3-8b__rec__b00: 69; spec dsr1-qwen3-8b__rec__b02: 62; spec olmo3-7b-think__rec__b08: 41; spec olmo3-7b-think__rec__b09: 59; spec qwen35-4b__rec__b09: 69; spec qwen35-4b__rec__b18: 81 | allocation ended (preempted, requeued, time limit or unreachable) [l.122] | 477 | 125 | 68 | TIMEOUT 14:13:03 |
| 14 Oct 14:49 | notch428-16203944 | RTX A6000 | spec dsr1-qwen3-8b__rec__b09: 139; spec qwen35-4b__rec__b14: 96 | allocation ended (preempted, requeued, time limit or unreachable) [l.124] | 235 | 40 | 0 | PREEMPTED 14:50:02 |
| 14 Oct 15:37 | notch447-16283156 | RTX 6000 Ada | spec dsr1-qwen3-8b__rec__b06: 142; spec dsr1-qwen3-8b__rec__b16: 123; spec dsr1-qwen3-8b__rec__b17: 86; spec dsr1-qwen3-8b__rec__b18: 132; spec qwen35-4b__rec__b22: 117; spec qwen35-4b__rec__b23: 92; spec qwen35-4b__rec__b24: 127 | allocation ended (preempted, requeued, time limit or unreachable) [l.126] | 819 | 91 | 0 | PREEMPTED 15:38:56 |
| 14 Oct 16:06 | notch474-15863336 | A40 | spec qwen35-4b__rec__b20: 107 | allocation ended (preempted, requeued, time limit or unreachable) [l.128] | 107 | 63 | 0 | PREEMPTED 16:06:58 |
| 14 Oct 19:06 | notch368-16279754 | RTX A6000 | spec dsr1-qwen3-8b__rec__b07: 97; spec dsr1-qwen3-8b__rec__b08: 58 | allocation ended (preempted, requeued, time limit or unreachable) [l.130] | 155 | 11 | 0 | TIMEOUT 19:07:25 |
| 14 Oct 22:05 | grn082-2161084 | RTX PRO 4000 Blackwell | spec qwen35-4b__rec__b21: 10; spec qwen35-4b__rec__b25: 96; help spec qwen35-4b__rec__b31: 1 | allocation ended (preempted, requeued, time limit or unreachable) [l.132] | 107 | 18 | 0 | TIMEOUT 22:06:14 |
| 14 Oct 23:02 | notch366-16252881 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b18: 113 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 113 | 19 | 0 | no end in 0-10 min |
| 14 Oct 23:02 | notch366-16252725 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b27: 76 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 76 | 76 | 0 | no end in 0-10 min |
| 14 Oct 23:29 | notch366-16253188 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b23: 104 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 104 | 8 | 0 | no end in 0-10 min |
| 14 Oct 23:29 | notch366-16280812 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b09: 100 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 100 | 19 | 0 | no end in 0-10 min |
| 14 Oct 23:29 | notch366-16253090 | A100 80GB PCIe | spec dsr1-qwen3-8b__cal__b07: 43; spec dsr1-qwen3-8b__rec__b08: 231 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 274 | 22 | 32 | no end in 0-10 min |
| 14 Oct 23:30 | notch366-16256359 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b00: 180 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 180 | 10 | 0 | no end in 0-10 min |
| 14 Oct 23:30 | notch366-16264413 | A100 80GB PCIe | spec dsr1-qwen3-8b__rec__b02: 84 | runner's action carrying out the user's 14 Oct ~22:55 'use the idle cards; keep the 7 holders': notch366 holders taken off the fleet for Qwen's checks (node.sh TERM) [l.135] | 84 | 14 | 0 | no end in 0-10 min |
| 15 Oct 02:10 | notch472-15874517 | A40 | spec dsr1-qwen3-8b__rec__b26: 129 | allocation ended (preempted, requeued, time limit or unreachable) [l.136] | 129 | 5 | 0 | PREEMPTED 02:10:38 |
| 15 Oct 02:31 | notch474-15863705 | A40 | spec dsr1-qwen3-8b__rec__b08: 141 | allocation ended (preempted, requeued, time limit or unreachable) [l.138] | 141 | 5 | 0 | PREEMPTED 02:31:32 |
| 15 Oct 10:41 | notch474-15869045 | A40 | help spec dsr1-qwen3-8b__rec__b08: 20 | allocation ended (preempted, requeued, time limit or unreachable) [l.142] | 20 | 2 | 0 | PREEMPTED 10:42:03 |
| 15 Oct 11:11 | grn030-2063860 | H200 | spec dsr1-qwen3-8b__cal__b07: 18 | grn030's giants programme restarted, or a giants placement attempt that took GPU 2; GPU 2's spare fleet worker stopped (TERM) [l.144] | 18 | 12 | 13 | no end in 0-10 min |

### 6.5 Group workers on 24 GB card pairs (from 15 Oct 03:20, after the user asked at about 03:00 to "orchestrate for maximum GPU usage"), and their `max-num-seqs`

- **What changed.** From about 02:00 on 15 Oct, the fleet's only open work was dsr1-qwen3-8b's
  speculative phase. A single 24 GB card cannot start it, so 23 such cards sat idle. From 03:20
  they run `group_node.sh` → `group_worker.py`: one fleet worker per card group (slots `p<i>`),
  serving a single vLLM server over the group (`observations.md` l.140–141):
  - **tensor-parallel 2** on card pairs: grn083 (RTX PRO 4000 Blackwell), grn085 (same) and
    notch328 (GeForce RTX 3090);
  - **pipeline-parallel 3** on notch414's three RTX A5500.
- **Automatic routing.** From 04:45 `node.sh` hands any new multi-card allocation of 19–31 GiB
  cards to `group_node.sh` (`observations.md` l.141 (f)). The group workers of grn086-2174000
  (RTX PRO 4000 Blackwell) started at 09:25 (`sources.py` §3).
- **What is unchanged.** Units, leases, helpers, records, model, revision, bf16 weights, prompts,
  seeds and sampling are all the fleet's own. Only the engine's parallelism differs, which is GPU
  usage.
- **Effect on this response: none.** **0 kept calibration records were made by a group worker**
  (`sources.py` §3). Group workers do run speculative recent units: at 12:38,
  `grn085-2161083-p3` held `variants_spec__dsr1-qwen3-8b__rec__b31` (`redraws.py`). So this note
  will apply to the recent records promoted at `accept-rec`.
- **GPU claim files deleted during the rollout** (`observations.md` l.141 (e)). The idle
  `node.sh` of each of the four jobs was stopped before it had exited, and its late cleanup deleted
  the claim files `group_node.sh` had just written at the same paths (03:20–03:28). All 46 were
  rewritten by hand at 04:29. `group_node.sh` now rewrites its claims every minute, and the launch
  loop waits for `node.sh` to exit. These files only tell other sessions the cards are in use: no
  unit, request or record was affected.
- **Not checked.** The records do not carry the tp degree, and no separate numerical check of
  tp = 2 against tp = 1 was run (`observations.md` l.141 (d)).
- **Correction to `observations.md` l.141 (f).** That entry says that group servers of
  DeepSeek-R1-0528-Qwen3-8B and Olmo-3-7B-Think started from 04:45 use `--max-num-seqs 16`. The
  server logs disagree (`sources.py` §3, every group worker's engine commands):
  - **8 such starts came after 04:45, and 7 of them used 128:**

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
    - grn086's processes started at 09:25 and run the new one.
  - **Effect.** This is engine scheduling only (GPU usage). It touches no kept calibration record.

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
- monitoring and dispatch only, writing no request or record: `e53d56c` and `fd50f87`
  (`gpu_watch.sh`), `98cae3d` (`status.py`), `7d6a1b8` (a dispatcher task list), and this
  response's commit (`runner_watch.py`).

### 6.7 Carried over from Responses 1 and 2, unchanged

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
   - **What it produced.** By 13:05 it had written 8 speculative lines (`redraws.py`, re-run 13:05;
     at 12:37–12:38 they were 5):
     - 7 are duplicates of final calibration ids already kept from `grn067-2163852-g0`;
     - 1 is a rejected rewrite (`...|rename|c4|3`).
   - **Why it cannot change a label.** `promote_spec` copies only a request with no real record,
     and Step C reads only `data/records/variants/`. The cost is GPU time.
   - **Cause: not verified.** One possibility is a stale view of `variant_phase.jsonl` on that
     node. The file was rewritten at 11:11:09, about 8 s before the list was built.
   - **Still running.** At 12:38 this run was the only calibration speculative unit still going.
     Any further results of speculative calibration units can never be promoted.
2. **gpt-oss-120b's MXFP4 backend differs by card type** (`server_logs.py`, all phases):
   - RTX PRO 6000 Blackwell: `FLASHINFER` attention, `MARLIN` MoE;
   - A100: `TRITON_ATTN`, `MARLIN`;
   - H200 and H200 NVL: `FLASH_ATTN`, `TRITON`.

   Base records came only from RTX PRO 6000 and A100 (Response 2 §4). Kept calibration rewrite
   records came from all four types (§2). The H200 / H200 NVL share is low 216, medium 424 and
   high 580 records (`sources.py` §2: 64 + 152, 392 + 32, 580 + 0). Draws are not bitwise
   reproducible across kernels in any case (Response 2, Observation 3).
3. **`max_drop_family` takes the first family on a tie.** `pipeline.py` uses
   `max(drops, key=drops.get)`, so ties go in the order rephrase, rename, domain, distract, typos.
   Among calibration rows with ≥ 3 families (`checks.py`):
   - 63 of the 97 robust rows are ties;
   - 57 of the 64 robust rows recorded as `rephrase` are ties;
   - 6 of 51 spurious and 9 of 36 in-between rows are ties.

   Read the column with the tie in mind. `checks.py` prints the full table.
4. **`observations.md` items this response corrects:**
   - l.141 (f), on `max-num-seqs` (§6.5);
   - l.144's "now the only 13 ... without a record". That was true at 11:11; all 13 have records
     since 11:59:14 (§6.4);
   - the 16:40 in `fleet.py`'s `SKIPPED` comment (§6.3).
5. **`keyed` equals `completions` in the variant summary.** Step A makes requests only on keyed
   pairs, so every variant record is graded.

## 8. Files

### Files in Response_for_experiments/response_4/

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_4/graded_base.parquet` | 1191261 | `98fd9aed59103783edca81484c223975cf32ffb09fc02d24fde974893f84f729` |
| `Response_for_experiments/response_4/graded_variant_phase.parquet` | 2006422 | `1317069931eaa465212e4a49ca4b58864875e8087935462ec24b03cf78cd9db9` |
| `Response_for_experiments/response_4/labels.parquet` | 54547 | `27211acc5bf34a81bd3371778cfe0805272352a3ae08c7552f33c3379c10f009` |
| `Response_for_experiments/response_4/sha256.md` | 1656 | `e3c3da24397d898e234530e941f7b7edb89dd0caa58ff9903308e3624adb333c` |
| `Response_for_experiments/response_4/variant_summary.csv` | 857 | `b26a27a3bdc2808684d422161f05d1f60beaeb8bbbc7d549752d8b57e1bfb6d8` |

- **`labels.parquet`:** 4,683 rows, one per keyed (problem, model) pair, all splits. Columns:
  - base: `base_n`, `base_correct`, `base_acc`, `base_truncated`;
  - per family: `<family>_variants`, `_n`, `_acc`;
  - `families_present`, `max_drop`, `max_drop_family`;
  - `label_official_cuts`: True = robust, False = spurious, null when `max_drop` is in between or
    the pair has fewer than 3 families;
  - `split` and `template_overlaps_calibration` (for grouping and filtering).
- **`graded_variant_phase.parquet`:** 68,461 rows, one per request with an error-free record, all
  splits. It holds request fields, `finish_reason`, token counts, `engine`, `seconds`, `utc`,
  `answer`, `gold`, `answered`, `truncated` and `correct`, and no text.
- **`graded_base.parquet`:** 37,632 rows, base graded with the final keys, written by Step A. Same
  columns.
- **`variant_summary.csv`:** the table in §4.
- **`sha256.md`:** `collect.py 4`'s lists, the response files and the raw records below. The
  `code/` list is only here.

### Code (`Response_for_experiments/response_4/code/`)

These scripts are read-only, run on CPU with the repository's `.venv`, resolve their own paths
(any working directory) and never read official labels. `sources.py` and `redraws.py` import
Response 2's `code/common.py`, which provides the kept-record rule, the time helpers and the
host → GPU map that they extend. The variant summary, the labels table and the file hashes come from
`Response_for_experiments/response_1/code/collect.py 4`.

- **`grading_change.py`:** §3, how many requests the grading change of 14 Oct added.
- **`checks.py`:**
  - §1, §4 and §5: Instruction 4 §4 checks 1–3;
  - the calibration label table;
  - the reconciliation of the printed `labelled` column by split;
  - the `max_drop_family` ties (§7.3).
- **`sources.py`:**
  - §2: hardware, `max_tokens`, engine field, engine commands, dates;
  - §4: records by route;
  - §6.2: the promotion checks;
  - §6.5: group workers and their engine commands;
  - §7.1–7.2.
- **`redraws.py`:** §6.4, the interrupted runs, the reconstruction and its checks, per cell and per
  cause. With `--sacct` it also matches each allocation end in `sacct` (read-only).

The response cites these runs, on 15 Oct: `grading_change.py` at 12:35, `checks.py` at 12:37,
`sources.py` at 12:37 and `redraws.py --sacct` at 12:38, and again at 13:05 after its cause labels
were reworded (otherwise identical except for units still running). Also re-run, from earlier responses: Response 2's
`code/server_logs.py` at 12:36, and `early_typos.py --verify` and `spec_variants.py --verify` at
12:35. Outside calibration, the numbers change as recent and pool progress.

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_4/code/checks.py` | 23362 | `c11675601bcf91fd5f35ce6f35b653f974974d4fb7c531b69ca3c0161ebd3221` |
| `Response_for_experiments/response_4/code/grading_change.py` | 2736 | `21873e628a605aa7a1bb54a013e0f97eefaac89003c5991d61bdd9a5e09bbf5c` |
| `Response_for_experiments/response_4/code/redraws.py` | 46851 | `9bbb2ef87648af63c60324548c019eb22ce04f3baa2e7a796f385066e1fba205` |
| `Response_for_experiments/response_4/code/sources.py` | 31396 | `86b2b01207db8ed1f80d4f69134e500ebe5f4314117b4a46ff9780e635da8418` |

### Kept on this machine (not committed)

The hashes are as `collect.py 4` printed them on 15 Oct 12:02. They describe the snapshot Step C
labelled:

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/variants/dsr1-qwen3-8b.jsonl` | 904007184 | `917de742bd5fc7119b850233f581440f73abfae180e6cceafbcec1487f654804` |
| `data/records/variants/gptoss-120b-high.jsonl` | 233419718 | `dd5dcdcffbb1aba54835edacfd140d91e1f914d3f882eba3f40924845468e087` |
| `data/records/variants/gptoss-120b-low.jsonl` | 45415076 | `af93142c06778a72e0bdff745295cd384f9897bde001c7fe6304ceee11dfcdf0` |
| `data/records/variants/gptoss-120b-medium.jsonl` | 138947584 | `7c442ff3fd323085c154fee3bdc62855b24d9adbced6bbc0710840146e8f6ae3` |
| `data/records/variants/olmo3-7b-think.jsonl` | 444634049 | `3429e0652d592915ec7005b674605ead8d620ef29db0933e10a3d191ae306c36` |
| `data/records/variants/qwen35-4b.jsonl` | 842821523 | `1ea65037e90fec25d5fa9d4b0fb799e8222ce943432dc6be096441bbbddfd859` |
| `data/records/variants/skywork-7b.jsonl` | 289113505 | `4422df7e4c09dfa661e48b52f3bdeba7a206a0afc55d8e3ce2b12a566829f981` |

- **A copy of the files as labelled is kept** in `data/records/variants_snapshot_20261015_1201/`
  (copied on 15 Oct at about 12:59; `sha256sum` of the copies equals this table), so the hashes stay
  reproducible after the merged files move on.
- **These files will change.** Each is the byte concatenation, in sorted order, of the per-worker
  parts under `data/fleet/parts/variants/<model_key>/`. Those parts keep growing as recent and pool
  records arrive, and the next `collect.py 4` rewrites the merged files. At 12:37, `checks.py`
  re-hashed the files on disk and they still matched this table.
- **Also kept, not merged:**
  - the speculative parts (`data/fleet/parts/variants_spec/`);
  - the id sidecars (`data/fleet/ids/`);
  - `data/fleet/spec/promoted.tsv`;
  - the early typo files (`data/fleet/early_typos/`).
- **The base records** Step A and Step C read are Response 2 §7's files, byte-identical (§3).
