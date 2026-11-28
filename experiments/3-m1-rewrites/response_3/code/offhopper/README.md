# GLM-5.1 and DeepSeek-R1 off Hopper and over Ray: kernel and pipeline tests (T1–T6)

These tests decided whether the two panel giants with no other host, GLM-5.1-FP8 (`panel-glm`) and
DeepSeek-R1-0528 (`panel-deepseek`), could run on RTX PRO 6000 / RTX PRO 4000 Blackwell (sm120)
cards, and across several Slurm jobs over Ray. Their results are behind `giants.py`'s `rtxray` role
(v5 to v5.3) and the RTX hardware deviations in Response 3.

They ran on 18–19 Oct 2026 (times MDT), on idle allocations the user authorized for them:

- **18 Oct 03:22:** "I authorize you to run the GLM off-Hopper test on our idle allocations
  (grn077 2063875, grn067 2163852's own 2 cards, grn073 2185614)".
- **18 Oct 13:10:** one card of grn082 2184874 for the same-arch test.
- **19 Oct 01:00:** "Just complete with the existing resources asap".

Who ran them: the orchestrating session (`data/fleet/ORCHESTRATOR_STATUS.md`, git-ignored), not
`giants.py`. No test touched a giants lease, marker or record. No request of the experiment was
answered by these servers.

## Paths

The scripts read paths from the environment:

| Variable | What it is |
| --- | --- |
| `$AIMO_REPO` | this repository |
| `$AIMO_ENVS` | `vllm030` (vLLM 0.30.0), `ray_overlay` (Ray 2.59.0), `moe_configs` |
| `$AIMO_HF` | the HF cache: GLM-5.1-FP8 at `f396cf80…`, DeepSeek-R1-0528 at `4236a6af…` |
| `$AIMO_TESTWORK` | the truncated checkpoints and every raw server log (`logs/`), kept on the runner's machine and not committed |
| `$AIMO_TEST` | where these files were made |

The Python scripts find the repository themselves (`Path(__file__).resolve().parents[4]`).

## Files

**Scripts:**

- `make_trunc.py` and `make_trunc_ds.py` build the truncated checkpoints; `verify_trunc.py` checks
  them.
- `serve.sh` (GLM) and `serve_ds.sh` (DeepSeek) start a vLLM server with the flags giants uses for
  that giant.
- `ray_glm_node.sh` is one Ray node per Slurm job, the same as `aimo_logs/ray_node.sh` except for
  ports and caches.
- `nll_probe.py` / `nll_probe_ds.py` and `compare.py`: the NLL probe and its comparison, with
  `kv_check.py`'s rule and tolerance (`|diff| <= 0.02 + 5% of the reference`).
- `tput.py`: the throughput probe. `fake_server.py`: the harness's own CPU test.

**Notes:** `glm_layer_sizes.txt`, `size.txt`, `hfconfig_check.txt`, `feature_check.txt`,
`ports_check.txt`, the build and verify logs, and `prompts*.jsonl.meta.json`.

**`results/`:**

- `t<n>_*.jsonl`: one line per probe item and repeat, with its own `.meta.json`.
- `cmp_*.json`: the comparisons.
- `tput_*.jsonl`, with `.requests.jsonl` timings per request.
- `t<n>.log` and `tput_*.log`.

**Left out:**

- `prompts.jsonl` / `prompts_ds.jsonl`: token ids of problem prompts and of finished answers, so text
  in effect. `nll_probe*.py build` regenerates them byte for byte from `data/requests/` and the
  `panel_originals` parts, and the meta files hold their sha256s.
- The `greedy_text` field of the probe rows (240 rows): the decoded output of a 6-layer model, which
  is noise. Each row keeps its `greedy_ids`, and `compare.py` reads only those. So each `.meta.json`'s
  `out_sha256` is the sha256 of the file before that field was dropped.
- Raw server logs and the checkpoints: these stay in `$AIMO_TESTWORK`.

## The truncated checkpoints

These are kernel tests, not quality tests. The first 6 decoder layers of each giant, unchanged
(`first_k_dense_replace` = 3, so 3 dense + 3 MoE), with `num_nextn_predict_layers` set to 0 (no MTP
layer):

- **GLM:** 4,779 of 119,028 tensors, 32.27 GiB, byte-compared against the source with 0 mismatches
  (`verify_trunc.log`).
- **DeepSeek:** 38 GiB, built the same way (`make_trunc_ds.log`).

A 6-layer model's next-token distribution is close to uniform: mean NLL about 12.9 on the probe
items. So the NLL comparison measures kernel numerics, and greedy-token agreement (15–24%) means
little.

## Tests

The probe set has 24 short items and 8 long ones, each scored twice (64 rows):

- **short:** panel-glm (or panel-deepseek) prompts of recent chunks 5–6;
- **long:** finished originals answers of 3k–11k tokens, picked by `kv_check.pick`'s rule.

| Test | When | Cards (job) | Shape | Outcome |
| --- | --- | --- | --- | --- |
| T1 | 18 Oct 08:28–08:38 | grn067 2163852, 1x H200 NVL (sm90, 600 W) | GLM-trunc, TP1, fp8 KV | reference |
| T2 | 18 Oct 08:28–08:38 | grn077 2063875, 1x RTX PRO 6000 Max-Q (sm120, 300 W) | GLM-trunc, TP1, fp8 KV | **matches T1** |
| T3 | 18 Oct 08:45–09:13; retry 13:29–13:43 | grn067 H200 NVL + grn073 2185614 RTX PRO 6000, Ray over `eth0.1510` | GLM-trunc, pp2 across two jobs, mixed sm90 + sm120 | **hangs in warmup**, twice |
| T4 | 18 Oct 13:13–13:28 | grn082 2184874 card 3, RTX PRO 4000 (sm120) + grn073 RTX PRO 6000, Ray | GLM-trunc, pp2 across two jobs, sm120 only | **passes** (second try) |
| T5 | 19 Oct 15:11–15:25 | grn073, 1x RTX PRO 6000 | DeepSeek-trunc, TP1, bf16 KV, 32 seqs, mem 0.94 | reference |
| T6 | 19 Oct 15:27–15:43 | grn082 card 3 (4000) + grn073 (6000), Ray | DeepSeek-trunc, pp2 across two jobs, sm120 only | **matches T5, stable** |

Every server used giants' flags for that giant: `serve.sh` / `serve_ds.sh` give the source log
lines, `max-model-len` 73728 and `max-num-batched-tokens` 2048. CUDA graphs were on in every test,
as in production.

### T1 and T2: GLM on sm120 against sm90

- **Backends:**
  - sm90: `FLASHMLA_SPARSE`, `fp8_ds_mla` KV, TRITON fp8 MoE.
  - sm120: `FLASHINFER_MLA_SPARSE_SM120`, `fp8_ds_mla` KV, DEEPGEMM fp8 MoE.
- **Weights loaded:** 33.08 / 32.81 GiB.
- **KV cache:** 20,723,712 / 11,362,432 tokens.
- **NLL, T2 against T1** (`cmp_t1_t2.json`): **32 of 32 pass**, max |diff| 0.0109, mean 0.0040.
- **Throughput at 512 max tokens** (`tput_sm90.jsonl`, `tput_sm120.jsonl`):

  | concurrent | sm90 (H200 NVL) | sm120 (RTX PRO 6000) |
  | ---: | ---: | ---: |
  | 32 | 2,216 tok/s | 984 tok/s |
  | 128 | 6,745 tok/s | 3,252 tok/s |
  | 512 | 22,478 tok/s | 8,750 tok/s |

  sm120 runs at 0.39–0.48x the H200 NVL here. grn030's H200s run capped at 200 W.
- **Lost card:** TimeWarp's auto-recycle released grn077 2063875 at 08:41:10. Its cards had been idle
  twice with 23:56 left after T2 stopped (TimeWarp's `logs/gpu_watch/granite.out`). T3's worker then
  moved to grn073.

### T3: mixed sm90 + sm120 pipeline

- **Placement:** PP0 on the H200 NVL (driver), PP1 on the RTX PRO 6000.
- **Startup:** both stages loaded (3.6 and 29.81 GiB), picked their backends and allocated the KV
  cache (24,173,504 tokens).
- **The hang:** PP1 logged `Warming up ll_bf16 router GEMM kernels` and then nothing more, at 0% GPU
  and with the process asleep.
  - First run: from 08:51 until it was stopped at 09:13.
  - Retry: from 13:33:29; judged hung at 13:42, and still hung when it was stopped at 17:52.
  - Meanwhile PP0 went on to FlashInfer autotune. The same step took 34 s on one sm120 card (T2) and
    45 s in T4.
- **Not the cache:** the retry used node-local caches (see T4), so NFS is not the cause.
- **Conclusion:** keep every Ray pipeline single-arch. The H200 NVL cards cannot join an RTX set.

### T4: sm120 across two jobs (GLM)

- **First try:** it failed in kernel warmup with `OSError: [Errno 116] Stale file handle` from
  Triton's compiler. Both nodes were compiling the same kernel into one cache directory on the vast
  NFS mount.
- **The fix:** node-local caches. With `VLLM_CACHE_ROOT`, `TRITON_CACHE_DIR` and
  `TORCHINDUCTOR_CACHE_DIR` under `/tmp/...` on every node, it started cleanly. vLLM's Ray executor
  copies the driver's `VLLM_*` to its workers, so the same `/tmp` path works on each node.
- **Memory:** PP0 (4000, embed + 3 dense) 3.07 GiB of weights, 16.68 GiB KV room. PP1 (6000) 29.81
  GiB of weights, 53.22 GiB of KV room. KV cache 7,575,808 tokens.
- **NLL** (`cmp_t1_t4.json`, `cmp_t2_t4.json`): **32 of 32** pass against T1 (max 0.0111) and 32 of
  32 against T2 (max 0.0027).
- **Throughput** (`tput_ray_sm120_pp2.jsonl`): 1,247 / 2,168 / 6,980 tok/s at 32 / 128 / 512
  concurrent.

### T5 and T6: DeepSeek on sm120, alone and across two jobs

- **Backends:** `TRITON_MLA`, FLASH_ATTN MLA prefill, DEEPGEMM fp8 MoE. bf16 KV (`auto`, as on
  `rtx`), 32 sequences, mem 0.94, and vLLM's CUDA-graph memory estimate on (as `rtx_placements`).
- **T5 (one card):** 37.73 GiB of weights, KV cache 7,021,760 tokens, 719 tok/s at 32 concurrent and
  512 max tokens.
- **T6 (two jobs):**
  - PP0 (4000, embed + 3 dense): 3.49 GiB, 14.17 GiB KV room.
  - PP1 (6000, 3 MoE + head): 34.27 GiB, 49.1 GiB KV room. KV cache 4,401,248 tokens.
- **NLL, T6 against T5** (`cmp_t5_t6.json`): **32 of 32 pass**, max |diff| 0.0301, mean 0.0158.
- **Stability:** sustained decode at 2,048 max tokens ran about 7 min at 777 tok/s (32 concurrent)
  and 756 tok/s (128 concurrent), with 0 errors and no illegal memory access (`tput_ds_ray.jsonl`).
  - The 16 Oct DeepSeek test over two RTX nodes died with a CUDA illegal memory access. It went
    through `runner.Server`, whose JIT caches sit on vast NFS.
  - T6 used node-local caches and did not crash. That is consistent with an NFS JIT-cache race
    behind the 16 Oct failure. It is not proven.

## Sizing numbers these tests gave (used for v5–v5.3's layer splits)

- **GLM MoE layer:** 9.29 GiB loaded (grn030's 7-stage server log).
- **DeepSeek MoE layer:** about 11.1 GiB.
- **Overhead beside weights + KV:**

  | card | GLM, mem 0.90 | DeepSeek, mem 0.94 |
  | --- | ---: | ---: |
  | RTX PRO 6000 (97,887 MiB) | about 3.0 GiB | about 6.5 GiB (TRITON_MLA decode buffer + graph estimate) |
  | RTX PRO 4000 (24,467 MiB) | about 1.75 GiB | about 4.8 GiB |

- **Stage order** (vLLM 0.30 `v1/executor/ray_utils.py` `get_bundles_sorted_by_node`): the driver
  node's GPUs come first, then the other nodes sorted by Ray node id. A node id is random per Ray node
  start; `VLLM_RAY_BUNDLE_INDICES` pins the order. In T3, T4 and T6, PP0 was on the driver's node.

## Re-running

On the runner's machine, from any directory:

```bash
export AIMO_ENVS=… AIMO_HF=… AIMO_TESTWORK=…
P=$AIMO_ENVS/vllm030/bin/python
D=Response_for_experiments/response_3/code/offhopper
$P -I $D/make_trunc.py $AIMO_HF/hub/models--zai-org--GLM-5.1-FP8/snapshots/f396cf80… $AIMO_TESTWORK/glm-trunc
$P -I $D/nll_probe.py build --out $AIMO_TESTWORK/prompts.jsonl      # nll_probe_ds.py for DeepSeek
# one server per test, inside its job (srun --jobid=<job> --overlap ...):
env CUDA_VISIBLE_DEVICES=0 PORT=18101 KV=fp8 CKPT=$AIMO_TESTWORK/glm-trunc CACHE=/tmp/aimo_test_cache bash $D/serve.sh
$P -I $D/nll_probe.py run --url http://127.0.0.1:18101 --prompts $AIMO_TESTWORK/prompts.jsonl --out t2.jsonl --repeat 2
$P -I $D/compare.py results/t1_sm90_fp8.jsonl t2.jsonl
```

For Ray: run `ray_glm_node.sh head|worker 3 [head_ip:26000]` in each job with `CACHE=/tmp/...`, then
`serve.sh` / `serve_ds.sh` in the head's job with `RAY_ADDRESS`, `RAY_TMPDIR=/tmp/aimo_ray_<headjob>`,
`PP=2` and `LAYER_PARTITION=3,3`. `sha256.md` lists every committed file.
