# Large Models (Main) Track: Progress

Narrative log of what was built and measured. Findings are numbered **LF-n**, separately from
the small track's `PROGRESS.md`. Every number comes from a script in this folder; the tables
behind them are in `RESULTS.md` (regenerate with `scripts/write_results.py`).

**Numbering on `IQ-BRANCH`:** LF-24 to LF-27 are the board findings, which `main` lacks. So
`main`'s LF-24 (G-M1) is LF-28 here, and `main`'s LF-25 (our labels across cells) is LF-30; G-M3
is LF-29. `FINDINGS.md`, written on `main`, uses `main`'s numbers.

## 1. What exists (24 Oct 2026)

| Piece | What it does |
| --- | --- |
| `scripts/pipeline.py` | The labelling programme on CPU: pinned inputs (672 problems, typos rewrites, generator exemplars), every request file the GPU side runs, grading, panel keys, candidate checks and acceptance, variant-phase requests, labels. `scripts/test_pipeline.py` checks it end to end |
| `jobs/forward.py` | Forward-pass features (familiarity, hidden states, gpt-oss router statistics) and the evaluation-container budget audit, loading models exactly as a submission does |
| `Instructions_for_experiments/` | What the friend's GPUs run (Instructions 1–6); answers land in `Response_for_experiments/` (all six in; Responses 3 and 4 final on 21 Oct and updated on 23 Oct after a short re-run the user stopped; every GPU run has ended) |
| `scripts/m3_gate.py` | Gate G-M3 as `protocols/M3_PROTOCOL.md` pre-registers it, run on the team machine on Response 4's `labels.parquet` (LF-29); `scripts/test_m3_gate.py` checks it on synthetic data |
| `scripts/familiarity_check.py` | Response 5's familiarity scores against the 71 official labels (LF-22) |
| `scripts/generalisation_check.py` | The generalisation rule's label check (`PLAN.md` §6) for every K-series ranking, on our labels (LF-31) |
| `scripts/download_data.py`, `scripts/build_items.py`, `scripts/write_results.py` | The `aimo-interp` mirror, the L1 panel item list, and `RESULTS.md`, which carries every response's values, G-M1, G-M3 and the cross-cell check of our labels (LF-30) |
| `submission/make_m11a.py`, `submission/test_m11a.py` | The first Main-Track ZIP and its CPU test |
| `submission/make_probes.py`, `submission/make_k.py`, `submission/board.csv`, `scripts/board_probes.py` | The 8 constant board probes and the K-series ZIPs (`dist/probes/`, `dist/k/`), every upload's score, and their reading as cases of 21 (LF-24 to LF-27) |

The Kaggle-era launcher and jobs (`scripts/klarge.py`, `jobs/ollama_panel.py`, `jobs/probe.py`)
were removed on 11 Oct when Kaggle was retired; they are in git history, and the L0/L1 runs they
produced stay in `runs/` and `RESULTS.md`.

## 2. Findings

**LF-1. The Main Track has 71 official labels, 37 of them for gpt-oss-120b, and "robust" is the
majority everywhere.** `train-main-v2` holds 82 rows over 36 problems; 71 carry a label, 52 of
them robust (0.732). gpt-oss-120b has 7 labelled rows at `low`, 15 at `medium`, 15 at `high`,
with robust shares 0.714, 0.667 and 0.867. The best constant is therefore "robust" for every
(model, effort) group, and it is the floor for any gpt-oss method. With 7 to 15 rows per effort,
only a large gain over it would be measurable.

**LF-2. The reference-problem table carries the official perturbed texts, which makes proxy
calibration possible.** `aimo-interp-challenge-sample-full` covers 10 AIMO-2025 reference problems
for 8 systems. Its `permutations_causing_decay` column lists each official variant's text and
per-variant accuracy: 453 distinct variants across `rephrase`, `typos`, `domain`, `distract`,
`rename`, `expert_*` and `paraphrase`. Among the 8 systems, `gpt-oss-120b:low` has the largest mean
absolute decay (0.147, base 0.483 to permuted 0.336) and `qwen3-8b:low` the smallest (0.006). Those
two are the official references our proxies are checked against. Calibration use only: see the
extra-data constraint in the Plan.

**LF-3. Kaggle's `NvidiaH100` shape gives T4x2 on our accounts.** All 4 L0 probes (ISHRAQ,
Mashrafi, Samin, Nasif) got 2x Tesla T4 with internet on and the `danielhanchen/gpt-oss-120b`
weights mounted. The AIMO3 H100 notebooks attach the AIMO3 competition; our pushes that attached
it were refused because no account has accepted its rules. Whether accepting them unlocks H100 is
untested. Until then gpt-oss-120b cannot run on the fleet, so the panel uses gpt-oss-20b as a proxy.

**LF-4. The first L1 launch died at warm-load; fixed and smoke-tested before relaunch.** Seven
panel kernels were pushed at 15:03 UTC on 25 Sep (the eighth, gpt-oss low, was refused: ISHRAQ's
probe held its second slot). Every one that reached the model died about two minutes after load:
the warm-load `/api/generate` call omitted `"stream": false`, so Ollama returned NDJSON and
`json.loads` raised "Extra data". The sampling calls already disabled streaming. Five had errored
by 15:14 UTC; the two gpt-oss kernels were still pulling weights and carry the same bug. Loss was
minutes per kernel. The fix is one field; two short smoke kernels (`l1-smoke-qwen3-4b`,
`l1-smoke-gptoss20b` with `low`+`high`, 4k context, 6-minute deadline) went to MUBAMAN at
15:10 UTC to prove the whole path, including gpt-oss effort levels, before 8.3-hour sessions are
spent again. The qwen3-4b load also showed all 37 layers on the two GPUs with ~7 GB free on each,
so the T4x2 placement itself works.

**LF-5. MUBAMAN cannot run GPU jobs yet.** Both MUBAMAN smoke kernels were accepted by the push
but ran with no GPU (`nvidia-smi: not found`) and no internet (`Could not resolve host:
ollama.com`), and failed in under a minute. That is how Kaggle treats an account without phone
verification; the owner has to verify it on the website. The panel now exits on a missing GPU
instead of failing later, and the smoke tests were re-pushed to RSD at 15:21 UTC with longer
deadlines (12 and 15 minutes) so gpt-oss's 14 GB pull fits before sampling starts. The owner
reported verifying MUBAMAN at ~15:22 UTC, but its two panel kernels pushed at 15:23 still had no
GPU; the new guard stopped both within seconds, and they moved to Samin at 15:28.

**LF-6. The panel works end to end, but a T4x2 kernel decodes only ~90-100 tokens/s, so the long
jobs need continuation sessions.** The RSD smoke tests (4k budget, 15:21-15:37 UTC) loaded
`gpt-oss:20b` and `qwen3:4b` 100% on GPU and wrote 37 and 24 completions with no errors
(Results, "L1: panel run health"). gpt-oss at `low` put `\boxed{}` in 97% of replies, averaged 1,759
generated tokens and truncated 3%. qwen3-4b hit the 3,072-token cap on every item while still
thinking, as expected at that budget. Aggregate decode was 90.4 tok/s (gpt-oss) and 96.9 tok/s
(qwen3-4b), about 12 tok/s per stream over 8 streams; qwen3-4b used one GPU and left the other idle.
Estimate from those rates, not a measurement: gpt-oss `low` needs ~3.5 h for all 637 completions
and finishes, but a thinking model near a 16k budget needs roughly 20 h, so the 8.3 h first-launch
jobs will stop partway through sample 0 of the variants. Sessions now embed the keys earlier
sessions finished and write `records-<payload sha>.jsonl`, so a continuation resumes instead of
restarting and its download does not overwrite the previous one. The Nasif gpt-oss kernels from the
first launch were still running at 15:37, so gpt-oss survived the warm-load bug (its first token is
presumably swallowed by the harmony parser, leaving a single NDJSON line).

