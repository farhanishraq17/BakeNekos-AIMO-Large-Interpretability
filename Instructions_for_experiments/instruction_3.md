# Instruction 3 — Rewritten problems: generate, verify, accept (experiment M1, gate G-M1)

| | |
| --- | --- |
| **Project** | AIMO Interpretability Challenge (NeurIPS 2026), **Main Track** (open, no model-size cap) |
| **Depends on** | Instruction 1 (setup, runner, `max_tokens.json`) |
| **Can run alongside** | Instructions 2, 5 and 6 |
| **Unblocks** | Instruction 4 |
| **GPU volume** | 8,064 panel completions on originals + 13,440 generator completions + up to 161,280 panel completions on rewrites (three ~0.4–1 TB models) |
| **Write your response to** | `Response_for_experiments/response_3.md` and `Response_for_experiments/response_3/` |

GPU usage is yours to decide (cards, parallelism, batching, concurrency). Kaggle is not used.

---

## 1. Why

The organizers label robustness with five surface rewrite families: `rephrase`, `rename`,
`domain`, `distract` and `typos`. Their own rewrites come from private data, so we make our own.
A rewrite is only useful if it keeps the problem's answer; a rewrite that silently changes it would
make a robust model look brittle. So every rewrite written by a model is **re-solved by a panel of
three strong models from three families**, and kept only if all three still reach the original
answer.

- `typos` are already made, mechanically, by `scripts/pipeline.py` (4 per problem, in
  `data/inputs/typos.jsonl`). Only letters inside ordinary words change; formulas, numbers and
  number words never do, so their answer is preserved by construction. They need no GPU.
- The other four families are written by the **generator** (Kimi-K2-Instruct-0905), 5 candidates
  per family per problem, and verified by the **panel**. The first 4 verified candidates per
  family are kept.

This instruction also gives the 20 calibration problems that have no published answer an answer:
when all three panel models agree on it.

## 2. Rules (the same as Instruction 1 §2)

Change no prompt, seed, parameter or request file; never look at the official labels; record
rather than repair; commit no secrets and no `data/`; if something looks wrong, stop that part and
report it with evidence. In particular: **never edit, filter or regenerate a candidate by hand**,
and never feed the generator anything except the requests as built. Save any model weights you
produce locally in `model_weights/` (no GitHub upload). GPU usage is yours.

## 3. Models and settings

| `model_key` | Repo @ revision | Role | temperature / top_p / top_k | Reply |
| --- | --- | --- | --- | --- |
| `generator` | `moonshotai/Kimi-K2-Instruct-0905` @ `ac6c49f04883bd0a0598b790693a72061c676629` | writes candidates (`trust_remote_code=True` for its tokenizer) | 0.6 / 1.0 / off | plain text |
| `panel-qwen` | `Qwen/Qwen3.5-397B-A17B-FP8` @ `ea5b4f81096f3901c91dea97f81324302495781d` | re-solves | 0.6 / 0.95 / 20 | thinks |
| `panel-deepseek` | `deepseek-ai/DeepSeek-R1-0528` @ `4236a6af538feda4548eca9ab308586007567f52` | re-solves | 0.6 / 0.95 / off | thinks |
| `panel-glm` | `zai-org/GLM-5.1-FP8` @ `f396cf805182f4ca10fa675e1a99815b3ca384db` | re-solves | 1.0 / 0.95 / off | thinks |

`min_p` 0, presence penalty 0, repetition penalty 1.0; `max_tokens` from
`Response_for_experiments/response_1/max_tokens.json` (defaults: 4,096 for the generator, 65,536
for the panel). No chat-template arguments: each panel model thinks by its template's default.
Released precision only (FP8 for all three panel models).

**Runner contract** (full text: Instruction 1 §6): calibration → recent → pool priority; prompt token ids from the pinned
chat template with `add_generation_prompt=True` and `return_dict=False`; the request's `messages`
untouched (generator requests carry their own system message: keep it); one completion per request
with the request's `seed`; append to `data/records/<phase>/<model_key>.jsonl` every request field
except `messages`, plus `text` (special tokens kept), `finish_reason`, `prompt_tokens`,
`completion_tokens`, `error`, `engine`, `seconds`, `utc`; resume by `request_id`; retry errors
once at the end.

## 4. Steps

### Step A — panel on the originals, and the generator (independent of each other)

```bash
<your runner> data/requests/panel_originals.jsonl    # 8,064: 672 problems x 3 panel models x 4 samples
<your runner> data/requests/generation.jsonl         # 13,440: 672 problems x 4 families x 5 candidates
```

