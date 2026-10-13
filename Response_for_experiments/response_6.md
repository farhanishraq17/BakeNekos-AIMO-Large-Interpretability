# Response 6 — Budget audit in the evaluation container (M10, gate G-M10)

Run on CHPC (University of Utah) granite, node `grn073` (Slurm job 2155457, a one-card
allocation), on 11 Oct 2026 from 07:57 to 14:10 MDT. The team's Claude Code session on the runner's
side ran it inside the competition-image replica of Response 1 §2 (`code/comp_job.sh audit`) and
wrote it up on 13 Oct 2026. The run is complete. gpt-oss-120b could not be measured, because in this
image it does not fit on one card (§1, §7).

## 1. Summary

- **Q1, does gpt-oss-120b load offline on one card, and does it stay in MXFP4?** No to both.
  - It is not kept in MXFP4. transformers 5.13.0 prints "MXFP4 quantization requires the
    `kernels` package … We will default to dequantizing the model to bf16." The image installs no
    `kernels`.
  - The bf16 weights are 217.6 GiB and the card has 94.97 GiB.
  - Loaded alone on the card, it ran out of memory inside the load call in both runs, with
    byte-identical errors. This happened after the loader's bar reached 615/615 (at 4:45 and 4:42).
  - Its `load_seconds` was never recorded.
- **Q2, the three forward-pass shapes over 30 problems per model:** measured for the four small
  models only.
  - In the audit files, per model, load + shape + unload takes 3.08 s (skywork-7b, prompt, run1)
    to 32.56 s (qwen35-4b, bare ×5, run1).
  - The four models together take 24.73–50.71 s in the audit files.
  - gpt-oss-120b: not measured (Q1).
- **Q3, gpt-oss k = 4 sampling at `low` with 4,096 new tokens:** not measured.
  - The only commands that included it were the full five-model audits. In those, gpt-oss loaded
    only by offloading part of itself to the CPU, and the commands then hit their 3 h limit with no
    gpt-oss result.
- **G-M10, for the shapes measured** (worst-case `totals_s` against 1,800 s and 3,600 s):
  - **Four small models: within both bounds.** The worst audit-file total is 50.71 s (run1,
    bare ×5). The worst total in any measurement, including the console lines of the timed-out
    full commands, is 68.62 s.
  - **Any shape that loads gpt-oss-120b: undecided.** It cannot be measured, because the model
    does not load on one card in this image. The `totals_s` of 0 in the gpt-oss files come from the
    error entry and are not times.
  - The built M11a ZIP loads no model and ran end to end in 0.65 s (§5).

## 2. Conditions

| | |
| --- | --- |
| GPU | 1× **NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition**, total capacity 94.97 GiB (from the OOM message). Card `grn073` GPU 0. |
| `device_count` inside the container | **1**: `device.txt` reads `1 NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition`. This is §4's first command, run inside the namespace. |
| Card used only by the audit | Yes. At the OOM, this process had 91.56 GiB in use and 3.40 GiB was free, out of 94.97 GiB. |
| Network | **Off**. Every command ran in an unprivileged user+mount+network namespace (`unshare -rmn`, the `offline()` function in `comp_job.sh`). A `urlopen("https://huggingface.co", timeout=5)` inside it failed, so `device.txt` reads `network: off`. |
| Cache mount | The pinned Hugging Face cache from Response 1 holds the five §3 checkpoints at their pinned revisions. It was bind-mounted read-only over its own path, with `HF_HOME` pointing to it. Also set: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `TOKENIZERS_PARALLELISM=false`; `forward.py --offline` (`local_files_only=True`). The cache sits at its own path rather than `/app/data/huggingface` (§6). |
| Image | **Replicated, not built** (Response 1 §2): a venv with `Dockerfile.competition`'s pins. Each audit file's `environment` reads Python 3.12.15, **torch 2.12.1+cu132, CUDA 13.2, transformers 5.13.0**. `pip freeze` (`response_1/environment.txt`) shows accelerate 1.13.0 and **no `kernels` package**; `Dockerfile.competition`'s pip line does not install one either. No patch was used: the `torch.ldexp` guard of Response 5 came later and applies only to the features job. |
| getting-started commit | `de794053debe75a711400696e66b60937cebbb1b` (17 Sep 2026, "Merge pull request #9") |
| Repository commit | **`3731c4e`** at the start. `db27606` was committed at 08:14, during run1, but touched none of `jobs/`, `vendor/`, `scripts/`, `dist/` or `comp_job.sh`. `jobs/forward.py` is as of `9684ac7` (sha256 `840f0f9c6360798592dd94e7b0287bcdf336e735290210f5bcb987dc56dfb624`). `comp_job.sh` is as of `ad1d123` (sha256 `37c77775b9ffbe2d65143b54a0b020a21485ea7f8dce2edcb8485e81950e7bdd`); its audit branch is unchanged since. The M11a ZIP, as of `ba03070`, is 3,223 bytes, sha256 `83f26eedecc0963052701e2b0892281a17be0193c795b77cc61d046de07141fa`. |
| Inputs | `data/inputs/problems.jsonl` `3962798d…bb27` and `typos.jsonl` `49eff3f7…c10e` (LF; Response 1 §3). The audit takes the first 30 `calibration` problems (`"problems": 30` in every file). |
| Date | 11 Oct 2026, 07:57:41–14:10:49 MDT |

