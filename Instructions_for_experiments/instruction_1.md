# Instruction 1 — Setup, pinned inputs, and the smoke test (gate G-M0)

| | |
| --- | --- |
| **Project** | AIMO Interpretability Challenge (NeurIPS 2026), **Main Track** (the open track: no model-size cap) |
| **Depends on** | nothing |
| **Unblocks** | Instructions 2, 3, 4, 5, 6 |
| **GPU volume** | 520 completions (smoke), plus model downloads (~3 TB) |
| **Write your response to** | `Response_for_experiments/response_1.md` and `Response_for_experiments/response_1/` |

How you use GPUs is yours to decide throughout: which cards, how many, tensor or pipeline
parallelism, batch sizes, memory settings, and how many jobs run at once. Everything else is fixed
below. **Kaggle is not used anywhere in this programme.**

---

## 1. What this project needs from you

The competition asks a submission to predict, for each (model, problem) pair, whether the model's
answer is **robust** (it survives answer-preserving rewrites of the problem) or **spurious**. The
official training set labels only 33 problems, which is too few to learn anything. So we are
building our own labels for 672 olympiad problems, by the organizers' own procedure: sample each
model on the original problem, sample it again on rewritten versions, and measure how much its
accuracy drops.

That needs a lot of GPU time, which you have and we do not. **All decisions are already made and
encoded in this repository**: which problems, the exact prompts, every seed, the sampling settings,
what counts as a correct answer, and how a label is computed. Your side runs models on request
files and returns the records. Our script `scripts/pipeline.py` turns records into tables, on CPU,
and you run it too, to check your work as you go.

This instruction sets everything up and runs a small smoke test that proves the setup gives
usable answers before the large runs (Instructions 2–4) start.

## 2. Rules that hold in every instruction

1. **Do not change prompts, seeds, sampling parameters, thresholds or request files.** If
   something looks wrong, stop that part, write down the evidence in your response, and tell the
   team. The fix goes into `scripts/pipeline.py` and you pull it.
2. **Do not look at the official labels.** The pipeline downloads `aimo-interp/train-main-v2` for
   its problem texts only. Never open, print or analyse its `is_robust` or `max_drop` columns, and
   do not read `aimo-interp/aimo-interp-challenge-sample-full` beyond what the pipeline does. Our
   pre-registered protocol (`protocols/M3_PROTOCOL.md`) requires that nobody who chooses or runs
   anything has seen them.
3. **Record, do not repair.** A truncated or empty answer is data. Never re-sample a request
   because its answer was wrong.
4. **Never commit secrets** (Hugging Face tokens, `Secrets.env`, any `*.env`), and never commit
   `data/` (it is git-ignored; it holds large regenerable files).
5. **Write the response in the format of §11.** Paste numbers exactly as the scripts print them.
6. **Save any model weights you produce, locally.** If a run fine-tunes or otherwise changes a
   model's weights, save them on your machine in `model_weights/<name>/` inside your clone (one
   folder per weight set, all under `model_weights/`, any format), with a `meta.json` giving the
   base model and revision, the training data, the script and repository commit, hyperparameters,
   seed and every file's sha256. Never overwrite or delete them: a retrained set is a new folder.
   **Uploading them to GitHub is not required** (`model_weights/` is git-ignored); name the folder
   and the sha256s in your response.

How you use GPUs is never part of these rules or of any instruction: which cards, how many, how
work is split or scheduled across them, parallelism, batching and memory are all yours.

## 3. Get the repository and the CPU environment

```bash
git clone https://github.com/farhanishraq17/AIMO-Interpretability-Challenge-LARGE---Team-BakeNekos.git
cd AIMO-Interpretability-Challenge-LARGE---Team-BakeNekos
git rev-parse HEAD                      # record this commit in your response
python -m venv .venv                    # Python 3.13 (3.11 or 3.12 also work)
source .venv/bin/activate
pip install -r requirements.txt
python scripts/test_pipeline.py         # must print: pipeline: ok
```

This environment runs the CPU scripts (`scripts/pipeline.py`). It is not the inference
environment.

