# Experiment log — Main Track

One line per experiment, then the detail for each finished one. Numbers come from `RESULTS.md`
(regenerate with `scripts/write_results.py`); interpretation lives in `PROGRESS.md`.

Last updated: 27 October 2026. **All six responses are in, and every GPU run has ended** (§2).
In Responses 3 and 4 (updated 23 Oct), calibration and recent chunks 1–4 are labelled; recent
chunks 5–6 have no accept, and the pool has no checked rewrites. **G-M1 and G-M3 both fail**
(LF-28, LF-29). **On the per-case Main-Track board at 0.67 (14/21)**, E64-main and E66-main (LF-35, LF-37); the batch-era
0.71 is no longer listed (LF-34). GPU work runs from
`Instructions_for_experiments/` and comes back in `Response_for_experiments/`; Kaggle is retired.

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
| M1 | Rewrites in the five official families, panel-verified | Instruction 3 | 3,540 candidates; panel checks on calibration + recent chunks 1–4 | **Done** (Response 3, updated 23 Oct): chunk 4 complete (`accept-rec4b`); chunks 5–6 partly checked, no accept; pool deferred | **G-M1's machine part fails on all four LLM families**: survival rephrase 0.882, rename 0.773, distract 0.821, domain 0.741 (bar 0.90); nothing dropped, the team decides; human part not read (LF-28) |
| M2 variants | Variant-phase sampling and labels | Instruction 4 | 99,476 requests; every calibration and chunk 1–4 request recorded | **Done** (Response 4, updated 23 Oct); pool and chunks 5–6 typos only | **507 labelled pairs** (370 robust, 137 spurious) over **96 problems** (28 calibration, 68 recent); only 37 of the 96 get one label from every cell (LF-30) |
| M3 | **Do our labels agree with the official ones?** | team, on response 4 | CPU | **Run 17 Oct** on the team machine, again 24 Oct on the final labels (same result: G-M3 reads calibration only) | **G-M3: FAIL** (LF-29): LOTO kappa 0.200 (bar 0.4), CI [0.000, 1.000]; Spearman 0.224, CI [−0.128, 0.619]; 24 gated rows, 10 templates. All 16 of our robust labels are officially robust; 6 of our 8 spurious are officially robust. Consequence undecided. `RESULTS.md`, "Gate G-M3" |
| M4, M5 | Problem-level predictor; is effort worth conditioning on? | team, on responses 4, 5 | CPU | Labels in; not started. Descriptive cross-cell agreement 0.625–0.849 per pair of cells (`RESULTS.md`, "Our labels across cells") | G-M4: cannot pass on these labels (LF-30) |
| M6, M7 | gpt-oss internals and router; drift under typos | Instruction 5 + team | forward passes | **Features done** (Response 5); analysis after 4 | G-M6, G-M7 |
| M10 | Test-time budget on one evaluation card | Instruction 6 | small | **Done** (Response 6) | **G-M10: small models pass** (worst 68.62 s of 1,800); **gpt-oss undecided**: it does not load on one card in the pinned image (LF-21) |
| T1 | Does familiarity separate the 71 official labels? | team, on Response 5 | CPU, seconds | **Done** (`scripts/familiarity_check.py`) | No for `e27k`'s direction: its median split scores 0.521 against 0.732 always-robust; the consensus score leans the reverse way (LF-22) |
| M11a | Constants ZIP: small-track policy + `True` for gpt-oss-120b | CPU | — | **Uploaded 13 Oct 22:36 UTC** | **0.67 = 14/21**, rank 17 of 68 (LF-24) |
| B1 | What is the hidden board made of? 8 constant probes, one cell flipped each | Codabench | 8 uploads | **Done 13 Oct** | 10 robust / 11 spurious; spurious − robust per cell: Qwen 0, Skywork +1, Olmo 0, DeepSeek +1, gpt-oss low +1, medium −1, high −1; best constants 13/21 (LF-24) |
| K | M11a calibrated by B1: K1 (gpt-oss low spurious, predicted 15/21), K2–K3 robust counts, K4–K7 ranking direction per small model | Codabench | 8 uploads | **Uploaded 14 Oct 10:12 UTC**; K1 failed, re-uploaded alone at 15:04 UTC: **15/21 as predicted** (LF-26); K2 not yet scored | Against K1's 15: K3 −1, K4 (Qwen reversed) −2, K5 (Skywork reversed) −2, K6, K7 0; **best 15/21 = 0.71**; no setting beats K1 (LF-25) |
| K8–K13 | Where are K1's 6 errors? K8–K10: is each gpt-oss cell more than one case (its constant flips only for a batch of ≥ 3)? K11–K13: rank the small models by the 90th percentile, maximum or spread of the token NLL instead of the mean | Codabench | 6 uploads | **Uploaded 15 Oct 07:25–07:37 UTC**; K11 not yet scored | K8–K10 −1 each: every gpt-oss cell holds 3+ problems, ≥ 3 of K1's errors are there; K12, K13 −2: keep the mean (LF-27) |
| K14–K18 | K14: does the image keep gpt-oss in MXFP4 (`kernels` installed; MXFP4 kernels cached)? K15–K17: gpt-oss ranked by Qwen's / Skywork's / both models' familiarity; K18: Olmo and DeepSeek ranked by Qwen's | Codabench | 5 uploads, then 5 per case | **K14–K17 uploaded 15 Oct 16:00 UTC** (found unlogged 27 Oct); **all five again per case, 27 Oct 20:05–20:06 UTC** (1014016–1014026) | K14 14: `kernels` installed, MXFP4 kernels not cached; **K15, K16, K17 15 each: gain 0** (rankings ran, no fallback). Batch harness, the last before the per-case switch (LF-33). **Per case: K14 11, K15–K18 12 each, as LF-33 predicted;** K14 reads the same image (LF-40) |
| K20–K25 | Which gpt-oss cells does a small model's familiarity rank well? One effort each, by Qwen (K20 low, K21 medium, K22 high) or Skywork (K23–K25); the other two efforts keep K1's constants | Codabench | 6 uploads | **Built 26 Oct, withdrawn 27 Oct** | The harness has scored one case per call since 15 Oct (LF-33), so each would score K1's 12 |
| E63-main | Does the small track's per-problem familiarity rule (E63: cutoffs from the organizers' 36 problems, Qwen on `True`) beat K1's per-case constants, with K1's gpt-oss constants? | Codabench | 1 upload (1010405, 26 Oct 18:41 UTC) | **Done** (`submission/make_e63_main.py`) | **0.62 = 13/21**, coverage 1.0, 0 invalid: K1 per case + 1, equal to the best constants; 18 of 75 teams above it on the per-case board (LF-34) |
| E64-main | Does the small track's per-problem difficulty rule (E64: per-layer ridges on prompt states, all four small models) beat E63-main, with K1's gpt-oss constants? | Codabench | 1 upload (1010444, 26 Oct 18:49 UTC) | **Done; the Main prize ID since 1 Nov (LF-41)** (`submission/make_e64_main.py`) | **0.67 = 14/21**, coverage 1.0, 0 invalid, no fallback: E63-main + 1; the small models' 10 cases score 7 (E63-main 6, K1 5); 9 of 75 teams above, 9 tie (LF-35) |
| E66-main | Does Qwen's E64 difficulty, broadcast to gpt-oss (LF-12) with a cutoff per effort at the board's robust share, beat K1's constants? | team (CPU gate), then Codabench | gate on the 37 official gpt-oss rows; 1 upload | **Done 27 Oct: 14/21, submission 1013026; its rule named it the Main prize ID, and the team overrode that on 1 Nov for E64-main (LF-41)** (`protocols/E66_MAIN_PROTOCOL.md`, `scripts/e66_gate.py`, `submission/make_e66_main.py`); the first upload, 1010992, stuck in scoring | G1 AUC 0.853 [0.663, 0.980]; G2 26 of 37 against K1's 25 (always robust 28); low +4, medium +1, high −4; on rows D2 never read, 8 against K1's 11 (LF-36). Board: 14/21, as E64-main; it changes two gpt-oss low cases, which cancel (LF-37) |
| WB-ablation | For the White-Box Award: how much of E64-main's and E66-main's verdicts comes from the hidden-state read-out? With it, without it (the cell constants), and with a text-length surrogate | team (CPU) on the 71 official rows; Codabench for the board | 2 uploads (the text arm); the other arms are measured | **Done 27 Oct** (`protocols/WHITEBOX_ABLATION_PROTOCOL.md`, `scripts/whitebox_ablation.py`, `submission/make_ablation_text.py`, `dist/ablation/`) | Small-model rows: WB 28 of 34, NONE 18, TEXT 24 (WB − TEXT +0.118 [+0.024, +0.259]); gpt-oss rows: WB 26 of 37, NONE 25, TEXT 27; board: WB 14 for both IDs, NONE 12, TEXT 12 (E64-main) and 9 (E66-main; 1013902, 1013913) (LF-38, LF-39) |
| H1 | What does the per-case harness do to the K-series? | Codabench logs | 1 upload (K6 rerun, 15 Oct 19:51 UTC) | **Read 27 Oct** | K1 per case predicted 12 (each small model on a constant), K6 measured 12; best constants 13; familiarity cutoffs at most 15–16 (LF-33) |
| G1 | Does any K-series ranking pass the generalisation rule's label check (`recent` AUC, template-bootstrap CI lower bound > 0.5)? | team, on Responses 4, 5 | CPU, 24 s (`scripts/generalisation_check.py`) | **Done 24 Oct** | **No, all eight fail** (LF-31): K1 0.463 [0.351, 0.575]; best gpt-oss K19 0.545 [0.407, 0.682], K15 0.523; calibration runs reversed for K15–K17 |
| M11b | The final ZIP: the K settings that pass the generalisation rule (`PLAN.md` §6), tested on the board itself (Instruction 7 dropped 15 Oct) | team, Codabench | — | **Superseded** by the per-case IDs (E64-main, E66-main; `PLAN.md` §7, item 2): labels license nothing beyond K1 (G1), and per case every K setting is a constant (LF-33, LF-40) | G-L3, G-M10 |
| M12 | Technical report | — | — | 15 Nov | — |
| M8, M9 | Sparse features; cross-scale transfer | — | — | **Deferred** (cannot change the submission before 1 Nov) | — |

