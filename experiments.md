# Experiment log — Main Track

One line per experiment, then the detail for each finished one. Numbers come from `RESULTS.md`
(regenerate with `scripts/write_results.py`); interpretation lives in `PROGRESS.md`.

Last updated: 17 October 2026. **Instructions 3 and 4 are running** on the friend's GPUs
(§2); Responses 1, 2, 5 and 6 are in, 3 and 4 partial (calibration done). **G-M1 and G-M3 both
fail on calibration** (M1, M3 rows). **On the Main-Track board at 0.71 (15/21)**. GPU work runs from `Instructions_for_experiments/` and
comes back in `Response_for_experiments/`; Kaggle is retired.

---

## 1. Summary

### Done: the T4-fleet era (25–26 Sep)

| ID | Question | Compute | Status | Outcome |
| --- | --- | --- | --- | --- |
| L0 | What does Kaggle's `NvidiaH100` shape actually allocate, and do the gpt-oss-120b weights mount? | 4 short kernels | Done | **T4x2 on 4 of 4** accounts, internet on, weights mount. gpt-oss-120b cannot run on the fleet (LF-3) |
| L1 smoke | Does the Ollama panel work end to end at all three efforts? | 2 kernels, 0.5 h | Done | Yes, after a warm-load fix. Also measured 90–97 tok/s on T4x2 (LF-4, LF-6) |
| L1 | Proxy panel: sample 46 originals (k=4) and 453 official variants (k=1) with everything that fits T4x2 | 12 kernels, ~120 GPU-h | **Done and read** | **One cell of eight is complete.** `gpt-oss:20b` at `low` finished 637/637; the rest are 11–64%, truncated 43–97% at a 16k context (LF-11) |
| L1-a | Grade the panel against ground truth | CPU | **Abandoned** | The 10 reference problems have no answers in the repo, and the only key available is model-derived. The panel answered nothing it was built to answer (LF-14) |
| L2 | Label-free gpt-oss signal at test time | — | Superseded | Folded into the M-programme (M7, M8) |
| L3 | First Main-Track ZIP | CPU | **Renamed M11a** (built 27 Sep, not uploaded) | See M11a below |
| L4 | Direct gpt-oss-120b runs | H100 | Superseded | M0 does this on provisioned hardware instead of waiting on Kaggle |

### Done: zero-GPU analysis of the official labels (27 Sep)

| ID | Question | Compute | Status | Outcome |
| --- | --- | --- | --- | --- |
| L5 | Is a label a property of the (model, problem) pair, or of the problem? | CPU, seconds | Done | **Of the problem.** All 11 problems labelled for ≥2 models agree, gpt-oss-120b included; a per-problem oracle scores 0.986 against 0.732 for always-robust (LF-12) |
| L6 | Does `reasoning_effort` change the label? | CPU | Done | Almost never: 2 flips in 22 comparisons, both at `low`; high vs medium agree 10/10 (LF-13) |

### The M programme (`PLAN.md` §4), as instructions