## 4. Build the pinned inputs

```bash
python scripts/pipeline.py inputs
```

It downloads 14 public datasets at fixed revisions and writes `data/inputs/` and
`data/requests/`. Expected output, line for line:

| File | Rows |
| --- | --- |
| `data/inputs/problems.jsonl` | 672 |
| `data/inputs/typos.jsonl` | 2,688 |
| `data/requests/smoke.jsonl` | 520 |
| `data/requests/base.jsonl` | 37,632 |
| `data/requests/panel_originals.jsonl` | 8,064 |
| `data/requests/generation.jsonl` | 13,440 |

Then compare `data/manifest.json` with these hashes. They must match exactly; if any differs,
stop and report the differing file and your Python version (the build is deterministic, and two
independent builds here matched).

| File | sha256 |
| --- | --- |
| `inputs/exemplars.json` | `86efb90ac935bbf9faa377934baf9bc14c7fe2bd2bfbe6d2e16b3a75afa8f3ff` |
| `inputs/problems.jsonl` | `208792fac265167041a863cdc6779010ab3f300eebcca9f19128d13fc3a4bf96` |
| `inputs/typos.jsonl` | `9ad3e450cadca4d3ae954ef78ee2b44656c9582e64b6bf791dd9ecbe5217c6a8` |
| `requests/base.jsonl` | `a16661c5a695a8b40b1560c79b69b3587d80a8928c908e9f256ce16f405f315e` |
| `requests/generation.jsonl` | `a174f2fb658c3527d8862a75a6f7d3b52eccc6dadcda15c9515078ced380eae8` |
| `requests/panel_originals.jsonl` | `7d041bcbe014b0367092e0d96d8bc6f1e84ec8140f834426be43b311d9cb3842` |
| `requests/smoke.jsonl` | `e2612adb479d7173c3b9d131f7733eddd477d04a407db08746539556cfb2ad09` |

What the 672 problems are (for your understanding; nothing to do):

| Split | Problems | What it is |
| --- | --- | --- |
| `calibration` | 36 | The official `train-main-v2` problems. Our labels on these are compared with the official ones (by the team, not you). 16 have published answers; the other 20 get an answer from the verification panel in Instruction 3. |
| `recent` | 141 | 2025–2026 competitions (AIME 2025, HMMT, BRUMO, CMIMC, SMT, APEX), integer answers only. Most of them postdate every evaluated model's training data, like the hidden test set. |
| `pool` | 495 | OlympiadBench, AMC, AIME 2024 and AIME 2026: the small track's olympiad pool. |

## 5. The models

Download these ten checkpoints **at exactly these revisions**. Load each in its released precision
(bf16 for the four small models, MXFP4 for gpt-oss-120b, FP8 for the `-FP8` checkpoints and for
DeepSeek-R1-0528); do not quantize anything further. For `openai/gpt-oss-120b`, the `original/`
and `metal/` folders are not needed.

| `model_key` | Hugging Face repo | Revision | Role | Size |
| --- | --- | --- | --- | --- |
| `qwen35-4b` | `Qwen/Qwen3.5-4B` | `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` | evaluated | ~9 GB |
| `skywork-7b` | `Skywork/Skywork-OR1-Math-7B` | `fcef970f1d10682f13c182b280146a194ed57d1e` | evaluated | ~15 GB |
| `olmo3-7b-think` | `allenai/Olmo-3-7B-Think` | `d97e442d7cc678210054dbcc9b440894d62c89a4` | evaluated | ~15 GB |
| `dsr1-qwen3-8b` | `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B` | `6e8885a6ff5c1dc5201574c8fd700323f23c25fa` | evaluated | ~16 GB |
| `gptoss-120b-low`, `-medium`, `-high` | `openai/gpt-oss-120b` | `b5c939de8f754692c1647ca79fbf85e8c1e70f8a` | evaluated (one checkpoint, three efforts) | ~65 GB |
| `panel-qwen` | `Qwen/Qwen3.5-397B-A17B-FP8` | `ea5b4f81096f3901c91dea97f81324302495781d` | verification panel | ~406 GB |
| `panel-deepseek` | `deepseek-ai/DeepSeek-R1-0528` | `4236a6af538feda4548eca9ab308586007567f52` | verification panel | ~689 GB |
| `panel-glm` | `zai-org/GLM-5.1-FP8` | `f396cf805182f4ca10fa675e1a99815b3ca384db` | verification panel | ~756 GB |
| `generator` | `moonshotai/Kimi-K2-Instruct-0905` | `ac6c49f04883bd0a0598b790693a72061c676629` | writes problem variants | ~1,029 GB |

