# Instruction 4 — Variant phase: sample every model on the accepted rewrites, and label (M2)

| | |
| --- | --- |
| **Project** | AIMO Interpretability Challenge (NeurIPS 2026), **Main Track** (open, no model-size cap) |
| **Depends on** | Instruction 2 (base records) and Instruction 3 (`variants.parquet`, `keys.json`) |
| **Can run alongside** | Instructions 5 and 6 |
| **Unblocks** | the team's analysis: the M3 gate, the predictor, the final submission |
| **GPU volume** | up to 376,320 completions (672 × 7 cells × 20 rewrites × 4 samples); in practice only pairs the model solved at least once, so likely 60–75% of that |
| **Write your response to** | `Response_for_experiments/response_4.md` and `Response_for_experiments/response_4/` |

GPU usage is yours to decide (cards, parallelism, batching, concurrency). Kaggle is not used.

---

## 1. Why

This is the second half of every label. For each (problem, evaluated cell) the model solved at
least once in Instruction 2, it is sampled 4 times on each selected rewrite: up to 4 per family
for `rephrase`, `rename`, `domain`, `distract`, and the 4 `typos`. Per family, accuracy over those
samples is compared with base accuracy; the largest drop, `max_drop`, is what the organizers'
label rule thresholds (robust at a drop ≤ 0.10, spurious at ≥ 0.25). These labels are the training
and evaluation data for the whole Main Track method.

## 2. Rules (the same as Instruction 1 §2)

Change no prompt, seed, parameter or request file; never look at the official labels; record
rather than repair; commit no secrets and no `data/`; if something looks wrong, stop that part and
report it with evidence; save any model weights you produce locally in `model_weights/` (no GitHub
upload). GPU usage is yours.

## 3. Steps

### Step A — build the requests (CPU)

The machine running this needs, in `data/derived/`, the `variants.parquet` and `keys.json` of
Instruction 3 (copy them from `Response_for_experiments/response_3/` if Instruction 3 ran
elsewhere), and the base records of Instruction 2 in `data/records/base/`.

```bash
git pull
python scripts/pipeline.py variant-requests --base-records "data/records/base/*.jsonl"
```

It prints how many (problem, model) pairs were solved at least once and writes
`data/requests/variant_phase.jsonl`, sorted calibration → recent → pool.

**Grading change of 14 Oct** (`protocols/M3_PROTOCOL.md`, Amendment 2): `pipeline.py` now reads
gpt-oss's equation boxes, so `\boxed{a+b = 507+3 = 510}` counts as 510. Pull it before the next
Step A. Step A then re-grades the base records with it and may add requests for gpt-oss pairs
it now counts as solved at least once. The runner skips everything already done, so nothing is
re-sampled. Step C's labels use it too. Report in your response how many requests Step A added
because of it. The prompt is the same as
everywhere else: the rewrite's text plus the standard suffix, as the user message.

### Step B — sample

```bash
<your runner> data/requests/variant_phase.jsonl
```

The same 7 evaluated cells, settings and `max_tokens` as Instruction 2:

| `model_key` | Repo @ revision | Template arguments | temperature / top_p / top_k / presence_penalty |
| --- | --- | --- | --- |
| `qwen35-4b` | `Qwen/Qwen3.5-4B` @ `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` | none | 1.0 / 0.95 / 20 / 1.5 |
| `skywork-7b` | `Skywork/Skywork-OR1-Math-7B` @ `fcef970f1d10682f13c182b280146a194ed57d1e` | none | 0.6 / 0.95 / off / 0 |
| `olmo3-7b-think` | `allenai/Olmo-3-7B-Think` @ `d97e442d7cc678210054dbcc9b440894d62c89a4` | none | 0.6 / 0.95 / off / 0 |
| `dsr1-qwen3-8b` | `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B` @ `6e8885a6ff5c1dc5201574c8fd700323f23c25fa` | none | 0.6 / 0.95 / off / 0 |
| `gptoss-120b-low` | `openai/gpt-oss-120b` @ `b5c939de8f754692c1647ca79fbf85e8c1e70f8a` | `reasoning_effort="low"` | 1.0 / 1.0 / off / 0 |
| `gptoss-120b-medium` | same | `reasoning_effort="medium"` | 1.0 / 1.0 / off / 0 |
| `gptoss-120b-high` | same | `reasoning_effort="high"` | 1.0 / 1.0 / off / 0 |