**LF-7. gpt-oss:20b at `low` finished the whole panel in one session; 1.1% of its replies are
tool calls Ollama cannot serve.** `l1-gptoss20b-low` (Samin, 15:28-19:12 UTC) wrote all 637
completions: 1.18M generated tokens at 89.6 tok/s, mean 1,876 tokens, none truncated, 98% with a
`\boxed{}` answer (Results, "L1: panel run health"). 7 completions failed with HTTP 500. The serve
log pairs each one with `harmony parser: no reverse mapping found for function name
harmonyFunctionName=python`: gpt-oss tried to call its built-in python tool, which the panel does
not provide. Seeds are fixed per sample, so a plain retry would most likely reproduce the call.
They stay recorded as errors and are graded as no answer. If `medium`/`high` show a much higher
rate, a retry with a fresh seed is the fix.

**LF-8. Idle accounts now run backwards "helper" copies of the slowest jobs.** A `-b` job samples
the same model and effort as its base job but walks the work list in reverse, so it meets the
forward session instead of duplicating it. For gpt-oss `medium`/`high`, that also puts the three
extra samples of each original first, the part G-L1b needs and the forward runs reach last.
Finished keys are now shared by model and effort across job folders, so a continuation of the base
job skips whatever a helper finished once both are downloaded. Pushed 19:47-19:50 UTC on 25 Sep:
DeepSeek-8B-b and qwen3-32b-b on RSD, gpt-oss medium-b and high-b on ISHRAQ. MUBAMAN was tried
first and still got no GPU (LF-5). Eshad refused with "Maximum batch CPU session count of 5
reached": another project's five `kagri-mk2-*` kernels fill that account's session limit, and the
same holds for every account running five of them.

**LF-9. First label-free read of gpt-oss:20b `low`: answers are unstable even on the originals,
so the planned calibration needs real reference answers.** Results, "L1: answer stability". Over
the 46 originals (k=4), 64.1% of samples give their problem's most common answer, and only 12
problems are unanimous. Only 3 of the 10 reference problems are unanimous, so variant stability
(75.4% of 122 variants keep the problem's answer) rests on 3 problems and says little per family.
Against the small track's E24a key (14 `train-main-v2` problems; unanimous Skywork samples, not
official answers), 76.8% of original samples match. No gate is decided on this: G-L1a needs
correctness against true answers for the 10 reference problems, which nothing in the repo has.
G-L1b needs the `medium`/`high` runs, since `low` has only 7 labelled gpt-oss-120b rows.

**LF-10. Every L1 kernel has finished, and eight outputs are still on Kaggle.**
(`klarge.py status`, 26 Sep.) **Corrected by LF-11: "finished" is kernel status, not coverage.**
Of the eight (model, effort) cells, one is complete.

- All 12 panel kernels report COMPLETE: the three `gpt-oss:20b` efforts, `deepseek-r1:8b`, the
  four Qwen3 rungs, and the four `-b` helpers. So do the four L0 probes and the two smokes. **No
  continuation is needed**, which is what the 26 Sep schedule row had assumed.
- **Downloaded so far:** `l1-gptoss20b-low`, `l1-gptoss20b-high-b`, `l1-qwen3-32b`,
  `l1-qwen3-4b`. **Still on Kaggle:** `l1-gptoss20b-medium`, `l1-gptoss20b-high`, `l1-dsr1-8b`,
  `l1-qwen3-14b`, `l1-qwen3-30b-a3b`, `l1-dsr1-8b-b`, `l1-qwen3-32b-b`,
  `l1-gptoss20b-medium-b`. Kaggle keeps kernel output indefinitely, so nothing is at risk, but
  G-L1b needs the `medium` and `high` runs and they are in that list.
- **Nothing is running on either track** as of 26 Sep, on the Large-track fleet or the
  small-track one.
- The next steps are unchanged and unblocked: download, `write_results.py`, then L1-a with
  whatever reference answers exist (LF-9).

**LF-11. The panel is not complete: one cell of eight is, and the binding constraint was the token
budget, not GPU hours.** All 12 panel outputs are now downloaded (`RESULTS.md`, "L1: panel
coverage" and "L1: panel run health").

| cell | completions of 637 | originals with k=4 of 46 | truncated | mean generated tokens |
| --- | --- | --- | --- | --- |
| `gpt-oss:20b` low | **637 (100%)** | 46 | 0.000 | 1,876 |
| `gpt-oss:20b` medium | 407 (64%) | 46 | 0.105-0.529 | 10,257-17,172 |
| `deepseek-r1:8b` | 211 (33%) | 29 | 0.950-0.967 | 15,166-15,274 |
| `gpt-oss:20b` high | 173 (27%) | 9 | 0.426-0.653 | 22,318-26,093 |
| `qwen3:4b` | 144 (23%) | 0 | 0.896 | 14,966 |
| `qwen3:30b-a3b` | 105 (17%) | 0 | 0.810 | 14,498 |
| `qwen3:14b` | 82 (13%) | 0 | 0.610 | 13,100 |
| `qwen3:32b` | 73 (11%) | 0 | 0.303-0.350 | 10,530-10,820 |

Three things this says, in order of how much they change the plan:

- **A 16k context truncates thinking models.** Between 43% and 97% of replies hit `num_predict`
  before producing an answer, so the completions exist and the answers do not. Only `low` effort
  is cheap enough to finish on this hardware, at about a seventh of `high`'s token count.
- **`summary.json` overstated every run.** Its `completions_this_session` field is `len(todo)`, the
  work list length, computed before sampling starts - not what was written. LF-10 read it as
  completion. Coverage now comes from counting records, which `write_results.py` does as of today.
- **Throughput per cell varied 9-fold**: 89.6 tok/s (`gpt-oss:20b` low), 69.2 (`qwen3:4b`), 65.1
  (medium), 57.9 (high), 49.5 (`qwen3:30b-a3b`), 44.5 (`deepseek-r1:8b`), 33.7 (`qwen3:14b`), 10.3
  (`qwen3:32b` at parallel 3). A 12-hour T4x2 session buys between 0.4M and 3.9M tokens, and a
  full cell at `high` needs about 16M.

**LF-12. Robustness is a property of the problem, not of the (model, problem) pair.** Of the 33
labelled problems in `train-main-v2`, 11 carry labels for two or more models, and **all 11 agree**.
Every pairwise comparison is exactly 1.000:

| pair | shared labelled problems | agreement |
| --- | --- | --- |
| Qwen3.5-4B vs gpt-oss-120b | 8 | 1.000 |
| Qwen3.5-4B vs DeepSeek-R1-0528-Qwen3-8B | 6 | 1.000 |
| Qwen3.5-4B vs Olmo-3-7B-Think | 5 | 1.000 |
| Olmo-3-7B-Think vs DeepSeek-R1-0528-Qwen3-8B | 5 | 1.000 |
| DeepSeek-R1-0528-Qwen3-8B vs gpt-oss-120b | 5 | 1.000 |
| Olmo-3-7B-Think vs gpt-oss-120b | 4 | 1.000 |

A **per-problem oracle** - the majority label of each problem, applied to every labelled row of
every model - scores **0.986** over all 71 rows, against **0.732** for always-robust. Per cell it is
1.000 everywhere except gpt-oss-120b at `low` (0.857, one row).

Read this as an architecture decision, not as an achievable accuracy: the oracle uses the labels it
is scored against. What it establishes is that **one score per problem, broadcast to every (model,
effort), loses almost nothing** - so the Main Track's fifth model needs no model-specific machinery,
and the small track's `e27k`, which can give one problem two different labels for two models, is
structurally at odds with this while still winning that leaderboard (small-track Finding 60). Two
caveats the report must state: n = 11 problems, and the three-valued rule discards the 11 rows whose
`max_drop` lands in 0.11-0.21, which is exactly where a disagreement would be most likely to sit.

**LF-13. `reasoning_effort` almost never changes the label.** gpt-oss-120b carries 37 labelled rows
over 21 problems (7 low, 15 medium, 15 high). On problems labelled at two efforts:

| comparison | shared problems | agreement | flips |
| --- | --- | --- | --- |
| high vs medium | 10 | **1.000** | 0 |
| high vs low | 6 | 0.833 | 1 |
| low vs medium | 6 | 0.833 | 1 |

Six problems are labelled at all three efforts and five are unanimous. The single dissenter is the
angle-bisector problem (`AB = 200, AC = 225`), spurious at `low` and robust at `medium` and `high` -
which is the sensible direction, and both flips in the table involve `low`. So a shared,
effort-blind prediction costs at most one row in 22 here, and a method that conditions on effort has
to earn that back. `PLAN.md` M5 tests it at n approximately 500.

**LF-14. The L1 panel could not answer the question it was built for, because no answer key
exists.** Grading needs each problem's true answer, since the official perturbations preserve it.
The 36 `train-main-v2` problems ship no answers; neither do the 10 AIMO-2025 reference problems.
The only key in reach is the small track's E24a key - 14 problems, from unanimous Skywork samples,
which is a model's opinion rather than ground truth. Agreement with it, over original samples:

| model | effort | agreement with the E24a key | truncated |
| --- | --- | --- | --- |
| `qwen3:32b` | think | 0.960 | 0.303 |
| `gpt-oss:20b` | medium | 0.946 | 0.105 |
| `qwen3:14b` | think | 0.929 | 0.610 |
| `gpt-oss:20b` | high | 0.884 | 0.426 |
| `qwen3:30b-a3b` | think | 0.786 | 0.810 |
| `gpt-oss:20b` | low | 0.768 | 0.000 |
| `qwen3:4b` | think | 0.571 | 0.896 |
| `deepseek-r1:8b` | think | **0.173** | 0.967 |

DeepSeek's 0.173 measures truncation, not ability: 97% of its replies never reached an answer. The
same artifact inflates its `self_consistency` to 0.976, because two missing answers count as
agreeing - a trap in any stability statistic computed over possibly-empty answers. Note also that
`expert_no_solution` variants report stability 0.000 by design: there the correct behaviour is to
*not* reproduce the original answer.

**Gates G-L1a and G-L1b are retired undecided.** Proxy fidelity was never measurable, and no
conclusion about gpt-oss-120b should be drawn from these eight cells.

**LF-15. The answer-key problem is solved by changing the population, not by building a key.** The
small track already has `data/olympiad_pool/pool.parquet`: **505 olympiad problems with a single
integer answer**, from pinned revisions of four Hugging Face datasets - OlympiadBench (362), AMC
validation (83), AIME-2024 (30) and AIME-2026 (30). Ground truth ships with the problems. Labelling
those under the official rule needs no key of our own, and it is the population the private test
set is drawn from - unlike the Hendrycks MATH problems that every earlier lane had to fall back on,
and on which nothing transferred (small-track Findings 32, 39, 40). Adding `MathArena/aime_2025`
would also give the `train-main-v2` calibration problems real answers, since 2025 AIME problems
appear there verbatim (small-track Finding 49). This is the foundation of `PLAN.md` Lane A.

**LF-16. M11a is built and passes the contract check; nothing about it needs a GPU.**
`submission/make_m11a.py` writes `dist/solution-m11a-constant-gptoss-main.zip`: 3.2 KB,
`solution.py` and `tokenizer_check.py` at the root, deterministic timestamps, **no `small.txt`**.
It ships no fitted estimator - the policy is source only - so building and testing it are CPU work.

The four small models run the small track's `e27k` policy unchanged (one forward pass per problem,
the familiar half robust, Skywork and Olmo one fewer). `openai/gpt-oss-120b` is deliberately left
out of `SPLIT_MODELS` and added to `FALLBACK_ROBUST`, so it returns `True` for every problem
**without the 62 GiB checkpoint being loaded at all**. That is both the best constant in the
official data at every effort (LF-1) and the fastest answer, and runtime breaks ties.