The panel-on-originals run does two jobs. It checks the panel can solve each original at all (a
rewrite of a problem the panel cannot solve cannot be verified, so its candidates are not even
sent to the panel), and it produces the answer key for the 20 unkeyed calibration problems.

### Step B — check candidates and build the panel requests (CPU)

```bash
python scripts/pipeline.py panel-requests \
    --generation-records "data/records/generation/*.jsonl" \
    --panel-records "data/records/panel_originals/*.jsonl"
```

This writes:

- `data/derived/keys.json`: an answer for each unkeyed problem whose three panel models all have
  the same strict-majority answer over their 4 samples.
- `data/derived/candidates.parquet`: every candidate with the result of the mechanical checks
  (`ok`, or the reason it failed: no `<problem>` block, unchanged, length, `\boxed`, a number
  changed, the answer leaked, or the panel cannot solve the original).
- `data/requests/panel_variants.jsonl`: the 3 panel models × 4 samples on every candidate that
  passed.

It prints the key count, how many originals the panel solves, and a table of check results by
family. Paste all three into your response.

### Step C — panel on the candidates

```bash
<your runner> data/requests/panel_variants.jsonl
```

### Step D — accept (CPU)

```bash
python scripts/pipeline.py accept --panel-records "data/records/panel_variants/*.jsonl"
```

A candidate is **confirmed** when, for each of the three panel models, the most common answer over
its 4 samples (a strict majority over every other answer, "no answer" counting as an answer) equals
the problem's answer. The first 4 confirmed candidates per (problem, family), by candidate
number, are **selected**; the 4 `typos` per problem are selected by construction. This writes:

- `data/derived/variants.parquet`: every candidate and typos variant with its text and flags.
  **Instruction 4 reads this file.**
- `data/derived/g_m1.csv`: per family, candidates, passed checks, verified, confirmed, selected,
  `survival` (= confirmed / verified) and problems with 4 selected.
- `data/derived/human_check.md`: 10 selected variants per family, chosen by hash, side by side with
  the original, for a person to read.

### Gate G-M1 (machine part)

Report `survival` per family from `g_m1.csv`. The pre-registered bar is **survival ≥ 0.90 per
family**. **Do not drop or patch anything yourself**: a family below the bar is the team's decision.
The human part of the gate (≥ 45 of 50 read variants answer-preserving) is done by the team on
`human_check.md`; leave its answer fields blank.

### Partial completion

The request files run calibration first, then recent, then pool. Steps B and D can be re-run at any
time on whatever records exist, and re-running B only adds requests; the runner skips finished
ones. If time is short, take **calibration and recent through all four steps** before pool, so
Instruction 4 can start on them.

## 5. Your response

`Response_for_experiments/response_3.md`, sections in this order:

1. **Summary.** Steps done, key count, panel solve count, survival per family, anything that blocks
   Instruction 4.
2. **Environment.** Repository commit; engine and version per `model_key`; precision actually used;
   `max_tokens` per model; hardware (as you ran it); dates.
3. **Step A.** `pipeline.py summary --records "data/records/panel_originals/*.jsonl" "data/records/generation/*.jsonl"`
   as printed.
4. **Step B.** The three printed outputs of `panel-requests`.
5. **Step C.** `pipeline.py summary --records "data/records/panel_variants/*.jsonl"` as printed.
6. **Step D / G-M1.** `g_m1.csv` as a table, and the survival verdict per family.
7. **Deviations.** "None" if none.
8. **Observations.** For example: generator refusals, a family whose candidates fail one check
   repeatedly, panel models that often disagree.
9. **Files.** Each file below with its sha256, and the sha256 of every raw record file (kept on
   your machine).

Files in `Response_for_experiments/response_3/`:

| File | From |
| --- | --- |
| `keys.json` | Step B |
| `candidates.parquet` | Step B (candidate texts are needed by the team; it is small) |
| `variants.parquet` | Step D |
| `g_m1.csv` | Step D |
| `human_check.md` | Step D, answer fields left blank |
| `graded_panel_originals.parquet`, `graded_panel_variants.parquet` | Steps B and D (no text) |
| `generation_summary.csv`, `panel_summary.csv` | `pipeline.py summary --out` on the step A and step C records |

Raw records (`data/records/panel_originals/`, `generation/`, `panel_variants/`): keep them on your
machine and list each file's sha256, as in Instruction 1 §10; they are not committed. Commit the
response files (never `data/`) and push, or open a pull request.
