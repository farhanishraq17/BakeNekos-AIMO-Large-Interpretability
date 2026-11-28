# Response 5 — Forward-pass features of the five evaluated models (M4, M6, M7)

Run on CHPC (University of Utah) granite, 10–12 Oct 2026, by the team's Claude Code session on the
runner's side. **Complete:** all five models, smoke and full run, every check of §5 of the
instruction.

## 1. Summary

- **All five models finished** with the expected rows: qwen35-4b, skywork-7b, olmo3-7b-think and
  dsr1-qwen3-8b with 3,360 each, gpt-oss-120b with 10,080 (3,360 texts × low/medium/high). Every
  tokenizer passed its round trip. There are **0 NaN** in `nll_mean` and `next_token_entropy`, in
  every other numeric field of `index.jsonl`, and in every `.npy` array.
- **gpt-oss-120b ran in bf16, not MXFP4:** `packed_params` = 0, dtypes `torch.bfloat16`. The pinned
  image has no `kernels` package, so transformers dequantized the checkpoint to bf16, 217.6 GiB
  (233.7 GB) of weights. Being offline did not cause this. The package is missing from the image,
  so a network would not have supplied it, and no networked re-run was made.
- **One deviation for gpt-oss-120b, approved by the user (§4.1).** In the pinned torch
  2.12.1+cu132, `torch.ldexp` has no device guard. transformers' MXFP4→bf16 dequantization
  therefore crashes on every multi-card load of gpt-oss-120b (CUDA illegal memory access). One
  card cannot hold the 217.6 GiB. The features were extracted on 8 cards, with a startup hook that
  runs `ldexp` under its input's own card. The four small models ran unpatched.
- **Nothing blocks the CPU analysis.** For the team:
  - `next_token_entropy` is about 0 for every row of dsr1-qwen3-8b and gpt-oss-120b, so it carries
    no signal for those two (§5.3).
  - gpt-oss's router statistics are taken over a full 128-expert softmax of the raw router logits
    (§5.5).
  - For the submission, not this analysis: in the pinned image gpt-oss-120b neither stays in MXFP4
    nor fits one card. The Instruction 6 audit records that OOM.

## 2. Environment

| | |
| --- | --- |
| Repository commit | instructions at `659d06e`. `jobs/forward.py` is unchanged since `9684ac7` and ran unmodified. The runner wrapper `Response_for_experiments/response_1/code/comp_job.sh` ran with the wrapper fix later committed in `ad1d123` (small models; `HEAD` was `d2710e7`) and as of `245842c`, which adds the ldexp patch (gpt-oss-120b; `HEAD` was `c350c5c`) |
| Image | **not built with Docker** (Response 1 §2): no NVIDIA container runtime on these nodes. A venv replica of `Dockerfile.competition`'s exact pins, getting-started commit `de794053debe75a711400696e66b60937cebbb1b` |
| torch / transformers (as recorded in every `meta.json`) | **2.12.1+cu132 / 5.13.0**, CUDA 13.2, Python 3.12.15 |
| `kernels` package | **absent** from the replica (`importlib.util.find_spec("kernels")` is `None`), and absent from `Dockerfile.competition`'s pins |
| Offline | **yes**, exactly as at evaluation. Every run was inside an unprivileged user+mount+network namespace (`unshare -rmn`: no network), with the Hugging Face cache bind-mounted read-only as `HF_HOME`, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and `--offline`. No model needed a networked re-run. |
| `--device-map` | **not passed**, so `forward.py`'s default `auto` for all five models |
| GPUs, small models | 1× **NVIDIA H200** (`grn030`, Slurm job 2063860, GPU index 2), one model after another. grn030's H200s are power-capped at 200 W by the site (Response 1 §4). |
| GPUs, gpt-oss-120b | 8× **NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition** (96 GB; 94.97 GiB as torch reports it), driver 595.91.07, `grn074` (Slurm job 2153134). PCIe, no NVLink (`nvidia-smi topo -m`: NODE/SYS); `torch.cuda.can_device_access_peer` is 1 for every pair. `srun -c 32 --mem=400G`. |
| Dates (MDT) | small models: 10 Oct 2026, 21:23–21:57. gpt-oss-120b: 12 Oct 2026, 13:29–14:08 (failed attempts 11 Oct 19:30 and 21:11, §4.1) |