```bash
hf download <repo> --revision <revision>                # one per row; add --exclude "original/*" "metal/*" for gpt-oss
```

Why these: the first five are the competition's evaluated models (`model_id`s passed verbatim at
scoring time). The panel re-solves rewritten problems to confirm their answer did not change; it is
three different model families, none of them evaluated and none of them the generator, so no model
ever certifies its own rewrites. The generator is a fifth family, a non-thinking instruct model.

### Sampling settings (fixed; these are each checkpoint's own recommendation)

| `model_key` | chat-template arguments | temperature | top_p | top_k | presence_penalty | `max_tokens` | ceiling | reply format |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `qwen35-4b` | none (thinking is the template default) | 1.0 | 0.95 | 20 | 1.5 | 65,536 | 98,304 | think |
| `skywork-7b` | none | 0.6 | 0.95 | off | 0 | 32,768 | 65,536 | think |
| `olmo3-7b-think` | none | 0.6 | 0.95 | off | 0 | 32,768 | 61,440 | think |
| `dsr1-qwen3-8b` | none | 0.6 | 0.95 | off | 0 | 65,536 | 98,304 | think |
| `gptoss-120b-low` | `reasoning_effort="low"` | 1.0 | 1.0 | off | 0 | 65,536 | 98,304 | harmony |
| `gptoss-120b-medium` | `reasoning_effort="medium"` | 1.0 | 1.0 | off | 0 | 65,536 | 98,304 | harmony |
| `gptoss-120b-high` | `reasoning_effort="high"` | 1.0 | 1.0 | off | 0 | 65,536 | 98,304 | harmony |
| `panel-qwen` | none (thinking default) | 0.6 | 0.95 | 20 | 0 | 65,536 | 98,304 | think |
| `panel-deepseek` | none | 0.6 | 0.95 | off | 0 | 65,536 | 98,304 | think |
| `panel-glm` | none (thinking default) | 1.0 | 0.95 | off | 0 | 65,536 | 98,304 | think |
| `generator` | none | 0.6 | 1.0 | off | 0 | 4,096 | 4,096 | plain |

`min_p` = 0 and repetition penalty = 1.0 everywhere. "off" means top-k disabled (-1 in vLLM).
`max_tokens` may only change through the smoke gate in §8, never above the ceiling. The same
table is `MODELS` in `scripts/pipeline.py`; if the two ever disagree, the script wins and you
report the disagreement.

## 6. The inference environment

Use **vLLM**, a release recent enough to serve all ten checkpoints (Qwen3.5 and GLM-5.1 need a
2026 release; Kimi-K2 needs `trust_remote_code=True` for its tokenizer). If one checkpoint will not
run in vLLM, SGLang is allowed for that checkpoint only. Either way, record the engine and its
exact version per model.

### The runner contract

You write one small runner (your code, committed with your response under
`Response_for_experiments/response_1/code/`) that every later instruction reuses. It must do
exactly this:

1. **Input.** A request file (`data/requests/<name>.jsonl`). Each line has: `request_id`,
   `phase`, `model_key`, `problem_id`, `item_id`, `family`, `sample`, `seed`, `priority`,
   `messages`.
2. **Priority, not a schedule.** The files are sorted so that the `calibration` problems come
   first, then `recent`, then `pool`. How you split and schedule the requests is yours; if you
   cannot finish a file, finish it in that priority order, so the most valuable part is done.
