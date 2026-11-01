# E66-main: E64's difficulty, broadcast to gpt-oss

Status: **pre-registered 27 October 2026, before any E66 cutoff was computed and before any official
gpt-oss label was compared with predicted difficulty.** Code: `scripts/e66_gate.py` (P1, G1, G2,
R1–R3) and `submission/make_e66_main.py` (cutoffs, ZIP, C1). Anything changed after the first
number is read is an amendment, dated in §8.

**Already seen before this was written** (26 Oct, while choosing the next step, scratchpad only):
on the 37 labelled gpt-oss rows of `train-main-v2`, K1's per-effort constants are right on 25 and
always-robust on 28. Where a small model's labels on the same problem agree, gpt-oss's label
matches them on 18 of 18 rows. No predicted difficulty was looked at against any gpt-oss label.

## Motivation

Per case (LF-33), E64-main's 11 gpt-oss cases answer K1's per-effort constants and get 7 right
(LF-35). Its 10 small-model cases score 7 with E64's per-problem rule, against 5 for K1's constants.
Robustness is a property of the problem (LF-12), and on the official rows gpt-oss's label agrees
with the small models' label wherever both exist. E64's read-out scored AUC 0.883 on the 34
small-model official rows (small-track D2). So gpt-oss's problems get Qwen's E64 read-out too.
Every verdict then depends on a hidden-state read-out, which is what the White-Box Award's
ablation asks for (`COMPETITION.md` §3).

## 1. The rule (frozen)

- **Small models:** E64 unchanged, as in E64-main (submission 1010444).
- **`openai/gpt-oss-120b` at `low`, `medium` and `high`:** load `Qwen/Qwen3.5-4B`, the model whose
  trace length the ridges were fitted to and the cheapest of the four. Read the problem's difficulty
  with E64's Qwen arrays, exactly as E64's Qwen path does. The problem is robust iff that
  difficulty is ≤ `c_e`.
- **`c_e`:** `numpy.quantile` (default, linear) of Qwen's predicted difficulty over the 36
  `train-main-v2` problems (revision `23791d9b`: E64's calibration population, no label read), at
  `p_e` = the board's robust share in that gpt-oss cell, per case: **low 2/5, medium 2/3, high
  2/3** (cell sizes from 991062's log, robust counts from the batch-era d; `board_probes.py`,
  RESULTS.md). This is E64's own rule, a per-cell `p_m` from the probe balances, applied to
  gpt-oss's three cells.
- **Predicted difficulty of the 36:** E64's table, `runs/e64/predicted_difficulty.csv` in the small
  track (written by `train/eval_e64.py` 4 minutes before commit `bb89bdd` built the ZIP; 548
  problems × 4 models; sha256 `4c7026a1901608e87ab0f94f1f82db2e28a82414ed989914e652e13f485dcdd6`),
  vendored byte for byte under `vendor/small_track/runs/e64/`. Its keys are the small track's
  `problem_key`: the first 16 hex digits of the sha1 of the whitespace-normalised text
  (`pipeline.key(text)[:16]`).
- **Fallbacks:** any failure in a gpt-oss call returns K1's per-effort constant (low `False`,
  medium and high `True`). A gpt-oss effort outside the three, such as `default`, returns `True`
  without loading anything, as in K1 and E64-main.
- No state across calls (CLAUDE.md invariant).

## 2. Checks