What ran, in order. Times come from the wrapper's log (`data/fleet/logs/audit.log`) and from the
output files' modification times. Times marked ≈ are the start time plus the 3 h limit.

| Step | Command (in the namespace, from the repository root) | Start | End | Result |
| --- | --- | --- | --- | --- |
| run1 full | `forward.py audit --offline --out data/audit/run1.json`, under `timeout 3h` | 07:57:47 | ≈10:57:47 | rc = 124 (time limit), no `run1.json` |
| run1 split, small | `forward.py audit --offline --models qwen35-4b,skywork-7b,olmo3-7b-think,dsr1-qwen3-8b --out data/audit/run1_small.json` | ≈10:57:47 | 10:59:07 | `run1_small.json` |
| run1 split, gpt-oss | `forward.py audit --offline --models gptoss-120b --skip-sampling --out data/audit/run1_gptoss_nosampling.json`, under `timeout 2h` | 10:59:07 | 11:04:11 | rc = 0; the entry is an OOM error |
| run2 full | as run1, `--out data/audit/run2.json` | 11:04:23 | ≈14:04:23 | rc = 124, no `run2.json` |
| run2 split, small | as run1 | ≈14:04:23 | 14:05:34 | `run2_small.json` |
| run2 split, gpt-oss | as run1 | 14:05:34 | 14:10:35 | rc = 0; OOM error, byte-identical to run1's file |
| M11a | `run_local.py` (§5) | 14:10:48 | 14:10:49 | rc = 0 |

## 3. Per model

From `run1_small.json`, `run2_small.json`, `run1_gptoss_nosampling.json` and
`run2_gptoss_nosampling.json`. Times are seconds over the 30 problems. Memory is in GB (10^9 bytes,
`torch.cuda.max_memory_allocated() / 1e9`). Every small-model entry has `quantization` null and
`tokenizer_round_trip` true. The model classes are `Qwen3_5ForCausalLM`, `Qwen2ForCausalLM`,
`Olmo3ForCausalLM` and `Qwen3ForCausalLM`.