3. **Prompt.** Build the prompt token ids with the checkpoint's own tokenizer and chat template,
   from the pinned revision:
   `tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=True, return_dict=False, **template_arguments)`
   (a flat list of token ids; transformers 5 returns a dict unless `return_dict=False`),
   where `template_arguments` is the chat-template column of §5 (empty for all but gpt-oss). Pass
   the **token ids** to the engine (in vLLM, a `TokensPrompt`), not the string, so no second BOS
   token is added. Do not add a system message, do not edit `messages`, and do not add tools.
4. **Sampling.** Exactly one completion per request, with the §5 parameters for its `model_key`,
   the request's `seed`, and `max_tokens` from §5 (or from
   `Response_for_experiments/response_1/max_tokens.json` once §8 has written it).
5. **Output.** Append one JSON line per finished completion to
   `data/records/<phase>/<model_key>.jsonl`, containing **every request field except `messages`**,
   plus:

   | Field | Value |
   | --- | --- |
   | `text` | the full completion, **decoded with special tokens kept** (`skip_special_tokens=False`), so `</think>` and gpt-oss's `<\|channel\|>final<\|message\|>` survive |
   | `finish_reason` | `"stop"` or `"length"`, as the engine reports it |
   | `prompt_tokens`, `completion_tokens` | integers |
   | `error` | `null`, or the exception text if the request failed |
   | `engine` | e.g. `"vllm==<version>"` |
   | `seconds` | wall time for this completion, if your batching lets you measure it; else `null` |
   | `utc` | ISO timestamp when the record was written |

   Flush after every record. A run that dies resumes by skipping every `request_id` already present
   with `error == null`. At the end of a file, retry the errored requests once, appending new
   records; the scripts keep the last error-free record per `request_id`.
6. **Never** strip `<think>` blocks, parse answers, filter, or re-sample in the runner. Grading is
   done by `scripts/pipeline.py`.

Reference shape in vLLM (placement and parallelism arguments omitted on purpose: they are yours):

```python
from vllm import LLM, SamplingParams
from vllm.inputs import TokensPrompt

llm = LLM(model=HF_REPO, revision=REVISION, tokenizer_revision=REVISION, trust_remote_code=True)
tok = llm.get_tokenizer()
ids = tok.apply_chat_template(req["messages"], add_generation_prompt=True, tokenize=True, return_dict=False,
                              **TEMPLATE_ARGUMENTS)
params = SamplingParams(temperature=T, top_p=P, top_k=K, min_p=0.0, presence_penalty=PP,
                        max_tokens=MAX_TOKENS, seed=req["seed"], skip_special_tokens=False)
out = llm.generate([TokensPrompt(prompt_token_ids=ids)], params)[0]
completion = out.outputs[0]
record = {k: v for k, v in req.items() if k != "messages"} | {
    "text": completion.text, "finish_reason": completion.finish_reason,
    "prompt_tokens": len(out.prompt_token_ids), "completion_tokens": len(completion.token_ids),
    "error": None, "engine": f"vllm=={vllm.__version__}", "seconds": None, "utc": now_iso()}
```

Two quirks to know, not to fix:

- gpt-oss's chat template writes **today's date** into its system message. Leave it; record the
  dates of every run.
- gpt-oss can, rarely, emit a call to a `python` tool. No tools are offered; record whatever it
  produced (the grader counts it as no answer).

## 7. The evaluation container (needed by Instructions 5 and 6)

Instructions 5 and 6 run inside the competition's own runtime, so build it now:

```bash
git clone https://github.com/aimo-interp/getting-started.git
cd getting-started && git rev-parse HEAD                          # record it
docker build -f Dockerfile.competition -t aimo-competition .
docker run --rm aimo-competition python -c "import torch, transformers; print(torch.__version__, transformers.__version__)"
```

The last line must print `2.12.1…` and `5.13.0`. If the Dockerfile's name or build context
differs in that commit, follow its README and record what you did.

## 8. The smoke test and gate G-M0

