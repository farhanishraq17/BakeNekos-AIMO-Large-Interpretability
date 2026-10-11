# Response 1 — Setup, pinned inputs, smoke test (gate G-M0) — *partial*

Run on CHPC (University of Utah) granite, 10–11 Oct 2026, by the team's Claude Code session on the
runner's side. *Partial*: the 7 evaluated cells and `panel-qwen` are complete and `max_tokens.json`
is final; the smoke requests of `panel-deepseek`, `panel-glm` and the generator run on the 8×H200
node in the same load as their Instruction 3 step and are added here when they finish.

## 1. Summary

- Everything in §3–§8 ran: CPU environment (`pipeline: ok`), pinned inputs (row counts match; all
  seven sha256s match the published ones **after LF→CRLF**, see §3), ten checkpoints at the pinned
  revisions, the runner (vLLM 0.30.0), a native replica of the competition image (§2), the smoke
  test.
- G-M0 per evaluated cell: **gpt-oss-120b low / medium / high pass** at 65536. **qwen35-4b,
  skywork-7b, olmo3-7b-think and dsr1-qwen3-8b** truncated more than 5% at their defaults, were
  re-run at their ceilings and **adopt the ceiling** (98304 / 65536 / 61440 / 98304); at the ceiling
  all four have truncated ≤ 0.028, and all but skywork-7b (answered 0.944, §5) answered ≥ 0.95.
  `panel-qwen` answered and got right 4 of 4.
- Nothing blocks Instruction 2: each cell's base phase started as soon as its own gate had decided
  (the scheduler does this per cell), with the `max_tokens` of §6; all seven are running.

## 2. Environment

| | |
| --- | --- |
| Repository commit | instructions at `659d06e`; runner code first committed in `9f859f5`, fixed in `d2710e7`, `ad1d123`, `15ab691` and this response's commit (fixes that touched records are in §7) |
| CPU Python | 3.13.16 (`.venv`, uv-managed CPython; the scratch conda Pythons were damaged by a purge) |
| CPU packages | torch 2.12.1+cpu, transformers 5.13.0, pandas 3.0.3, pyarrow 25.0.0 (`requirements.txt`) |
| Engine, every `model_key` | **vLLM 0.30.0** (torch 2.13.0+cu132, transformers 5.19.0, FlashInfer 0.6.18.post1), Python 3.12.15 |
| getting-started commit | `de794053debe75a711400696e66b60937cebbb1b` |
| Competition image | **not built with Docker**: these GPU nodes have no NVIDIA container runtime (no CDI, no OCI hook) and rootless podman cannot reach the GPUs. Replicated instead as a venv with `Dockerfile.competition`'s exact pins and run, for Instructions 5 and 6, inside an unprivileged user+mount+network namespace: no network, the Hugging Face cache bind-mounted read-only, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` (`code/comp_job.sh`). |
| Replica's torch / transformers | **2.12.1+cu132 / 5.13.0** (CUDA 13.2; scikit-learn 1.8.0) |

`environment.txt` holds the `pip freeze` of both environments.

## 3. Inputs

`python scripts/pipeline.py inputs`: every row count matches. The sha256s in `data/manifest.json`
do not match the published ones byte for byte, but every file matches **once its line endings
are converted to CRLF**: `pipeline.py` writes with `Path.write_text`, which emits CRLF on Windows,
where the published hashes were made. The content is identical; on Linux the same build gives LF.
Table from `code/check_inputs.py` (also `inputs_check.md`):

