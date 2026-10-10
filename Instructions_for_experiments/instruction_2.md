# Instruction 2 — Base phase: 8 samples of every model on every original problem

| | |
| --- | --- |
| **Project** | AIMO Interpretability Challenge (NeurIPS 2026), **Main Track** (open, no model-size cap) |
| **Depends on** | Instruction 1 (setup, runner, `max_tokens.json`, gate G-M0 passed) |
| **Can run alongside** | Instructions 3, 5 and 6 |
| **Unblocks** | Instruction 4 |
| **GPU volume** | 37,632 completions: 672 problems × 7 evaluated cells × 8 samples |
| **Write your response to** | `Response_for_experiments/response_2.md` and `Response_for_experiments/response_2/` |

GPU usage is yours to decide (cards, parallelism, batching, concurrency). Kaggle is not used.

---

## 1. Why

A robustness label compares a model's accuracy on a problem with its accuracy on rewritten
versions of it. This instruction measures the first half: **base accuracy**, from 8 independent
samples of each evaluated model on each original problem. It also decides which (problem, model)
pairs go on to the expensive variant phase (Instruction 4): only pairs the model solved at least
once, because a model that never solves a problem has no accuracy left to lose.

## 2. Rules (the same as Instruction 1 §2)

Change no prompt, seed, parameter or request file; never look at the official labels
(`is_robust`, `max_drop` in `aimo-interp/train-main-v2`); record rather than repair; commit no
secrets and no `data/`; if something looks wrong, stop that part and report it with evidence; save
any model weights you produce locally in `model_weights/` (no GitHub upload). GPU usage is yours.

## 3. What to run

```bash
git pull                                        # take any fixes the team made since Instruction 1
python scripts/pipeline.py inputs               # only if data/ is missing on this machine; hashes as Instruction 1 §4
<your runner> data/requests/base.jsonl          # the Instruction 1 runner, unchanged
```

- **Models and settings:** the 7 evaluated `model_key`s, with the sampling parameters of
  Instruction 1 §5 and `max_tokens` from `Response_for_experiments/response_1/max_tokens.json`:

  | `model_key` | Repo @ revision | Template arguments | temperature / top_p / top_k / presence_penalty |
  | --- | --- | --- | --- |
  | `qwen35-4b` | `Qwen/Qwen3.5-4B` @ `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` | none | 1.0 / 0.95 / 20 / 1.5 |
  | `skywork-7b` | `Skywork/Skywork-OR1-Math-7B` @ `fcef970f1d10682f13c182b280146a194ed57d1e` | none | 0.6 / 0.95 / off / 0 |
  | `olmo3-7b-think` | `allenai/Olmo-3-7B-Think` @ `d97e442d7cc678210054dbcc9b440894d62c89a4` | none | 0.6 / 0.95 / off / 0 |
  | `dsr1-qwen3-8b` | `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B` @ `6e8885a6ff5c1dc5201574c8fd700323f23c25fa` | none | 0.6 / 0.95 / off / 0 |
  | `gptoss-120b-low` | `openai/gpt-oss-120b` @ `b5c939de8f754692c1647ca79fbf85e8c1e70f8a` | `reasoning_effort="low"` | 1.0 / 1.0 / off / 0 |
  | `gptoss-120b-medium` | same | `reasoning_effort="medium"` | 1.0 / 1.0 / off / 0 |
  | `gptoss-120b-high` | same | `reasoning_effort="high"` | 1.0 / 1.0 / off / 0 |

- **Runner contract** (full text: Instruction 1 §6): calibration → recent → pool priority; prompt token ids from the
  pinned chat template with `add_generation_prompt=True`; one completion per request with the
  request's `seed`; append to `data/records/base/<model_key>.jsonl` every request field except
  `messages`, plus `text` (special tokens kept), `finish_reason`, `prompt_tokens`,
  `completion_tokens`, `error`, `engine`, `seconds`, `utc`; resume by `request_id`; retry errors
  once at the end.
- **Order and partial completion.** The file runs calibration (36 problems), then recent (141),
  then pool (495). Cells are independent: run them in any order or at once. If time is short,
  finish **calibration and recent for all 7 cells** before any pool problem; report where each cell
  stopped.

## 4. Checks while it runs and when it ends

```bash
python scripts/pipeline.py summary --records "data/records/base/*.jsonl" --out data/derived/base_summary.csv
```

Run it as often as you like; it reads whatever records exist. At the end:

1. **Completeness.** For every `model_key`, `completions` = 5,376 (672 × 8). If not, list the
   missing count per cell and why.
2. **Errors.** `errors` should be 0 after the retry. List any that remain, with their messages.
3. **Truncation.** Compare each cell's `truncated` with its smoke value. A cell above 0.05 is not
   re-run (the `max_tokens` decision is fixed); report it.
4. **Accuracy.** `accuracy` is over keyed problems (652 of 672 are keyed now; the 20 unkeyed
   calibration problems get keys in Instruction 3). Report it as printed. A cell far below the
   others is worth a sentence (e.g. gpt-oss `low` below `high` is expected).

Run the summary one more time after Instruction 3 has written `data/derived/keys.json`: it then
grades the calibration problems too. Report both versions if you have both.

## 5. Your response

`Response_for_experiments/response_2.md`, sections in this order:

1. **Summary.** Completion status per cell, error count, anything that blocks Instruction 4.
2. **Environment.** Repository commit; engine and version per `model_key`; `max_tokens` used per
   cell; hardware (as you ran it); start and end dates.
3. **Results.** The `pipeline.py summary` table exactly as printed (and the re-run after keys, if
   done).
4. **Throughput.** Generated tokens and wall-clock hours per cell, if you measured them.
5. **Deviations.** "None" if none.
6. **Observations.** Anything odd.
7. **Files.** Each file below with its sha256, and the sha256 of every raw record file (kept on
   your machine).

Files in `Response_for_experiments/response_2/`:

| File | From |
| --- | --- |
| `base_summary.csv` | `pipeline.py summary --out` |
| `base_summary.graded.parquet` | the same command; one row per completion, answers and correctness, no text |
| `code/` | only if the runner changed since Instruction 1 (it should not have) |

Raw records (`data/records/base/`): keep them on your machine and list each file's sha256, as in
Instruction 1 §10; they are not committed. Commit the response files (never `data/`) and push, or
open a pull request.