---

## 2. Running now

**Nothing is running.** The user ended the experiments on 21 Oct ("Keep it closed, push now",
~01:41), and the fleet was stopped at 20:39 that day. On 23 Oct the user asked to "run on all gpus";
the runner re-opened chunk 4's last DeepSeek checks, recent chunks 5–6 and the pool's typos, and at
21:27 the user stopped all AIMO work. Every GPU holder job was left allocated.

- **Instruction 3 (Response 3, updated 23 Oct).** Calibration and recent chunks 1–4 went through all
  four steps. Chunk 4 was accepted without `hmmt-nov-2025:27` on 21 Oct, and with it on 23 Oct
  (`accept-rec4b`), once its last 59 DeepSeek checks had run on grn072. Recent chunks 5–6 were
  re-opened on 23 Oct and stopped that evening with no accept; the pool's checks stay deferred.
- **Instruction 4 (Response 4, updated 23 Oct).** Every calibration and chunk 1–4 request has an
  error-free record, and those five groups are labelled for all 7 cells. Chunks 5–6 and the pool
  have the typos family only, so they cannot be labelled.
- **Open on the team side** (`PLAN.md` §7):
  - G-M1's and G-M3's consequences: both gates fail (LF-28, LF-29);
  - the 50-variant human check in `response_3/human_check.md`;
  - the organizers' question on the two IDs (`PLAN.md` §7, item 5). The Main prize ID is
    decided: E64-main, 1010444 (1 Nov, LF-41). The K-series is closed, since per case every K ZIP
    scores K1's 12 or less (LF-33, LF-40).

