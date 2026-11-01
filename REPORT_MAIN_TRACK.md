# Main Track sections for the joint report

Draft of 1 Nov 2026, to merge into the joint report (`PAPER_DRAFT/PAPER.md` in the small track's
repository). Numbers come from `RESULTS.md`, or are outside readings marked with source and time.
`LF-n` cites a finding in `PROGRESS.md`.

## Merge notes (not part of the report)

1. **Name both IDs in the form: `1010961, 1010444`.** `leaderboard_submission_ids` takes one or two
   IDs, from either track (the small track's reading of the form, 31 Oct). The small track's plan
   puts 1010961 first and leaves the second open. If the second is not 1010444, the Main Track is
   not ranked.
2. **One question is still open.** The organizers say "the final score is the best of the 2
   nominations" (`getting-started` issue #6, read 1 Nov 11:33 UTC). They do not say whether the two
   span both tracks. `PLAN.md` §7, item 5 has the question ready to send.
3. **The body limit is 5 pages, anonymized, in the NeurIPS template.** Part 1 is about one page.
   `PAPER.md` is about 18,000 words and shows an author's name, an email and a repository with the
   team's name, so it needs cutting and anonymizing. Its `README.md` still says 15 Nov and "no Main
   Track content". This draft does not touch that repository.
4. **Name clash.** `PAPER.md` §6.12's E66 is the 64k-cap refit. This file's E66-main is a different
   experiment, so Part 1 calls it "the broadcast".
5. **Section numbers.** §4, §4.2 and §4.3 below are `PAPER.md`'s current numbers. Update them after
   the cut.
6. **Re-read the board after Codabench closes**, and replace the reading in Part 1.
7. **The AI use statement must cover the Main Track too.** Claude Code drafted these sections and
   wrote much of this repository's code and documents (the commits' `Co-Authored-By` lines). The
   form's checklist has to match it.
8. **Fill in `[CODE]`:** an anonymized repository link, or a ZIP of at most 50 MB.
9. **The White-Box tick covers 1010444.** Part 1 says plainly that gpt-oss's verdicts have no
   white-box part.

---

## Part 1: main body

### The Main Track

The Main Track adds `openai/gpt-oss-120b`, at three reasoning efforts, to the four small models,
which makes seven (model, effort) cells. We nominate submission **1010444** (LF-35). On the small
models it is E64 unchanged (§4). On gpt-oss it answers one constant per effort, spurious at low and
robust at medium and high, and never loads the model, so gpt-oss's 11 of the 21 validation cases get
no white-box signal. We could not load it: in the published image the checkpoint dequantizes to
217.6 GiB against a 94.97 GiB card, and a probe of the evaluation image found the MXFP4 kernels not
cached (LF-21, LF-40).

It scores **14 of 21** hidden validation cases (0.67), with 0 invalid predictions and 0 timeouts.
The whole run takes 59.9 s, because each small-model case needs one model load and one forward pass.
At our last reading, 21 users had a higher best score and 14 tied with ours; the top score was 1.00
(Codabench API, 1 Nov 2026, 11:31 UTC, before the close; LF-42).

**White-Box ablation.** The protocol was frozen before any text-length number was computed. Every
arm uses one rule: a problem is robust if its signal is at or below its cell's quantile over the 36
official problems. Only the small models' signal changes (LF-38, LF-39).

| Small-model signal | Board, of 21 | Official small-model rows, of 34 | AUC on those rows |
| --- | --- | --- | --- |
| E64's hidden-state read-out | **14** | **28** | 0.883 [0.706, 1.000] |
| None: one constant per cell | 12 | 18 | n/a |
| Problem length in characters, no model loaded | 12 | 24 | 0.529 [0.216, 0.944] |

On the official rows, the read-out's accuracy beats the constants by +0.294 [+0.062, +0.519] and
length by +0.118 [+0.024, +0.259] (template-bootstrap 95% CIs). On the board, it changes two cases
against the constants, one Skywork and one Olmo, and both changes are right. Both results need
caution: the small track read these official rows when it chose E64, so they are not a clean test,
and two cases of 21 is thin evidence.

**Three negative results.**

*Broadcasting the read-out to gpt-oss adds nothing measurable.* On the official labels, all 11
problems labelled for two or more models get one label across those models (LF-12). So we
pre-registered a variant that reads gpt-oss's problems with Qwen's read-out, at one cutoff per
effort. It ranks the 37 official gpt-oss rows well (AUC 0.853 [0.663, 0.980]), but its decisions
barely beat the constants: 26 rows right against 25, and 8 against 11 on the 19 rows E64's selection
never read (LF-36). On the board it also scores 14, because the two gpt-oss cases it changes cancel
(LF-37). Its protocol named it our prize ID on that tie. We overrode the protocol after these
readings and nominate 1010444, which ran faster (59.9 s against 122.2 s) and carries the whole
measured effect (LF-41).

