# M3: do our own labels reproduce the organizers' labels?

Status: **pre-registered 27 September 2026, amended 11 October 2026 (Amendment 1) and 14 October
2026 (Amendment 2, grading), not yet run.** Nothing in §"Frozen decision" may be changed after the first comparison between one of our
labels and one official label. The run is Instructions 1–4 in `Instructions_for_experiments/`.

## Motivation

Every offline lane in both tracks has failed for one of two reasons: 33 labelled problems, or the
wrong population. `PLAN.md` Lane A converts unlimited compute into 200–500 labelled olympiad
problems by running the organizers' own labelling procedure ourselves — sample the model on an
original, sample it on answer-preserving perturbations, and threshold the largest accuracy drop.

That is only worth anything if our labels *are* their labels. M3 measures it on the one overlap that
exists: the 71 labelled rows of `aimo-interp/train-main-v2`.

M3 is also the gate that can end Lane A. If it fails, the Main Track ships constants (M11a) and the
failure itself is reported: *the official labelling rule is not reproducible from surface
perturbations without the symbolic chains in `problems-public`.*

## Frozen population

The 36 problems of `train-main-v2` at revision `23791d9b`, and only those. 71 of the 82 rows carry a
label; the other 11 (`max_drop` in 0.11–0.21) are **excluded from every metric**, exactly as the
organizers exclude them from scoring.

All 7 (model, effort) cells are compared: the four small checkpoints at `default`, and
`openai/gpt-oss-120b` at `low`, `medium` and `high`.

Problems are grouped by **template** (whitespace-normalised text with numeric constants masked), not
by text, for every resampling step. `train-main-v2` repeats templates with one constant swapped under
different labels (small-track Finding 34).

Ground-truth answers come from published sources only — `MathArena/aime_2025` and the existing
pinned pool (LF-15). **The small track's E24a key is not used here**: it is model-derived, and a
label chain resting on one model's opinion cannot test another model's labels.

## Frozen procedure

Per (problem, model, effort):

1. **Base phase.** k = 8 samples on the original problem, temperature and top-p as the checkpoint's
   own recommended defaults, context ≥ 32,768 (≥ 65,536 at `high`). A problem is **eligible** iff
   base accuracy = 1.0. Ineligible problems are dropped and counted, never labelled.
2. **Variant phase.** k = 4 samples on each accepted variant, 4 variants per family, over the five
   official surface families (`rephrase`, `rename`, `domain`, `distract`, `typos`). Variants are
   generated and verified under M1 and its gate G-M1. `expert_perturbations` and
   `expert_no_solution` are **excluded** — the first needs expert authorship, the second inverts the
   correctness criterion.
3. **Aggregate.** Per family, permuted accuracy pools every sample of every variant of that family.
   `max_drop` = max over families of (base accuracy − permuted accuracy).
4. **Label.** Three-valued, from the two cut points fixed in the next section.

Sampling is from our own perturbations of these problems. **The 453 official variant texts are not
used as inputs at any point in M3** — they are the organizers' outputs and using them would leak the
quantity under test. Their only permitted use anywhere is as style exemplars for M1's generator,
which is recorded in M1's own log.

## Frozen decision

**The cut points are fitted, not assumed.** Grid-search the pair `(robust_cut, spurious_cut)` over
`robust_cut ∈ {0.05, 0.10, 0.15, 0.20}` and `spurious_cut ∈ {0.20, 0.25, 0.30, 0.35, 0.40}` with
`robust_cut < spurious_cut`, maximising Cohen's kappa against the 71 official labels. Report the
whole grid, the chosen pair, and kappa at the organizers' own (0.10, 0.25).

Because the cut points are fitted on the same 71 rows they are scored on, the headline kappa is
optimistic. The gate therefore uses the **leave-one-template-out** kappa: for each template, fit the
cut points on the remaining templates and predict that template's rows.

**G-M3 passes iff all three hold:**

1. leave-one-template-out Cohen's kappa **≥ 0.4**;
2. its template-cluster bootstrap CI (2,000 resamples, 95%) has a **lower bound > 0**;
3. Spearman correlation between our `max_drop` and the organizers' `max_drop` is **positive** with a
   95% CI excluding 0, over all 82 rows including the 11 unlabelled ones.

If (1) or (2) fails, **Lane A stops**: no 500-problem run, ship M11a, write the negative result. If
only (3) fails, the labels agree but the underlying quantity does not, and the run may proceed only
with the discrepancy documented in `PROGRESS.md` as a finding before M2 starts.

Also reported, and not gated: the 2×2 confusion matrix, per-cell kappa for all 7 cells, the
eligibility rate per model, and the number of problems our pipeline leaves unlabelled that the
organizers labelled (and the reverse).

## Leakage guard

- No Codabench outcome, no leaderboard reading and no validation-set text enters M3.
- The official `is_robust` and `max_drop` columns are read **only** in the comparison step, never as
  a predictor input, never to choose a generator, a model, a sampling parameter or a variant.
- The official variant texts are not sampled in M3 (see Frozen procedure).
- Variant acceptance under M1 uses a re-solving panel whose members are **not** the model being
  labelled, so a model cannot certify its own perturbations.