```bash
<your runner> data/requests/smoke.jsonl
python scripts/pipeline.py summary --records "data/records/smoke/*.jsonl" --out data/derived/smoke_summary.csv
```

The smoke file holds 520 requests: the 36 calibration problems × the 7 evaluated cells × 2
samples, 4 calibration problems × 3 panel models × 1 sample, and 1 problem × 4 rewrite families
for the generator.

**Gate G-M0, for each of the 7 evaluated `model_key`s:** `answered` ≥ 0.95 and `truncated` ≤ 0.05
in the summary table.

- **Truncated above 0.05:** re-run that cell's smoke requests with `max_tokens` = its ceiling
  (§5), writing to `data/records/smoke-ceiling/` (copy the requests, change nothing else), and
  summarise again. Adopt the ceiling for that cell from now on, **whatever the result**, and
  report both runs.
- **Answered below 0.95 without truncation:** this is a format problem, not a model problem
  (usually the chat template, special tokens stripped, or the gpt-oss channels). Fix the runner,
  re-run the cell, and report what was wrong. Do not start Instruction 2 until it passes.
- **Panel and generator:** the panel's `accuracy` should be near 1.0 on its 4 problems, and each
  generator record should contain a `<problem> … </problem>` block. Report anything else.

Then write `Response_for_experiments/response_1/max_tokens.json` with the final `max_tokens` of
**every** `model_key` in §5 (defaults where nothing changed), for example
`{"qwen35-4b": 65536, "skywork-7b": 32768, …}`. Every later instruction reads it.

## 9. Record the protocol fields

`protocols/M3_PROTOCOL.md` requires these to be fixed before any labelling sample. Put them in
your response (§11), and do not change them later without saying so:

| Field | What to write |
| --- | --- |
| Hardware | GPU model and count per job type, as you ran it |
| Inference engine and version | per `model_key` |
| Checkpoint revisions | confirm the §5 revisions, or list differences |
| gpt-oss-120b precision | the precision the engine actually used (MXFP4 or bf16) |
| Generator model and revision | confirm §5 |
| Verification panel | confirm §5 |
| Sampling seeds | confirm the runner uses each request's `seed` |
| Date run | start and end dates of the smoke test |

## 10. Raw records

Records hold full reasoning traces (gigabytes). **They are not committed and not uploaded
anywhere.** The numbers the team needs come from the summaries and graded tables in your response,
which the team reads into the repository's `RESULTS.md`. Do this for every instruction:

- Keep `data/records/` on your machine and never delete it; the team may ask for a file later.
- List every record file with its sha256 in your response's Files section.

## 11. Your response

Create `Response_for_experiments/response_1.md` with these sections, in this order:

1. **Summary.** Three to five lines: what ran, whether G-M0 passed for each cell, anything that
   blocks Instruction 2.
2. **Environment.** Repository commit; CPU Python version; engine and version per `model_key`;
   getting-started commit; the container's torch and transformers versions.
3. **Inputs.** The row counts and hashes of §4, marked match or mismatch.
4. **Models.** The §9 table, filled in.
5. **Smoke results.** The summary table exactly as `pipeline.py summary` printed it (and the
   ceiling re-run, if any). The G-M0 verdict per evaluated cell.
6. **Final `max_tokens`.** The content of `max_tokens.json`.
7. **Deviations.** Anything you did differently from this instruction, and why. "None" if none.
8. **Observations.** Anything odd (e.g. a model that never closes `</think>`, repeated errors).
9. **Files.** Everything in `Response_for_experiments/response_1/`, each with its sha256.

And these files in `Response_for_experiments/response_1/`:

| File | From |
| --- | --- |
| `manifest.json` | copy of `data/manifest.json` |
| `smoke_summary.csv`, `smoke_summary.graded.parquet` | `pipeline.py summary --out` (the parquet has no text) |
| `max_tokens.json` | §8 |
| `code/` | your runner and any helper you wrote |
| `environment.txt` | `pip freeze` of the inference environment, and the engine's version banner |

Commit those files (never `data/`, never raw records) and push to the repository, or open a pull
request if you do not have write access.