*Within-batch rankings stop working when each call holds one problem.* The harness made that change
on 15 Oct, which turns any rank within a batch into a constant. One ZIP scored 15 of 21 before the
change and 12 after it. Five more ZIPs of that series scored 11 and 12 per case, as predicted
(LF-33, LF-40).

*Our own labels failed both pre-registered gates.* We wrote rewrites in the official families and
labelled 507 (problem, cell) pairs. Rewrite survival was 0.741 to 0.882 in the four LLM-written
families, against a bar of 0.90 (LF-28). Agreement with the official labels reached a kappa of 0.200
against a bar of 0.4, on only 24 rows (LF-29). Only 37 of our 96 problems got one label across all
cells (LF-30). The nominated ID reads none of these labels.

---

## Part 2: limitations (outside the page limit)

- **14 of 21 is not a clean estimate.** Eight constant probes on the same 21 cases chose the gpt-oss
  constants (LF-24), so the score includes constants fitted to the cases that score them. One case
  is worth 0.048.
- **The gpt-oss constants may not transfer.** The board is 10 robust of 21, while the official rows
  are 52 robust of 71. The low constant is right on 2 of the 7 official low rows, where always-robust
  is right on 5 (LF-36). The private set holds 30–50 new questions (organizers, `getting-started`
  issue #6, read 1 Nov; LF-42).
- **The white-box claim covers the small models only.** gpt-oss's verdicts depend on the cell alone.
- **The official small-model rows are not a clean test** (LF-38). The small track read them when it
  chose E64, and they also set E64's direction (§4.3). E64's cutoff shares come from validation
  balances (§4.2).
- **The ablation has one black-box arm.** Length is the only surrogate we tried, and there is no
  shuffled read-out arm (`protocols/WHITEBOX_ABLATION_PROTOCOL.md` §5).
- **Our ID departs from a pre-registered rule.** The override came after the board and ablation
  readings, and both IDs score 14, so no score decided it
  (`protocols/E66_MAIN_PROTOCOL.md` §8, LF-41).
- **The loading result is ours, not the organizers'.** The starter kit's README says gpt-oss fits and
  loads in about 4 s. We have no organizer answer that explains the difference (LF-21).
- **The label gates are weak as well as failed.** The kappa's CI is [0.000, 1.000] on 24 rows. All 16
  of our robust labels match the official ones, while 6 of our 8 spurious labels do not (LF-29). The
  human half of the rewrite gate (50 variants) has not been read (LF-28).
- **The broadcast's cutoffs rest on 3 to 5 board cases per effort.** Its high cutoff calls a third of
  the problems spurious, but 13 of the 15 official high rows are robust (LF-36).

---

## Part 3: appendix

### A.1 The nominated rule, per cell

Cases, robust counts and the constants' scores are from `scripts/board_probes.py`. The read-out's two
changes are both right (LF-38), which gives the last column.

| Cell | Board cases | Robust | Constant | Constant right | `p` | Read-out cutoff | Nominated ID right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3.5-4B | 2 | 1 | robust | 1 | 0.600 | 10.386 | 1 |
| Skywork-OR1-Math-7B | 3 | 1 | spurious | 2 | 0.333 | 9.969 | 3 |
| Olmo-3-7B-Think | 2 | 1 | spurious | 1 | 0.333 | 9.944 | 2 |
| DeepSeek-R1-0528-Qwen3-8B | 3 | 1 | robust | 1 | 0.667 | 10.392 | 1 |
| gpt-oss-120b low | 5 | 2 | spurious | 3 | n/a | n/a | 3 |
| gpt-oss-120b medium | 3 | 2 | robust | 2 | n/a | n/a | 2 |
| gpt-oss-120b high | 3 | 2 | robust | 2 | n/a | n/a | 2 |
| **All** | **21** | **10** | | **12** | | | **14** |

### A.2 Reproducing it

The code is at `[CODE]`.

- **Bundle:** `dist/solution-e64-main.zip`, sha256
  `44909bd75820f35a1f1618362d72881f61390ba2254a2474692eab2698cd9281`. Its members are
  `e64_difficulty.npz`, `solution.py`, `system_prompt.txt` and `tokenizer_check.py`.
- **Source:** the small track's E64 bundle, sha256
  `665f86ddd28730c2a232fba6b19ab2f7073018209a58a0ecf12880f3bd6ab220`, vendored unchanged. The build
  drops `small.txt`, adds one gpt-oss branch to `solution.py`, and copies every other member byte for
  byte.
- **Training data and code:** §4.3. No robustness label enters the fit, and the Main Track fits
  nothing new.
- **Time limit:** the organizers enforce 160 s per call in the final run (issue #6, read 1 Nov;
  LF-42). A
  small-model case took about 6 s on the board, and a gpt-oss case about 0 s (LF-35).

```bash
python submission/make_e64_main.py       # must print: e64-main: ok
python submission/make_ablation_text.py  # must print: ablation-text: ok
python scripts/e66_gate.py               # the broadcast's gate
python scripts/whitebox_ablation.py      # the ablation
python scripts/board_probes.py           # the board's scores as cases of 21
python scripts/write_results.py          # regenerates RESULTS.md
```

### A.3 The board runs this report uses

These are outside readings from Codabench, kept in `submission/board.csv` and `submission/logs/`.
Each run has 0 invalid predictions and 0 timeouts. 1013643 is the nominated ZIP again, with the same
21 predictions and the same 14.

| Run | Submission | Right, of 21 | Seconds |
| --- | --- | --- | --- |
| Read-out, gpt-oss constants (**nominated**) | 1010444 | 14 | 59.9 |
| Read-out, gpt-oss broadcast | 1013026 | 14 | 122.2 |
| Constants only | 991062 | 12 | 62.0 |
| Length, gpt-oss constants | 1013902 | 12 | 1.9 |
| Length, gpt-oss length | 1013913 | 9 | 2.4 |
| Token NLL (reference; the award excludes it) | 1010405 | 13 | 47.5 |

### A.4 The ablation on all official rows

`train-main-v2` at `23791d9b`, with 95% CIs from 2,000 template resamples (LF-38). In the "All,
nominated ID" row, gpt-oss answers its constants in every arm.

| Population | Rows | Robust | Constants right | Read-out right | Length right | Read-out − constants | Read-out − length |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Small-model rows | 34 | 24 | 18 | 28 | 24 | +0.294 [+0.062, +0.519] | +0.118 [+0.024, +0.259] |
| gpt-oss rows, broadcast | 37 | 28 | 25 | 26 | 27 | +0.027 [−0.205, +0.231] | −0.027 [−0.194, +0.118] |
| All, nominated ID | 71 | 52 | 43 | 53 | 49 | +0.141 [+0.033, +0.258] | +0.056 [+0.013, +0.121] |
| All, broadcast | 71 | 52 | 43 | 54 | 51 | +0.155 [−0.014, +0.312] | +0.042 [−0.048, +0.149] |

On the gpt-oss rows, the read-out's AUC is 0.853 [0.663, 0.980] and length's is 0.762 [0.553, 0.918],
so length ranks them almost as well.

### A.5 The broadcast, per effort

The cutoff is the board's robust share in that cell, as a quantile over the 36 official problems.
The protocol was frozen before any cutoff or score was computed (LF-36).

| Effort | Rows | Robust | `p` | Cutoff | Broadcast right | Constants right | Always-robust right |
| --- | --- | --- | --- | --- | --- | --- | --- |
| low | 7 | 5 | 0.400 | 10.116 | 6 | 2 | 5 |
| medium | 15 | 10 | 0.667 | 10.413 | 11 | 10 | 10 |
| high | 15 | 13 | 0.667 | 10.413 | 9 | 13 | 13 |

On the 19 rows whose problem has no labelled small-model row, its AUC is 0.648.

### A.6 The labelling programme

One generator wrote candidate rewrites, and a panel of three other model families re-solved them. A
candidate counted only if every panel model's majority answer was the problem's answer (LF-28).

| Family | Verified | Confirmed | Survival (bar 0.90) |
| --- | --- | --- | --- |
| rephrase | 465 | 410 | 0.882 |
| distract | 480 | 394 | 0.821 |
| rename | 422 | 326 | 0.773 |
| domain | 351 | 260 | 0.741 |

- **Labels:** 507 (problem, cell) pairs over 96 problems, 370 of them robust, under the organizers'
  `max_drop` cuts.
- **Agreement across cells:** only 37 problems get one label across all their cells. A problem's
  majority label scores 0.826 on these labels, against 0.986 on the official ones (LF-12, LF-30).
- **Gate against the official labels:** leave-one-template-out kappa 0.200 [0.000, 1.000] on 24 rows,
  and `max_drop` Spearman 0.224 [−0.128, 0.619] on 25 rows. All three conditions fail (LF-29).
- **Generalisation check:** none of the eight rankings tested on these labels has a CI lower bound
  above 0.5. Familiarity on the small models scores 0.463 [0.351, 0.575] over 203 pairs (LF-31).

These failures do not separate noisy labels from absent signal. We report them as failures.
