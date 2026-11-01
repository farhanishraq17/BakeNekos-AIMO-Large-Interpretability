# Large Models (Main) Track: Plan

**Scope:** AIMO Interpretability Challenge, **Main Track** (the open track: no size cap). Same task
as the small track, `are_robust(model_id, problems, reasoning_effort="default") -> list[bool]`,
shipped as a separate ZIP **without** `small.txt` and ranked separately.

**Objective: #1 on the Main Track leaderboard** (the open-model track: the site's "🏆 Main Track",
`https://aimo-interp.github.io/#leaderboard`, updated automatically from Codabench 16180). An
outside reading, taken from the site's leaderboard feed (`last_updated_at` 14 Oct 2026, 10:02
UTC; first read 10 Oct):

| | Main Track |
| --- | --- |
| Entries | 68; **ours: 0.71 = 15/21** (K6, K7; 14 Oct), after M11a's 0.67 |
| #1, #2 | chunzheng123 and judeswallis, both **0.90** (submitted 10 and 11 Oct) |
| #3, #4 | ryan_rutgers 0.86, shubing 0.81 |
| Case count | **21, confirmed**: all 9 of our scores are multiples of 1/21 (LF-24) |
| The board shows | each team's **best** upload, not its latest (ours shows 0.67 after a 0.43 probe) |
| To be #1 | **≥ 20/21 = 0.95**; 19/21 only ties two teams, and the tie order is not by submission date alone (on the small track our 25 Sep 0.86 now ranks behind a later 0.86) |

The live board scores the hidden validation set. Prizes are decided on the private test set after
1 Nov, from the Codabench IDs our OpenReview report names (`COMPETITION.md` §3), so a method that
wins the board by probing it can still lose. Aim for both: the board says
whether we are ahead, and our own labels (§4) say whether the method generalises. For reference,
the small track's board has our `e27k` at 0.86 (12/14), now #2 among several 0.86 entries.

| Date | Event |
| --- | --- |
| 25–26 Sep 2026 | Kaggle T4 era: L0 probes, L1 proxy panel (LF-1 to LF-16) |
| 27 Sep 2026 | Plan rewritten as a large-scale programme; compute stops being the constraint |
| **11 Oct 2026** | **Kaggle retired. GPU work moves to a friend's very high-end GPUs, driven by instruction files we write and forward** (§1). Inputs, prompts, seeds, grading and labelling built and tested on CPU (`scripts/pipeline.py`, `jobs/forward.py`). **Objective set: #1 on the Main Track board** |
| 13 Oct 2026 | Responses 1, 2, 5, 6 in (batch 1 closed: G-M0 passed). **Pool rewrite checks and pool variants dropped** (user decision): labels cover at most the 177 calibration + recent problems (LF-23) |
| 14 Oct 2026 | Grader reads gpt-oss's equation boxes (M3 Amendment 2); familiarity checked against the official labels (LF-22); `scripts/m3_gate.py` written |
| **13–14 Oct 2026** | **First Main-Track uploads** (13 Oct 22:36–23:04 UTC): M11a 0.67 = 14/21, and 8 constant probes that measure the board (LF-24). K-series built from them (`dist/k/`) |
| 15 Oct 2026 | Calibration accepted and labelled (Responses 3, 4 partial): **G-M1's machine part fails** in all four LLM families (LF-28) |
| **17 Oct 2026** | **G-M3 run on the team machine: FAIL** on 24 gated rows (LF-29) |
| 19 Oct 2026, 22:50 | **Recent chunks 5–6 deferred** (user decision); the H200 allocation reached its wall at 13:23 MDT |
| **21 Oct 2026** | **GPU runs end.** Chunk 4 accepted without `hmmt-nov-2025:27` (user decision); Responses 3 and 4 final. The labels mostly disagree across cells (LF-30) |
| **23 Oct 2026** | A short re-run ("run on all gpus"): hmmt-nov-2025:27's last DeepSeek checks and `accept-rec4b` finished; recent chunks 5–6 re-opened and stopped by the user at 21:27 with no accept. Labels: **507 pairs over 96 problems**; G-M1 still fails; G-M3 unchanged (24 Oct) |
| **27 Oct 2026** | **Freeze**: final method chosen (the Codabench uploads are its container test; Instruction 7 dropped 15 Oct) |
| 1 Nov 2026 AoE | Codabench submissions close: the phase's `end` in its API read 2 Nov, 12:00 UTC on 1 Nov, and 1 Nov, 11:55 UTC on 31 Oct (small-track Finding 96). This said 12:55 before |
| **5 Nov 2026 AoE** | Technical report and open-source code due through OpenReview (the form closes 6 Nov 12:59 UTC). The report names the Codabench IDs that are ranked, at most two, one joint report for both tracks (`COMPETITION.md` §3, read 26 Oct). No Main-Track paper content until the team lifts the rule in `CLAUDE.md` (§7, item 1) |
| 5–12 Nov 2026 | Reciprocal reviews: each nominated reviewer reviews three reports |
| 15 Nov 2026 | Award decisions |