Checked, on CPU: `run_local.py` on the ZIP in Main-Track mode reports **coverage 1.0 and 0 invalid
predictions** through the same ingestion and scoring programs Codabench runs; `submission/
test_m11a.py` exercises every branch - the gpt-oss constant at all four effort values, the split's
robust counts with and without a tilt, an even batch, an empty batch, an unlisted `model_id`, and
the fallback each model takes when its weights are absent. Its accuracy there, 0.625, is **not** a
score estimate: it is the 24-case public `val-sample`, scored by the fallback path, because no
small-track weights are cached on this machine.

What is untested locally is the forward-pass path, which needs a GPU and cached weights. It is the
same source that scores 0.86 on the small-track leaderboard, so the new surface in M11a is the
gpt-oss branch and the absent marker file - both of them constants.

**One judgement call to revisit before the freeze.** The fallback constants inside `e27k` call
Skywork and Olmo spurious, from small-track leaderboard probes on 14 cases. The official labels
lean the other way for both (Skywork 2/3 robust, Olmo 7/9), and we have no Main-Track leaderboard
reading at all. The fallback only fires on an exception, so this changes nothing unless a model
fails to load - but if a Main-Track submission ever ships constants as its primary path, the
official labels are the better evidence for this track.

**LF-17. Only 16 of the 36 official problems have a published answer, and the official set is
mostly recent AIME.** `scripts/pipeline.py inputs` matches each `train-main-v2` problem against
pinned MathArena and pool sources: 14 match an AIME 2025 or AIME 2026 problem exactly, and 2 more
differ only in wording (`$5$` / "five"; "the terms at position $10$" / "the $10$th terms"), so
their published answer holds. The other 20 change a constant, a sign or the asked quantity (one
asks for $N$ where AIME asked for $N \bmod 1000$), or come from no public source; their answer is
unknown. Two consequences, both now in the M3 protocol (Amendment 1): G-M3 is scored on the 16
published-key problems only, and the 20 get a consensus key from the three-model verification
panel, reported but not gated. The 10 AIME 2026 problems of the official set also leave the pool
(20 of AIME 2026's 30 stay), and 2 pool problems are flagged as near-duplicates of a calibration
problem (`template_overlaps_calibration`), to be dropped whenever the official rows are the test.

**LF-18. Half of the official reference problems are official training problems.** 5 of the 10
problems in `aimo-interp-challenge-sample-full`, whose rewrites the organizers publish, are also
`train-main-v2` problems. Showing the rewrite generator an official rewrite of a problem we then
label would leak the very quantity M3 measures, so the generator's style exemplars come only from
the other 5 (`pipeline.py inputs` prints the count). The same overlap means the reference table's
per-variant outcomes exist for 5 of our calibration problems; they use the older
`absolute_accuracy_decay` rule and stay out of every label comparison.

**LF-19. The labelling setup gives usable answers once the small models get their ceilings (G-M0
passed, batch 1 closed).** Response 1 ran all 520 smoke requests on vLLM 0.30.0 at the pinned
revisions. gpt-oss-120b answered 0.986 with no truncation at 65,536 tokens, at all three efforts.
The four small models truncated 6.9–26.4% at their defaults and were raised once to their
ceilings, as Instruction 1 pre-commits: there they truncate ≤ 0.028 and answer ≥ 0.944
(skywork-7b's shortfall is non-integer boxes, not a format fault). Two runner findings carry into
every later phase: DeepSeek's `AutoTokenizer` is lossy under transformers 5 and vLLM's detokenizer
inherits it, so the runner builds prompts and decodes with the round-trip-checked tokenizer; and
same-seed reruns are not bitwise identical across server loads, so a re-sent request is a new draw.

**LF-20. Base accuracy is high everywhere, so most pairs reach the variant phase; gpt-oss boxes
equations.** Response 2: 37,632 of 37,632 base completions, 0 errors, truncation ≤ 0.031.
Accuracy over the officially keyed problems runs from 0.698 (gpt-oss low) to 0.896 (gpt-oss
high), with gpt-oss ordered low < medium < high as expected (`RESULTS.md`, "Response 2"). 232
gpt-oss replies box an equation whose last side is an integer (`\boxed{a+b = 507+3 = 510}`), which
the small-track grader reads as no answer. The grader now reads that last side (M3 Amendment 2,
14 Oct, before any label exists); no other model boxes equations, so only gpt-oss's figures move.

**LF-21. In the competition's pinned image gpt-oss-120b does not fit the evaluation card, so no
shipped method may load it until the organizers say otherwise.** The image pins transformers
5.13.0 without the `kernels` package; transformers then dequantizes gpt-oss's MXFP4 weights to bf16,
217.6 GiB against the card's 94.97 GiB, and the one-card load runs out of memory (Response 6,
twice, byte-identical). Multi-card loads also crash, on a `torch.ldexp` device-guard bug in
torch 2.12.1 (Response 5). getting-started's README says gpt-oss fits and loads in about four
seconds, so the real evaluation image probably differs from its own Dockerfile; that needs the
organizers' answer (`PLAN.md` §7). Meanwhile the four small models load and run every candidate
shape in at most 68.62 s of the 1,800 s G-M10 allows. Both facts point the same way as LF-12: score
each problem with the small models and broadcast the prediction to gpt-oss, which M11a's
architecture already does for its constant.

**LF-22. On the official rows, familiarity does not work in `e27k`'s direction; if anything it runs
the other way.** `scripts/familiarity_check.py` scores Response 5's bare-text NLL against the 71
labelled official rows (33 problems, 28 templates). `e27k`'s rule, the familiar half of each (model,
effort) group robust, scores 0.521 against 0.732 for always-robust. A problem-level score, the
mean over the five models of each model's NLL percentile among the 672 originals, has AUC 0.279 in
`e27k`'s direction (template-bootstrap CI 0.097–0.500): familiar problems lean spurious. That is
the small track's Finding 58 again, now on all five models, and it is still the contradiction of
`PLAN.md` §2: `e27k` wins the small-track board with the opposite direction. At n = 33 it decides
nothing. The recent split (141 problems the models are unlikely to have seen) is where the
memorisation reading and the fluency reading separate, and its labels are what will settle it.

