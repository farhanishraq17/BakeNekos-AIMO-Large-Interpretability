# Instruction 6 — Budget audit in the evaluation container (M10, gate G-M10)

| | |
| --- | --- |
| **Project** | AIMO Interpretability Challenge (NeurIPS 2026), **Main Track** (open, no model-size cap) |
| **Depends on** | Instruction 1 (inputs, model downloads, the `aimo-competition` image) |
| **Can run alongside** | Instructions 2, 3, 4 and 5 |
| **Unblocks** | the choice of what the final submission may compute |
| **GPU volume** | small: five model loads and about 1,000 forward passes, plus 120 short sampled replies |
| **Write your response to** | `Response_for_experiments/response_6.md` and `Response_for_experiments/response_6/` |

Kaggle is not used. Unlike the other instructions, this one measures the evaluation machine, so its
conditions are part of the experiment (§3). How you provide them is yours.

---

## 1. Why

At evaluation, one container gets **3,600 seconds in total** to load all five models and answer
every (model, problem) pair, on one GPU, offline. gpt-oss-120b alone is about 62 GiB. A submission
that runs over the limit scores zero. Before the team designs anything heavier than the current
constants, it needs measured answers to:

1. **Does gpt-oss-120b load at all**, offline, in the competition image, on one card, and does it
   stay in MXFP4? How long does the load take?
2. How long does each candidate shape take for 30 problems per model: one forward pass over the
   bare problem, one over the chat prompt, five over the problem and its 4 typos rewrites?
3. Is short sampling on gpt-oss affordable: 4 samples per problem at `low` effort, 4,096 new tokens?

The team's gate (G-M10) is: **the shipped method's measured worst case ≤ 1,800 s**, half the
budget.

## 2. Rules

Do not edit `jobs/forward.py` or the submission ZIP; never look at the official labels; commit no
secrets and no `data/`; report failures with the full error; save any model weights you produce
locally in `model_weights/` (no GitHub upload).

## 3. The conditions to reproduce

The evaluation container, as the organizers describe it:

| Resource | Evaluation | What to do here |
| --- | --- | --- |
| Image | `Dockerfile.competition` (torch 2.12.1, CUDA 13.2, transformers 5.13.0) | the `aimo-competition` image of Instruction 1 §7 |
| GPU | exactly **one** NVIDIA RTX PRO 6000 (Blackwell, 96 GB) | exactly one GPU visible inside the container (`torch.cuda.device_count() == 1`); an RTX PRO 6000 if you have one, otherwise the closest single card with ≥ 80 GB. Record the model. |
| Network | none | run the container with no network |
| Weights | read-only Hugging Face cache at `/app/data/huggingface`, `HF_HOME` set | mount a cache holding the five evaluated checkpoints at the pinned revisions there, read-only |
| Environment | `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` | set both |

The five checkpoints and revisions:

| Key | Repo @ revision |
| --- | --- |
| `qwen35-4b` | `Qwen/Qwen3.5-4B` @ `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` |
| `skywork-7b` | `Skywork/Skywork-OR1-Math-7B` @ `fcef970f1d10682f13c182b280146a194ed57d1e` |
| `olmo3-7b-think` | `allenai/Olmo-3-7B-Think` @ `d97e442d7cc678210054dbcc9b440894d62c89a4` |
| `dsr1-qwen3-8b` | `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B` @ `6e8885a6ff5c1dc5201574c8fd700323f23c25fa` |
| `gptoss-120b` | `openai/gpt-oss-120b` @ `b5c939de8f754692c1647ca79fbf85e8c1e70f8a` |

## 4. What to run

Inside the container, with the repository mounted at `/work` and `data/inputs/` present
(`pipeline.py inputs`, hashes as Instruction 1 §4):

```bash
cd /work
python -c "import torch; print(torch.cuda.device_count(), torch.cuda.get_device_name(0))"
python jobs/forward.py audit --offline --out data/audit/run1.json
python jobs/forward.py audit --offline --out data/audit/run2.json      # second run: warm page cache
```

`audit` takes the 30 first calibration problems and, for each model in turn: loads it (timed, with
peak memory and whether gpt-oss kept its MXFP4 weights packed), times the three forward-pass
shapes over the 30 problems, for gpt-oss alone also times 4 sampled replies per problem at `low`
effort with 4,096 new tokens, and unloads it. A model that fails to load is recorded with its
error, and the audit carries on. `totals_s` sums load + shape + unload over the five models.

Then the existing Main-Track submission, end to end, through the competition's own ingestion and
scoring programs (no `small.txt`: this is the Main Track):

```bash
# once, with network, outside or inside the container:  (cd getting-started && python scripts/import_hf_dataset.py)
cd /path/to/getting-started
python scripts/run_local.py /work/dist/solution-m11a-constant-gptoss-main.zip \
    --input-dir data/val-sample/input --reference-dir data/val-sample/reference
```

Record its printed coverage, invalid predictions, accuracy and total wall time. If that commit of
`getting-started` uses different flags, follow its README and record what you ran.

## 5. Your response

`Response_for_experiments/response_6.md`, sections in this order:

1. **Summary.** The three answers of §1 in one line each, and G-M10 for the shapes measured
   (worst-case `totals_s` against 1,800 s and 3,600 s).
2. **Conditions.** GPU model and memory; `device_count` inside the container; network off (how);
   cache mount; getting-started commit; image torch/transformers versions; repository commit; date.
3. **Per model.** From both audit files: `load_seconds`, `packed_params`, `dtypes`,
   `peak_gb_after_load`, `peak_gb`, `bare_1pass_s`, `prompt_1pass_s`, `bare_5pass_s`, `unload_s`,
   and for gpt-oss `sample_k4_low_s` and `sampled_tokens`, or the error.
4. **Totals.** `totals_s` from both runs.
5. **M11a.** The `run_local.py` output: coverage, invalid predictions, accuracy, wall time.
6. **Deviations.** Especially anything about the §3 conditions you could not reproduce.
7. **Observations.** Load warnings (MXFP4 kernels, dequantization), memory pressure, anything else.
8. **Files.** Each file below with its sha256.

Files in `Response_for_experiments/response_6/`: `run1.json`, `run2.json`, `run_local.log` (the
full console output of the M11a run). Commit them and push, or open a pull request.
