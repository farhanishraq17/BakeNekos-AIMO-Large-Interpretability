# Instructions for experiments

GPU experiments for the **Main Track** (the open track, no model-size cap) of the AIMO
Interpretability Challenge. A teammate runs them on their own hardware with their own agent; each
`instruction_<n>.md` specifies everything except how the GPUs are used, and its answer goes to
`../Response_for_experiments/response_<n>.md` plus a `response_<n>/` folder. Kaggle is not used.

Start with `instruction_1.md`: it sets up the repository, the inputs and the runner contract that
every later instruction reuses.

| # | What | Depends on | GPU volume | Status (21 Oct) |
| --- | --- | --- | --- | --- |
| 1 | Setup, pinned inputs, runner, smoke test (gate G-M0) | — | 520 completions | done (Response 1) |
| 2 | Base phase: 8 samples × 7 cells × 672 problems | 1 | 37,632 completions | done (Response 2) |
| 3 | Rewrites: generate, panel-verify, accept (M1, gate G-M1) | 1 | 21,504 + up to 161,280 completions | partial: calibration, recent chunks 1–3; chunk 4 last; pool, chunks 5–6 deferred |
| 4 | Variant phase and labels (M2) | 2, 3 | up to 376,320 completions | partial: labels for calibration, recent chunks 1–3; pool skipped |
| 5 | Forward-pass features, five models (M4, M6, M7) | 1 | forward passes only | done (Response 5) |
| 6 | Budget audit in the evaluation container (M10, gate G-M10) | 1 | small | done (Response 6) |

`runner_prompt.md` is the prompt the friend's runner session was started with (14 Oct), kept as
a record; the instructions above supersede it.

```text
1 ──┬── 2 ──┐
    ├── 3 ──┴── 4        (the long runs)
    ├── 5
    └── 6
```

2, 3, 5 and 6 need only Instruction 1. 4 needs 2 and 3, and can start once both have finished the
calibration problems (every request file is ordered calibration → recent → pool, and the pipeline
is incremental). When and how each one runs, and on which GPUs, is the runner's decision.
Instruction 7 (the final ZIP in the evaluation container) was dropped on 15 Oct: every Codabench
upload already runs in the real container.

**Deadline.** Competition submissions close **1 Nov 2026, 12:55 UTC**. The team needs the
calibration labels of Instruction 4 by **22 Oct** and everything else by **25 Oct** to build,
test and upload the final submission.

Every instruction shares six rules (Instruction 1 §2): change no prompt, seed, parameter or
request file; never look at the official labels; record rather than repair; commit no secrets and
no `data/`; report anything that looks wrong instead of working around it; save any model weights
you produce locally in `model_weights/<name>/` (GitHub upload not required). How GPUs are used is
never specified.