| model | run | `load_seconds` | `packed_params` | `dtypes` | `peak_gb_after_load` | `peak_gb` | `bare_1pass_s` | `prompt_1pass_s` | `bare_5pass_s` | `unload_s` |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| qwen35-4b | run1 | 16.99 | 0 | bfloat16 | 8.41 | 10.11 | 3.97 | 3.17 | 15.42 | 0.16 |
| qwen35-4b | run2 | 11.36 | 0 | bfloat16 | 8.41 | 10.11 | 3.64 | 3.12 | 15.18 | 0.16 |
| skywork-7b | run1 | 2.34 | 0 | bfloat16 | 23.68* | 23.68* | 0.62 | 0.59 | 2.86 | 0.15 |
| skywork-7b | run2 | 2.45 | 0 | bfloat16 | 23.68* | 23.68* | 0.63 | 0.59 | 2.87 | 0.15 |
| olmo3-7b-think | run1 | 2.40 | 0 | bfloat16 | 29.86* | 29.86* | 0.68 | 0.78 | 3.50 | 0.17 |
| olmo3-7b-think | run2 | 2.40 | 0 | bfloat16 | 29.86* | 29.86* | 0.69 | 0.78 | 3.48 | 0.18 |
| dsr1-qwen3-8b | run1 | 2.58 | 0 | bfloat16 | 31.01* | 31.01* | 0.78 | 0.87 | 4.01 | 0.15 |
| dsr1-qwen3-8b | run2 | 2.57 | 0 | bfloat16 | 31.01* | 31.01* | 0.77 | 0.81 | 3.94 | 0.15 |

\* This figure includes the previous model's weights, which were still on the card during this
load (Observation 5). By the checkpoints' safetensors headers, the models' own bf16 weights are
15.23 GB (skywork-7b), 14.60 GB (olmo3-7b-think) and 16.38 GB (dsr1-qwen3-8b)
(`response_6/code/ckpt_bytes.py`). This table is printed by `response_6/code/audit_tables.py`.

**gptoss-120b, both runs** (the two files are byte-identical). There are no `load_seconds`,
`packed_params`, `dtypes`, peaks, shape times, `sample_k4_low_s` or `sampled_tokens`, because
`--skip-sampling` was set and the load failed. The recorded error, which `forward.py` cuts to 500
characters:

```
OutOfMemoryError: CUDA out of memory. Tried to allocate 3.96 GiB. GPU 0 has a total capacity of 94.97 GiB of which 3.40 GiB is free. Including non-PyTorch memory, this process has 91.56 GiB memory in use. Of the allocated memory 74.93 GiB is allocated by PyTorch, and 15.98 GiB is reserved by PyTorch but unallocated. If reserved but unallocated memory is large try setting PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True to avoid fragmentation.  See documentation for Memory Management  (https://docs.pytorch.org/doc
```

## 4. Totals

`totals_s` sums load + shape + unload over the models in each file. `response_6/code/audit_tables.py`
recomputes each total from the entries, and every one matches. It also prints the console rows and
the worst case for each shape:

| Source | Models | `bare_1pass_s` | `prompt_1pass_s` | `bare_5pass_s` |
| --- | --- | ---: | ---: | ---: |
| `run1_small.json` | 4 small | 30.99 | 30.34 | **50.71** |
| `run2_small.json` | 4 small | 25.16 | 24.73 | 44.89 |
| `run1_gptoss_nosampling.json` | gpt-oss (error) | 0 | 0 | 0 |
| `run2_gptoss_nosampling.json` | gpt-oss (error) | 0 | 0 | 0 |
| run1 full command, console lines | 4 small | 29.15 | 28.34 | 48.43 |
| run2 full command, console lines | 4 small | 49.06 | 48.25 | **68.62** |

There is no five-model `totals_s`. The 0 rows are not measurements: `forward.py` adds
`m.get("load_seconds", 0)` and so on, and an error entry has none of these fields. The two console
rows come from the per-model lines that the timed-out full commands printed before gpt-oss
(Observation 6). run2's figure is higher because one skywork-7b load took 22.58 s.

G-M10 (bound: measured worst case ≤ 1,800 s; budget 3,600 s):

| Candidate | Worst measured | ≤ 1,800 s | ≤ 3,600 s |
| --- | ---: | --- | --- |
| Four small models, bare, 1 pass | 49.06 s | yes | yes |
| Four small models, chat prompt, 1 pass | 48.25 s | yes | yes |
| Four small models, bare + 4 typos, 5 passes | 68.62 s | yes | yes |
| Any of these shapes with gpt-oss-120b as the fifth model | not measurable: does not load on one card | undecided | undecided |
| gpt-oss-120b k = 4 sampling at `low` | not measured | undecided | undecided |
| M11a (constant, no model load), `run_local.py` wall time | 0.65 s | yes | yes |

