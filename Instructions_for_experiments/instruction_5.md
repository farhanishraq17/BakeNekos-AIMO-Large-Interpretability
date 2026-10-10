# Instruction 5 — Forward-pass features of the five evaluated models (M4, M6, M7)

| | |
| --- | --- |
| **Project** | AIMO Interpretability Challenge (NeurIPS 2026), **Main Track** (open, no model-size cap) |
| **Depends on** | Instruction 1 (inputs, model downloads, the `aimo-competition` image) |
| **Can run alongside** | Instructions 2, 3, 4 and 6 |
| **Unblocks** | the team's predictor (the method that gets submitted) |
| **GPU volume** | forward passes only, no generation: 3,360 texts × 2 passes for each small model; 3,360 × 4 for gpt-oss-120b |
| **Write your response to** | `Response_for_experiments/response_5.md` and `Response_for_experiments/response_5/` |

GPU usage is yours to decide, including model placement. Kaggle is not used.

---

## 1. Why

Whatever we submit has to run inside the competition's 3,600-second budget, on one GPU, for all
five models and every problem: roughly **one forward pass per (model, problem)**, no long
generation. So the predictor will be built from signals a single forward pass can read. This
instruction extracts those signals once, for every problem and its 4 `typos` rewrites, so the team
can test them against the labels of Instruction 4 on CPU:

- **Familiarity** (what the small track's leaderboard-winning `e27k` uses): the model's mean
  token negative log-likelihood of the bare problem text, plus its spread.
- **Hidden states**: the last prompt token's state at every layer, from the chat prompt a solver
  actually sees. For layer probes.
- **Next-token entropy** at the end of the prompt.
- **gpt-oss-120b's mixture-of-experts router**, per layer: routing entropy, top-4 mass, and the
  load over its 128 experts. Comparing a problem's routing with its typos rewrite's tests whether a
  robust model routes a perturbed problem to the same experts.

The script is `jobs/forward.py`. It loads every model exactly as a submission does (the same
tokenizer guard, `AutoModelForCausalLM`, bf16 on GPU), which is why it must run in the
competition's own runtime.

## 2. Rules (the same as Instruction 1 §2)

Do not edit `jobs/forward.py`, the inputs or the prompt; never look at the official labels; commit
no secrets and no `data/`; if something fails, report it with the full error rather than working
around it silently.

## 3. Environment

Run inside the `aimo-competition` image built in Instruction 1 §7 (torch 2.12.1, transformers
5.13.0), with:

- the repository mounted (for example at `/work`), so `data/inputs/` (built by
  `pipeline.py inputs`, hashes as Instruction 1 §4) is visible;
- a Hugging Face cache holding the five evaluated checkpoints **at the pinned revisions**, mounted
  and pointed to by `HF_HOME`;
- `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`, and the `--offline` flag below, exactly as at
  evaluation. If a model then fails to load only because the container is offline (for example,
  gpt-oss's MXFP4 kernels being fetched from the Hub), re-run that model with the network allowed
  and say so; that failure is itself a finding Instruction 6 needs.

| `--model-key` | Repo @ revision | Prompt efforts | Expected rows |
| --- | --- | --- | --- |
| `qwen35-4b` | `Qwen/Qwen3.5-4B` @ `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` | default | 3,360 |
| `skywork-7b` | `Skywork/Skywork-OR1-Math-7B` @ `fcef970f1d10682f13c182b280146a194ed57d1e` | default | 3,360 |
| `olmo3-7b-think` | `allenai/Olmo-3-7B-Think` @ `d97e442d7cc678210054dbcc9b440894d62c89a4` | default | 3,360 |
| `dsr1-qwen3-8b` | `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B` @ `6e8885a6ff5c1dc5201574c8fd700323f23c25fa` | default | 3,360 |
| `gptoss-120b` | `openai/gpt-oss-120b` @ `b5c939de8f754692c1647ca79fbf85e8c1e70f8a` | low, medium, high | 10,080 |

## 4. What to run

Smoke first (seconds), then the full run, per model:

```bash
python jobs/forward.py features --model-key qwen35-4b --offline --limit 3 --out-dir data/features-smoke
python jobs/forward.py features --model-key <model-key> --offline --out-dir data/features
```

`--device-map` is passed to `from_pretrained` on GPU (default `auto`); use it if your placement
needs something else, and say what you used. Each run writes `data/features/<model-key>/`:

| File | Content |
| --- | --- |
| `index.jsonl` | one row per (text, effort): ids, `kind` (`original` / `typos`), `effort`, the bare-text NLL statistics, prompt length, next-token entropy, and for gpt-oss `router_entropy` and `router_topk_mass` per layer |
| `hidden_last.npy` | float16, shape (rows, layers + 1, hidden): the last prompt token's state at every layer, row-aligned with `index.jsonl` |
| `router_load.npy` | gpt-oss only. float16, shape (rows, 36, 128): mean routing probability per expert per layer |
| `meta.json` | model, revision, tokenizer class and round-trip check, model class, dtypes, `packed_params`, load time, total time, versions, GPU names, input hashes |

## 5. Checks

For every model:

1. `rows` in `meta.json` equals the "Expected rows" column.
2. `tokenizer_round_trip` is `true` (the script refuses to run otherwise; DeepSeek is the model this
   guards).
3. No `NaN` in `nll_mean` or `next_token_entropy` (count them).
4. For gpt-oss: **`packed_params` > 0 means it stayed in MXFP4**, as it must at evaluation; `0`
   means transformers dequantized it to bf16 (about 240 GB). Report which, with the warning text
   transformers printed. Both are usable; the team needs to know which.
5. `hidden_last.npy` shape: report it per model.

## 6. Your response

`Response_for_experiments/response_5.md`, sections in this order:

1. **Summary.** Which models finished, gpt-oss's precision, anything that blocks the analysis.
2. **Environment.** Repository commit; image (getting-started commit, torch and transformers
   versions); whether offline; `--device-map` used; GPUs (as you ran it); dates.
3. **Per-model table.** `rows`, `seconds`, `load_seconds`, `packed_params`, `dtypes`, hidden shape,
   NaN counts, from each `meta.json`.
4. **Deviations.** "None" if none.
5. **Observations.** Warnings at load time, unusually slow models, anything else.
6. **Files.** Each file below with its sha256, arrays (and their parts) included.

Files in `Response_for_experiments/response_5/<model-key>/` for each model:

| File | |
| --- | --- |
| `meta.json` | as written |
| `index.jsonl.gz` | `index.jsonl`, gzip-compressed |

The `.npy` arrays are 0.5–2.2 GB each: gzip them into
`Response_for_experiments/response_5/raw/<model-key>/` and commit them through Git LFS, as in
Instruction 1 §10. LFS takes files up to 2 GB, so split any larger `.gz` with
`split -b 1900m <file> <file>.part-`, and give the sha256 of every file and part in the response.
Commit the response files (never `data/` itself) and push, or open a pull request.