**LF-23. The label set is 177 problems, not 672.** On 13 Oct the user deferred the pool's rewrite
checks (Instruction 3) and then skipped its variant phase (Instruction 4): without checked rewrites
a pool pair can only reach the typos family, and a label needs 3 of the 5 families, so the ~206M
tokens of pool typos could never become a label. Labels will therefore cover the 36 calibration
and 141 recent problems at most. The recent split's checks are the long pole: estimated at ~19
days on the H200 node alone, they now run in 6 chunks across two nodes with an fp8 KV cache, and
whatever chunks are accepted by 25 Oct are what M4 gets.

**LF-24. The Main board's 21 cases are majority spurious, and `e27k`'s familiarity direction works
there; M11a scores 14/21.** On 13 Oct (22:36–23:04 UTC) M11a and the 8 constant probes of
`submission/make_probes.py` went up (`submission/board.csv`; `RESULTS.md`, "Main-Track board
probes", from `scripts/board_probes.py`). Every score is a multiple of 1/21, so the hidden set has
21 scored cases. Read as cases:

- **The board is 10 robust, 11 spurious** (always-robust 0.476), against 0.732 robust in
  `train-main-v2`: the floor here is a coin flip, not 0.73.
- **Spurious minus robust per cell**: Qwen 0, Skywork +1, Olmo 0, DeepSeek +1, gpt-oss low +1,
  medium −1, high −1. They add up to 11 − 10, so every case is in one of the 7 cells; only the cell
  sizes' parity is known (Qwen and Olmo even, possibly empty; the other five odd).
- **The best constant per cell scores 13/21. M11a scores 14/21**: on the small models `e27k`'s
  familiar-half-robust split is 4 cases above all-robust and 2 above the best constants. So on the
  board familiarity carries signal in `e27k`'s direction, the opposite of LF-22's lead on the
  official rows: the same split the small track found between its official rows and its hidden set
  (its Findings 58 and 60). The Main board's small-model cases are also not the small track's 14:
  if they were, `e27k`'s 12/14 there would force gpt-oss's cells to lean +3 spurious, not −1.
- **The public board shows each team's best upload**, not the latest (feed, 14 Oct 10:02 UTC: our
  entry 0.67, rank 17 of 68, tied with ranks 12–18; #1 and #2 at 0.90).

Board accuracy is a sum over cells, so a cell's change adds exactly: **K1 = M11a with gpt-oss `low`
answered spurious is predicted at 15/21** (`submission/make_k.py`). The K2–K7 probes measure, per
small model, the robust count and the ranking direction. 20/21 allows one error in all. With
gpt-oss on constants that is possible only if each gpt-oss cell holds one case (the fewest the
probes allow, and then the constants make no error), leaving the small models at most one error
between them. Every larger gpt-oss cell forces an error onto its constant.

**LF-25. No K setting beats K1, and the familiarity direction is confirmed for Qwen and Skywork:
the board's remaining gains are not in counts.** The K-series went up on 14 Oct 10:12–10:13 UTC
(`submission/board.csv`; `RESULTS.md`, "Main-Track board probes"). K1 itself failed on Codabench
(status Failed, no score) and K2 was still running. K1's code is the same as K2–K7's, which ran,
and the harness turns an exception inside `are_robust` into invalid predictions, not a failed run,
so the failure is the run dying (most likely 7 uploads at once competing for the shared GPUs). Read
against K1's predicted 15/21:

- reversing Qwen's or Skywork's ranking costs **2 cases each**: on the board, familiar = robust
  holds for both, so the small track's direction (and LF-24's) is not one model's accident;
- reversing Olmo's or DeepSeek's changes nothing, and DeepSeek with one fewer robust loses 1;
- the best upload is 15/21 = 0.714 (K6, K7), which equals K1's prediction.

The board-derived count (K3) lost a case, as a count tuned to 21 cases may. What would generalise
instead is a better ranking, not a better count: per LF-12 the label is the problem's, so the
next lever is a problem-level familiarity score shared across models, which gpt-oss's cells,
answered by constants today, need most.

**What the harness does** (getting-started `main`, `components/ingestion_program/ingestion.py`,
read 14 Oct): it groups cases into one `are_robust` call per (model_id, effort), in the order each
key first appears in the hidden input file; it imports the solution once, so module-level state
persists across calls; it enforces no timeout of its own; it never reads labels, so whether a
batch also holds unscored problems is a property of the data, not of the harness.

**LF-26. Additivity holds (K1 = 15/21 measured), and our labels will be thin: G-M3 can use at most
11 problems.** K1, re-uploaded alone on 14 Oct 15:04 UTC, scored 0.71 = 15/21, exactly the
prediction of M11a's 14 plus gpt-oss `low`'s +1: board scores are sums over cells, so every
single-setting upload reads as a clean gain. Response 3 (partial, 14 Oct) bounds what our labels
can do (`RESULTS.md`, "Response 3"):

- A problem's LLM-written rewrites are checked only if the panel solves the original. It solves
  **28 of 36 calibration and 100 of 141 recent** problems; the rest can reach only the `typos`
  family, and a label needs 3 families.
- **Of the 16 published-key problems G-M3 is scored on, the panel solves 11.** Only their pairs
  with base accuracy 8/8 are gated, so G-M3 will rest on a few dozen rows at most, and its CI may
  straddle 0 for lack of rows rather than for disagreement. That outcome is to be reported as
  "underpowered", not as "our labels disagree".
- The recent split's checks need 12–17 days of one node by the friend's measured rates; they run
  in 6 chunks of 23–24 problems on the H200 node (allocation ends 19 Oct) and an A100 node, so
  expect a few chunks of recent labels by 25 Oct, not all 100 solvable problems.

So the board stays the main guide until the freeze, and the generalisation rule's label check
(`PLAN.md` §6) will run on the calibration labels plus whatever recent chunks are accepted.