## 5. M11a

`/usr/bin/time -v python scripts/run_local.py <repo>/dist/solution-m11a-constant-gptoss-main.zip
--input-dir data/val-sample/input --reference-dir data/val-sample/reference` was run from
getting-started `de79405`. These are the README's flags. The ZIP has no `small.txt`. The command
ran inside the same no-network namespace, with the cache read-only. It printed:

| coverage | invalid_predictions | accuracy | wall time | user / sys | max RSS | exit |
| ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 1.0 | 0 | 0.625 | 0:00.65 | 0.37 s / 0.04 s | 23,304 kB | 0 |

`data/val-sample/` has been in the getting-started checkout since 10 Oct 18:02 MDT. It is not
tracked there. The command that built it, presumably `import_hf_dataset.py`, is not in the audit's
logs. The accuracy is the scoring program's printed aggregate; this side did not open the
reference.

## 6. Deviations

1. **No `run1.json` or `run2.json`: each run was split.**
   - Why: `forward.py` writes its report only at the end. So `comp_job.sh` was written before the
     run to give the full command 3 h (`timeout 3h`). If that failed, it would rerun the four small
     models and gpt-oss-120b `--skip-sampling` (under a 2 h limit) as separate commands, so that no
     model's timings were lost. The split went in when `comp_job.sh` was first committed
     (`9f859f5`, 10 Oct 18:28 MDT). The expectation then was that gpt-oss would dequantize, then
     spill to the CPU or be OOM-killed.
   - What happened: both full commands hit the limit (`run<k>.mode`: `full command failed rc=124
     -- split run`). Both gpt-oss commands returned 0, because `forward.py` records a failed load as
     the model's `error` and carries on.
   - Consequence: the files hold four-model totals and a gpt-oss error. The k = 4 sampling step was
     never timed.
2. **Files differ from the instruction's table.** In place of `run1.json` and `run2.json`, the
   response commits `run<k>_small.json` and `run<k>_gptoss_nosampling.json`. It also commits
   `run<k>.mode`, `run<k>.console.log` (the only record of the timed-out full commands and of the
   load warnings) and `device.txt`. `run_local.log` is as specified. `collect.py`'s phase-6 branch
   was changed to copy these files.
3. **The full error is not recorded.**
   - `forward.py` stores `str(exc)[:500]` and prints the first 400 characters of each entry. So the
     end of the OOM message (after "(https://docs.pytorch.org/doc") and the traceback, which would
     show where in `from_pretrained` it failed, are lost.
   - The run was not repeated to get them, because that needs the GPU and the same failure.
4. **The image is replicated, not built** (Response 1 §2).
   - The `pytorch/pytorch:2.12.1-cuda13.2-cudnn9-runtime` base image's own contents were not
     reproduced, only its torch/CUDA build and `Dockerfile.competition`'s pip pins. So "no `kernels`"
     is checked against the Dockerfile's pip line and the replica, not against the base image.
   - The repository was at its own path, not mounted at `/work`. The cache was at its own path, not
     `/app/data/huggingface`, with `HF_HOME` set to it. `forward.py` resolves its own paths, so
     neither difference changes what was loaded.
   - The cache also holds the panel and generator checkpoints. Loads are by repository and pinned
     revision, so they were not touched.
5. **Card edition.** This card is the RTX PRO 6000 Blackwell **Max-Q Workstation Edition**.
   getting-started's README says only "one NVIDIA RTX PRO 6000 (Blackwell, compute capability 12.0)
   with 96 GB of VRAM" and names no edition. Timings on another edition may differ.
6. **CPU and RAM.** The README describes 192 cores and no per-container memory cap. This
   allocation's CPU and memory limits were not recorded. The CPU-offloaded gpt-oss load in the full
   commands (Observation 4) depends on host memory.
7. **`run_local.py` was run with the replica's Python** (`…/aimo_envs/competition/bin/python`),
   not `uv run` as in the README.