| id | check | rule |
| --- | --- | --- |
| P1 | the vendored table reproduces E64's shipped arrays: each small model's `p_m` quantile over the 36 equals its `{short}__cutoff` in the ZIP (abs diff ≤ 1e-5), and all 36 problems have a row | **must pass before G1 and G2 are read** |
| G1 | AUC of −(Qwen predicted difficulty) against the official label, on the 37 labelled gpt-oss rows, efforts pooled | **gate:** point AUC ≥ 0.60 (E64's D2 bar) |
| G2 | E66's decisions on the same 37 rows, against K1's constants on the same rows (25 correct) | **gate:** at least 26 of 37 correct |
| R1 | G1's 95% template-bootstrap CI (`pipeline.template_id`, `familiarity_check.template_ci`, 2,000 resamples) | reported |
| R2 | per effort: rows, robust, E66 correct, K1 correct, always-robust correct; the share of the 36 called robust | reported |
| R3 | G1 and G2 on the rows whose problem has no small-model row, which E64's D2 never read (the other rows are partly seen through D2) | reported |
| C1 | CPU, on the built ZIP: members (no `small.txt`); every member but `solution.py` byte-identical to E64's; gpt-oss loads Qwen and reads each effort's cutoff exactly (cutoff ± 0.01 gives robust, robust, spurious); the fallbacks; the real read-out finite; the small models unchanged | **must pass before any upload** |

## 3. Ship rule

- P1 fails: stop and fix the key mapping; G1 and G2 are not read.
- G1 or G2 fails: E66-main does not ship and is not uploaded; 1010444 stays the Main ID. The result
  is a Finding.
- G1, G2 and C1 pass: **one upload**, to the Main task (36237) only, after the user's go-ahead. A
  board read is a veto, never a selector:
  - **at least 14/21** (E64-main's score, `PLAN.md` §6 rule 1): E66-main becomes the Main prize
    ID;
  - **13 or fewer:** 1010444 stays.
- **Veto:** if the organizers answer that `are_robust` may not load a model other than the one it
  scores (`PLAN.md` §7, item 5), E66-main is withdrawn and 1010444 stays.

## 4. Runtime

Each gpt-oss case adds one Qwen load and forward pass, about 6 s (1010444's log). On the board that
is 21 cases at about 6 s each, about 126 s in all. G-M10's 1,800 s allows about 300 such cases.

## 5. Not done

- No `p_e`, scoring model, layer or cutoff changes after any number is read.
- No gpt-oss label enters a cutoff. The cutoffs come from the board's per-cell balance and the
  unlabelled 36 problems. The 37 rows are read once, for G1, G2 and R1–R3 (the CLAUDE.md leakage
  guard).
- No use of `train-main-v2` revision `25e45665`.

## 8. Amendments

- **1 Nov 2026: the team names E64-main (1010444) the Main prize ID, overriding §3.** §3 made
  E66-main (1013026) the ID on its 14/21 (LF-37). This is the team's decision after those reads,
  not a result of the rule, and §1, §2 and the measured results stand. E64-main also scores 14/21,
  so the board does not separate them. The reasons (LF-41):
  - ties rank by runtime (`COMPETITION.md` §3), and ingestion took 59.9 s against 122.2 s;
  - E66-main's gpt-oss read-out adds nothing measurable: 0 cases on the board and 1 row of 37 on
    the official rows (LF-37, LF-38);
  - E64-main loads only the model it scores, so §3's veto cannot reach it;
  - Codabench shows 1013026 as "Cancelled" (it keeps its 0.67), and 1010444 and its identical
    re-run 1013643 as "Finished".

## 9. Recorded before the first number

| Field | Value |
| --- | --- |
| E64's ZIP (`vendor/small_track/dist/solution-e64-difficulty-small.zip`) | sha256 `665f86ddd28730c2a232fba6b19ab2f7073018209a58a0ecf12880f3bd6ab220`, small-track commit `bb89bdd` |
| E64's difficulty table | sha256 `4c7026a1901608e87ab0f94f1f82db2e28a82414ed989914e652e13f485dcdd6` |
| `train-main-v2` | revision `23791d9b120132087877b0459f953d5959fc8455`, `data/train-00000-of-00001.parquet` sha256 `bedfb551ea0f4d95d5e70e1df7cf61395ce2d36eeba2869aba6a90fc3c198824` |
| Stack | Python 3.13.3, numpy 2.5.3, pandas 3.0.3 (the repo's `.venv`), CPU only |
| Pre-registration commit | the commit that adds this file, on `IQ-BRANCH`, before `scripts/e66_gate.py` exists |