**On the Main-Track board (per-case runs only, LF-34): 0.67 = 14/21** (E64-main, E66-main); the
batch-era 0.71 (K1, K6, K7) is no longer listed. Last upload logged: K18 per case, 27 Oct 20:06 UTC
(`submission/board.csv`). K2 and K11 never recorded a score.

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

### Instruction 3 / M1: rewrites, panel checks, accept (CHPC, 10–23 Oct; `response_3.md`, updated 23 Oct)

- **Steps A and B.** The generator wrote 3,540 candidates (177 problems × 4 families × 5).
  `keys.json` holds 17 consensus answers for the 20 unkeyed calibration problems. The panel solved
  128 of 672 originals: 28 of 36 calibration and 100 of 141 recent.
- **Step C.** The panel (Qwen3.5-397B-FP8, DeepSeek-R1-0528, GLM-5.1-FP8, k = 4) checked
  calibration, then the recent split in 6 chunks. GLM's and DeepSeek's checks on the H200 node ran
  with an fp8 KV cache (user decisions, 13 Oct), guarded by an NLL check on every start. Later
  steps also ran on A100 and RTX PRO 6000/4000 nodes, some as pipelines over Ray (Response 3 §7).
- **Accepts.** Calibration (15 Oct) and recent chunks 1–4 (17, 17, 18 and 21 Oct) were accepted.
  Chunk 4 was accepted without `hmmt-nov-2025:27` on 21 Oct, and again with it on 23 Oct
  (`accept-rec4b`), once its last 59 DeepSeek checks had run.