## 7. Observations

1. **Load warnings.**
   - gpt-oss-120b, all four loads: `[transformers] MXFP4 quantization requires the kernels package:
     pip install kernels>=0.12.0. We will default to dequantizing the model to bf16.` The warning
     comes before the weight-loading bar, so the model is set to dequantize before any weight is
     loaded. The multi-card
     features run of Instruction 5, in the same image, recorded `packed_params` 0 and bf16
     (`data/features/gptoss-120b/meta.json`).
   - Installing `kernels` would not be enough offline. In transformers 5.13.0,
     `quantizers/quantizer_mxfp4.py` (line 60) also fetches `kernels-community/gpt-oss-triton-kernels`
     (version 1) through `get_kernel`, so that repository would need to be in the cache. This was
     read from the installed source, not tested.
   - qwen35-4b: `The fast path is not available because one of the required library is not
     installed. Falling back to torch implementation` (flash-linear-attention, causal-conv1d).
   - dsr1-qwen3-8b: `Unrecognized keys in rope_parameters for 'rope_type'='yarn': {'attn_factor'}`.
2. **The size gap.**
   - Read from the safetensors headers of the pinned snapshot (`response_6/code/gptoss_size.py`):
     the checkpoint stores 65,248,815,744
     bytes (60.77 GiB: 56.73 GiB of uint8 MXFP4 blocks and scales, 4.04 GiB of bf16).
   - Dequantized, it is 116,829,156,672 parameters × 2 bytes = 233,658,313,344 bytes = **217.6
     GiB**, 2.29× the card's 94.97 GiB.
   - Method: each `*_blocks` byte holds two FP4 values, the `*_scales` tensors disappear on
     dequantization, and every other tensor keeps its size.
   - The `comp_job.sh` comment's "~240 GB" was an earlier estimate. The computed figure is 233.7 GB.
3. **Memory at the OOM**, identical in both runs:
   - 3.96 GiB requested; 74.93 GiB allocated by PyTorch; 15.98 GiB reserved but unallocated.
   - 91.56 GiB in use by the process; 3.40 GiB free.
   - The exception came from inside `load()`: the entry has no `load_seconds`, which is written
     only after `load()` returns. It came after the weight-loading bar reached 615/615 at 4:45
     (run1) and 4:42 (run2).
   - The hint about `expandable_segments` addresses at most the 15.98 GiB of fragmentation, not a
     bf16 model 2.29× the card's size.
4. **In the full commands, gpt-oss loaded with CPU offload instead.**
   - In both full commands, the gpt-oss bar reached 615/615 at 4:20 (run1) and 4:14 (run2). The
     next line was `Some parameters are on the meta device because they were offloaded to the cpu.`
     There was no OOM.
   - After that, nothing was printed until the 3 h kill, about 2 h 50 min later. `forward.py`
     prints a model's line only after all its timings, so which step gpt-oss was in (forward passes
     or sampling) is not recorded.
   - Placement was `device_map="auto"`, `forward.py`'s default, in every load.
   - Why the same load offloaded here but OOMed when alone is not established. One recorded
     difference is Observation 5: dsr1-qwen3-8b's ~16.4 GB was still on the card.
   - Either way, getting-started's README says that on the evaluation card `device_map="auto"`
     "places the whole model on that card", that gpt-oss-120b fits, and that it loads in about four
     seconds. None of that holds in this replica.
5. **`forward.py`'s `unload()` does not free the model before the next load.**
   - `unload(model)` deletes only its own argument. The audit loop's `model` keeps the previous
     model alive until the next `load()` returns.
   - The numbers show it. Each `peak_gb_after_load` after the first equals the previous model's
     weights plus the model's own, to within 0.04 GB, by the checkpoints' header sizes
     (`response_6/code/ckpt_bytes.py` prints both sides for both runs):
     - qwen35-4b's language-model weights are 8.412 GB, and its figure is 8.41.
     - skywork-7b: 8.41 + 15.23 vs. 23.68.
     - olmo3-7b-think: 15.23 + 14.60 vs. 29.86.
     - dsr1-qwen3-8b: 14.60 + 16.38 vs. 31.01.
   - So for skywork-7b, olmo3-7b-think and dsr1-qwen3-8b, `peak_gb_after_load` and `peak_gb`
     overstate one model's footprint.
   - `unload_s` (0.15–0.18 s) times `gc.collect()` and `empty_cache()` while the model is still
     referenced, not its release.
   - In the five-model commands, gpt-oss loaded next to dsr1-qwen3-8b's weights.
   - Not changed here: `forward.py` is the team's (§2 rule).