**LF-27. Every gpt-oss cell holds 3+ problems, so its constant is where most of K1's errors sit;
the mean NLL stays the small models' statistic.** Uploads of 15 Oct 07:25–07:37 UTC
(`submission/board.csv`), read as gains over K1 = 15:

- **K8, K9, K10 (one gpt-oss effort's constant flipped only for a batch of ≥ 3): −1 each.** So
  each gpt-oss batch holds at least 3 problems. Each gpt-oss cell's spurious-minus-robust is ±1
  (LF-24), so if its batch is all scored, a cell of 3 holds a 2–1 split and its constant gets one
  case wrong; a cell of 5, two. **At least 3 of K1's 6 errors are then in gpt-oss's cells**, and at
  most 3 in the small models'. If a batch also holds unscored problems, the bound loosens.
- **K12 (token-NLL maximum) and K13 (spread): −2 each.** The mean (e27k's) ranks better; K11 (90th
  percentile) had not scored yet.

So the next gain is a ranking for gpt-oss. `submission/make_k.py` K14 reads whether the
evaluation image could keep gpt-oss in MXFP4 (the `kernels` package; the MXFP4 kernels in the
cache), which decides whether gpt-oss's own familiarity is usable (LF-21). K15–K17 rank gpt-oss's
cells by Qwen's, Skywork's or both models' familiarity (LF-12: the label is the problem's), and
K18 ranks Olmo's and DeepSeek's by Qwen's. K15–K18 load a model other than the batch's
`model_id` from the worker cache; whether the final submission may do so is the organizers'
question 2 (`PLAN.md` §7).

**LF-28. G-M1's machine part fails on all four LLM families, and its pre-registered consequence
would leave no labels at all.**
- **Survival** (confirmed / verified, the committed `g_m1.csv` over calibration and recent chunks
  1–4, with hmmt-nov-2025:27 since 23 Oct): rephrase 0.882, distract 0.821, rename 0.773, domain
  0.741 (21 Oct, without it: 0.885, 0.819, 0.777, 0.743). The bar of 0.90 was written on 10 Oct,
  before any check ran.
- **What the rule does.** `PLAN.md` drops a family below the bar from M2's labels. Dropping all four
  leaves only typos, and a label needs 3 families, so no pair could be labelled. Instruction 3 left
  the decision to the team, and nothing was dropped: Response 4's labels use all five families.
- **Much of the shortfall looks like the panel, not the rewrites.** On calibration, 112 verified
  candidates were not confirmed (Response 3 §6.4–6.5):
  - in 75 of them, no panel model's modal answer is a different integer: every miss is "no answer"
    or a tie;
  - 44 fail only because panel-qwen's modal answer is "no answer" or a tie, while panel-deepseek's
    and panel-glm's equal the key;
  - 91 of panel-qwen's 95 unanswered samples on those 44 have no `\boxed{}` at all.
- **Domain is the weakest family**, under 0.90 on every split.
- **The human half of the gate** (≥ 45 of 50 variants in `response_3/human_check.md`) has not been
  read.

The team decides among three options:
1. apply the rule, which leaves no labels, so M11a ships;
2. keep the families and report the miss;
3. pre-register a grader change for panel-qwen's format, then score survival again.

**LF-29. G-M3 fails all three conditions, on few rows, and our labels lean spurious.**
`scripts/m3_gate.py` on Response 4's `labels.parquet` (`RESULTS.md`, "Gate G-M3"; run 17 Oct and
again on 24 Oct on the final labels of 23 Oct, unchanged because G-M3 reads only calibration rows):

- **The gated population is 24 rows on 10 templates** (published key, base = 1, ≥ 3 families).
  LOTO kappa is **0.200** against a bar of 0.4, its template-bootstrap CI is [0.000, 1.000], and
  the `max_drop` Spearman is 0.224, CI [−0.128, 0.619], over 25 rows. Conditions 2 and 3 fail for
  lack of rows, as LF-26 predicted. Condition 1 fails on its point value.
- **The disagreement has one direction.** With the organizers' cuts (also the fitted pair), all 16
  of our robust labels are officially robust. Of our 8 spurious labels, 6 are officially robust and
  2 spurious. The gated rows hold only 2 officially spurious rows, so kappa moves a lot with each
  one.
- **The pre-registered consequence** (`PLAN.md` §5) is "stop using our labels; ship M11a, write
  the negative result". Whether the G-M1 failure explains the spurious lean, and what to do about
  either gate, is the team's decision. It must not be made by trying families or cuts against the
  official labels (leakage guard).

**LF-30. Our labels cover 96 problems, and on them robustness is mostly not a property of the
problem.**
- **Coverage.** Response 4 (updated 23 Oct) labels 507 (problem, cell) pairs, 370 robust and 137
  spurious, over 96 problems: 28 calibration and 68 recent. Of the 127 problems with label rows in
  the five finished groups, those 96 get at least one label. Recent chunks 5–6 (47 problems) have no
  accept (deferred 19 Oct; a re-run on 23 Oct was stopped before any), so the 177 of LF-23 became 96.
- **Agreement across cells.** Every one of the 96 is labelled by at least two cells, but only 37
  get the same label from all of them (32 all robust, 5 all spurious).
  - Agreement per pair of cells runs 0.625–0.849. Only two pairs are above 0.8:
    gptoss-120b-high vs qwen35-4b (0.849) and gptoss-120b-high vs gptoss-120b-medium (0.817).
  - LF-12's per-problem oracle (each problem's majority label, own cell included) scores 0.826
    here, against 0.986 on the official labels.
  - Taken from a problem's other cells only, the majority scores 0.757, against 0.730 for
    always-robust.
- **For G-M4.** On these labels, G-M4's bar (cross-model agreement, CI lower bound > 0.8) cannot
  pass as written.
- **Two readings remain.**
  - Our labels may be noisier than the official ones: with 8 base samples and at most 16 per family,
    many `max_drop` values sit near the 0.10 and 0.25 cuts.
  - Or LF-12's 11 of 11 was a small-sample accident.

  G-M3 (LF-29) leans to the first: on its 24 gated pairs, all 16 of our robust labels match the
  official ones and 6 of our 8 spurious labels do not. At 24 rows that is a lean, not a proof.

Tables: `RESULTS.md`, "Our labels across cells".

**LF-31. No ranking the K-series ships or proposes passes the generalisation rule's label check.**
`scripts/generalisation_check.py` scores eight settings on Response 4's labels (`RESULTS.md`,
"Generalisation check on our labels", 24 Oct). The settings, the split and the bootstrap were
written before any AUC was computed.

- **On `recent`, all eight fail.** No 95% CI lower bound is above 0.5, and none is above 0.41.
  - Point AUCs run from 0.374 (K18) to 0.545 (K19).
  - K1, what ships, scores 0.463 [0.351, 0.575] over 203 pairs on the four small models.
  - The best gpt-oss rankings are K19 (own NLL) at 0.545 [0.407, 0.682] and K15 (Qwen's NLL) at
    0.523 [0.382, 0.663].
- **On calibration, the small-model familiarity rankings of gpt-oss run reversed**, as LF-22 found
  on the official rows: K15 0.299, K16 0.339, K17 0.332, and the consensus 0.397. K19 alone is
  above 0.5 (0.551).
- **Per cell on `recent`, the direction splits along the board's lines.**
  - Familiar = robust holds weakly for Qwen (K1 0.563), where the board supports it (LF-25).
  - It runs reversed for Olmo (0.375) and DeepSeek (0.429), whose direction the board leaves open.
  - For gpt-oss, K15 gives high 0.614 and medium 0.599 but low 0.375. Low is the cell the board
    already answers spurious (LF-24).
- **What it licenses: nothing beyond K1.**
  - If the team accepts G-M3's consequence (stop using our labels), the rule falls back to its
    pre-label clause: only settings the board supports in at least two cases ship. That clause
    keeps K1.
  - If the team keeps the labels, the rule as written fails every setting, K1 included. Then
    nothing licensed by labels exists, and the board's 15/21 is the only evidence that tells
    settings apart.
  - Either way, a fail on labels that fail G-M3 and agree across cells as little as LF-30 shows
    can be label noise as much as absent signal. Reversing Olmo's and DeepSeek's direction because
    of these numbers would be a post-hoc choice, and it would still fail (K18 reversed:
    lower bound 1 − 0.508 = 0.492).

**LF-32. The 23 scores allow 12 board layouts, and in all of them gpt-oss's cells hold 3–5 of
K1's 6 errors.** `scripts/board_probes.py` `layouts()` (`RESULTS.md`, "Main-Track board probes",
26 Oct) lists every (cases, K1 errors) per cell that every score allows, if each batch is fully
scored and no cell holds more than 9 cases. The constraints are the per-cell d, K3–K7 as gains
over K1, K8–K10's sizes of at least 3, 21 cases and K1's 15.