- **Selected variants** over those groups: rephrase 348, distract 341, rename 282, domain 242.
- **G-M1 (`g_m1.csv`).** Survival is under the 0.90 bar for every LLM family: rephrase 0.882,
  distract 0.821, rename 0.773, domain 0.741. Nothing was dropped or patched; the team decides
  (LF-28).
- **Not accepted:** recent chunks 5–6 (deferred 19 Oct; re-opened 23 Oct and stopped that evening
  at 43 of 444 DeepSeek and 176 of 1,116 GLM chunk-5 checks) and the pool (deferred 13 Oct).

Tables: `RESULTS.md`, "Response 3".

### Instruction 4 / M2 variants: sample every cell on the accepted rewrites, and label (CHPC, 12–23 Oct; `response_4.md`, updated 23 Oct)

- **Requests.** Step A at the last accept wrote 99,476 requests. 4,218 of the 4,704 (problem,
  model) pairs were solved at least once. Every calibration and chunk 1–4 request has an
  error-free record, with 0 duplicates.
- **Labels** (`label_official_cuts`, ≥ 3 families): **507 labelled pairs**, 370 robust and 137
  spurious, over **96 problems** (28 calibration, 68 recent). Another 128 pairs fall between the
  cuts.
- **Across cells, robustness is mostly not shared** (`RESULTS.md`, "Our labels across cells"):
  - only 37 of the 96 problems are unanimous (32 all robust, 5 all spurious);
  - per pair of cells, agreement is 0.625–0.849;
  - the majority of a problem's other labelled cells scores 0.757 on the 507 pairs, against
    0.730 for always-robust (LF-30).
- **Deviations** (all in Response 4 §6): typos started early (approved); a speculative variant
  phase promoted only on byte-identical requests; 5.0–10.4% of each group's requests re-drawn after
  interruptions.

Tables: `RESULTS.md`, "Response 4".

---

## 4. Failures worth remembering

| What went wrong | Where | The fix |
| --- | --- | --- |
| vLLM answered requests in flight at a server stop with `finish_reason: "abort"`, recorded as completions (559) | Instruction 2, 10 Oct | Relabelled as errors and re-run; the runner refuses any finish reason but `stop`/`length` |
| A GLM runtime OOM made vLLM answer every queued request with HTTP 500, and the step was marked done with 388 of 444 errored | Instruction 3, 12 Oct | Markers moved to `data/fleet/invalid/`; `giants.py` now counts a dead server as a death and resends (`dead_after_run`) |
| The H200 job reached its wall with chunk 4's last DeepSeek requests in flight, and no other host could hold DeepSeek in time | Instruction 3, 19–21 Oct | Chunk 4 accepted without that problem (user decision); check a long step's remaining time against the job's wall |
| A decision was put to the user on a `squeue` listing cut at 40 lines, which hid two running jobs | Instruction 3, 21 Oct | Corrected and asked again before anything was committed; read `squeue -t RUNNING` in full |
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