Each model ran as `comp_job.sh features <model-key>`, which runs the instruction's two commands in
order: `forward.py features --model-key <key> --offline --limit 3 --out-dir data/features-smoke`,
then the same without `--limit`, with `--out-dir data/features`. The `revision` in every
`meta.json` equals the instruction's §3 table. `inputs_sha256` equals the files in `data/inputs/`
today: `problems.jsonl` `3962798d…bb27`, `typos.jsonl` `49eff3f7…c10e`. These are the "as written
(LF)" hashes of Response 1 §3, which match the published ones after LF→CRLF.

## 3. Per-model table

From each `meta.json` and `index.jsonl`, printed by `collect.py 5` as is:

| model_key | rows | expected | seconds | load_seconds | packed_params | dtypes | hidden shape | NaN nll_mean | NaN next_token_entropy | tokenizer_round_trip |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |
| dsr1-qwen3-8b | 3360 | 3360 | 265 | 6.6 | 0 | torch.bfloat16 | (3360, 37, 4096) | 0 | 0 | True |
| gptoss-120b | 10080 | 10080 | 2155 | 18.7 | 0 | torch.bfloat16 | (10080, 37, 2880) | 0 | 0 | True |
| olmo3-7b-think | 3360 | 3360 | 316 | 5.8 | 0 | torch.bfloat16 | (3360, 33, 4096) | 0 | 0 | True |
| qwen35-4b | 3360 | 3360 | 788 | 5.2 | 0 | torch.bfloat16 | (3360, 33, 2560) | 0 | 0 | True |
| skywork-7b | 3360 | 3360 | 220 | 7.0 | 0 | torch.bfloat16 | (3360, 29, 3584) | 0 | 0 | True |