| File | Rows | Expected | sha256 as written (LF) | sha256 with CRLF | Published | Match |
| --- | ---: | ---: | --- | --- | --- | --- |
| `inputs/exemplars.json` | - | - | `152a010591b3b43db3a854369b4789d97f188db6a4acc01c5c67e5e1ca641ca3` | `86efb90ac935bbf9faa377934baf9bc14c7fe2bd2bfbe6d2e16b3a75afa8f3ff` | `86efb90ac935bbf9faa377934baf9bc14c7fe2bd2bfbe6d2e16b3a75afa8f3ff` | CRLF |
| `inputs/problems.jsonl` | 672 | 672 | `3962798d0e4c03b515d74e09e953090926a717776f755c881d1ac66dd300bb27` | `208792fac265167041a863cdc6779010ab3f300eebcca9f19128d13fc3a4bf96` | `208792fac265167041a863cdc6779010ab3f300eebcca9f19128d13fc3a4bf96` | CRLF |
| `inputs/typos.jsonl` | 2688 | 2688 | `49eff3f7f72cdf6bb101c2f28baa7922d813614442a0aee5f25c576763a5c10e` | `9ad3e450cadca4d3ae954ef78ee2b44656c9582e64b6bf791dd9ecbe5217c6a8` | `9ad3e450cadca4d3ae954ef78ee2b44656c9582e64b6bf791dd9ecbe5217c6a8` | CRLF |
| `requests/base.jsonl` | 37632 | 37632 | `14b6297b24666ef20785545dc07409ab8e50acf6743e17a9f30c97a860a41e73` | `a16661c5a695a8b40b1560c79b69b3587d80a8928c908e9f256ce16f405f315e` | `a16661c5a695a8b40b1560c79b69b3587d80a8928c908e9f256ce16f405f315e` | CRLF |
| `requests/generation.jsonl` | 13440 | 13440 | `9fa810d07ac9a81f36cb9fea562e42cf5aa5359c0c74d97e98456281449f9a15` | `a174f2fb658c3527d8862a75a6f7d3b52eccc6dadcda15c9515078ced380eae8` | `a174f2fb658c3527d8862a75a6f7d3b52eccc6dadcda15c9515078ced380eae8` | CRLF |
| `requests/panel_originals.jsonl` | 8064 | 8064 | `88156d699d9a2e4e027443d43ba8e206a6d526807f72654d048f20be39becb86` | `7d041bcbe014b0367092e0d96d8bc6f1e84ec8140f834426be43b311d9cb3842` | `7d041bcbe014b0367092e0d96d8bc6f1e84ec8140f834426be43b311d9cb3842` | CRLF |
| `requests/smoke.jsonl` | 520 | 520 | `253bb668e886e52cda042790be85db62f6f4b521989b12f3e1a7e0a7528f4737` | `e2612adb479d7173c3b9d131f7733eddd477d04a407db08746539556cfb2ad09` | `e2612adb479d7173c3b9d131f7733eddd477d04a407db08746539556cfb2ad09` | CRLF |

## 4. Models (protocol fields, `protocols/M3_PROTOCOL.md`)