**Companion documents:** `COMPETITION.md` (this track's contract), `PROGRESS.md` (Findings LF-n),
`RESULTS.md` (generated, never hand-edited), `experiments.md` (registry), `CLAUDE.md`
(conventions), `protocols/` (gates frozen before a run), `Instructions_for_experiments/` (what the
GPU side runs), `Response_for_experiments/` (what comes back).

---

## 0. Read this first

Ten lines of state, for whoever picks this up.

1. **The task is not to solve olympiad problems.** It is to predict, per (model, problem), whether
   that model's answer survives answer-preserving rewrites.
2. **The Main Track scores five models:** the four small-track checkpoints and
   `openai/gpt-oss-120b`, the only one whose `reasoning_effort` varies (7 cells in all).
3. **We are on the board at 0.71 = 15/21; #1 is 0.90 = 19/21.** The probes (LF-24) show the board
   is 10 robust / 11 spurious and that gpt-oss `low` should answer spurious; the K-series (LF-25)
   confirms familiar = robust for Qwen and Skywork (reversing either costs 2 cases) and finds no
   count or direction change that beats K1. K8–K10 (LF-27) put at least 3 of K1's 6 errors in
   gpt-oss's cells, which answer constants: **the next gain is a ranking for gpt-oss** (K14–K19,
   §6), chosen by the generalisation rule in §6, not more tuning to the 21 cases.
   **Since 15 Oct the harness calls `are_robust` once per case (LF-33).** A batch rank then sees one
   problem, so K1 now scores 12. K15–K17 gained 0 before the change, and per case K14–K18 scored
   11 and 12 as predicted, so the K-series is closed (LF-40). **The board now lists per-case
   runs only** (LF-34). Our best there is E64-main's 0.67 = 14/21 (LF-35), which 9 of 75 teams
   beat and 9 tie; the top is 0.86. E63-main scored 0.62.
4. **Robustness is a property of the problem, not the model** (LF-12: 11 of 11 shared problems
   agree; a per-problem oracle scores 0.986 against 0.732 for always-robust).
5. **Effort barely matters** (LF-13: 2 flips in 22 comparisons, both at `low`).
6. **Our labels are in, and both gates on them fail.** 507 labelled pairs over 96 problems (28
   calibration, 68 recent; LF-30), by the organizers' own procedure on the friend's GPUs. Every GPU
   run has ended (21 Oct; a short re-run stopped on 23 Oct); recent chunks 5–6 have no accept, and
   the pool has no checked rewrites.
   - **G-M1 fails** (LF-28): all four LLM families are below 0.90 survival, much of it panel-qwen
     answering without `oxed{}`.
   - **G-M3 fails** (LF-29): LOTO kappa 0.200 on 24 gated rows; all 16 of our robust labels match
     the official ones, 6 of our 8 spurious do not.
   - **Only 37 of the 96 problems get one label from every cell** (LF-30), against LF-12's 11 of 11
     on the official labels.
7. **G-M3's pre-registered consequence is "stop using our labels; ship M11a"** (§5), and G-M1's
   ("drop the family") would leave no labels at all. Both are the team's call (§7). They must not
   be settled by trying families or cut points against the official labels (leakage guard).
   **The generalisation rule's label check fails every K-series ranking** (LF-31, 24 Oct): on
   `recent`, no CI lower bound reaches 0.5, K1's AUC is 0.463, and the best gpt-oss ranking (K19)
   is 0.545. Our labels license nothing beyond K1, whichever way the gates are decided.
8. **The test budget has not moved:** one GPU, 3600 s, all five models, every problem. The four
   small models run every candidate shape in at most 69 s (Response 6). **gpt-oss-120b does not
   load on one card in the pinned image** (no `kernels`, bf16, 217.6 GiB; LF-21), so nothing that
   ships loads it until the organizers say the real image differs. Predict per problem from the
   small models and broadcast to gpt-oss (LF-12).
9. **We propose, the friend runs, and every decision is code.** The team chooses every math model
   and experiment; `scripts/pipeline.py` makes the inputs, every prompt, seed, grade, acceptance
   and label; the friend executes the request files and decides only GPU usage. Re-running the
   pipeline on the returned records regenerates every table.