6. **The four small models were also timed in the two full commands.** The values come from the
   console lines, which are cut at 400 characters, so `peak_gb` is missing. They are parsed by
   `response_6/code/audit_tables.py`, which also prints the loading-bar times above and the ranges
   in Observation 7:

   | model | full run | `load_seconds` | `bare_1pass_s` | `prompt_1pass_s` | `bare_5pass_s` | `unload_s` |
   | --- | --- | ---: | ---: | ---: | ---: | ---: |
   | qwen35-4b | run1 | 15.01 | 4.06 | 3.15 | 15.21 | 0.16 |
   | skywork-7b | run1 | 2.33 | 0.63 | 0.60 | 2.88 | 0.15 |
   | olmo3-7b-think | run1 | 2.43 | 0.69 | 0.79 | 3.44 | 0.18 |
   | dsr1-qwen3-8b | run1 | 2.58 | 0.77 | 0.81 | 3.91 | 0.15 |
   | qwen35-4b | run2 | 14.67 | 4.14 | 3.22 | 15.54 | 0.16 |
   | skywork-7b | run2 | 22.58 | 0.64 | 0.59 | 2.84 | 0.15 |
   | olmo3-7b-think | run2 | 2.40 | 0.69 | 0.78 | 3.43 | 0.18 |
   | dsr1-qwen3-8b | run2 | 2.56 | 0.76 | 0.81 | 3.97 | 0.15 |

7. **Load and pass times of the small models.**
   - Loads take 2.3–2.6 s for the 7–8B models, near the README's "about two seconds from the warm
     cache". There are two exceptions:
     - qwen35-4b, the first load of every command, took 11.4–17.0 s.
     - skywork-7b took 22.58 s once: the first small-model load of run2's full command, after
       run1's gpt-oss loads had read the 61 GiB checkpoint.
   - Forward passes over 30 problems take 0.59–0.87 s per single-pass shape for the 7–8B models
     and 2.8–4.0 s for the five-pass shape.
   - qwen35-4b is the slowest at 3.1–4.1 s per single pass and 15.2–15.5 s for five passes. It is
     the model that falls back to the torch implementation (Observation 1); whether that is the
     cause was not tested.
8. **Open for the team (not decided here):**
   - Whether the evaluation image really differs from this replica. The README says gpt-oss-120b
     fits and loads in about 4 s. Here it dequantizes to 217.6 GiB and does not fit.
   - Whether to add `kernels` to the replica, and to the cache the `gpt-oss-triton-kernels` hub
     repository it fetches. Either changes the pinned image, but it is the only way found to measure
     gpt-oss in MXFP4 on one card.
   - Whether `forward.py`'s `unload()` and the 500-character error cut (Observations 3 and 5) should
     be fixed before any re-audit.
   - Whether shapes that need gpt-oss-120b white-box stay candidates.

## 8. Files

### Files in Response_for_experiments/response_6/