| Field | Value |
| --- | --- |
| Hardware | Evaluated cells: NVIDIA RTX PRO 6000 Blackwell Max-Q (96 GB), one vLLM server per card, 7 cards (granite `grn075` ×4, `grn073` ×3); every smoke, ceiling and base record so far came from these cards. Panel and generator: one node of 8× NVIDIA H200 (141 GB, `grn030`), whose cards the site caps at 200 W; the panel models run pipeline-parallel over 7 of its cards (the eighth runs hot and held the others back in tensor parallel), Kimi-K2 tensor-parallel over all 8. |
| Inference engine and version | vLLM 0.30.0, every `model_key` (no SGLang) |
| Checkpoint revisions | exactly the §5 revisions, downloaded with `hf download --revision` (`code/download_models.sh`); gpt-oss without `original/` and `metal/` |
| gpt-oss-120b precision | MXFP4 (vLLM's native MXFP4 MoE on Blackwell), released precision |
| Generator model and revision | `moonshotai/Kimi-K2-Instruct-0905` @ `ac6c49f04883bd0a0598b790693a72061c676629`, FP8 as released |
| Verification panel | `Qwen/Qwen3.5-397B-A17B-FP8` @ `ea5b4f81…`, `deepseek-ai/DeepSeek-R1-0528` @ `4236a6af…`, `zai-org/GLM-5.1-FP8` @ `f396cf80…`, FP8 as released |
| Sampling seeds | each request's own `seed` (= its sample index), passed per request |
| Date run | smoke test 11 Oct 2026 00:01–02:48 UTC (10 Oct 18:01–20:48 MDT); ceiling re-runs 00:17–06:46 UTC; `panel-qwen` 00:54–01:01 UTC; `panel-deepseek`, `panel-glm`, generator: pending (with their Instruction 3 steps) |

## 5. Smoke results

`pipeline.py summary --records "data/records/smoke/*.jsonl"`, as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| smoke | dsr1-qwen3-8b | 72 | 0 | 0.736 | 0.264 | 32 | 0.781 | 41844.736 |
| smoke | gptoss-120b-high | 72 | 0 | 0.986 | 0.000 | 32 | 0.969 | 12367.861 |
| smoke | gptoss-120b-low | 72 | 0 | 0.986 | 0.000 | 32 | 0.688 | 1924.847 |
| smoke | gptoss-120b-medium | 72 | 0 | 0.986 | 0.000 | 32 | 1.000 | 4511.583 |
| smoke | olmo3-7b-think | 72 | 0 | 0.903 | 0.097 | 32 | 0.844 | 17172.875 |
| smoke | panel-qwen | 4 | 0 | 1.000 | 0.000 | 4 | 1.000 | 11555.000 |
| smoke | qwen35-4b | 72 | 0 | 0.944 | 0.069 | 32 | 0.969 | 31135.708 |
| smoke | skywork-7b | 72 | 0 | 0.917 | 0.069 | 32 | 0.781 | 13976.792 |

The ceiling re-run (`data/records/smoke-ceiling/`, the same requests with `max_tokens` = ceiling),
as printed:

| phase | model_key | completions | errors | answered | truncated | keyed | accuracy | mean_completion_tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| smoke | dsr1-qwen3-8b | 72 | 0 | 0.972 | 0.028 | 32 | 0.938 | 48066.861 |
| smoke | olmo3-7b-think | 72 | 0 | 0.972 | 0.000 | 32 | 0.875 | 17813.694 |
| smoke | qwen35-4b | 72 | 0 | 0.986 | 0.014 | 32 | 0.969 | 32399.167 |
| smoke | skywork-7b | 72 | 0 | 0.944 | 0.014 | 32 | 0.781 | 15171.319 |

| model_key | default | smoke answered / truncated | ceiling | ceiling answered / truncated | G-M0 verdict | final `max_tokens` |
| --- | ---: | --- | ---: | --- | --- | ---: |
| qwen35-4b | 65536 | 0.944 / 0.069 | 98304 | 0.986 / 0.014 | truncated > 0.05 → ceiling adopted | 98304 |
| skywork-7b | 32768 | 0.917 / 0.069 | 65536 | 0.944 / 0.014 | truncated > 0.05 → ceiling adopted | 65536 |
| olmo3-7b-think | 32768 | 0.903 / 0.097 | 61440 | 0.972 / 0.000 | truncated > 0.05 → ceiling adopted | 61440 |
| dsr1-qwen3-8b | 65536 | 0.736 / 0.264 | 98304 | 0.972 / 0.028 | truncated > 0.05 → ceiling adopted | 98304 |
| gptoss-120b-low | 65536 | 0.986 / 0.000 | — | — | pass | 65536 |
| gptoss-120b-medium | 65536 | 0.986 / 0.000 | — | — | pass | 65536 |
| gptoss-120b-high | 65536 | 0.986 / 0.000 | — | — | pass | 65536 |

skywork-7b answers 0.944 at its ceiling, under 0.95. The rule adopts the ceiling whatever the
result, and this is not the "answered below 0.95 without truncation" case: of its 4 unanswered
replies, 1 is truncated and 3 finished with a non-integer `\boxed{}` (§8), which is the model's
answer, not a format problem. So the runner was not changed.

Panel: `panel-qwen` 4 of 4 answered and correct (accuracy 1.000, as expected). `panel-deepseek`,
`panel-glm` and the generator's 4 rewrite requests: pending.

## 6. Final `max_tokens`

`Response_for_experiments/response_1/max_tokens.json`:

```json
{
 "qwen35-4b": 98304,
 "skywork-7b": 65536,
 "olmo3-7b-think": 61440,
 "dsr1-qwen3-8b": 98304,
 "gptoss-120b-low": 65536,
 "gptoss-120b-medium": 65536,
 "gptoss-120b-high": 65536,
 "panel-qwen": 65536,
 "panel-deepseek": 65536,
 "panel-glm": 65536,
 "generator": 4096
}
```

Every base record so far was run with exactly these values (checked from the records' `max_tokens`).

## 7. Deviations

1. **Input hashes** match only after LF→CRLF (§3). Nothing was changed; the requests are those
   pipeline.py builds on this platform.
2. **Tokenizer.** Prompts are built with, and completions decoded by, the round-trip-checked
   tokenizer of `vendor/small_track/datagen/tokenizer_check.py` (`PreTrainedTokenizerFast` from the
   checkpoint's `tokenizer.json`), not `AutoTokenizer`. Under transformers 5, `AutoTokenizer` turns
   DeepSeek-R1-0528-Qwen3-8B's byte-level tokenizer into a lossy legacy conversion (small track,
   Finding 14), and vLLM's detokenizer inherits it: a test completion came back as
   `<think>ĊTheĠproblem…`, and the prompt lost its spaces (128 tokens instead of 145). The runner
   therefore asks vLLM for the completion's token ids and decodes them itself, with
   `skip_special_tokens=False`, dropping the token that stopped generation exactly as vLLM's
   `completion.text` does. For the four other evaluated checkpoints this decode was checked to be
   identical to vLLM's own text. `apply_chat_template(..., add_generation_prompt=True,
   tokenize=True, return_dict=False, **template)` is called exactly as specified, on that tokenizer.
3. **Engine through its HTTP server.** The runner drives `vllm serve` (OpenAI completions endpoint,
   token-id prompts) rather than the offline `LLM` class, so several cards and nodes can share the
   request files; every sampling parameter is sent explicitly with each request (temperature,
   top_p, top_k, min_p = 0, presence and frequency penalty, repetition penalty = 1.0, seed,
   max_tokens, `skip_special_tokens=False`), so no default from `generation_config.json` can apply;
   its EOS token lists still do, as in the reference `LLM(...)`.
4. **Records are written per worker** (`data/fleet/parts/<phase>/<model_key>/<worker>.jsonl`) and
   concatenated into the contract's `data/records/<phase>/<model_key>.jsonl` before every
   `pipeline.py` step. Same fields, same resume rule.
5. **Smoke and originals in one load.** The panel's and generator's 4-request smoke runs go through
   in the same model load as their Instruction 3 originals/generation (their `max_tokens` is not
   gated). The evaluated cells were gated per cell, as §8 says.
6. **Aborted requests, repaired.** While deploying a runner fix at 18:06–18:07 I stopped two vLLM
   servers with requests in flight; vLLM answered them with HTTP 200 and `finish_reason: "abort"`,
   which the first runner version recorded as completions (559 records in gpt-oss-120b-low and
   -medium base). They were relabelled `error` (text kept), their units re-run, and the runner now
   refuses any finish reason but `stop`/`length`.
7. **Competition image replicated, not built** (§2).
8. **Instruction 2 started per cell.** Each cell's base phase began as soon as that cell's own gate
   had decided, with the `max_tokens` that cell's gate set, instead of after all seven gates and
   `max_tokens.json`. The values are the same (§6); only the order differs. dsr1-qwen3-8b, the last
   gate (06:46 UTC), started its base phase last.

## 8. Observations

1. **gpt-oss-120b writes sums inside the box.** One reply per effort level (3 of 216) finished in
   the `final` channel with an expression in the box, `\boxed{13+85=98}` (low and medium, the same
   problem `tm2:de9f9b5f7e8e`) and `\boxed{m+n=175+48=223}` (high, `tm2:388d76023fcb`, sample 1).
   `pipeline.py`'s extractor finds no answer there, so they count as unanswered. The high reply's
   last number equals the key (223). Recorded, not repaired; whether to read the value after the
   last `=` is a grading decision for the team.
2. **Non-integer boxes.** skywork-7b and olmo3-7b-think sometimes box a non-integer:
   `\dfrac{8}{231}` and `\dfrac{2}{13}` (skywork, `tm2:81984bde3e49`), `\frac{\sin 64^\circ}{\sin
   52^\circ}` (skywork, `tm2:bee4a132e28e`), `\dfrac{2122}{3}` (olmo, `tm2:4b85dfb90ce0`). One
   olmo3-7b-think reply at the ceiling (`tm2:f952eeb78b2a`, sample 1, 36,744 tokens) closed
   `</think>` and then stopped (EOS) mid-summary, before any box.
3. **Reruns are not bitwise identical across server loads.** Every smoke request that finished
   under the default was run again in the ceiling re-run with the same seed. skywork-7b reproduced
   all 67 texts exactly; qwen35-4b (67), olmo3-7b-think (65) and dsr1-qwen3-8b (53) reproduced none.
   vLLM's numerics depend on batch composition, which differed between the two runs; the seed is
   passed per request in both.
4. **Lengths.** Mean completion tokens at the final `max_tokens`: dsr1-qwen3-8b 48,067,
   qwen35-4b 32,399, olmo3-7b-think 17,814, skywork-7b 15,171, gpt-oss high / medium / low
   12,368 / 4,512 / 1,925. dsr1-qwen3-8b at 65536 truncated 26% of its replies.
5. **No errors** in any smoke or ceiling record (0 of 796), and no finished reply without `</think>` or a
   `final` channel other than the truncated ones.

## 9. Files

### Files in Response_for_experiments/response_1/

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_1/environment.txt` | 6550 | `50b543e6976b539efda5e20de7fdd2b9d1a4dfc175495117f0210cd62ff606b6` |
| `Response_for_experiments/response_1/inputs_check.md` | 1930 | `05bac7b4c960f4a57b2e927005a02c5da5e4216be3406438732e3750309e5010` |
| `Response_for_experiments/response_1/manifest.json` | 667 | `5e8f035ef5786acf138ef91c94b957c5373f6c16311094597a03bbf209dcfc25` |
| `Response_for_experiments/response_1/max_tokens.json` | 271 | `62d35a78b8c42c8b570bd81c8f825c91a0ae75c93db847206ca765682d308142` |
| `Response_for_experiments/response_1/smoke_ceiling_summary.csv` | 445 | `7229700968a81c123a34d68f99d551e47ba0abb5afa6e892d3392afd354e2e3c` |
| `Response_for_experiments/response_1/smoke_ceiling_summary.graded.parquet` | 23582 | `9209e10f330ad5c1c474cbac1562c2a03a625a991bf8b660c8289f6df3a6079d` |
| `Response_for_experiments/response_1/smoke_summary.csv` | 732 | `d0c518ad9a418627e3003f38f97900ea9f3ae400a501c51a39c4bac65e3aab69` |
| `Response_for_experiments/response_1/smoke_summary.graded.parquet` | 29563 | `900bee7269aaa490438ed0cb71cceda6db4905133e56e48199c654327dcfe47a` |

### Kept on this machine (not committed)

| File | Bytes | sha256 |
| --- | ---: | --- |
| `data/records/smoke/dsr1-qwen3-8b.jsonl` | 7917655 | `25cdd89f371096ef89c19bb814ebf37d577e6dda30ad950e1e3ba07b8f493553` |
| `data/records/smoke/gptoss-120b-high.jsonl` | 2809464 | `11703c415f5c6951278ac4aa15958f30f363c8b0c2cc5e3e1c621a57e29c2e96` |
| `data/records/smoke/gptoss-120b-low.jsonl` | 421292 | `aaa4b93c9f549ec8146febeb3dc1ca2fe0c65821b082a32f4b44f2d87c4c753c` |
| `data/records/smoke/gptoss-120b-medium.jsonl` | 1007302 | `82eb22934ed35ad7171aa7f9d46c7f6c8775d33a482a22e33d31673695abe444` |
| `data/records/smoke/olmo3-7b-think.jsonl` | 3807756 | `668e518484ca145ef23c7f29390d7a6a50ab82a96dfa50bf71183091d716be58` |
| `data/records/smoke/panel-qwen.jsonl` | 110384 | `a2827fab3478bce859014bf0b259b334b71dd243cb5d6e6febb5f8a39fb3503d` |
| `data/records/smoke/qwen35-4b.jsonl` | 5486165 | `55483d0fb54efaeefc325746066ac967926271dbb8b90a8c70a0cecb80e92d1b` |
| `data/records/smoke/skywork-7b.jsonl` | 2756988 | `4df090ff2cbf94a5b40d3073c02ef8ebad1ab56927f11b897d85282435cc55d3` |
| `data/records/smoke-ceiling/dsr1-qwen3-8b.jsonl` | 8873200 | `c252c80a1cb1ff6327d94d3d73955ddbb4d89e120b35daaaf4b60d47314c996f` |
| `data/records/smoke-ceiling/olmo3-7b-think.jsonl` | 3947297 | `395217d36227b38a3de50c959b382f884edc3deb4cba4b24bf3d8683fbb158f8` |
| `data/records/smoke-ceiling/qwen35-4b.jsonl` | 5786580 | `12548b5206eca2153c09f6d7d54159aa30d83adc8f394dc54f6bb60edda150c5` |
| `data/records/smoke-ceiling/skywork-7b.jsonl` | 3023874 | `f9b12830c54d209ea56b8bfd8f2bf7347478f9b7bd594c70c49c5d971d9a4040` |

### `code/` (as of this commit)

| File | Bytes | sha256 |
| --- | ---: | --- |
| `Response_for_experiments/response_1/code/check_inputs.py` | 2129 | `b4de48c9e0d2d3dc0f6e603a46de0ac079307d102b576ee1b7e63b6a116b27c6` |
| `Response_for_experiments/response_1/code/collect.py` | 7191 | `dab50a603a44e7b38ffabfc8a960acfad9c5c80398ccc0d1956188d6acf31d43` |
| `Response_for_experiments/response_1/code/comp_job.sh` | 3908 | `37c77775b9ffbe2d65143b54a0b020a21485ea7f8dce2edcb8485e81950e7bdd` |
| `Response_for_experiments/response_1/code/download_models.sh` | 2496 | `96102757e312bb5d82d0d1258dda2b33ebb8a4d6ec2d92e593a69052779faed6` |
| `Response_for_experiments/response_1/code/fleet.py` | 25578 | `8051f3c194b2472f21a814227c82384d90bb6632944fbfb451951ae64e7d3018` |
| `Response_for_experiments/response_1/code/giants.py` | 12194 | `4204c71f3fc88a7c9376f31021443b120bd8c9f38dec1039fb1a72afe90e39d4` |
| `Response_for_experiments/response_1/code/node.sh` | 3384 | `57278feaeda232782226f189c612c330e2cc4af07442b627b76e44e5aedc8509` |
| `Response_for_experiments/response_1/code/restart_slot.py` | 2714 | `1e821002696aedfce533531dcda629850869ef7315fc80790cc5c597ca213fcf` |
| `Response_for_experiments/response_1/code/run_jobs_on.py` | 1679 | `1a521a9edcb1eb60437f801ff973584555a8f4c1758e64b3144c9180abfdeb36` |
| `Response_for_experiments/response_1/code/runner.py` | 23723 | `da38cd97afb47c96c723a023299f324b938c3115132e2781a5d66561b4ddb22b` |
| `Response_for_experiments/response_1/code/status.py` | 14059 | `7a1a7dec8fa167aedf6e2e6214fa914ad9bfdd77e2cc4b9a6d71f54a3c0648f5` |
| `Response_for_experiments/response_1/code/tasks.txt` | 967 | `f05df85bda0fbb6f24b7ce1e5a432182310b5b266e4f5039a412251ff8db958b` |
| `Response_for_experiments/response_1/code/tasks_giants.txt` | 224 | `79c3fa12fcff787f82b4dabfb61184739642982ad81b026ef06e21c589080c01` |

