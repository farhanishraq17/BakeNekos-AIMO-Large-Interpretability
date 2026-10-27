# The White-Box ablation: E64-main and E66-main with and without the hidden-state read-out

Status: **pre-registered 27 October 2026, before any number for the text-only arm was computed on
any population.** Code: `scripts/whitebox_ablation.py` (the analysis, a `RESULTS.md` section) and
`submission/make_ablation_text.py` (the two text-only ZIPs and their CPU checks). Anything changed
after the first text-only number is read is an amendment, dated in §8.

**Already seen before this was written:**
- **Board readings** (`submission/board.csv`, `submission/logs/`): 991062 = 12/21, 1010405 (E63-main)
  = 13, 1010444 (E64-main) = 14, 1013026 (E66-main) = 14, and each run's per-case predictions.
  991062's predictions equal E64-main's fallback constants on all 21 cases. Against them:
  - E64-main changes two small-model cases;
  - E66-main changes two more, both gpt-oss low;
  - E63-main changes one.
- **Official rows:** E64's AUC 0.883 on the 34 labelled small-model rows (small track, D2), and
  E66's gate on the 37 gpt-oss rows (LF-36). The row counts per model, but no label, were read
  again on 27 Oct.
- No problem length was computed or looked at.

## Why

The White-Box Award requires "an ablation with vs. without the white-box component" for each ID
that ticks it (`COMPETITION.md` §3). Both Main IDs tick it: E64-main (1010444) and E66-main
(1013026). Their white-box component is E64's read-out: the scored model's prompt hidden states,
mean-pooled per layer, through per-layer ridges fitted to Qwen's log trace length, averaged over
layers. The ablation holds the rest of the rule fixed and changes only that component.

## 1. The arms (frozen)

The rule in every arm: a problem is robust iff its signal is at or below the `p` quantile
(`numpy.quantile`, linear) of the same signal over the 36 `train-main-v2` problems. `p` is E64's
`p_m` for a small model (Qwen 0.6, Skywork 1/3, Olmo 1/3, DeepSeek 2/3) and E66's `p_e` for gpt-oss
(low 2/5, medium 2/3, high 2/3).

| Arm | Small models | gpt-oss | What it is |
| --- | --- | --- | --- |
| **WB** | E64's read-out, the model's own ridges | E64-main: K1's constants. E66-main: Qwen's read-out | the shipped IDs |
| **NONE** | the cell's constant: Qwen and DeepSeek robust, Skywork and Olmo spurious | K1's constants: low spurious, medium and high robust | the component removed. The rule's own fallback, the majority side of each `p` |
| **TEXT** | the problem's length in characters after whitespace normalisation (`len(" ".join(text.split()))`; longer = harder) | E64-main: K1's constants. E66-main: the same length, at `p_e` | a black-box surrogate of the same signal: no model is loaded |

TEXT keeps WB's population, quantile and direction, so the only change is where difficulty comes
from. Its direction is fixed here and is not flipped if it reads backwards.

## 2. Populations and metrics

**B. The board** (21 hidden validation cases; outside readings from Codabench):
- WB and NONE are measured already: E64-main 1010444, E66-main 1013026, NONE 991062.
- TEXT needs two uploads, to the Main task (36237) only, after the user's go-ahead. They are
  `dist/ablation/ablation-e64-main-text.zip` and `dist/ablation/ablation-e66-main-text.zip`. Neither
  is ever named in the report as a prize ID.
- Reported per arm: cases right, and the cases each arm changes against NONE, per (model, effort)
  cell.
- E63-main (1010405, token NLL) is shown beside them as the logprob-only reference the award
  excludes. It is not an arm.

**O. The official rows:** `train-main-v2` at revision `23791d9b`, the 71 labelled rows (three-valued
rule), grouped by template for every CI.
- O-small: the 34 small-model rows (E64-main's component).
- O-gptoss: the 37 gpt-oss rows. Here WB-E64 equals NONE, and WB-E66 is E66's read-out.
- Reported per arm and population:
  - rows right;
  - the AUC of minus the signal (WB, TEXT), with a template-bootstrap 95% CI;
  - the paired differences WB − TEXT and WB − NONE in accuracy, each with a template-bootstrap 95%
    CI.
- The bootstrap is `familiarity_check.py`'s: 2,000 resamples of templates, seed 0.

**Caveats, stated with every number:**
- O-small is the small track's D2. The small track read it when it chose E64, so it is not a clean
  test of the small-model component.
- O-gptoss was read once, by E66's gate.
- B is 21 cases; one case is 0.048.

## 3. What it decides

- **No gate, and nothing ships from it.** The ablation is reported whatever it shows, in the joint
  report's White-Box section and in `RESULTS.md`.
- The report states the component's effect as measured here, a null or negative one included.
  If TEXT matches or beats WB, the report says so.
- Neither the shipped IDs nor the ablation's arms change after a number is read.

## 4. Checks before any upload (C1, CPU, on each built ZIP)

- The members equal E64-main's, with no `small.txt`. Every member but `solution.py` is
  byte-identical.
- No call loads a model.
- Each small model splits exactly at its length cutoff: the floor of the cutoff is robust, one
  character more is spurious.
- gpt-oss gives:
  - in the E64 ZIP, K1's constants at low, medium and high;
  - in the E66 ZIP, the same exact split at each effort's length cutoff;
  - in both, robust at `default` without loading anything.
- An empty list returns an empty list.

## 5. Not done

- No other black-box surrogate (token counts, a text model, a ridge on text features). The training
  set of E64's ridges is the small track's, not in this repository.
- No shuffled-read-out arm.
- No change to `p_m`, `p_e`, the 36 or the direction after any number is read.
- No use of `train-main-v2` revision `25e45665`.

## 8. Amendments

None.

## 9. Recorded before the first number

| Field | Value |
| --- | --- |
| E64-main | `dist/solution-e64-main.zip`, sha256 `44909bd75820f35a1f1618362d72881f61390ba2254a2474692eab2698cd9281`; submission 1010444 |
| E66-main | `dist/solution-e66-main.zip`, sha256 `4ac82cbf8e0c8292d1d23b79f0e2081fce4a68a7e734292ea93f6140623f05fc`; submission 1013026 (1010992 stuck in scoring) |
| NONE on the board | submission 991062 (`k6-olmo-unfamiliar-main.zip`, per case) |
| E64's difficulty table | `vendor/small_track/runs/e64/predicted_difficulty.csv`, sha256 `4c7026a1901608e87ab0f94f1f82db2e28a82414ed989914e652e13f485dcdd6` |
| `train-main-v2` | revision `23791d9b120132087877b0459f953d5959fc8455`, `data/train-00000-of-00001.parquet` sha256 `bedfb551ea0f4d95d5e70e1df7cf61395ce2d36eeba2869aba6a90fc3c198824`; 82 rows, 36 problems, 71 labelled rows (Qwen 12, Skywork 3, Olmo 9, DeepSeek 10, gpt-oss 37) |
| Stack | Python 3.13.3, numpy 2.5.3, pandas 3.0.3 (the repo's `.venv`), CPU only |
| Pre-registration commit | the commit that adds this file, on `IQ-BRANCH`, before `scripts/whitebox_ablation.py` and `submission/make_ablation_text.py` exist |
