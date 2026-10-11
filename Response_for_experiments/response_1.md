# Response 1 — Setup, pinned inputs, smoke test (gate G-M0) — *partial*

Run on CHPC (University of Utah) granite, 10 Oct 2026, by the team's Claude Code session on the
runner's side. *Partial*: the 7 evaluated cells are complete; the smoke requests of the panel and
the generator run on the 8×H200 node together with Instruction 3 and are filled in as they finish.

## 1. Summary

- Everything in §3–§8 ran: CPU environment (`pipeline: ok`), pinned inputs (row counts match; all
  seven sha256s match the published ones **after LF→CRLF**, see §3), ten checkpoints at the pinned
  revisions, the runner (vLLM 0.30.0), a native replica of the competition image (§2), the smoke
  test.
- G-M0 per evaluated cell: SMOKE_VERDICTS
- Nothing blocks Instruction 2: each cell's base phase starts as soon as its own gate has decided
  (the scheduler does this per cell), with the `max_tokens` of §6.

## 2. Environment

| | |
| --- | --- |
| Repository commit | `9f859f5` (runner code) on top of `659d06e` (the instructions); later fixes are listed in §7 |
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

INPUTS_TABLE

## 4. Models (protocol fields, `protocols/M3_PROTOCOL.md`)

| Field | Value |
| --- | --- |
| Hardware | Evaluated cells: NVIDIA RTX PRO 6000 Blackwell Max-Q (96 GB), one vLLM server per card, 7 cards (granite `grn075` ×4, `grn073` ×3); later also H200 (141 GB). Panel and generator: 8× NVIDIA H200 (141 GB) on one node (`grn030`), tensor parallel 8. |
| Inference engine and version | vLLM 0.30.0, every `model_key` (no SGLang) |
| Checkpoint revisions | exactly the §5 revisions, downloaded with `hf download --revision` (`code/download_models.sh`); gpt-oss without `original/` and `metal/` |
| gpt-oss-120b precision | MXFP4 (vLLM's native MXFP4 MoE on Blackwell), released precision |
| Generator model and revision | `moonshotai/Kimi-K2-Instruct-0905` @ `ac6c49f04883bd0a0598b790693a72061c676629`, FP8 as released |
| Verification panel | `Qwen/Qwen3.5-397B-A17B-FP8` @ `ea5b4f81…`, `deepseek-ai/DeepSeek-R1-0528` @ `4236a6af…`, `zai-org/GLM-5.1-FP8` @ `f396cf80…`, FP8 as released |
| Sampling seeds | each request's own `seed` (= its sample index), passed per request |
| Date run | smoke test SMOKE_DATES |

## 5. Smoke results

SMOKE_TABLE

## 6. Final `max_tokens`

MAX_TOKENS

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

## 8. Observations

OBSERVATIONS

## 9. Files

FILES