- **gpt-oss holds 9–13 of the 21 cases and 3–5 of the 6 errors.** 9 of the 12 layouts put 4 or 5
  errors there.
- **DeepSeek errs in every layout**: 1 error in a cell of 3, or 3 in a cell of 7. In the cell of 3,
  the one robust case is DeepSeek's second most familiar, which K1 calls robust together with the
  first; K3's −1 and K7's 0 force that.
- **Qwen and Skywork are each error-free in 11 of 12 layouts** (both in 10). Olmo has 0 cases in
  9 layouts, and 2 cases with 1 error in the other 3. K1 calls Olmo's cell all spurious, so K6's 0
  says nothing about its ranking; K2 (never scored) is the only probe of it.
- **The cap on a gain.** A gpt-oss cell of n cases, ranked well, gains at most (n − 1)/2. The small
  models hold only 1–3 of K1's errors, so most of the +4 that the bar (19/21) needs has to come
  from gpt-oss.

So `submission/make_k.py` adds K20–K25, which rank one gpt-oss effort each by Qwen's or Skywork's
familiarity. Each reads one cell's gain exactly, as K8–K10 read one cell's size. K15 = K20 + K21 +
K22 and K16 = K23 + K24 + K25 by additivity (LF-26), so neither needs an upload. (Withdrawn the
next day: LF-33.)

**LF-33. Since 15 Oct the harness scores one case per call, so every within-batch ranking is now
a constant; K14–K17 were read just before the change.** Codabench's submissions page and our
uploads' logs, read 27 Oct (`submission/board.csv`, now with a `harness` column;
`submission/logs/`; `RESULTS.md`, "Main-Track board probes"):

- **Five uploads of 15 Oct had never been logged.**
  - K14 scored 14 (−1). So the `kernels` package is installed and the MXFP4 kernels are not
    cached; the image's tag now ends in `kernels0.15.2`.
  - K15, K16 and K17 scored 15 each, a gain of 0. Their logs show the scorer loaded once per
    gpt-oss effort and no fallback, so the 0s are real.
  - K6 again, at 19:51 UTC, scored 12. It scored 15 on 14 Oct.
- **The harness changed between 16:01 and 19:51 UTC on 15 Oct.**
  - Every upload up to K17 loaded each model once per batch.
  - The K6 rerun's ingestion log lists 21 calls of one case each ("case 1/21 … ok in 7s"), with one
    model load per small-model case.
  - The small track found the same on 21 Oct (its Finding 79).
- **What K1 becomes per case.** With one problem per call, K1 answers each small model with a
  constant (Qwen and DeepSeek robust, Skywork and Olmo spurious) and keeps gpt-oss's constants.
  From the cells' d and the log's cell sizes that predicts 12/21, and K6 measured 12. The log's
  sizes (Qwen 2, Skywork 3, Olmo 2, DeepSeek 3, gpt-oss low 5, medium 3, high 3) are one of LF-32's
  12 layouts.
- **Consequences.**
  - The board keeps our batch-era 15/21. Every K-series ZIP, K20–K25 included, now scores K1's
    12 (K14 scores 11), so the 26 Oct queue was not uploaded.
  - Per case, the best constant per cell gives 13. A per-problem cutoff on the same NLL can reach
    at most 15–16 on this board, given the batch-era scores. So the familiarity family can raise
    our board score by one case at most.
  - The prize ZIP will be scored per case too, if the private run uses this harness (nothing says
    otherwise). A within-batch ZIP then ships as constants. The Main-Track ZIP needs a per-problem
    rule, as the small track's E61, E63 and E64 have.

**LF-34. E63-main scores 13/21 per case, one case above K1's constants, and the board now lists only
per-case runs, which puts us 19th.**

- **The build.** `submission/make_e63_main.py` takes the small track's E63 `solution.py` (commit
  `130ad5b`, vendored under `vendor/small_track/dist/`) unchanged and adds K1's per-effort gpt-oss
  constants. Each small model's mean token NLL over the bare problem is compared with a cutoff taken
  from the organizers' 36 problems; Qwen stays on its constant `True` (small-track Finding 87). The
  CPU checks pass and the ZIP has no `small.txt`.
- **The upload.** One upload, on 26 Oct at 18:41 UTC, to the Main task (36237) only: submission
  1010405 (`submission/board.csv`, `submission/logs/`).
- **The score: 0.62 = 13/21, coverage 1.0, 0 invalid.**
  - The log shows Qwen and gpt-oss answering in 0 s, as constants. Skywork, Olmo and DeepSeek
    loaded once per case with no fallback. The run took 47.5 s in all.
  - The 21 case ids are the K6 rerun's.
- **Read against the rule fixed before the upload.** 13 is above K1 per case (12) and equal to the
  best constants (13). It is below the cutoffs' ceiling, which is 14–15 with Qwen on its constant
  (LF-33). Net of each other, the cutoffs gain one case over K1's constants across Skywork, Olmo
  and DeepSeek.
- **The board** (Codabench leaderboard API, phase 30038, read 26 Oct 18:50 UTC, an outside
  reading).
  - The Main leaderboard lists 273 runs with a Main score, all from 15 Oct 16:57 UTC onwards. Our
    batch-era 0.71 is not on it.
  - Our runs on it are E63-main at 0.62 and the K6 rerun at 0.57.
  - 18 of the 75 teams with a Main score are above 0.62. The top is 0.86 (18/21), then 0.81 (two
    teams), 0.76, and five teams at 0.71.
- **So per-problem familiarity cannot reach the top.** Its ceiling here is 14–15, and the board's
  best is 18. Passing 0.71 needs a signal beyond familiarity cutoffs, for gpt-oss above all, whose
  11 cases still answer constants.

**LF-35. E64-main scores 14/21 per case, one above E63-main, which ties us with nine teams for
10th.**

- **The build.** `submission/make_e64_main.py` takes the small track's E64 ZIP (commit `bb89bdd`,
  vendored whole under `vendor/small_track/dist/`). It drops `small.txt`, ships the other members
  byte for byte, and adds K1's per-effort gpt-oss constants to `solution.py`.
  - E64 reads difficulty from the scored model's prompt states: mean-pooled per layer, through
    per-layer ridges fitted to Qwen's log trace length. Easier than the model's cutoff is robust.
  - It covers all four small models, Qwen included.
  - The CPU checks pass: the members, gpt-oss's constants, every cutoff read exactly, the
    fallbacks, and a finite read-out on real mean states.
- **The upload.** One upload, on 26 Oct at 18:49 UTC, to the Main task (36237) only: submission
  1010444. The uploaded file's sha256 matches the build (`44909bd7…`). It queued until 19:02 and
  finished by 19:04 (`submission/board.csv`, `submission/logs/`).
- **The score: 0.67 = 14/21, coverage 1.0, 0 invalid.**
  - The log lists the same 21 case ids as E63-main and the K6 rerun.
  - Each small-model case took 6 s, and stderr shows one model load per case (Qwen 2, Skywork 3,
    Olmo 2, DeepSeek 3), with no fallback. gpt-oss answered in 0 s. The run took 59.9 s in all.