`max_tokens` from `Response_for_experiments/response_1/max_tokens.json`. **Runner contract** (full
text: Instruction 1 §6): calibration → recent → pool priority; prompt token ids from the pinned chat template with
`add_generation_prompt=True` and `return_dict=False`; one completion per request with its `seed`;
records to `data/records/variants/<model_key>.jsonl` (the request's `phase` is `variants`) with
every request field except `messages`, plus `text` (special tokens kept), `finish_reason`,
`prompt_tokens`, `completion_tokens`, `error`, `engine`, `seconds`, `utc`; resume by `request_id`;
retry errors once at the end.

### Step C — labels (CPU)

```bash
python scripts/pipeline.py labels \
    --base-records "data/records/base/*.jsonl" \
    --variant-records "data/records/variants/*.jsonl"
python scripts/pipeline.py summary --records "data/records/variants/*.jsonl" --out data/derived/variant_summary.csv
```

`labels` writes `data/derived/labels.parquet`: one row per (problem, model) with base accuracy,
per-family variants, samples and accuracy, `families_present`, `max_drop`, the family that
produced it, and `label_official_cuts` (the organizers' 0.10 / 0.25 rule, left empty when fewer
than 3 of the 5 families are present; the team calibrates its own cut points later, so treat this
column as provisional). It prints a count of pairs, labelled,
robust and spurious per cell. Paste it.

### Partial completion and incremental runs

The pipeline is incremental. You may start Step A as soon as the calibration (or calibration and
recent) problems are finished in Instructions 2 and 3, run Step B on what it produced, and later
re-run Step A: it re-creates the file with every eligible pair, and the runner skips the requests
already done. Run Step C at any point; it labels whatever is complete. **Priority if time is short:
calibration for all 7 cells first (the team's M3 gate needs exactly that), then recent, then pool.**
Send a partial response (`response_4.md` marked *partial*, with Step C on the calibration problems)
as soon as calibration is labelled, then update it.

## 4. Checks

1. Every request in `variant_phase.jsonl` has an error-free record (`completions` in the variant
   summary equals the request count per `model_key`). Report any shortfall per cell.
2. `truncated` per cell, compared with Instruction 2's. A big rise on rewrites is worth a sentence.
3. `families_present` should be 5 for most labelled rows; report how many rows have fewer, by
   family missing (it tells us which families failed verification most).

## 5. Your response

`Response_for_experiments/response_4.md` (mark it *partial* or *final* in the title line), sections
in this order:

1. **Summary.** Requests built, completed per cell, labelled pairs per cell, anything incomplete.
2. **Environment.** Repository commit; engine and version per cell; `max_tokens`; hardware (as you
   ran it); dates.
3. **Step A.** The printed line of `variant-requests`.
4. **Step B.** The variant summary table as printed.
5. **Step C.** The `labels` table as printed, and the `families_present` breakdown of §4.3.
6. **Deviations.** "None" if none.
7. **Observations.**
8. **Files.** Each file below with its sha256, and the sha256 of every raw record file (kept on
   your machine).

Files in `Response_for_experiments/response_4/`:

| File | From |
| --- | --- |
| `labels.parquet` | Step C |
| `graded_variant_phase.parquet` | Step C (one row per completion, no text) |
| `graded_base.parquet` | written by Step A (base graded with the final keys) |
| `variant_summary.csv` | Step C |

Raw records (`data/records/variants/`): keep them on your machine and list each file's sha256, as
in Instruction 1 §10; they are not committed. Commit the response files (never `data/`) and push,
or open a pull request.