`seconds` is the feature loop after loading. It excludes `load_seconds`. Where each model ran
(times MDT, from the job logs and the files' modification times, as `code/check5.py` prints them):

| model_key | host (job), GPUs | model class | started | smoke `meta.json` | full `meta.json` | smoke rows | smoke `load_seconds` |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| dsr1-qwen3-8b | grn030 (2063860), 1× H200 | Qwen3ForCausalLM | 10 Oct 21:23:39 | 21:24:27 | 21:29:29 | 3 | 7.4 |
| olmo3-7b-think | grn030 (2063860), 1× H200 | Olmo3ForCausalLM | 10 Oct 21:29:39 | 21:30:24 | 21:36:11 | 3 | 6.3 |
| qwen35-4b | grn030 (2063860), 1× H200 | Qwen3_5ForCausalLM | 10 Oct 21:36:39 | 21:37:18 | 21:50:59 | 3 | 5.6 |
| skywork-7b | grn030 (2063860), 1× H200 | Qwen2ForCausalLM | 10 Oct 21:51:39 | 21:52:42 | 21:57:01 | 3 | 30.8 |
| gptoss-120b | grn074 (2153134), 8× RTX PRO 6000 | GptOssForCausalLM | 12 Oct 13:29:07 | 13:31:43 | 14:08:16 | 9 | 119.2 |

**Checks (instruction §5):**

1. **`rows` = expected** for all five (3,360 × 4; 10,080).
2. **`tokenizer_round_trip` is `true`** for all five (`tokenizer_class` `TokenizersBackend`, the
   checked tokenizer of `vendor/small_track/datagen/tokenizer_check.py`).
3. **NaN in `nll_mean` and `next_token_entropy`: 0** for every model. Beyond what was asked:
   - no `None` and no non-finite value in any numeric field of `index.jsonl` (`nll_q10`,
     `nll_q50`, `nll_q90`, `nll_max`, `nll_std`, `n_tokens_*`, and for gpt-oss every value of
     `router_entropy` and `router_topk_mass`);
   - no NaN or Inf in any `hidden_last.npy` or `router_load.npy`.
4. **gpt-oss-120b: `packed_params` = 0, so transformers dequantized it to bf16.** The warning
   transformers printed at every load (smoke and full run), verbatim:

   ```
   [transformers] MXFP4 quantization requires the `kernels` package: `pip install kernels>=0.12.0`. We will default to dequantizing the model to bf16.
   ```

   The size comes from the checkpoint's safetensors headers (`code/bf16_size.py`, headers only):

   - 57,330,892,800 packed expert bytes hold 114,661,785,600 FP4 values;
   - plus 2,167,371,072 bf16 parameters;
   - that is 116,829,156,672 parameters after dequantization;
   - × 2 bytes = **217.6 GiB = 233.7 GB** (the instruction's "about 240 GB").

   `meta.json`'s `quantization` is `null`. The checkpoint's `config.json` says
   `"quant_method": "mxfp4"`, so the loaded model no longer carries a quantization config.
5. **`hidden_last.npy` shapes**, read from the `.npy` headers, all float16, each equal to
   (`rows`, *`hidden_shape`) in `meta.json`:
   - dsr1-qwen3-8b (3360, 37, 4096)
   - gptoss-120b (10080, 37, 2880)
   - olmo3-7b-think (3360, 33, 4096)
   - qwen35-4b (3360, 33, 2560)
   - skywork-7b (3360, 29, 3584)

   gpt-oss's `router_load.npy` is (10080, 36, 128) float16. Each layer's 128 values sum to
   0.9999–1.0001.

Alignment, also checked:

- `row_index` runs 0…rows−1 without gaps.
- The rows follow the inputs exactly: the 672 originals, then the 2,688 `typos` rewrites. Each
  `problem_id` and `variant_id` appears once per effort, and gpt-oss's efforts run low, medium,
  high within each text.
- gpt-oss's bare-text statistics are identical across the three effort rows of a text. They are
  computed once per text.
- `response_5/<model-key>/index.jsonl.gz` decompresses to the exact bytes of
  `data/features/<model-key>/index.jsonl`, and each `meta.json` copy is byte-identical.

## 4. Deviations

1. **gpt-oss-120b was loaded with a `torch.ldexp` device guard and on the main thread.** The user
   approved this deviation on 12 Oct (commit `245842c`, 12:19 MDT, before the run).
   - **What failed** (from `data/fleet/logs/features__gptoss-120b.log`; markers in
     `data/fleet/failed_history/`). Both attempts crashed while loading, before any row was
     written:
     - Attempt 1: 11 Oct 19:30 MDT, `grn075` (job 2153193), 4× RTX PRO 6000, default threaded
       load. The last progress printed was "Loading weights 191/615".
     - Attempt 2: 11 Oct 21:11 MDT, `grn074` (job 2153134), 8× RTX PRO 6000,
       `HF_DEACTIVATE_ASYNC_LOAD=1` (commit `a08286e`). The last progress printed was "Loading
       weights 74/615".

     The full error of attempt 2 follows. Path prefixes are shortened to `<repo>` and `<env>` (the
     replica's `site-packages`), and the caret lines are removed:

     ```
     [transformers] MXFP4 quantization requires the `kernels` package: `pip install kernels>=0.12.0`. We will default to dequantizing the model to bf16.
     Traceback (most recent call last):
       File "<repo>/jobs/forward.py", line 244, in <module>
         main()
       File "<repo>/jobs/forward.py", line 240, in main
         {"features": cmd_features, "audit": cmd_audit}[args.command](args)
       File "<repo>/jobs/forward.py", line 138, in cmd_features
         tokenizer, model, info = load(model_id, None if args.model_path else revision, args.offline, args.device_map)
       File "<repo>/jobs/forward.py", line 55, in load
         model = AutoModelForCausalLM.from_pretrained(
       File "<env>/transformers/models/auto/auto_factory.py", line 402, in from_pretrained
         return model_class.from_pretrained(
       File "<env>/transformers/modeling_utils.py", line 4368, in from_pretrained
         loading_info, disk_offload_index = cls._load_pretrained_model(model, state_dict, checkpoint_files, load_config)
       File "<env>/transformers/modeling_utils.py", line 4502, in _load_pretrained_model
         loading_info, disk_offload_index = convert_and_load_state_dict_in_model(
       File "<env>/transformers/core_model_loading.py", line 1660, in convert_and_load_state_dict_in_model
         realized_value = mapping.convert(
       File "<env>/transformers/core_model_loading.py", line 1130, in convert
         collected_tensors = self.materialize_tensors()
       File "<env>/transformers/core_model_loading.py", line 925, in materialize_tensors
         tensors = [func() for func in tensors]
       File "<env>/transformers/core_model_loading.py", line 1199, in _job
         return _materialize_copy(tensor, device, dtype)
       File "<env>/transformers/core_model_loading.py", line 1185, in _materialize_copy
         tensor = tensor.to(device=device, dtype=dtype)
     torch.AcceleratorError: CUDA error: an illegal memory access was encountered
     Search for `cudaErrorIllegalAddress' in https://docs.nvidia.com/cuda/cuda-runtime-api/group__CUDART__TYPES.html for more information.
     CUDA kernel errors might be asynchronously reported at some other API call, so the stacktrace below might be incorrect.
     For debugging consider passing CUDA_LAUNCH_BLOCKING=1
     Compile with `TORCH_USE_CUDA_DSA` to enable device-side assertions.
     ```

     Attempt 1's traceback is the same, except that `materialize_tensors` collects the tensor
     from a loader thread (`core_model_loading.py` line 922, `future.result()`, through
     `concurrent/futures/thread.py`).
   - **Root cause.** This was diagnosed on 12 Oct around 12:10 MDT on `grn082` (4× RTX PRO 4000
     Blackwell), in the same replica; the diagnosis is logged in `data/fleet/observations.md`.
     - torch 2.12.1+cu132's `torch.ldexp` has no device guard. Take tensors on `cuda:1` while the
       current device is `cuda:0`: `torch.ldexp(x, e)` raises a CUDA illegal memory access, with or
       without `out=`. Inside `with torch.cuda.device(1):` it works.
     - transformers 5.13.0 dequantizes MXFP4 to bf16 in `integrations/mxfp4.py`,
       `_convert_moe_packed_tensors`, line 302: `torch.ldexp(sub, exp, out=sub)`. That code runs on
       each parameter's own card and does not switch the current device.
     - So in the pinned image, every multi-card load of gpt-oss-120b crashes at the first layer
       placed off `cuda:0`. On grn082 that layer was at 39/615, where `cuda:1` starts.
     - Plain copies host→`cuda:1` and `cuda:0`→`cuda:1` were correct on the same cards, so this is
       not broken P2P.

     The diagnosis's repro, which was not re-run for this response (both scripts are in
     `Response_for_experiments/response_1/code/patches/ldexp_guard/repro/`: `ldexp.py` below, and
     `micro.py`, transformers' own conversion on real layer-4 tensors):

     ```python
     x = torch.ones(1024, 32, dtype=torch.bfloat16, device="cuda:1")
     e = torch.full((1024, 1), 3, dtype=torch.int32, device="cuda:1")
     torch.cuda.set_device(0)
     torch.ldexp(x, e, out=x)            # illegal memory access; under torch.cuda.device(1): ok
     ```
   - **Why not one card.** Without `kernels`, the model is 217.6 GiB in bf16. Instruction 6's
     one-card loads on `grn073` (1× RTX PRO 6000) went out of memory, per
     `data/audit/run1_gptoss_nosampling.json`: "Tried to allocate 3.96 GiB. GPU 0 has a total
     capacity of 94.97 GiB of which 3.40 GiB is free".
   - **The patch.** `Response_for_experiments/response_1/code/patches/ldexp_guard/sitecustomize.py`
     is a startup hook on `PYTHONPATH`. It replaces `torch.ldexp` with a wrapper that runs the
     original under `torch.cuda.device(input.device)` whenever the input is on a GPU. The
     arguments, the arithmetic and the result are unchanged. Commit `245842c` records the
     diagnosis's check: "real layer-4 tensors dequantize to an identical result (mean
     0.019673969596624374 either way)".
     - **Scope.** Only `comp_job.sh`'s gpt-oss-120b branch of `features` sets it. It sets it
       together with `HF_DEACTIVATE_ASYNC_LOAD=1`, which loads on the main thread with the same
       weights, dtype and placement. The run's log records it:
       `[comp] deviation: torch.ldexp device guard via <repo>/Response_for_experiments/response_1/code/patches/ldexp_guard/sitecustomize.py`.
     - The four small models ran on 10 Oct, before the patch existed, in the pinned image
       untouched. The audit does not use the patch.
   - **Result.** Attempt 3, 12 Oct 13:29–14:08 MDT, `grn074` (job 2153134), 8× RTX PRO 6000,
     `device_map` `auto`:
     - both loads, smoke and full, reached "Loading weights 615/615"; the smoke run wrote 9 rows;
     - the full run: 10,080 rows, bf16, `packed_params` 0, `hidden_last` (10080, 37, 2880), no NaN;
     - `rc=0` at 14:08:18 (`data/fleet/done/features__gptoss-120b`).
2. **Competition image replicated, not built** (Response 1 §2 and Deviation 7). The same venv
   replica and offline namespace served all five models (§2).

## 5. Observations

1. **Load-time warnings** (each printed at both loads, smoke and full run):
   - gpt-oss-120b: the MXFP4 `kernels` warning, quoted in §3, check 4.
   - dsr1-qwen3-8b: `[transformers] Unrecognized keys in `rope_parameters` for 'rope_type'='yarn': {'attn_factor'}`.
   - qwen35-4b: `[transformers] The fast path is not available because one of the required library is not installed. Falling back to torch implementation. To install follow https://github.com/fla-org/flash-linear-attention#installation and https://github.com/Dao-AILab/causal-conv1d`.
   - olmo3-7b-think and skywork-7b: no warning.
2. **Speed.**
   - **qwen35-4b is the slowest small model** although it is the smallest: 788 s, 0.117 s per
     pass. The others take 0.033–0.047 s per pass (skywork-7b 220 s, dsr1-qwen3-8b 265 s,
     olmo3-7b-think 316 s; each does 2 passes per text). The torch fallback named in its warning is
     the likely reason; this was not measured.
   - gpt-oss-120b took 2,155 s over 8 cards: 0.160 s per pass, 4 passes per text.
   - The four small models shared one H200, grn030's GPU 2, where `run_jobs_on.py` ran them: the
     card is too slow for labelling units (its docstring). On 12 Oct it was seen at 345 MHz and 97 °C under thermal and
     power throttle (commit `b105ad7`). Its state during these runs was not logged. So these
     `seconds` measure nothing about the evaluation hardware; Instruction 6's audit does.
   - `load_seconds` depends on the page cache. In each job the smoke load came first and was cold:
     gpt-oss-120b 119.2 s, then 18.7 s for the full run straight after; skywork-7b 30.8 s, then
     7.0 s.
3. **`next_token_entropy` is about 0 for dsr1-qwen3-8b and gpt-oss-120b**:
   - dsr1-qwen3-8b: at most 7.3e-06 nats, median 2.0e-08;
   - gpt-oss-120b: at most 1.1e-07, median 4.9e-08;
   - no row of either is above 1e-3.

   Their chat prompts end before the reasoning starts:
   - DeepSeek's ends at `<｜Assistant｜>`;
   - gpt-oss's ends at `<|start|>` `assistant`;
   - the next token is fixed by the format there (presumably `<think>` and `<|channel|>`).

   The other three end at or just after `<think>`, and their entropies spread: olmo3-7b-think
   0.079–1.260 (median 0.505), qwen35-4b 0.033–1.124 (median 0.732), skywork-7b 0.293–0.591
   (median 0.434). As built, this feature has no signal for the two models. The last prompt tokens
   come from the same tokenizer and template call, on a test prompt (`code/prompt_tail.py`).
4. **gpt-oss's three efforts change the prompt.** For every text the three prompts have the same
   token length. They differ in one token, the word after `Reasoning:` in the system message
   (checked on a test prompt, `code/effort_diff.py`). Yet no text has identical `hidden_last` across its efforts (0 of
   3,360), and none has identical `router_entropy`. The median of the largest absolute difference is 1,656 (low–medium), 2,048
   (low–high) and 1,536 (medium–high).
5. **gpt-oss's router statistics are over all 128 experts.** In transformers 5.13.0,
   `output_router_logits` records output 0 of `GptOssTopKRouter`, the raw logits
   (`modeling_gpt_oss.py` lines 132–135 and 409). `forward.py` softmaxes them over all 128 experts.
   The model itself mixes only its top 4, with a softmax over those 4. So the `router_*` values are
   not the model's mixing weights. Averaged over the prompt's tokens, they are flat:
   - `router_topk_mass` 0.082–0.165;
   - `router_entropy` 4.286–4.718 nats, against a maximum of ln 128 = 4.852;
   - `router_load` per expert 0.000012–0.066.
6. **Hidden-state magnitudes in float16.**
   - gpt-oss-120b reaches |35,328| at layer index 31, about half of float16's 65,504. At that size
     float16 steps by 32.
   - Its largest value per layer index rises overall from 21 (embeddings) to 35,328 at index 31,
     then falls to 188 at index 36, the last.
   - The small models stay within |1,032| (skywork-7b), |588| (dsr1-qwen3-8b), |73| (qwen35-4b)
     and |70| (olmo3-7b-think).
   - Nothing overflowed (0 Inf).
7. **Smoke and full run agree exactly.** For all five models the smoke rows equal the full run's
   first rows, with the same ids and a difference of 0.0 in `nll_mean` and
   `next_token_entropy`. These were two separate loads on the same cards.
8. **No bare text reached the 2,048-token truncation.** The longest `n_tokens_bare` is 1,290–1,307
   tokens across models (median 79–83). Prompt lengths have medians of 101 (dsr1-qwen3-8b), 103
   (skywork-7b), 109 (qwen35-4b), 161 (gpt-oss-120b) and 170 (olmo3-7b-think).
9. **The first launch of the four small models failed in the wrapper**, 10 Oct 21:13–21:16 MDT,
   before any model loaded:
   `exec: <repo>/jobs/forward.py: cannot execute: Permission denied`.
   `comp_job.sh`'s offline wrapper shifted one argument too many and dropped the interpreter.
   It was fixed (`ad1d123`), and each model was launched again minutes later. Those failed launches
   wrote nothing.

## 6. Files

`collect.py 5` copied the data files and computed their sha256s, which are also in
`response_5/sha256.md`. It ran unchanged: its phase 5 already writes the instruction's file names.

Every number in this response that `collect.py` does not print comes from one of the scripts in
`response_5/code/`. Each resolves its own paths, and all ran from there on CPU in the repository's
`.venv`. The three that read a tokenizer or the checkpoint also need `HF_HOME` set to the model
cache and `HF_HUB_OFFLINE=1`. Model ids, revisions, the prompt suffix and the template call come
from `jobs/forward.py`.

- `code/check5.py` prints, per model, the following, used in §2, §3, §5.2 and §5.6–§5.9:
  - the alignment with the inputs, the NaN/Inf counts, token-length and NLL/entropy ranges;
  - router ranges, the largest |value| of each array, the gzip round trip and the input hashes;
  - smoke-vs-full agreement, seconds per pass, and when the files were written;
  - from each job log, every attempt's start, GPUs, warnings, last weight-loading progress, and
    its result or error.
- `code/entropy_effort.py` prints `next_token_entropy` at full precision, and gpt-oss's
  effort-to-effort differences and its largest |hidden state| per layer index (§5.3, §5.4, §5.6).
- `code/prompt_tail.py` prints the last four tokens of each model's chat prompt (§5.3).
- `code/effort_diff.py` prints the range of `router_load.npy` and the one token in which gpt-oss's
  low/medium/high prompts differ (§5.4, §5.5).
- `code/bf16_size.py` prints gpt-oss-120b's parameter count and bf16 size after dequantization,
  read from the safetensors headers (§1, §3 check 4, §4.1).

### Files in Response_for_experiments/response_5/

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_5/dsr1-qwen3-8b/index.jsonl.gz` | 292833 | `3c20ecca0cba884406c6fc3947f104963ffba457b993976691f979b6d40a8517` |
| `Response_for_experiments/response_5/dsr1-qwen3-8b/meta.json` | 941 | `0881e958b45817ea89fad284be3ff678cfab91fdb890d6aed9deb430c7b11502` |
| `Response_for_experiments/response_5/gptoss-120b/index.jsonl.gz` | 6567212 | `4b60d67a6be82758791e2d9bd52ef84e18bd8fa92ac82562854e285d2297c526` |
| `Response_for_experiments/response_5/gptoss-120b/meta.json` | 1401 | `1db93dddde7888b9d24c6d096bc33449a06024d6c7d52d8b9839108192b8f259` |
| `Response_for_experiments/response_5/olmo3-7b-think/index.jsonl.gz` | 287852 | `d4c54dee877db5dd360739affda0608cc567ef6f0e644e1e5c648ed984a4730a` |
| `Response_for_experiments/response_5/olmo3-7b-think/meta.json` | 928 | `ee9621b8c54b307b430678c92fc97a97d10e8a85fce11cbe95753802d6b53eb8` |
| `Response_for_experiments/response_5/qwen35-4b/index.jsonl.gz` | 289189 | `6572188bdf4c3e1f18c3d493f3c6b0bf9449c17c4a9c505fa5f91dbe760cf8f2` |
| `Response_for_experiments/response_5/qwen35-4b/meta.json` | 915 | `3ed088dc83bbc6c04de818b0337bfe258544a22652d1939f4a6e1a81b2475077` |
| `Response_for_experiments/response_5/skywork-7b/index.jsonl.gz` | 284859 | `5459413a71c024e622c1cf95d5d03b6a05661f2daf6419786b4a0abb42c25b41` |
| `Response_for_experiments/response_5/skywork-7b/meta.json` | 928 | `203aa35667320b127b6ca53badbd27e9d462682d502ce47ffee7e1f7604c56a4` |
| `Response_for_experiments/response_5/code/bf16_size.py` | 1891 | `f8b8c07ee1af06dc6d233657cfc06e8ae77b0e1c796b3c3444ebb89a84a3c313` |
| `Response_for_experiments/response_5/code/check5.py` | 8170 | `f72b9485b635ea36c764ef67f07d3ec0a56a0139aafeac2919e12de0d8564c74` |
| `Response_for_experiments/response_5/code/effort_diff.py` | 1452 | `5577f9978f59575607e9b6e772aa5bf615c47f87cb97a25089756f629af0771a` |
| `Response_for_experiments/response_5/code/entropy_effort.py` | 2257 | `9b7975deb4b8a379d9814cf567927a01e7197511a3b625c350ae4d172e8b23f8` |
| `Response_for_experiments/response_5/code/prompt_tail.py` | 1214 | `b3f31e6d4be8273236b252b0047df97c9bc8ef9ba9a3e450ac3d0a99225029d0` |

### Kept on this machine (not committed)

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/features/dsr1-qwen3-8b/hidden_last.npy` | 1018429568 | `58fd2fa4351407b0dea5d939d57f79130dc7b3718906b5319982d884df00b790` |
| `data/features/gptoss-120b/hidden_last.npy` | 2148249728 | `d8efe5e66e31d4493239dafa2fe9a994dfdf214e71a7d57c564519ec9e9bb2b6` |
| `data/features/gptoss-120b/router_load.npy` | 92897408 | `12385c90665465858a4a845904ec95e6ed75fc5554c7de5c10a5b399167e4508` |
| `data/features/olmo3-7b-think/hidden_last.npy` | 908329088 | `68c4f2862bbf9d4b3b8737d88ec040537169156f55fe88042b8483730fbb121b` |
| `data/features/qwen35-4b/hidden_last.npy` | 567705728 | `4852c6365098f1a965650786fdc974524ba555f94bfe9ad9447913c9c70a61bd` |
| `data/features/skywork-7b/hidden_last.npy` | 698450048 | `77d57bc56e1fe9cbba16a7465564a239603bd94c5733b33b64fd254cfac432cd` |

The smoke outputs stay in `data/features-smoke/` and are kept as well.

### Code used (in `Response_for_experiments/response_1/code/`, as committed at `e51b79f`)

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_1/code/comp_job.sh` | 5130 | `8a6f0dcc6ef977b077924b81005018d324e974064cac840e3700031191343a85` |
| `Response_for_experiments/response_1/code/patches/ldexp_guard/sitecustomize.py` | 947 | `ccdc5fb86ed6f8541090f2fd7b7d934f7d1c125f4ccba3be263fac984dea0269` |
| `Response_for_experiments/response_1/code/run_jobs_on.py` | 1679 | `1a521a9edcb1eb60437f801ff973584555a8f4c1758e64b3144c9180abfdeb36` |
| `Response_for_experiments/response_1/code/collect.py` | 7191 | `dab50a603a44e7b38ffabfc8a960acfad9c5c80398ccc0d1956188d6acf31d43` |

`collect.py 5` ran in this committed version. A later change for Response 6 touches only its
phase 6 branch.