| ID | Question | Runs as | Volume | Status | Outcome / gate |
| --- | --- | --- | --- | --- | --- |
| M0 | Do the models answer usably at the chosen settings? | Instruction 1 | 520 completions | **Done** (Response 1, final) | **G-M0 passed**: gpt-oss at 65,536; the four small models at their ceilings (LF-19) |
| M2 base | Base accuracy: 672 problems × 7 cells × 8 samples | Instruction 2 | 37,632 completions | **Done** (Response 2) | 37,632 / 37,632, 0 errors; accuracy 0.70 (gpt-oss low) to 0.90 (gpt-oss high) (LF-20) |
| M1 | Rewrites in the five official families, panel-verified | Instruction 3 | 21,504 + ≤ 161,280 completions | **Running**; Response 3 partial (15 Oct): calibration through Step D (`accept-cal` 15 Oct 11:10 MDT); recent checked in 6 chunks, chunk 1 under way; pool deferred | **G-M1 machine part: all four LLM families below the 0.90 bar** on calibration: rephrase 0.870, rename 0.815, distract 0.779, domain 0.658. 44 of the 112 unconfirmed candidates fail only because panel-qwen ends without `\boxed{}` (grader fact, not regraded). Nothing dropped yet; the pre-registered consequence (drop the family) is the team's call. Human part: `response_3/human_check.md`, 50 blank. `RESULTS.md`, "Response 3" |
| M2 variants | Variant-phase sampling and labels | Instruction 4 | calibration + recent only | **Running**; Response 4 partial (15 Oct): calibration complete, 13,024 / 13,024 records, 0 errors; recent typos only; pool skipped (13 Oct) | **148 calibration labels** (97 robust, 51 spurious, 36 in between) on 28 problems with ≥ 3 families, all four LLM families kept. `RESULTS.md`, "Response 4" |
| M3 | **Do our labels agree with the official ones?** | team, on response 4 | CPU | **Run 17 Oct** on `response_4/labels.parquet` (`data/derived/m3_gate.json`) | **G-M3: FAIL** on all three conditions: LOTO kappa 0.200 (bar 0.4), CI [0.000, 1.000]; Spearman 0.224, CI [−0.128, 0.619]. 24 gated rows, 10 templates. All 16 of our robust labels are officially robust, but 6 of our 8 spurious labels are officially robust: our labels lean spurious. `RESULTS.md`, "Gate G-M3" |
| M4, M5 | Problem-level predictor; is effort worth conditioning on? | team, on responses 4, 5 | CPU | After 4 | G-M4 |
| M6, M7 | gpt-oss internals and router; drift under typos | Instruction 5 + team | forward passes | **Features done** (Response 5); analysis after 4 | G-M6, G-M7 |
| M10 | Test-time budget on one evaluation card | Instruction 6 | small | **Done** (Response 6) | **G-M10: small models pass** (worst 68.62 s of 1,800); **gpt-oss undecided**: it does not load on one card in the pinned image (LF-21) |
| T1 | Does familiarity separate the 71 official labels? | team, on Response 5 | CPU, seconds | **Done** (`scripts/familiarity_check.py`) | No for `e27k`'s direction: its median split scores 0.521 against 0.732 always-robust; the consensus score leans the reverse way (LF-22) |
| M11a | Constants ZIP: small-track policy + `True` for gpt-oss-120b | CPU | — | **Uploaded 13 Oct 22:36 UTC** | **0.67 = 14/21**, rank 17 of 68 (LF-24) |
| B1 | What is the hidden board made of? 8 constant probes, one cell flipped each | Codabench | 8 uploads | **Done 13 Oct** | 10 robust / 11 spurious; spurious − robust per cell: Qwen 0, Skywork +1, Olmo 0, DeepSeek +1, gpt-oss low +1, medium −1, high −1; best constants 13/21 (LF-24) |
| K | M11a calibrated by B1: K1 (gpt-oss low spurious, predicted 15/21), K2–K3 robust counts, K4–K7 ranking direction per small model | Codabench | 8 uploads | **Uploaded 14 Oct 10:12 UTC**; K1 failed, re-uploaded alone at 15:04 UTC: **15/21 as predicted** (LF-26); K2 not yet scored | Against K1's 15: K3 −1, K4 (Qwen reversed) −2, K5 (Skywork reversed) −2, K6, K7 0; **best 15/21 = 0.71**; no setting beats K1 (LF-25) |
| K8–K13 | Where are K1's 6 errors? K8–K10: is each gpt-oss cell more than one case (its constant flips only for a batch of ≥ 3)? K11–K13: rank the small models by the 90th percentile, maximum or spread of the token NLL instead of the mean | Codabench | 6 uploads | **Uploaded 15 Oct 07:25–07:37 UTC**; K11 not yet scored | K8–K10 −1 each: every gpt-oss cell holds 3+ problems, ≥ 3 of K1's errors are there; K12, K13 −2: keep the mean (LF-27) |
| K14–K18 | K14: does the image keep gpt-oss in MXFP4 (`kernels` installed; MXFP4 kernels cached)? K15–K17: gpt-oss ranked by Qwen's / Skywork's / both models' familiarity; K18: Olmo and DeepSeek ranked by Qwen's | Codabench | 5 uploads | **Built 15 Oct** (`dist/k/`), awaiting upload | — |
| M11b | The final ZIP: the K settings that pass the generalisation rule (`PLAN.md` §6), tested on the board itself (Instruction 7 dropped 15 Oct) | team, Codabench | — | After the gpt-oss ranking and the calibration labels | G-L3, G-M10 |
| M12 | Technical report | — | — | 15 Nov | — |
| M8, M9 | Sparse features; cross-scale transfer | — | — | **Deferred** (cannot change the submission before 1 Nov) | — |

---

## 2. Running now

As of Responses 3 and 4 (partial, snapshots of 15 Oct 12:02–17:01 MDT; the friend's last commit is
16 Oct), on CHPC:

- **Instruction 3 (rewrite checks).** Calibration is done (`accept-cal`, 15 Oct 11:10). The recent
  split is checked in 6 chunks, each ending in its own `accept-rec<c>`: chunk 1's Qwen checks are
  done, `pv-rec1-deepseek-r` was running on grn030 (258 of 648) and `pv-rec2-qwen` on notch366;
  `pv-rec1-deepseek-h` and `pv-rec1-glm` follow on grn030 before `accept-rec1`. **The pool's
  checks are deferred** (13 Oct). Allocations end: notch366's Ray head 17 Oct 09:25 MDT, grn030
  19 Oct 13:23 MDT.
- **Instruction 4 (variant phase).** Calibration is complete and labelled
  (`response_4/labels.parquet`). Recent has its typo records (12,576 of 12,576); its LLM-family
  records are run speculatively and promoted at each `accept-rec<c>`. **Pool variants are
  skipped** (13 Oct), so labels cover at most **177 problems** (36 calibration + 141 recent).
- **The grading change of 14 Oct** (M3 Amendment 2) added 0 variant requests (Response 4 §3).
- **Decisions waiting on the team:** G-M1 says drop every family below the bar, and all four LLM
  families are below it, which would leave typos only and no label at all. G-M3 fails on the
  labels as returned. Read `human_check.md` (G-M1's human part).

**On the Main-Track board: 0.71 = 15/21** (K6, K7; 14 Oct), up from M11a's 0.67; #1 is 0.90.
K1 failed on Codabench and is to be re-uploaded alone; K2 was still running. Every score goes into
`submission/board.csv`.

**From `main` (14 Oct):** the friend's fleet now runs a *speculative* variant phase (`f9f7307`):
the variant requests of every calibration and recent rewrite that passed the mechanical checks,
before the panel confirms it, so idle GPUs work ahead of the panel. After each accept, records
whose request equals the real one are promoted unchanged; rejected rewrites never reach a label.
Labels should therefore arrive soon after each accept rather than a day later.

---

## 3. Completed experiments

### L0: what `NvidiaH100` allocates (ISHRAQ, Mashrafi, Samin, Nasif, 25 Sep, ~0.1 h each)

Four probe kernels requesting the `NvidiaH100` accelerator. All four got **2× Tesla T4** with
internet enabled and the `danielhanchen/gpt-oss-120b` weights mounted read-only. Pushes that
attached the AIMO3 competition were refused: no fleet account has accepted the AIMO3 rules, and
whether accepting them unlocks an H100 is still untested.

Consequence: gpt-oss-120b (62 GiB in MXFP4) cannot be loaded on the fleet, so L1 used
`gpt-oss:20b` as a proxy — a decision that M0 now reverses.

### L1 smoke: does the panel run? (RSD, 25 Sep, 0.5 h)

The first L1 launch died about two minutes after model load on every kernel: the warm-load
`/api/generate` call omitted `"stream": false`, so Ollama returned NDJSON and `json.loads` raised
"Extra data". One field. Two short smoke kernels then proved the whole path, including effort
levels, before 8-hour sessions were spent again.

The smokes also produced the throughput number that should have changed the plan on the spot:
**90.4 tok/s (gpt-oss:20b) and 96.9 tok/s (qwen3:4b) aggregate over 8 parallel streams**, i.e. about
12 tok/s per stream. `qwen3:4b` hit its 3,072-token cap on every item while still thinking.

### L1: the proxy panel (8 base jobs + 4 reverse helpers, 25–26 Sep, ~120 GPU-h)

Eight (model, effort) cells: `gpt-oss:20b` at low/medium/high, `deepseek-r1:8b`, and Qwen3 at
4B/14B/30B-A3B/32B. Four "`-b`" helpers walked the same work list backwards so an idle account
could meet the forward session instead of duplicating it.

Every kernel reported `COMPLETE`. **Coverage did not follow** (`RESULTS.md`, "L1: panel coverage"):

| cell | completions of 637 | originals with k=4 | truncated |
| --- | --- | --- | --- |
| gpt-oss:20b low | **637 (100%)** | 46 of 46 | 0% |
| gpt-oss:20b medium | 407 (64%) | 46 | 11–53% |
| deepseek-r1:8b | 211 (33%) | 29 | 95–97% |
| gpt-oss:20b high | 173 (27%) | 9 | 43–65% |
| qwen3:4b | 144 (23%) | 0 | 90% |
| qwen3:30b-a3b | 105 (17%) | 0 | 81% |
| qwen3:14b | 82 (13%) | 0 | 61% |
| qwen3:32b | 73 (11%) | 0 | 30% |

Only `low` effort is cheap enough to finish on this hardware: 1,876 generated tokens per reply
against 17,172 at medium and 26,093 at high. See LF-11 for why `summary.json` read as complete.

### L1-a: grading, abandoned (27 Sep)

The panel was built so that per-variant correctness could be compared with the official
`gpt-oss-120b:low` outcomes (gate G-L1a). Grading needs the *true* answer to each problem, because
the official perturbations preserve it. The 36 `train-main-v2` problems ship no answers, and the
10 AIMO-2025 reference problems ship none either. The only key in reach is the small track's E24a
key — 14 problems, derived from unanimous Skywork samples — which is a model's opinion, not ground
truth.

Against that key, original-sample agreement was: qwen3:32b 0.960, gpt-oss medium 0.946, qwen3:14b
0.929, gpt-oss high 0.884, qwen3:30b-a3b 0.786, gpt-oss low 0.768, qwen3:4b 0.571 and
`deepseek-r1:8b` **0.173** — the last one because 97% of its replies were truncated before an
answer appeared, not because it is wrong. The same truncation inflates its self-consistency to
0.976, since two missing answers count as agreeing.

G-L1a and G-L1b are therefore **undecided and retired**. The replacement is the M programme, which
labels problems that come with published answers (`PLAN.md` M2).

### L5 / L6: what the official labels say (local, 27 Sep, seconds)

Zero-GPU analysis of all 82 rows of `train-main-v2`, the highest-value-per-second work in either
track so far. Full numbers in LF-12 and LF-13. The two results:

- **Cross-model:** 11 problems are labelled for two or more models; all 11 agree. Every pairwise
  comparison is 1.000, including `gpt-oss-120b` against each of the four small models (n = 4 to 8).
  A per-problem majority label, scored on every labelled row, reaches **0.986** against the 0.732
  always-robust floor.
- **Cross-effort:** `high` vs `medium` agree on 10 of 10 shared problems; `high` vs `low` and
  `low` vs `medium` each flip once out of 6. Of the 6 problems labelled at all three efforts, 5 are
  unanimous. Both flips involve `low`.

---

### Instruction 1 / M0: setup and smoke test (CHPC, 10–12 Oct; `response_1.md`, final)

Inputs matched the published hashes after LF→CRLF. Ten checkpoints at the pinned revisions on
vLLM 0.30.0. **G-M0 passed**: gpt-oss-120b at 65,536 tokens at all three efforts; qwen35-4b,
skywork-7b, olmo3-7b-think and dsr1-qwen3-8b truncated more than 5% at their defaults and adopted
their ceilings (98,304 / 65,536 / 61,440 / 98,304), where all four truncate ≤ 0.028. The three
panel models got 4 of 4; the generator's 4 replies each held one `<problem>` block. Tables:
`RESULTS.md`, "Response 1".

### Instruction 2 / M2 base: 8 samples of every cell on every original (CHPC, 10–12 Oct; `response_2.md`)

37,632 of 37,632 completions, 0 errors after the retry, truncation ≤ 0.031. Accuracy over the
officially keyed problems: gpt-oss high 0.896, qwen35-4b 0.866, gpt-oss medium 0.831,
dsr1-qwen3-8b 0.826, olmo3-7b-think 0.780, skywork-7b 0.720, gpt-oss low 0.698. 232 gpt-oss
replies boxed an equation (`\boxed{13+85=98}`) and were graded unanswered; the grader now reads
them (M3 Amendment 2, 14 Oct), so these figures move up slightly at the friend's next re-grade.
1,225 kept draws (3.3%) replaced a draw cut at an interruption and lean short. Tables:
`RESULTS.md`, "Response 2".

### Instruction 5: forward-pass features of the five models (CHPC, 10–12 Oct; `response_5.md`)

Every model finished with the expected rows and no NaN. gpt-oss-120b ran in **bf16, not MXFP4**:
the pinned image has no `kernels` package, so transformers dequantized it to 217.6 GiB, and it
loaded only across 8 cards with a `torch.ldexp` device-guard patch (approved deviation).
`next_token_entropy` is about 0 for dsr1-qwen3-8b and gpt-oss (their prompts end before the
reasoning token), so it carries no signal for them. The hidden-state arrays stay on the friend's
machine. Tables: `RESULTS.md`, "Response 5".

### Instruction 6 / M10: budget audit (CHPC, 11 Oct; `response_6.md`)

The four small models load and run every shape in at most 68.62 s, far inside the 1,800 s bound.
**gpt-oss-120b does not load on one 96 GB card in the pinned image** (bf16, 217.6 GiB, OOM), so no
gpt-oss shape could be measured; the README's "fits and loads in about 4 s" does not hold in the
replica. M11a ran end to end through getting-started `de79405`: coverage 1.0, 0 invalid, 0.65 s.
Tables: `RESULTS.md`, "Response 6".

### T1: familiarity against the official labels (local, 14 Oct, seconds)

`scripts/familiarity_check.py` scores Response 5's bare-text NLL against the 71 labelled official
rows (33 problems, 28 templates). `e27k`'s rule, the familiar half robust within each (model,
effort), scores **0.521** against **0.732** for always-robust. The problem-level consensus score
(mean NLL percentile over the five models) has AUC **0.279** in `e27k`'s direction, CI 0.097–0.500
over templates: familiar problems lean spurious here, the reverse of what `e27k` ships. Exploratory
at this n; the recent split's labels test it properly. Tables: `RESULTS.md`, "Familiarity against
the official labels".

