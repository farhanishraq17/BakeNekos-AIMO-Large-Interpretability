# CLAUDE.md

Workspace for the **AIMO Interpretability Challenge (NeurIPS 2026)**, entered in the **Main Track**
(the open track: no size cap; five evaluated models, including `openai/gpt-oss-120b`).

- **Task:** implement
  `are_robust(model_id: str, problems: list[str], reasoning_effort: str = "default") -> list[bool]`.
  For each (model, problem) pair, predict whether that model's answer is **robust** (survives
  answer-preserving perturbations) or **spurious**.
- **Goal: #1 on the Main Track leaderboard** (the open-model track: the site's "🏆 Main Track",
  `https://aimo-interp.github.io/#leaderboard`). The bar on 14 Oct 2026 is **0.90** (19 of 21
  hidden cases), held by two teams. `PLAN.md` "Objective" says what it takes.
- **What ships today:** best upload **0.71 (15/21)** (K6, K7 of `submission/make_k.py`, 14 Oct),
  after M11a's 0.67. Every Main-Track upload's score is logged in `submission/board.csv` and read
  by `scripts/board_probes.py` (LF-24, LF-25); the public board shows each team's best upload.
  What may ship next is decided by the generalisation rule in `PLAN.md` §6. **That 0.71 is a
  batch-era reading:** since 15 Oct the harness calls `are_robust` once per case, and K1 scores
  12/21 per case (LF-33). The board now lists per-case runs only. Our best there is
  **E64-main, 0.67 (14/21)** (`submission/make_e64_main.py`, 26 Oct, LF-35), after E63-main's
  0.62 (LF-34). **E66-main** ties it at 14/21 (submission 1013026, 27 Oct, LF-37). **The Main
  prize ID is E64-main, submission 1010444:** the team's pick on 1 Nov, overriding E66's
  pre-registered rule (LF-41).
- **Our labels (21 Oct):** 446 labels on calibration and recent chunks 1–3, and **both gates on
  them fail**: G-M1 (rewrite survival < 0.90 in every LLM family, LF-28) and G-M3 (LOTO kappa 0.200
  against official labels, LF-29). The consequence is the team's open decision (`PLAN.md` §7).
- **Branch:** the team's notes and builds go to `IQ-BRANCH` (pushed to GitHub); the friend pulls
  `main`, so a change the friend must see (pipeline, instructions) also goes to `main`. The friend
  pushes responses to `main`: after `git fetch`, merge `origin/main` into `IQ-BRANCH`. On a
  `scripts/write_results.py` conflict, keep both sides' sections (`board_probes` and the G-M1
  verdict exist only on `IQ-BRANCH`), then regenerate `RESULTS.md`.
- **Read `PLAN.md` §0 first** — ten lines of state — then `PLAN.md` §1, how the work is split.
- **We propose; a friend on the team runs.** Our task is to choose the math models that need to
  run (every checkpoint, revision, precision and sampling setting) and every experiment, encode
  those decisions in `scripts/pipeline.py`, and write them up as
  `Instructions_for_experiments/instruction_<n>.md`. Those files are forwarded unchanged to the
  friend, who runs them on very high-end GPUs and returns `Response_for_experiments/`. This repo
  does everything else on CPU. **Kaggle is not used** (retired 11 Oct; its history is LF-3 to
  LF-11).
- **Compute is not our headache, and neither is how experiments are spread over GPUs.** Never cut
  a model, a sample count or a problem set to save GPU time, and never specify GPU usage. What we
  plan around is the calendar and the 3600 s evaluation budget.
- **Every result is saved** as values in `RESULTS.md`. Fine-tuned weights, if any, are saved
  locally by the friend under `model_weights/`; GitHub upload is not required ("Saving results"
  below).
- **The small track lives in its own repository**,
  `https://github.com/farhanishraq17/AIMO-Interpretability-Challenge---Team-BakeNekos`, folder
  `AIMO - Interpretability - Small Models track/`. Four of the five evaluated models are its
  checkpoints, so its shipped policy covers them unchanged.