`sha256.md` in that folder is written by `code/collect.py 6` (response_1's code folder).

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_6/device.txt` | 71 | `77acf21508ebdd84ba2f057321acf2dcf10987b3e4191642a318c28a7d609a4e` |
| `Response_for_experiments/response_6/run1.console.log` | 32008 | `a6d13aafd9a0990e2e3bec20cb00fa6a829a6070a04ba441bc12cff48cc04b94` |
| `Response_for_experiments/response_6/run1.mode` | 68 | `e029498c796a054d74b3748f94f402159a93a12cb811c578177aee22175d44c6` |
| `Response_for_experiments/response_6/run1_gptoss_nosampling.json` | 890 | `e4c5b711942fdf4a1dbfea4d269b0ef2ee24bbefcb3282cf13a15158e6d4433f` |
| `Response_for_experiments/response_6/run1_small.json` | 2327 | `58ac7f24910ffa64d1b3b20b9cc826d2cafe0e860badd50825f1064469b9fb46` |
| `Response_for_experiments/response_6/run2.console.log` | 34154 | `7884de04fbc1c80f4c07f364cfec6d14af2add38344fdbac6ddfdbb28ca6510d` |
| `Response_for_experiments/response_6/run2.mode` | 68 | `e029498c796a054d74b3748f94f402159a93a12cb811c578177aee22175d44c6` |
| `Response_for_experiments/response_6/run2_gptoss_nosampling.json` | 890 | `e4c5b711942fdf4a1dbfea4d269b0ef2ee24bbefcb3282cf13a15158e6d4433f` |
| `Response_for_experiments/response_6/run2_small.json` | 2332 | `8109ddf28f62f117354814840f6bc44ca389ffef9d9c407a31f94c31700190c4` |
| `Response_for_experiments/response_6/run_local.log` | 1099 | `49813d41685ee4f9488868ffa0b6c89f95be3510fc46f21f7ff2b19d7828e1bc` |

Each is a byte copy of the file of the same name in `data/audit/`, with the same sha256.

### Code

The scripts behind every number in this response that is not copied straight from an audit file.
Each resolves its own paths (`ROOT = Path(__file__).resolve().parents[3]`) and reads the pinned
revisions from `jobs/forward.py`'s `MODELS`. `collect.py`'s file list skips anything under `code/`,
so `sha256.md` does not list these three; they are listed here instead.

- `code/audit_tables.py` reads the committed files in `response_6/` and prints:
  - the §3 per-model table;
  - each file's `totals_s`, as recorded and as recomputed;
  - whether the two gpt-oss files are byte-identical;
  - the console lines of the full commands (Observation 6) and the gpt-oss loading-bar times
    (Observations 3 and 4);
  - the §4 four-model totals and the worst case per shape;
  - the ranges quoted in §1 and Observation 7.

  Run: `python Response_for_experiments/response_6/code/audit_tables.py`.
- `code/gptoss_size.py` reads only the safetensors headers of the pinned gpt-oss-120b snapshot. It
  prints the stored size, the parameter count after dequantization, and the bf16 size: 217.6 GiB,
  2.29× the 94.97 GiB that the OOM message reports (Observation 2).

  Run: `AIMO_HF_HOME=<the cache comp_job.sh mounts> python …/gptoss_size.py`. `--hf-home` also
  works, and `HF_HOME` is the fallback.
- `code/ckpt_bytes.py` reads the safetensors headers of the four small checkpoints and prints their
  weight bytes. It also compares each `peak_gb_after_load` in both `run<k>_small.json` with the
  previous model's weights plus the model's own (the §3 footnote and Observation 5). It takes the
  same cache arguments as `gptoss_size.py`.

All three were run from this folder with the repository's `.venv` and printed the numbers quoted
above.

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_6/code/audit_tables.py` | 6442 | `5aab69ec25255d47b1aeddd61ad4cf20d4924233368b5d4c3d98f0d976ac0179` |
| `Response_for_experiments/response_6/code/ckpt_bytes.py` | 3876 | `427cc4bdf2c4154967f6b931630263c81b76fee94ea8e51eac1792c7c9624d10` |
| `Response_for_experiments/response_6/code/gptoss_size.py` | 3746 | `246de6cd85edc12afbace3af79a26d8bfaf6f2d02f190cb53ab479160fa53237` |

### Kept on this machine (not committed)

Every file in `data/audit/` is committed above. The audit wrote no records or feature arrays. The
wrapper's own log, which gives the step times in §2, stays on this machine:

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/fleet/logs/audit.log` | 354 | `9be749b0edd1b22ee14dcd65c8ac1baaf937823c3a5869e434613cddc9c55830` |