- **Read against the per-case table** (`board_probes.py`). gpt-oss's 11 cases answer the same
  constants in K1, E63-main and E64-main, and those constants score 7. So the small models' 10
  cases score 7 for E64-main, 6 for E63-main and 5 for K1 per case.
  - E64-main is above the best constants (13) and E63-main (13).
  - It is below the 15–16 that LF-33 gives as the familiarity cutoffs' ceiling. E64's rule is
    difficulty, not familiarity, so that ceiling does not bind it; it is only a comparison.
- **The board** (Codabench leaderboard API, phase 30038, read 26 Oct 19:04 UTC, an outside
  reading).
  - 275 Main runs from 75 teams. Our best is 0.67.
  - 9 teams are above us: 0.86, 0.81 (two teams), 0.76, and five at 0.71. Nine more teams tie us
    at 0.67.
- **What is left.** The small models can gain at most 3 more cases, and reaching 0.71 needs one of
  them. With gpt-oss on its constants, a run tops out at 17 = 0.81. The board's 0.86 needs
  gpt-oss's cases too.

**LF-36. E66-main's gate passes by one row. Qwen's E64 difficulty ranks gpt-oss's official rows well
(AUC 0.853), but its decisions only just beat K1's constants.**

- **What it is.** `submission/make_e66_main.py` builds E64-main with one change: gpt-oss's cases load
  Qwen and read the problem's difficulty with E64's Qwen ridges (LF-12).
  - The cutoff per effort is the board's robust share in that cell (low 2/5, medium and high 2/3),
    taken as a quantile of the 36 `train-main-v2` problems' predicted difficulty.
  - K1's per-effort constants are the fallback.
  - It was pre-registered in `protocols/E66_MAIN_PROTOCOL.md` (commit `dbfbc1f`) before any
    cutoff or score was computed.
- **P1 passes.** The vendored E64 table reproduces the cutoffs E64's ZIP ships, within the 1e-5
  tolerance for every model, with all 36 problems keyed.
- **The gate** (`scripts/e66_gate.py`, RESULTS.md; the 37 labelled gpt-oss rows of
  `train-main-v2` at `23791d9b`):
  - G1: AUC 0.853, template-bootstrap CI [0.663, 0.980]. Pass.
  - G2: E66 right on 26, K1's constants on 25, always robust on 28. Pass, exactly at the bar.
  - Per effort: low 6 of 7 (K1 2), medium 11 of 15 (K1 10), high 9 of 15 (K1 13). The high cutoff
    calls a third of the problems spurious, but 13 of the 15 official high rows are robust.
  - R3: on the 19 rows whose problem has no labelled small-model row, which E64's D2 never read,
    the AUC is 0.648, and E66 is right on 8 against K1's 11.
- **Reading.** The ranking carries over to gpt-oss, which is the evidence the gate asked for.
  - The decisions' gain is one row, and it rests on rows D2 partly saw. On the unseen rows the
    constants do better.
  - The weak part is the per-effort cutoffs, set from the board's 3–5 cases per cell, above all at
    high.
  - By the protocol, nothing changes after the read.
- **The build.** `dist/solution-e66-main.zip`, 5,191,512 B, sha256 `4ac82cbf…`. C1 passes:
  - no `small.txt`, and every other member is E64-main's byte for byte;
  - gpt-oss loads only Qwen and splits exactly at each cutoff;
  - the fallbacks give K1's constants, and the small models are unchanged.
- **What decides it.** It is not uploaded yet. One board read decides: at least 14/21 keeps it
  as the Main ID, by the protocol. An organizer "no" to loading a model other than the one scored
  vetoes it (`PLAN.md` §7, item 5).

**LF-37. E66-main scores 14/21, the same as E64-main. On the board it changes only two gpt-oss
low cases, and they cancel. By its protocol, it becomes the Main prize ID.**

- **The uploads** (`submission/board.csv`, `submission/logs/`; outside readings from Codabench):
  - **1010992** (26 Oct 21:40 UTC): prediction finished cleanly (21 cases, 0 invalid, 0
    timeouts, 124.8 s), but scoring never started. At 27 Oct 12:48 UTC it was still "Running"
    after 15 hours, with no scoring logs and no leaderboard entry. It is logged as stuck, with no
    score.
  - **1013026** (27 Oct 12:43 UTC): the same ZIP. Codabench's copy of both uploads has sha256
    `4ac82cbf…`, the build's. It scored **0.67 = 14/21**, with 0 invalid and 122.2 s of ingestion.
    The score was on the leaderboard by 12:47 UTC, although the status still read "Running" at
    12:53, and that is the status `board.csv` records.
  - Every gpt-oss case loaded Qwen's weights, and no case fell back to K1's constants.
- **What changed on the board.** Both runs' predictions are identical, and they differ from
  E64-main's (1010444) on exactly two cases. Both are gpt-oss low, `case-d076…` and `case-86b4…`,
  and E66 calls them robust where K1's constant says spurious.
  - The score is unchanged, so exactly one of the two is robust. Low stays at 3 of 5.
  - At medium and high, Qwen's difficulty is under the cutoff for all six board cases, so E66
    calls each one robust, as K1's constants do.
  - gpt-oss stays at K1's 7 of 11. On this board, E66 acts only at low, and it breaks even there.
- **Reading.** The gate's one-row margin (LF-36) carried over as no gain at all. Broadcasting
  Qwen's difficulty to gpt-oss neither helps nor hurts on the 11 board cases. The board's 0.86
  still needs gpt-oss cases that neither the constants nor E66 get right.
- **The ship rule** (`protocols/E66_MAIN_PROTOCOL.md` §3): at least 14/21 makes E66-main
  (**1013026**) the Main prize ID. Two things for the team's pick (`PLAN.md` §7, item 2):
  - the board breaks ties by runtime (`COMPETITION.md` §3), and 1010444's ingestion took 59.9 s
    against 122.2 s;
  - the organizers have not answered the loading question that would veto E66.
- **The board** (27 Oct 12:49 UTC, `get_leaderboard`, best accuracy per Codabench user on the
  Main task): 86 users. The top is 0.86, then three users at 0.81 and one at 0.76. Twelve users
  are above our 0.67, and ten more tie with it.

**LF-38. The White-Box ablation, official rows and the measured board arms: E64's read-out beats
both the cell constants and a text-length surrogate on the small-model rows. E66's gpt-oss read-out
beats neither.**

- **The design** (`protocols/WHITEBOX_ABLATION_PROTOCOL.md`, commit `511dc40`, frozen before any
  length was computed). There is one rule: robust iff the signal is at or below its cell's quantile
  over the 36 `train-main-v2` problems. Only the signal changes between arms:
  - WB is E64's hidden-state read-out, as shipped;
  - NONE is the cell constants, the rule's fallback;
  - TEXT is the problem's length in characters, with no model loaded.
- **The board** (`scripts/whitebox_ablation.py`, RESULTS.md; outside readings):
  - NONE is 991062, whose predictions equal the fallback on all 21 cases: 12/21.
  - E64-main's read-out changes two cases against NONE (one Skywork, one Olmo), and both changes
    are right: 14.
  - E66-main also changes two gpt-oss low cases, which cancel: 14.
  - TEXT needs two uploads, both built and checked (`dist/ablation/`, C1 passes).