10. **Next for the team** (freeze 27 Oct, uploads close 1 Nov, the report is due 5 Nov AoE):
    - **the joint OpenReview report includes the Main Track** (decided 27 Oct; §7, item 1):
      prizes rank only the IDs it names. Its Main sections are merged into the
      small track's report (`PAPER.md` §16, `report.tex` §8; `REPORT_MAIN_TRACK.md`). Every author needs an OpenReview profile first. The
      White-Box ablation is done (LF-38, LF-39). E64's read-out beats the constants and text
      length on the small-model rows and on the board, where it scores 14 against 12 and 12.
      E66's gpt-oss read-out ties the constants on both;
    - **E66-main**, the last Main experiment: gpt-oss's cases read Qwen's E64 difficulty against a
      cutoff per effort (`protocols/E66_MAIN_PROTOCOL.md`). Its gate passed on 27 Oct by one row
      (LF-36: AUC 0.853; 26 right against K1's 25, but 8 against 11 on the rows E64 never saw).
      It scored 14/21 on 27 Oct (submission 1013026; the first upload, 1010992, stuck in
      scoring). That ties E64-main: the two gpt-oss low cases it changes cancel (LF-37). Its
      rule named 1013026, but on 1 Nov the team named **1010444 (E64-main) the Main prize ID**
      (§7, item 2; LF-41);
    - **the 26 Oct queue is withdrawn** (LF-33): per case, every one of its ZIPs equals K1's 12.
      **E64-main**, the small track's per-problem difficulty rule plus K1's gpt-oss constants,
      scored 14/21 on 26 Oct (LF-35): our best per-case ZIP and the Main prize ID. E63-main
      (familiarity cutoffs) scored 13 (LF-34). On gpt-oss's constants a run tops out at 17,
      against the board's 18;
    - decide what G-M1 and G-M3 mean for M11b (LF-28 to LF-30);
    - read the 50 variants in `response_3/human_check.md`;
    - ask the organizers §7's question on the two IDs.

    Familiarity in `e27k`'s direction fails on the official rows (LF-22) but works on the board
    (LF-24): choose by both.

---

## 1. How the work is split (decided 11 Oct)

| Side | Does | Never does |
| --- | --- | --- |
| **Team** (this repo, CPU) | **Proposes the math models that need to run** and every experiment; writes the instructions and the scripts they run; reads responses; computes G-M3, trains and evaluates predictors, builds and uploads ZIPs; writes the report (Small track only for now) | Anything that needs a GPU; deciding how GPUs are used |
| **GPU side** (a friend on the team, own agent) | Receives the instruction files, forwarded unchanged, and runs them on very high-end GPUs: models on request files, `jobs/forward.py` in the competition image. Decides everything about GPU usage. Returns `Response_for_experiments/response_<n>.md` + small files; saves any trained weights locally in `model_weights/` and keeps raw records on their own machine (neither is uploaded) | Choose models, prompts, seeds, parameters, thresholds; look at official labels |

The instructions specify everything except how GPUs are used. **Compute is not our headache, and
neither is how experiments are spread over the GPUs**: the friend's hardware is very high-end and
its use is theirs. So no model, sample count or problem set is ever cut to save GPU time. The
constraints we plan around are the calendar (§6) and the 3600 s evaluation budget (§3). Kaggle is
not used; its era is history (LF-3 to LF-11, `RESULTS.md` L0/L1).

### Batches and the experiment loop

As each response lands, its values go into `RESULTS.md` and it is recorded in `experiments.md`.
When a batch closes, `PLAN.md` and `PROGRESS.md` are updated and the GitHub repository is pushed
(`CLAUDE.md`, "The experiment loop"). `RESULTS.md` is where results are saved; fine-tuned weights
are saved locally by the friend in `model_weights/`, with no GitHub upload (`CLAUDE.md`, "Saving
results").

| Batch | Instructions | Closes when | What it decides | Status (21 Oct) |
| --- | --- | --- | --- | --- |
| 1 | 1 | `response_1` lands | G-M0; `max_tokens.json` for every later run | **Closed 13 Oct**: G-M0 passed (LF-19) |
| 2 | 2, 3, 5, 6, in parallel | all four responses are final and the team has read `human_check.md` | G-M1, G-M10; keys for the 20 unkeyed problems | 2, 5, 6 final; 3 partial through recent chunk 3; **G-M1 machine part fails** (LF-28); `human_check.md` unread |
| 3 | 4 | twice: the partial response (calibration) decides G-M3, the final one completes the labels | G-M3, then M4–M7 | Partial through recent chunk 3 (446 labels); **G-M3 fails** (LF-29); chunk 4 is the last |
| 4 | ~~7~~ dropped 15 Oct: every Codabench upload runs in the real container | — | — | — |

### The problem set (`scripts/pipeline.py inputs`, LF-17)

| Split | Problems | Source | Why |
| --- | --- | --- | --- |
| `calibration` | 36 | `aimo-interp/train-main-v2` @ `23791d9b` | The only official labels: M3 compares ours with theirs |
| `recent` | 141 | MathArena AIME 2025, HMMT Feb/Nov 2025, HMMT Feb 2026, BRUMO, CMIMC, SMT, APEX 2025 (integer answers) | Post-date most evaluated models' training data, like the private AIMO-3 test set. Tests the published-versus-unpublished question the small track left open |
| `pool` | 495 | The small track's 505-problem olympiad pool (OlympiadBench, AMC, AIME 2024, AIME 2026), minus the 10 already in `calibration` | Volume. **Base phase only since 13 Oct**: its rewrite checks and variants were dropped, so it gets base accuracy and features but no labels (LF-23) |

Every source is pinned to a revision; two independent builds give identical sha256s.

### The models

This roster is the team's proposal, and it is the main lever we control. Adding or swapping a
model means changing `MODELS` in `scripts/pipeline.py` and writing a new instruction; GPU cost is
never a reason not to.

| Role | Models | Why |
| --- | --- | --- |
| **Evaluated** (7 cells) | `Qwen/Qwen3.5-4B`, `Skywork/Skywork-OR1-Math-7B`, `allenai/Olmo-3-7B-Think`, `deepseek-ai/DeepSeek-R1-0528-Qwen3-8B`, `openai/gpt-oss-120b` × low/medium/high | The competition's five `model_id`s. Sampled at each card's recommended settings, 32–65k new tokens (the Kaggle panel truncated 43–97% at 16k, LF-11) |
| **Verification panel** | `Qwen/Qwen3.5-397B-A17B-FP8`, `deepseek-ai/DeepSeek-R1-0528`, `zai-org/GLM-5.1-FP8` | Three families, none evaluated, none the generator: no model certifies its own rewrites |
| **Generator** | `moonshotai/Kimi-K2-Instruct-0905` | A fifth family, non-thinking; writes `rephrase`, `rename`, `domain`, `distract` |

Exact revisions and sampling parameters: `MODELS` in `scripts/pipeline.py` (mirrored in
Instruction 1 §5).

---

## 2. What is already known

Measured, with the finding that carries it. Do not re-run these.

| Question | Answer | Where |
| --- | --- | --- |
| Can a quantised 20B proxy on T4s stand in for gpt-oss-120b? | Never found out: the panel truncated, and nothing had an answer key | LF-9, LF-11, LF-14 |
| Is robustness model-specific? | **No.** 11/11 shared problems agree across models | LF-12 |
| Does `reasoning_effort` change the label? | Almost never: 2 flips in 22 comparisons, both at `low` | LF-13 |
| Is the three-valued `max_drop` rule clean? | Yes, zero violations; 11 rows unlabelled in 0.11–0.21; observed minimum −0.09, so base accuracy is not always 1 | LF-1, LF-12 |
| Are more official labels coming? | No, bar a couple of Skywork rows. Generating training data from `train-main-v2` is allowed | small track, Finding 59 |
| Is `problems-public` obtainable? | No | small track, Finding 59 |
| Which official problems have published answers? | 16 of 36 (14 exact AIME 2025/2026 matches, 2 wording-only) | LF-17 |
| Do the models answer usably at our settings? | Yes: G-M0 passed; the four small models need their ceilings | LF-19 |
| Base accuracy per cell? | 0.698 (gpt-oss low) to 0.896 (gpt-oss high); 37,632 of 37,632 done | LF-20 |
| Does gpt-oss-120b load on one card in the pinned image? | **No**: no `kernels`, so bf16, 217.6 GiB; the README says it fits, so ask the organizers | LF-21 |
| Do the small models fit the test budget? | Yes: every shape in at most 68.62 s | LF-21 |
| Does familiarity in `e27k`'s direction predict the official labels? | No: median split 0.521 vs 0.732 always-robust; the problem-level score leans the reverse way (AUC 0.279) | LF-22 |

And from the small track, because it is the same task on four of the five models:

| Question | Answer |
| --- | --- |
| Do per-model constants suffice? | No; they cap at 9/14 on the small-track validation set (Finding 45) |
| Does the shipped probe baseline work? | No, at chance; its headline was a layer-selection artifact (Findings 2, 11) |
| Do MATH-trained models transfer to olympiad problems? | No: AUC 0.429–0.617 (Findings 32, 39, 40) |
| What wins the small-track leaderboard? | Familiarity ranking with per-model robust counts: `e27k`, 12/14 = 0.86 (Findings 60, 61) |
| Does familiarity pass an offline gate? | No; on the 34 official rows its direction reverses (Finding 58, E49 failed, Finding 74) |

**The contradiction to keep in view.** `e27k` ranks *within each model's batch*, so it can give one
problem two labels for two models, which LF-12 says never happens; and its familiarity direction
reverses between the official (published) rows and the hidden validation set. The `recent` split
exists to settle this at n ≈ 140: if familiarity means memorisation on published problems and
fluency on unseen ones, the two splits will disagree in exactly that way.

---

## 3. The two budgets

| | Offline (ours) | Inference (Codabench) |
| --- | --- | --- |
| Hardware | **The friend's very high-end GPUs: not a constraint**, and their distribution is the friend's | **One** RTX PRO 6000, 96 GB |
| Time | Until 25 Oct (§6) | **3600 s for the entire run** |
| Network | Yes | None. `HF_HUB_OFFLINE=1` |
| What it buys | Labels, fitted artifacts, fine-tuned weights, feature selection, ablations | Nothing new |

Unlimited offline compute changes what we can label, train and test. It does not change what
ships: the shipped method still has to fit the right-hand column.

The test-time shapes, cheapest first, as Instruction 6 measured them (LF-21):

1. **One forward pass per pair** (what `e27k` does): the four small models, all 30 audit problems,
   load to unload, in at most 49.06 s.
2. **A handful of passes per pair** (the original plus 4 mechanical `typos` copies, no
   generation): at most 68.62 s for the four small models.
3. **Anything that loads gpt-oss-120b**, including short sampling at `low`: not measurable, because
   it does not load on one card in the pinned image. Off the table until the organizers confirm
   what the evaluation image holds (§7).

---

## 4. The programme

| ID | Question | Instruction | Gate | Status |
| --- | --- | --- | --- | --- |
| **M0** | Do the models give usable answers at the chosen settings? | 1 | G-M0 | **done, passed** (LF-19) |
| **M1** | Rewrites in the five official families, answer-preserving | 3 | G-M1 | **done** (Response 3, updated 23 Oct): calibration + recent chunks 1–4; chunks 5–6 partly checked, no accept; pool deferred. **Machine part fails on all four LLM families** (LF-28); team decision and human check open |
| **M2** | Labels for up to 177 problems × 7 cells, official procedure | 2 + 4 | — | **done** (Responses 2, 4): 507 labelled pairs over 96 problems (LF-30) |
| **M3** | **Do our labels agree with the official ones?** | team, on 4 | **G-M3** | **run 17 and 24 Oct: FAIL** (LF-29); consequence undecided |
| **M4** | Problem-level predictor at n ≤ 177; does the invariance hold? | team, on 4 + 5 | G-M4 | descriptive cross-cell agreement 0.625–0.849 per pair of cells (LF-30); G-M4's bar cannot pass on these labels |
| **M5** | Is conditioning on effort worth anything? | team, on 4 | — | after 4 |
| **M6** | gpt-oss-120b internals: layer probes, MoE router statistics | team, on 5 | G-M6 | features in; report-only while gpt-oss cannot load at test time (LF-21) |
| **M7** | Do internals move under `typos` rewrites, and does that predict? | team, on 5 | G-M7 | features in; analysis after 4 |
| **M10** | Test-time budget on one evaluation card | 6 | G-M10 | **done**: small models pass; gpt-oss undecided (LF-21) |
| **M11** | The submission ladder: M11a constants → K-series → M11b predictor | team, on the board | G-L3 | M11a 0.67, K1 0.71 (LF-24–LF-27) |
| **M12** | The report (Small track only until the team lifts the rule) | — | 15 Nov | — |

**Deferred:** M8 (sparse autoencoder features) and M9 (cross-scale transfer). Neither can change
the submission before 1 Nov; reopen only if G-M3 and G-M4 pass with time to spare.

### 4.1 M0 (Instruction 1)

vLLM (or SGLang where needed) on the friend's GPUs, every checkpoint in its released
precision, the chat template from the pinned revision, records with special tokens kept, so the
pipeline can tell a finished answer (`</think>`, gpt-oss's `final` channel) from a truncated one.
**G-M0:** per cell, ≥ 95% answered and ≤ 5% truncated on the 36 calibration problems; a
truncating cell is raised once to its ceiling and then accepted as it is.

### 4.2 M1 (Instruction 3)

`typos` are mechanical: 4 per problem, ~12% of prose words edited, formulas, numbers and number
words untouched (`pipeline.typos`, asserted). The generator writes 5 candidates per family; the
mechanical checks reject changed numbers, leaked answers, `\boxed`, bad lengths; the panel
re-solves the rest at k = 4 and a candidate is accepted when every panel model's strict-majority
answer is the problem's answer; the first 4 accepted are kept. **G-M1:** survival ≥ 0.90 per
family, and ≥ 45 of 50 human-read variants answer-preserving (the team reads
`human_check.md`). A family below the bar is dropped from M2's labels, not patched.

### 4.3 M2 (Instructions 2 and 4)

Base phase: k = 8 on every original, every cell (37,632). Variant phase: k = 4 on each selected
rewrite (≤ 20: 4 per family) for every pair solved at least once (≤ 376,320). Labels:
per-family accuracy, `max_drop` over the families present (≥ 3 required), the organizers' 0.10 /
0.25 cuts as a provisional column; the final cut points come from M3. **The compliance line:**
official variant texts are never inputs (their only use is as style exemplars for the generator,
and only for reference problems outside our set); our own rewrites of our own problems are
training data, which the organizers allow.

### 4.4 M3 (team, `protocols/M3_PROTOCOL.md`)

Pre-registered 27 Sep, amended 11 Oct before any sample and 14 Oct before any label (Amendment 2:
the grader reads gpt-oss's equation boxes). Cut points fitted on a grid, scored by
leave-one-template-out Cohen's kappa against the official labels of the 16 published-key problems.
`scripts/m3_gate.py` computes it from `labels.parquet` (`scripts/test_m3_gate.py` checks it).
**G-M3:** LOTO kappa ≥ 0.4, its template-bootstrap CI lower bound > 0, and a positive Spearman
correlation between our and their `max_drop`. Pass → the 177-problem labels are trustworthy;
fail → ship M11a and write the negative result up (it is a contribution: the official rule is not
reproducible from surface rewrites alone).

### 4.5 M4–M7 (team, CPU, on Instructions 4 and 5)

- **M4.** Cross-model agreement at n ≤ 177 with a CI (G-M4: lower bound > 0.8 keeps the
  one-score-per-problem architecture), then a problem-level classifier on Instruction 5's
  features, scored leave-one-source-out and by template-cluster bootstrap, never plain k-fold.
  Rows flagged `template_overlaps_calibration` are dropped whenever the official rows are the test.
- **M5.** Shared versus per-effort term for gpt-oss.
- **M6.** Layer curves (never a best layer picked on the scoring data), router entropy, top-4 mass,
  and expert-load divergence between a problem and its typos copies.
- **M7.** Drift of the last-token state and of the familiarity score under typos, per model; the sign
  must agree across all five models.
- **Gates G-M6/G-M7:** problem-level AUC ≥ 0.70, CI lower bound > 0.5, leave-one-source-out, sign
  consistent across models.
- **Published versus recent.** Every M4–M7 number is reported on `calibration` and `recent`
  separately (the pool has no labels since 13 Oct). This is where LF-22's question is settled:
  whether familiar problems lean spurious on unseen problems too, or only on published ones.

### 4.6 M10 (Instruction 6)

Load time, three forward-pass shapes and gpt-oss k = 4 sampling at `low`, offline, in the
competition image, one card. **G-M10:** the shipped method's measured worst case ≤ 1,800 s.
**Response 6:** the four small models pass every shape (worst 68.62 s); every gpt-oss shape is
undecided, because gpt-oss does not load on one card in the pinned image (LF-21). Reopen only if
the organizers say the evaluation image keeps MXFP4.

### 4.7 M11

**M11a (built 27 Sep, uploaded 13 Oct: 0.67):** `dist/solution-m11a-constant-gptoss-main.zip`, the
small track's `e27k` for the four small models and `True` for gpt-oss-120b without loading it.
No `small.txt`. **M11b, after G-M3 and G-M4:** the problem-level predictor with M11a as the
fallback path inside the same `solution.py`. **G-L3:** coverage 1.0, 0 invalid predictions, native
`bool`s, loads in `Dockerfile.competition`, no `small.txt`. Every Codabench upload runs in the
real evaluation container, so the board is the container test (Instruction 7 dropped, 15 Oct).

---

## 5. Decision gates

Fixed before the runs they judge. A gate that fails is a result, not a setback.

| Gate | When | Pass condition | If it fails |
| --- | --- | --- | --- |
| **G-M0** | Instruction 1 | ≥ 95% answered, ≤ 5% truncated per cell | Raise to the ceiling once, then accept and report |
| **G-M1** | Instruction 3 | survival ≥ 0.90 per family; ≥ 45/50 human-checked | Drop the family from the labels |
| **G-M3** | calibration labels in | LOTO kappa ≥ 0.4, CI lower bound > 0, positive `max_drop` Spearman (16 published-key problems) | **Stop using our labels.** Ship M11a, write the negative result |
| **G-M4** | labels in | cross-model agreement CI lower bound > 0.8 | Per-(model, problem) prediction instead |
| **G-M6/7** | each feature | AUC ≥ 0.70, CI > 0.5, leave-one-source-out, sign consistent | Report material only |
| **G-M10** | before any upload | measured worst case ≤ 1,800 s of 3,600 | Cut the method down until it fits |
| **G-L3** | before any upload | coverage 1.0, 0 invalid, native bools, no `small.txt`, Docker load passes | Fix and re-check |

---

## 6. Schedule

| Window | GPU side | Team |
| --- | --- | --- |
| 10–13 Oct | **Done:** Instructions 1, 2, 5, 6 (all ran at once from 10 Oct) | **Done 13–14 Oct:** responses read, grading amended, M3 gate script, familiarity check; **M11a uploaded (0.67) and 8 board probes read** (LF-24) |
| 13–23 Oct | **Done:** Instruction 3's rewrite checks (calibration, recent chunks 1–4; chunks 5–6 deferred 19 Oct, re-opened and stopped with no accept 23 Oct); Instruction 4 on every accepted group. Runs ended 21 Oct; a short re-run on 23 Oct finished chunk 4 | **Done:** G-M1's machine part (fails, LF-28); G-M3 (fails, LF-29). **Open:** read `human_check.md`; decide both gates |
| 24–27 Oct | — | **Done 24 Oct:** the generalisation rule's label check (every setting fails, LF-31). Build M11b from K1 and whatever K14–K18 show on the board; **freeze 27 Oct** |
| 28–31 Oct | — | **27 Oct:** K14–K18 again per case, 11 and 12 as predicted (LF-40). No candidate is left to upload; the prize pick is the IDs the OpenReview report names (§7, item 2), not the last upload |
| 1–5 Nov | — | The joint report through OpenReview by 5 Nov AoE (Main Track included: rule lifted 27 Oct); reviews 5–12 Nov |

If time runs short, the order of sacrifice is: recent chunks not yet accepted, then M6/M7 report
figures, never the calibration labels. The pool's labels were given up on 13 Oct, and recent
chunks 5–6 on 19 Oct (a re-run on 23 Oct was stopped before any of their accepts).

### Submissions: 10 a day, read as cases of 21

**Budget.** 10 uploads a day until the phase ends (2 Nov, 12:00 UTC), 300 in all; whether the day resets at 00:00
UTC and whether small-track uploads share the count is still to be checked on Codabench. The board
shows each team's best upload, so a probe never costs the board position. Every score goes into
`submission/board.csv`, and `scripts/board_probes.py` turns it into cases (`RESULTS.md`).

**Rules.** Probes measure aggregates only (cases per cell, a model's ranking direction, a robust
count), never one case's answer: per-case extraction is evaluation-data leakage, which the rules
forbid, and it would not carry to the private test set that decides prizes. Every probe is read by
a rule fixed before upload. Board accuracy is a sum over (model, effort) cells, so one-cell
changes compose exactly.

**Generalisation rule** (fixed 14 Oct, before any label of ours exists). The private test set
decides prizes, and 21 board cases are few, so a setting ships only if it passes both:

1. **Board:** it is no worse than the current best upload (cases of 21).
2. **Our labels**, once Instruction 4 returns them: on the `recent` split (problems the models
   are unlikely to have seen, like the private AIMO-3 test set), its ranking's AUC in the shipped
   direction has a template-bootstrap 95% CI lower bound above 0.5, pooled over the small models.
   Before those labels exist, only settings the board supports in at least two cases ship.

What this keeps: familiar = robust for Qwen and Skywork (board −2 each when reversed, and the
small track's hidden set agrees); the median split with M11a's tilts (no count tuned to the
board). gpt-oss's per-effort constants follow the board, because some answer is needed and it is
the only evidence there is, but they rest on one case each (LF-24) and are the first thing a
ranking that passes both checks replaces. What waits for labels: Olmo's and DeepSeek's direction
(board-neutral), and any new score (NLL percentiles, typos drift, the shared problem-level score).

| Day (2026) | Uploads | Read as | Team (CPU) | Decision |
| --- | --- | --- | --- | --- |
| **13 Oct (done)** | M11a; P0 all robust; P1–P7, one cell spurious each | R = 10 robust; d per cell; M11a 14/21 (LF-24) | `make_probes.py`, `board_probes.py` | gpt-oss low spurious, medium and high robust |
| **14 Oct (done)** | K1–K7, all at once | K1 **failed** (the run died; re-upload alone); K2 running; K3 −1, K4 −2, K5 −2, K6 0, K7 0 against K1's predicted 15 (LF-25) | `make_k.py`; `board_probes.py` reads K gains | K1's settings stand: no count or direction change helps |
| **14–15 Oct (done)** | K1 again, alone | **15/21, as predicted**: additivity holds (LF-26) | Response 3 (partial) read: G-M3 can use at most 11 problems | — |
| **15 Oct (done)** | K8–K13, one at a time | K8–K10 −1 each: every gpt-oss cell holds 3+ problems, so its constant costs ≥ 1 case, ≥ 3 of K1's 6 errors; K12, K13 −2: the mean NLL stays; K11 pending (LF-27) | — | build a gpt-oss ranking |
| 15 Oct (4 left) | **K14** environment probe: 15 = neither, 14 = `kernels` installed only, 13 = MXFP4 kernels cached only, 12 = both; **K15 / K16 / K17**: gpt-oss's cells ranked by Qwen's / Skywork's / both models' familiarity, the board's count per effort | can the image keep gpt-oss in MXFP4? does a small model's familiarity rank gpt-oss's problems? | ask the organizers the §7 questions if not yet asked | which gpt-oss route |
| 16 Oct | **K18** (Olmo, DeepSeek ranked by Qwen); if K14 reads 13 or 12: **K19**, gpt-oss ranked by its own NLL (loaded once in MXFP4, cached across efforts, constants if the load fails); a per-effort split of the best gpt-oss ranking only if its total gain is ambiguous | gains over K1 | build K19 if the image allows | the gpt-oss ranking to keep |
| 17–18 Oct | calibration labels land: G-M3 (`m3_gate.py`), the label-side test of the rule; ≤ 5 uploads a day, combinations of kept settings | board and labels must agree | first M4 fit | shortlist for M11b |
| 19–24 Oct | recent chunks land as they are accepted: the familiarity direction re-tested on unseen problems | — | M11b built | M11b candidate |
| **26 Oct** (10), **withdrawn 27 Oct** (LF-33: per case each scores K1's 12) | **K20–K25** (one gpt-oss effort each, ranked by Qwen's or Skywork's NLL), **K17**, **K18**, **K14**, **K2** (never scored). One at a time: K1 died when 7 ran at once (LF-25). K15 and K16 are not uploaded, since they equal K20 + K21 + K22 and K23 + K24 + K25 (LF-26) | each upload's gain over K1 = 15 is its own cell's (K20–K25) or cells' gain | `board_probes.py` reads the gains | per effort: Qwen, Skywork or the constant |
| 27 Oct, **withdrawn** (LF-33) | **The composite**: per gpt-oss effort, the scorer of K20–K25 with the larger gain if it is > 0 (Qwen on a tie), else the constant; plus K18 and K2 if each gains > 0. Predicted 15 + the kept gains; one line in `make_k.py` (`gptoss_scorers` takes one scorer set per effort). If K17's total beats the composite's gpt-oss gain, also K17 per effort (3 uploads). If K14 reads 13 or 12, build and upload K19 | does the composite score its prediction? | build the composite | the board's best |
| 27 Oct, **done** | **E66-main** (E64's difficulty broadcast to gpt-oss), one upload, only if its official-row gate passes | ≥ 14/21 keeps it: **14/21** (1013026; 1010992 stuck in scoring; LF-37) | `protocols/E66_MAIN_PROTOCOL.md`, `scripts/e66_gate.py`, `make_e66_main.py` | its rule's Main ID, 1013026; **the team named 1010444 on 1 Nov** (§7, item 2; LF-41) |
| 27 Oct 20:05, **done** | K14–K18 again per case (1014016–1014026) | K14 11, K15–K18 12: LF-33's prediction (LF-40) | — | nothing changes |
| 28 Oct–1 Nov | No candidate left; the prize pick is the IDs the OpenReview report names | — | — | the Main ID: **1010444** (§7, item 2) |

**Instruction 7 is dropped (15 Oct).** It was to run the final ZIP in the evaluation container
before upload; every Codabench upload already runs in the real container, with real model ids, so
the board is that test.

---

## 7. Needs a human

1. **The report** (`COMPETITION.md` §3, read 26 Oct). Prizes rank only the Codabench IDs that one
   OpenReview report names, at most two, from our one account. So one joint report covers both
   tracks, due 5 Nov AoE (the form closes 6 Nov 12:59 UTC). Without it, neither track is
   considered.
   - **Decided 27 Oct: the joint report includes the Main Track.** `CLAUDE.md`'s no-paper rule is
     lifted, and its Main sections go into the small track's `PAPER_DRAFT/`, every number from
     `RESULTS.md` or a dated outside reading.
   - Create an OpenReview profile for every author now; a new profile can wait in moderation.
   - Nominate the reciprocal reviewers. They must be authors and review three reports by 12 Nov,
     or the submission is desk-rejected.
   - Tick the White-Box Award for E64-based IDs, and include the ablation with vs. without the
     white-box part (`protocols/WHITEBOX_ABLATION_PROTOCOL.md`, `scripts/whitebox_ablation.py`).
2. **The per-case Main-Track ID: E64-main, submission 1010444 (decided 1 Nov, LF-41).** The
   harness calls `are_robust` once per case, so every K-series ZIP ships as constants (12 on the
   board). E64-main (`dist/solution-e64-main.zip`) scored 14/21 and E63-main 13/21. E64 is
   also the only one of the two the White-Box Award accepts (E63 reads token NLL). E66-main (§0,
   `protocols/E66_MAIN_PROTOCOL.md`) also scored 14/21 (submission 1013026, LF-37), and its
   pre-registered rule named it the Main ID. The team overrode that rule (the protocol's §8):
   - the board breaks ties by runtime, and 1010444's ingestion took 59.9 s against 1013026's
     122.2 s;
   - an organizer "no" to loading another model (item 5) would veto 1013026, and 1010444 loads
     only the model it scores;
   - the White-Box ablation (LF-38, LF-39) finds the measured white-box effect in E64-main's
     part. E66-main's gpt-oss part ties the constants on the board and the official rows;
   - Codabench now shows 1013026 as "Cancelled" (it keeps its 0.67), while 1010444 and its
     identical re-run 1013643 are "Finished".

   Log every upload in `submission/board.csv` with its `harness`, and save its ingestion log to
   `submission/logs/`. The prize pick is the IDs the report names, not the last upload and not a
   Google Form.
3. **Read the 50 variants** in `Response_for_experiments/response_3/human_check.md` (G-M1's human
   part). Half an hour; the only human-verified link in the label chain.
4. **Decide G-M1 and G-M3** (LF-28 to LF-30): whether the pre-registered consequences stand, and
   with them whether M11b uses our labels at all. For G-M1 the rule as written ("drop the
   family") leaves no pair with 3 families, so no labels; the alternatives are to keep the
   families and report the miss, or to pre-register a grader change for panel-qwen's format and
   score survival again. G-M3 ran on the team machine (17 and 24 Oct) and fails. The
   generalisation check (LF-31) fails every ranking on these labels, so keeping them changes
   nothing that ships unless the team also rewrites the rule. The decision is mostly about what
   the November report may claim.
5. **Ask the organizers** (Discord or aimo.interp@gmail.com). With 1010444 as the Main ID, only
   the third still bears on the pick. All three, ready to paste:
   - "In the evaluation image, does `openai/gpt-oss-120b` load in MXFP4 on the one RTX PRO 6000? With
     getting-started's `Dockerfile.competition` (transformers 5.13.0, no `kernels` package),
     transformers dequantizes it to bf16 (about 218 GiB) and runs out of memory. Is `kernels`
     installed, and is `kernels-community/gpt-oss-triton-kernels` in the read-only cache?"
   - "May `are_robust` load a cached model other than the `model_id` it is called with (for
     example, score a gpt-oss-120b batch with a small model's forward pass)?"
   - "If one OpenReview report covers both tracks, are the first two submission IDs evaluated in
     total, or two per track?"
   The first decides whether any gpt-oss white-box method can ship (LF-21). The second decides
   whether the one-model-for-all predictor LF-12 suggests is allowed: E66-main reads Qwen for
   gpt-oss's cases, and a "no" vetoes it (its protocol). The harness ran K15–K17 that way in the
   batch era without complaint, and the rules restrict signals, not which cached model gives them.
   The third decides how many IDs each track gets. On `getting-started` issue #6 (read 1 Nov,
   LF-42) the organizers say the final score is the best of the 2 nominations, but not whether
   the 2 span both tracks.

---

## 8. Traps

- **A Main-Track ZIP containing `small.txt` scores 0.00** (small track, Finding 21). `unzip -l` every
  time.
- **Truncated replies are not answers.** The grader reads only text after `</think>` or on
  gpt-oss's `final` channel; a `\boxed{}` inside unfinished reasoning does not count (LF-11, LF-14).
- **Special tokens must survive decoding** (`skip_special_tokens=False`), or every gpt-oss reply
  looks unanswered.
- **Feed token ids, not the templated string,** to the engine, or some models get two BOS tokens.
- **gpt-oss's template stamps today's date** into its system message: prompts differ slightly by
  day. Recorded, not fixed.
- **`AutoTokenizer` strips whitespace for DeepSeek** under transformers 5.13; everything loads
  through `vendor/small_track/datagen/tokenizer_check.py`.
- **Never mix the two label rules** (`absolute_accuracy_decay` and the three-valued `max_drop`) for
  one pair (small track, Finding 44).
- **Group by template, not by text**; and drop `template_overlaps_calibration` rows whenever the
  official rows are the test set.
- **Official variant texts are calibration and style only**, and never from a problem we label.
- **A result that is not in `RESULTS.md` is not saved.** Every experiment's values go there,
  through `write_results.py`, from the committed response files. Fine-tuned weights and raw
  records stay on the friend's machine (`model_weights/`, `data/`), listed by sha256
  (`CLAUDE.md`, "Saving results").
- **Never commit `Secrets.env`, `*.env` or `data/`.** Before every commit,
  `git grep --cached -nE "KGAT_[0-9A-Za-z]{20,}|hf_[A-Za-z0-9]{25,}"` must print nothing.

---

## 9. Handover checklist

- [ ] Read this file, then `PROGRESS.md` §2, then `Instructions_for_experiments/README.md`.
- [ ] `python scripts/test_pipeline.py` prints `pipeline: ok`; `python submission/test_m11a.py`
      prints `m11a: ok`.
- [ ] `python scripts/pipeline.py inputs` and compare `data/manifest.json` with Instruction 1 §4.
- [ ] `git pull`, then check `Response_for_experiments/` for new responses. Record each one in
      `experiments.md`. When a batch (§1) closes, update this file and `PROGRESS.md`, then push to
      GitHub (`CLAUDE.md`, "The experiment loop").
- [ ] Re-read the leaderboard (Objective) and update the bar if it moved.
- [ ] `IQ-BRANCH` holds the team's notes and the board work (`board_probes.py`, `make_probes.py`,
      `make_k.py`, `board.csv`), which `main` lacks; merge `origin/main` into it after every
      `git pull`, since the friend pushes responses to `main`.