### B1: the first Main-Track uploads (Codabench, 13 Oct 22:36–23:04 UTC)

M11a, then 8 constant ZIPs from `submission/make_probes.py`: P0 answers robust everywhere, P1–P7
answer spurious in one (model, effort) cell each. Scores in `submission/board.csv`, read by
`scripts/board_probes.py` (`RESULTS.md`, "Main-Track board probes"):

| Upload | Score | Cases right of 21 |
| --- | --- | --- |
| M11a | 0.67 | 14 |
| P0 all robust | 0.48 | 10 |
| P1 Qwen / P2 Skywork / P3 Olmo / P4 DeepSeek spurious | 0.48 / 0.52 / 0.48 / 0.52 | 10 / 11 / 10 / 11 |
| P5 / P6 / P7 gpt-oss low / medium / high spurious | 0.52 / 0.43 / 0.43 | 11 / 9 / 9 |

21 cases confirmed; 10 robust, 11 spurious; the best constant per cell scores 13/21; `e27k`'s
familiar-half-robust split gains 2 cases over the best constants on the small models; gpt-oss
`low` should answer spurious, which predicts K1 at 15/21. The public board shows each team's best
upload. Interpretation: LF-24.

---

## 4. Failures worth remembering

| What went wrong | Where | The fix |
| --- | --- | --- |
| vLLM answered requests in flight at a server stop with `finish_reason: "abort"`, recorded as completions (559) | Instruction 2, 10 Oct | Relabelled as errors and re-run; the runner refuses any finish reason but `stop`/`length` |
| DeepSeek's `AutoTokenizer` is lossy under transformers 5, and vLLM's detokenizer inherits it | Instruction 1 | Prompts built and completions decoded with the round-trip-checked tokenizer |
| The pinned image has no `kernels`, so gpt-oss-120b dequantizes to 217.6 GiB and OOMs on one card | Instructions 5, 6 | Open: ask the organizers what the evaluation image holds; no shipped method loads gpt-oss until then |
| torch 2.12.1's `ldexp` has no device guard, so every multi-card gpt-oss load crashed | Instruction 5 | A startup hook runs `ldexp` under its input's device (approved deviation, features only) |
| gpt-oss boxes equations, which the small-track grader reads as no answer | Instruction 2 | Grader reads the last side of a single equation chain (M3 Amendment 2) |
| A missing `"stream": false` killed 7 kernels two minutes after model load | L1, first launch | One field, plus a smoke test before every long launch (LF-4) |
| `NvidiaH100` silently gives T4x2 | L0 | Probe the hardware before planning around it (LF-3) |
| A 16k context truncated 43–97% of thinking-model replies | L1 | 32k minimum, 65k at `high` (LF-11) |
| `summary.json` said 637 completions when 82 were written | L1 | Count records, not the work list; `write_results.py` now prints coverage (LF-11) |
| A complete pipeline that could answer nothing, because no answer key existed | L1-a | Choose a population that ships ground-truth answers (LF-14, LF-15) |
| Kernels accepted onto accounts with no GPU | L1 | Exit early on missing `nvidia-smi`; phone-verify the account (LF-5) |
| Pushes refused on accounts shared with another project | L1 | Check `klarge.py accounts` first; five `kagri-*` kernels block an account (LF-8) |

---

## 5. Where this leaves the approach

The T4-fleet era answered one question — *can a quantised proxy on undersized hardware stand in for
gpt-oss-120b?* — with "we never found out, and it cost 120 GPU-hours". The zero-GPU analysis that
followed answered two much better questions in seconds.

The lesson is in the ordering, and `PLAN.md` §4 is built on it: **read the labels before sampling
anything.** With compute now unlimited, the programme spends it on the one thing that has blocked
every lane in both tracks — the 33 labelled problems — and keeps the shipped method inside one
forward pass per pair, because the 3600-second evaluation budget has not changed.