- **The official rows** (71 labelled rows at `23791d9b`; template-bootstrap 95% CIs):
  - **Small-model rows** (34, 24 robust): NONE 18, WB 28, TEXT 24.
    - WB − NONE is +0.294 [+0.062, +0.519], and WB − TEXT is +0.118 [+0.024, +0.259].
    - AUC: WB 0.883 [0.706, 1.000], TEXT 0.529 [0.216, 0.944]. Length carries no ranking here.
    - Caveat: these rows are the small track's D2, read when it chose E64.
  - **gpt-oss rows** (37, 28 robust): NONE 25, WB 26, TEXT 27.
    - WB − NONE is +0.027 [−0.205, +0.231], and WB − TEXT is −0.027 [−0.194, +0.118].
    - AUC: WB 0.853, TEXT 0.762 [0.553, 0.918]. Length ranks gpt-oss's rows almost as well.
  - **All 71 rows:**
    - E64-main: NONE 43, WB 53, TEXT 49. WB − NONE is +0.141 [+0.033, +0.258], and WB − TEXT is
      +0.056 [+0.013, +0.121].
    - E66-main: NONE 43, WB 54, TEXT 51. WB − NONE is +0.155 [−0.014, +0.312], and WB − TEXT is
      +0.042 [−0.048, +0.149].
- **Reading.**
  - The award's ablation holds for E64-main's component: on the small-model rows it beats both the
    constants and length, with CIs above zero, and it gains two cases on the board.
  - E66-main's extra component, Qwen's read-out for gpt-oss, gains nothing measurable: 0 on the
    board, +1 row over the constants and −1 against length.
  - The report can claim the first, with the D2 caveat, and has to report the second as a null.
- **For the ID pick** (`PLAN.md` §7, item 2): this is a third point beside runtime and the veto.
  1010444 carries the whole measured white-box effect, and 1013026 adds only an unmeasured part.
  The pre-registered rule still names 1013026, and the team decides.

**LF-39. The White-Box ablation's board text arm: length scores 12 for E64-main and 9 for E66-main,
against 14 for both with the read-out. On the board, the hidden-state read-out beats both
ablations for both IDs.**

- **The uploads** (Main task; outside readings from Codabench, `submission/board.csv`,
  `submission/logs/`). The bytes match the builds:
  - **1013902**, `ablation-e64-main-text.zip`, sha256 `e2fa1f51…`: 0.57 = **12/21**. Ingestion
    took 1.9 s, with no model loaded.
  - **1013913**, `ablation-e66-main-text.zip`, sha256 `559cb492…`: 0.43 = **9/21**, in 2.4 s.
- **How they got there:**
  - 1013643 was `dist/solution-e64-main.zip` picked by mistake. It is E64-main again: 14/21, the
    same 21 predictions as 1010444, in 59.0 s.
  - 1013794, the first `ablation-e64-main-text.zip`, stored its file, but Codabench's submit call
    returned 500. It stays at "Submitting" with no task, like 989276.
  - The E66 text ZIP went to both tasks: parent 1013912, Main child 1013913, and Small child
    1013914. The form's Small box showed unticked, but the form had kept the task. 1013914 scored
    0.00 with 14 invalid predictions on the Small task (a Main ZIP there), and it is the small
    track's to note.
- **Against NONE** (991062, 12), per cell (`scripts/whitebox_ablation.py`, RESULTS.md):
  - TEXT-E64 changes two Olmo cases, and they cancel: 12.
  - TEXT-E66 also changes five gpt-oss cases: three low to robust, one medium and one high to
    spurious. Net −3: 9.
- **The ablation on the board**, by ID:

  | ID | with the read-out (WB) | cell constants (NONE) | text length (TEXT) |
  | --- | --- | --- | --- |
  | E64-main | 14 | 12 | 12 |
  | E66-main | 14 | 12 | 9 |

  - On the board, E64-main's read-out is worth +2 over both ablations, all from the small models.
  - E66-main's gpt-oss read-out is worth 0 over the constants and +3 over length.
- **Reading, with LF-38.**
  - The small-model component beats both ablations on the board and on the official rows. That is
    the White-Box claim the report can make, with D2's caveat for the official rows.
  - For gpt-oss, the read-out ties the constants everywhere. Against length it wins on the board
    (+3) and loses one row on the official rows. Each population is small (11 board cases, 37
    rows), so the report calls this a null.

**LF-40. K14–K18, uploaded again per case, score what LF-33 predicted: K14 11, K15–K18 12 each.
K14 reads the same image as on 15 Oct.**

- **The uploads** (Main task, 27 Oct 20:05–20:06 UTC; scores from Codabench's submissions page,
  read 29 Oct, an outside reading; `submission/board.csv`): 1014016 K14 0.52 = **11/21**; 1014018
  K15, 1014019 K16, 1014022 K17 and 1014026 K18, each 0.57 = **12/21**. K18 had never been scored.
  Their ingestion logs are not saved: the browser that read them was not signed in to Codabench.
- **Read against LF-33.** One problem per call turns every within-batch rank into a constant.
  - K15–K17 answer gpt-oss low with (1 − 1)//2 = 0 robust and medium and high with (1 + 1)//2 = 1,
    which are K1's constants. K18 ranks one Olmo or DeepSeek problem by Qwen's NLL and keeps K1's
    counts, which are K1's constants too. Each equals K1 per case (991062): 12.
  - K14 flips gpt-oss low to robust when `kernels` imports, and medium and high when the MXFP4
    kernels are cached. Per case, each flip costs one (low: 5 cases, 2 robust; medium and high:
    3 cases, 2 robust). 11 = `kernels` installed, MXFP4 kernels not cached, as the batch-era 14 read
    (LF-33). gpt-oss still cannot run its own forward pass in MXFP4 offline (LF-21).
- **Consequence.** Nothing that ships changes. The per-case best stays 14/21 (E64-main, E66-main;
  LF-35, LF-37), and the K-series is closed.

**LF-41. The team names E64-main (1010444) the Main prize ID, overriding E66's pre-registered
rule.**

- **The decision** (1 Nov, `protocols/E66_MAIN_PROTOCOL.md` §8). §3 of that protocol named 1013026
  after its 14/21 (LF-37). E64-main also scores 14/21, so no board number separates them. The team
  overrode the rule on four points:
  - ties rank by runtime (`COMPETITION.md` §3), and ingestion took 59.9 s against 122.2 s;
  - E66-main's gpt-oss read-out adds nothing measurable: 0 cases on the board and 1 row of 37 on
    the official rows (LF-37, LF-38);
  - E64-main loads only the model it scores and never loads gpt-oss, so an organizer "no" to
    loading another model cannot reach it;
  - Codabench shows 1013026 as "Cancelled" (it keeps its 0.67), and 1010444 and its identical
    re-run 1013643 as "Finished".
- **What it is not.** It is a decision, not a measurement, and it was made after those reads. The
  gate (LF-36), the board read (LF-37) and the ablation (LF-38, LF-39) stand.
- **For the report.** It names 1010444, says the rule was overridden, and reports E66-main's
  gpt-oss part as a null. In `PLAN.md` §7, item 5, only the two-ID question still bears on the
  pick.

**LF-42. Before the close, the board's top is 1.00 and 21 users are above our 0.67. The organizers say
the final score is the best of two nominations.**

- **The board** (Codabench leaderboard API, phase 30038, both pages, read 1 Nov 11:30-11:31 UTC, an
  outside reading; best accuracy per user on the Main task): 1.00, 0.90, 0.86 (two users), 0.81
  (four), 0.76 and 0.71 (twelve). That is 21 users above our 0.67, and 14 more tie with it. On
  27 Oct the top was 0.86 and 12 users were above us (LF-37).
- **`getting-started` issue #6** (organizers, read 1 Nov 11:33 UTC):
  - the final score is the best of the 2 nominations;
  - the private set has 30-50 questions;
  - 160 s is enforced on each call, and a call over it is scored wrong. E64-main's small-model cases
    took about 6 s on the board (LF-35).
- **Still open.** They do not say whether the 2 nominations span both tracks (`PLAN.md` §7, item 5).
  The form takes one or two IDs from either track, so 1010444 needs one of the two slots
  (`REPORT_MAIN_TRACK.md`).
- **The close moved.** The small track re-read the phase's `end` on 1 Nov as 2 Nov, 12:00 UTC (its Finding 96). On
  31 Oct it read 1 Nov, 11:55 UTC, which commit `d83ef1e` recorded here. Nothing is left to upload.