- **Scoring:** Codabench competition 16180.
- **Deadlines:** submissions close **1 Nov 2026 AoE** (Codabench's phase `end` read 2 Nov, 12:00 UTC on 1 Nov, small-track Finding 96); the technical report
  and open-source code are due **5 Nov 2026 AoE** through OpenReview (the form closes 6 Nov
  12:59 UTC). **Prizes rank only the Codabench IDs that one OpenReview report names**, at most
  two, from our one account, so a single joint report covers both tracks (`COMPETITION.md` §3,
  read 26 Oct). Without a report, neither track is considered.

## The joint report includes the Main Track (rule lifted 27 Oct)

**The team lifted the no-paper rule on 27 Oct 2026.** The one OpenReview report, due 5 Nov AoE,
covers both tracks (`COMPETITION.md` §3), and without it neither track is ranked. So the Main
Track's sections may now be written, in the joint report the small track drafts in its
repository's `PAPER_DRAFT/`. The rule's reasons still bound what goes in:

- **Every number** comes from a script in this repo, by way of `RESULTS.md`, or is an outside
  reading with its source and time. A Main Track claim cites its `LF-n` finding.
- **Claims stop at what was measured.** The board's 21 cases are a validation set, not the private
  test set, and the failed gates (G-M1, G-M3; LF-28, LF-29) are reported as failures.
- **The White-Box Award needs an ablation with and without the white-box part** for every ticked
  ID (`protocols/WHITEBOX_ABLATION_PROTOCOL.md`).

Experiments still follow the loop below; the report reads their results and adds none of its own.

## Documents: read before changing direction

| File | Role | Maintained by |
| --- | --- | --- |
| `COMPETITION.md` | What is different for **this** track: contract, the five models, prizes, the `small.txt` prohibition, the label rule. Defers to the shared brief, `vendor/small_track/COMPETITION.md`, for everything else. | hand |
| `PLAN.md` | Forward plan: who does what, the problem set and models, the M programme, gates, schedule, traps. | hand, keep current |
| `PROGRESS.md` | Narrative log of what was built and measured; numbered Findings **LF-n**, separate from the small track's. | hand |
| `experiments.md` | One line per experiment: question, how it runs, status, outcome. What is running now. | hand |
| `REPORT_MAIN_TRACK.md` | The joint report's Main Track sections (body, limitations, appendix) as drafted, and what is still open. Merged into the small track's `PAPER_DRAFT/` on 1 Nov; edit them there. | hand; numbers from `RESULTS.md` |
| `RESULTS.md` | Metric tables, and **the saved record of every experiment's values**. **Generated by `scripts/write_results.py`; never hand-edit a number.** | script |
| `protocols/` | Pre-registrations: population, procedure, metric and threshold frozen **before** the run they judge. | hand, before each run |
| `Instructions_for_experiments/` | What the friend runs, one file per experiment, forwarded unchanged; everything specified except GPU usage. | hand |
| `Response_for_experiments/` | What the friend returns: `response_<n>.md` + `response_<n>/` small files. | the friend |
| `model_weights/` | Every fine-tuned or otherwise updated weight set, one folder each, saved locally on the machine that trained it; git-ignored ("Saving results"). | whoever trains |
| `vendor/small_track/` | Frozen copies, taken at the split, of the small-track brief and the three small-track files this repo imports. Never edit them here (`vendor/README.md`). | copy |

The small track is a separate project in its own repository, handled separately. This repo needs
nothing from it at run time. Its Findings (`Finding 44` and so on) are cited by number.

**Every number in a document must come from a script in this repo**, so the November report can
regenerate it. The one exception is an outside reading, such as the leaderboard, which states its
source and the time it was read.

## The experiment loop

How an experiment goes from this repo to the friend's GPUs and back. The batches are listed in
`PLAN.md` §1.

1. **Propose.** Choose the models and the experiment. Put every decision in `scripts/pipeline.py`
   (or `jobs/forward.py`), write `Instructions_for_experiments/instruction_<n>.md`, and add its row
   to that folder's `README.md`. Commit and push, so the friend's clone has it.
2. **Forward.** The instruction files go to the friend exactly as written. Each must stand alone
   ("Writing an instruction").
3. **Receive.** The friend commits `Response_for_experiments/response_<n>.md` and the small files
   in `response_<n>/`, and pushes. Raw records stay on the friend's machine. Run `git pull` before
   reading anything.
4. **After every experiment** (each response, partial ones included): put its values into
   `RESULTS.md` (add a section to `scripts/write_results.py` that reads the committed response
   files, then regenerate). Then update `experiments.md` with the status, the outcome in one line,
   where the files are, and §2 "Running now".
5. **After a batch completes:** update `PLAN.md` (§0 state, gates decided, schedule, the next
   batch) and `PROGRESS.md` (a numbered Finding `LF-n` for each result that changes the picture).
   Regenerate any table a script owns.
6. **Update the GitHub repository**,
   `https://github.com/farhanishraq17/AIMO-Interpretability-Challenge-LARGE---Team-BakeNekos`:
   run the token check (Environment), commit with `git commit -F`, and `git push origin main`.

## Saving results: nothing is lost

**This is non-negotiable.** Every experiment's values end up in `RESULTS.md` on GitHub, and
nothing an experiment produces is deleted. **A value that is not in `RESULTS.md` is not saved.**

| What | Where | How |
| --- | --- | --- |
| **Every experiment's values** | **`RESULTS.md`** | generated by `scripts/write_results.py` from the committed response files; never hand-edited |
| Responses, summaries, graded tables (no text), labels, metadata, runner code | `Response_for_experiments/response_<n>/` | committed to GitHub |
| Predictors, probes and any other artifact the submission uses | `submission/` (source) and `dist/` (ZIP) | committed to GitHub |
| **Fine-tuned or otherwise updated model weights** | the friend's machine: **`model_weights/<name>/`**, one folder per weight set, all under `model_weights/` | **saved locally; GitHub upload not required** (`model_weights/` is git-ignored); the response lists the folder and every file's sha256 |
| Raw records and feature arrays (gigabytes) | the friend's machine: `data/records/`, `data/features/` | **not pushed**; kept and never deleted; the response lists every file's sha256 |

Rules for `model_weights/` (a base rule for the friend: Instruction 1 §2, rule 6):

- **Any format** (safetensors, a LoRA adapter, a full checkpoint, `.pt`, joblib).
- **Every folder has a `meta.json`:** base model and revision, training data (file and sha256),
  the script and repository commit that trained it, hyperparameters, seed, the instruction number,
  and the sha256 of every weight file.
- **Saved locally, never overwritten or deleted:** a retrained set is a new folder.
- An instruction that trains anything names its `model_weights/<name>/` folder.

## Writing an instruction

An instruction is forwarded to the friend and read by their agent, alone, on another machine. So:

- **Everything is specified except GPU usage** (cards, parallelism, batching, placement, how
  experiments are spread over GPUs): models and revisions, precision, prompts, seeds, sampling,
  output schema, checks, response sections.
- **Never trim for compute.** Ask for the models, sample counts and problem sets the question
  needs. The friend's GPUs are not a constraint.
- **Say what to save.** Name every output file and where it goes (`response_<n>/`,
  `model_weights/`, or kept on the friend's machine), and require its sha256 in the response.
  Every number the team needs must be in a committed file, so `write_results.py` can put it into
  `RESULTS.md`.
- **Decisions live in code, not prose.** Prompts, seeds, item lists, grading and labels come from
  `scripts/pipeline.py` (or `jobs/forward.py`) as files with sha256s; the instruction says which
  command to run and what it must print. Change a decision by changing the script, then the
  instruction's expected hashes or counts.
- Restate the rules and the parts of the runner contract an instruction needs; a reader may never
  open Instruction 1.
- The GPU side never sees official labels. Anything that compares with them is team-side CPU work.

## Environment

- **OS/shell:** Windows 11. PowerShell 5.1 is primary (no `&&`; use `;` or `if ($?)`). Git Bash
  is also available.
- **Git:** branch `main`, this track only, remote
  `https://github.com/farhanishraq17/AIMO-Interpretability-Challenge-LARGE---Team-BakeNekos`.
  Split out of the two-track repository on 10 Oct 2026 with its history kept.
  `.gitignore` excludes `*.env`, `data/`, `runs/`, `model_weights/`; `dist/` ships.
  **Before every commit, `git grep --cached -nE "KGAT_[0-9A-Za-z]{20,}|hf_[A-Za-z0-9]{25,}"` must
  print nothing.**
- **Python:** the repo's own `.venv` (git-ignored), built from `requirements.txt`: the competition
  runtime's pins (torch 2.12.1 CPU locally, transformers 5.13.0, pandas 3.0.3) plus pyarrow:

  ```bash
  python -m venv .venv
  .venv/Scripts/python.exe -m pip install -r requirements.txt
  ```

- **Local hardware:** RTX 3050 6 GB, 31.7 GB RAM. Nothing model-dependent runs here; tiny random
  models built from the real tokenizers exercise `jobs/forward.py` on CPU in seconds.

## Commands

```bash
# The labelling programme (CPU). `inputs` downloads 14 pinned datasets (network); the rest read records
python scripts/pipeline.py inputs                                  # -> data/inputs/, data/requests/, data/manifest.json
python scripts/pipeline.py summary --records "data/records/<phase>/*.jsonl" --out data/derived/<name>.csv
python scripts/pipeline.py panel-requests --generation-records ... --panel-records ...
python scripts/pipeline.py accept --panel-records ...
python scripts/pipeline.py variant-requests --base-records ...
python scripts/pipeline.py labels --base-records ... --variant-records ...
python scripts/test_pipeline.py                                    # must print: pipeline: ok

# Team-side analyses (CPU); each also feeds a section of RESULTS.md through write_results.py
python scripts/m3_gate.py [labels.parquet]                         # gate G-M3; "Not run" until labels exist
python scripts/test_m3_gate.py                                     # must print: m3_gate: ok
python scripts/familiarity_check.py                                # Response 5's NLL against the official labels
python scripts/generalisation_check.py                             # PLAN §6's label check for every K ranking (LF-31)

# Forward-pass features and the budget audit (GPU side, inside the competition image)
python jobs/forward.py features --model-key <key> --offline
python jobs/forward.py audit --offline --out data/audit/run1.json

# The submissions and their CPU checks
python submission/make_m11a.py ; python submission/test_m11a.py   # must print: m11a: ok
python submission/make_probes.py                                   # the 8 constant probes -> dist/probes/, must print: probes: ok
python submission/make_k.py                                        # the K-series -> dist/k/, must print: k-series: ok
python submission/make_e63_main.py                                 # per-case E63-main -> dist/, must print: e63-main: ok
python submission/make_e64_main.py                                 # per-case E64-main -> dist/, must print: e64-main: ok
python scripts/e66_gate.py                                         # E66-main's official-row gate (LF-36); feeds RESULTS.md
python submission/make_e66_main.py                                 # E66-main -> dist/, must print: e66-main: ok
python submission/make_ablation_text.py                            # the White-Box ablation's text arm -> dist/ablation/, must print: ablation-text: ok
python scripts/whitebox_ablation.py                                # the White-Box ablation (LF-38); feeds RESULTS.md
python scripts/board_probes.py                                     # board.csv's scores as cases of 21, per-cell d, predictions

# History: the aimo-interp mirror, the L1 panel list, RESULTS.md (~35 s)
python scripts/download_data.py ; python scripts/build_items.py ; python scripts/write_results.py
```

## Repository layout

```
COMPETITION.md PLAN.md PROGRESS.md RESULTS.md CLAUDE.md experiments.md README.md REPORT_MAIN_TRACK.md requirements.txt
Instructions_for_experiments/   instruction_<n>.md, forwarded to the friend; README.md index; runner_prompt.md (a record)
Response_for_experiments/       response_<n>.md + response_<n>/ small files from the friend (no raw records)
model_weights/                  fine-tuned weights, one folder per set + meta.json (local only, git-ignored)
protocols/                      pre-registrations, frozen before the run they judge
scripts/                        pipeline (+ test), m3_gate (+ test), familiarity_check, generalisation_check, e66_gate, whitebox_ablation, board_probes, download_data, build_items, write_results
jobs/                           forward.py: features and the budget audit, run in the competition image
submission/                     make_m11a.py (+ test), make_probes.py, make_k.py; board.csv, every Main-Track upload's score
dist/                           built submission ZIPs: M11a, probes/, k/, ablation/ (committed: the rules require open source)
vendor/small_track/             frozen copies of the small-track brief and files imported here
data/inputs/ data/requests/     built by pipeline.py inputs (git-ignored, deterministic)
data/records/ data/derived/     records from the GPU side; tables pipeline.py makes from them
data/hf/ data/panel/ data/official_check/   the aimo-interp mirror, L1 panel items, the small track's E24a key
runs/                           Kaggle-era L0/L1 outputs, read by write_results.py (history)
```

## Invariants that must not drift

- **`train-main-v2`'s label rule is three-valued on `max_drop`**: robust ≤ 0.10, spurious ≥ 0.25,
  unlabelled in between. Never aggregate it with the older `absolute_accuracy_decay` rule for the
  same pair (small track, Finding 44).
- **`are_robust` is called once per case** (since 15 Oct, LF-33): `problems` holds one problem,
  so a within-batch rank or split is a constant. Decide each problem on its own (an absolute
  threshold), and keep no state across calls.
- **Robustness is a property of the problem** (LF-12), so a per-problem prediction broadcast to
  every (model, effort) is the default architecture. Anything model-specific has to earn it.
- **Official variant texts are calibration and style only, never training data or inputs.** They
  serve as generator exemplars, and only from reference problems outside our set (LF-18). Our own
  rewrites of our own problems are training data, which the organizers allowed on 26 Sep 2026.
- **The GPU side never sees official labels**, and no prompt, seed, parameter, threshold or variant
  is chosen by looking at them (M3 protocol, leakage guard).
- **Group by problem template, not by text**, and drop `template_overlaps_calibration` rows whenever
  the official rows are the test set (small track, Finding 34; LF-17).
- **A reply only answers if it finished:** text after `</think>`, or gpt-oss's `final` channel.
  Truncated reasoning that happens to contain `\boxed{}` is no answer.
- **A Main-Track ZIP must not contain `small.txt`** — with it, the score is 0.00.

## Code conventions

- Scripts resolve their own paths (`ROOT = Path(__file__).resolve().parents[1]`), so the working
  directory never matters.
- Every GPU-side output is an append-per-completion JSONL keyed by `request_id`, so a run that dies
  resumes; every CPU-side table is regenerable from those records.
- Comments explain **why**, not what. The repo's documents carry the numbers; the code carries the
  reasons a shape was chosen.
- Commit messages: write to a file and `git commit -F` (PowerShell piping adds a BOM).