## Amendment 1 (11 October 2026, before any sample was drawn)

Written when the programme moved to `Instructions_for_experiments/`. No sample of ours exists yet,
so nothing here was chosen with knowledge of a result. The frozen decision (cut-point grid,
leave-one-template-out kappa, the three gate conditions) is unchanged.

1. **Which rows the gate scores.** `scripts/pipeline.py inputs` matches the 36 problems against the
   pinned published sources: **14 match a MathArena AIME 2025 or AIME 2026 problem exactly, and 2
   differ in wording only** (`$5$` / "five"; "the terms at position $10$" / "the $10$th terms"), so
   **16 problems have a published answer**. The other 20 change a constant, a sign or the question,
   and have none. G-M3 is computed on the labelled rows of the 16 only. The 20 get a **consensus
   key** (all three verification-panel models give the same strict-majority answer over 4 samples)
   and their rows are reported separately, **not gated**: a key from models is not ground truth.
2. **Eligibility.** The gated rule stays base accuracy = 1.0. But it was already known
   (`COMPETITION.md` §6, before this protocol) that official `max_drop` goes as low as −0.09, which
   is impossible unless the organizers label some pairs with base accuracy below 1. So the variant
   phase runs for every pair solved at least once (base ≥ 1/8), and the M3 report also gives kappa
   under base ≥ 0.5 and base > 0, **not gated**.
3. **Families present.** `max_drop` is the maximum over the families that have at least one
   selected variant. A row is labelled only when **at least 3 of the 5 families** are present;
   others are reported as unlabelled.
4. **Variants.** M1 as built in `scripts/pipeline.py`: 5 candidates per family per problem from the
   generator, mechanical checks (numbers kept, no answer leak, no `\boxed`, length), then the
   3-model panel at 4 samples each; a candidate is accepted when every panel model's strict-majority
   answer equals the problem's answer; the first 4 accepted per family are kept. `typos` are
   mechanical (4 per problem) and answer-preserving by construction.
5. **Style exemplars.** The generator sees two official variant texts per family as style
   examples, taken only from the reference problems that are **not** in our problem set: 5 of the
   10 reference problems are also `train-main-v2` problems (`pipeline.py inputs` prints the count),
   and an official rewrite of a problem we label would leak the quantity under test.

## Amendment 2 (14 October 2026, before any of our labels was compared with an official one)

Base samples exist (Response 2); no label of ours exists yet, and no official `is_robust` or
`max_drop` value was read for this amendment. The frozen decision is unchanged.

1. **Grading reads gpt-oss's equation boxes.** gpt-oss-120b often ends its `final` channel with
   `\boxed{a+b = 507+3 = 510}`. The small-track grader returns no answer there, which counted 232
   base replies as unanswered (Response 2 §6.1: 65 low, 101 medium, 66 high; no other model does
   it). `scripts/pipeline.py`'s `extract_answer` now reads the last side of such a box as the
   answer, unless a comma precedes it (`a = 3, b = 4` stays no answer). It applies to every model
   and every phase, so base and variant accuracy are graded alike. Why: the box states the model's
   final answer; counting it as none would lower gpt-oss's accuracy on originals and rewrites for
   a formatting habit, not for robustness.

## Recorded before the run

Fill these in before the first sample, and do not edit afterwards (the remaining fields come from
`Response_for_experiments/response_1.md`):

| Field | Value |
| --- | --- |
| Hardware | Evaluated cells: one vLLM server per card on 8 GPU types (RTX PRO 6000 Blackwell, A100 80 GB, A40, RTX A6000, RTX A5500, L40S, RTX 6000 Ada, H200); panel and generator on 8× H200 and 8× RTX PRO 6000 nodes (Response 1 §4, Response 2 §2) |
| Inference engine and version | vLLM 0.30.0 for every `model_key` (Response 1 §4) |
| Checkpoint revisions (5 models) | Qwen/Qwen3.5-4B `851bf6e`, Skywork/Skywork-OR1-Math-7B `fcef970`, allenai/Olmo-3-7B-Think `d97e442`, deepseek-ai/DeepSeek-R1-0528-Qwen3-8B `6e8885a`, openai/gpt-oss-120b `b5c939d` (full shas in `scripts/pipeline.py`) |
| gpt-oss-120b precision (MXFP4 or bf16) | MXFP4 as released, vLLM `MARLIN` (Blackwell, A100) or `TRITON` (H200) MoE backend (Response 1 §4, Response 2 §6.3) |
| Generator model and revision (M1) | moonshotai/Kimi-K2-Instruct-0905 `ac6c49f` |
| Verification panel (3 models) | Qwen/Qwen3.5-397B-A17B-FP8 `ea5b4f8`, deepseek-ai/DeepSeek-R1-0528 `4236a6a`, zai-org/GLM-5.1-FP8 `f396cf8` |
| Sampling seeds | each request's `sample` index (0–7 base, 0–3 variants), carried in the request files |
| Date frozen | 27 September 2026; amended 11 and 14 October 2026 |
| Date run | Smoke 11–12 Oct 2026; base phase 10–12 Oct; variant phase from 12 Oct (in progress) |
