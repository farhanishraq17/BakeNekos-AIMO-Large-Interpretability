# vendor/small_track

The small track is a separate project in its own repository,
`https://github.com/farhanishraq17/AIMO-Interpretability-Challenge---Team-BakeNekos`. This folder
holds byte-identical copies of the small-track files this repository uses, taken at the split:
commit `9ec200c` of that repository, folder `AIMO - Interpretability - Small Models track/`, at the
same relative paths.

| File | Used by | Why |
| --- | --- | --- |
| `COMPETITION.md` | `COMPETITION.md` | the long-form competition brief, shared by both tracks |
| `datagen/perturb/answers.py` | `scripts/pipeline.py`, `scripts/write_results.py` | the `\boxed{}` grader |
| `submission/e27d-familiarity/solution.py` | `submission/make_m11a.py` | the policy M11a edits and ships |
| `datagen/tokenizer_check.py` | `submission/make_m11a.py`, `jobs/forward.py` | shipped inside the M11a ZIP; the tokenizer guard for every model load |
| `dist/solution-e63-official-quantile-small/solution.py` | `submission/make_e63_main.py` | copied on 27 Oct, from small-track commit `130ad5b`: the `solution.py` inside that ZIP (its `tokenizer_check.py` is byte-identical to the copy above), the per-problem rule E63-main ships (LF-34) |
| `runs/e64/predicted_difficulty.csv` | `submission/make_e66_main.py`, `scripts/e66_gate.py` | copied on 27 Oct from the small track's working tree, where `runs/` is git-ignored: written by `train/eval_e64.py` 4 minutes before commit `bb89bdd` built the ZIP below (sha256 `4c7026a1…5dcdd6`). E64's predicted difficulty, 548 problems × 4 models; E66-main's cutoffs and gate read it, and the gate checks it against the ZIP's own cutoffs (LF-36) |
| `dist/solution-e64-difficulty-small.zip` | `submission/make_e64_main.py` | copied whole on 27 Oct, from small-track commit `bb89bdd` (sha256 `665f86dd…ab220`): the per-problem difficulty rule E64-main ships (LF-35); its ridges are a 5 MB `.npz` |

Do not edit these here; they are this repository's own from now on. Changes in the small track do
not flow here unless someone copies them over on purpose, then rebuilds with `make_m11a.py` and
checks with `test_m11a.py`.

Nothing else is borrowed. The labelling programme (rewrite families, grading, labels) is this
repository's own `scripts/pipeline.py`; it does not reuse the small track's `datagen/perturb/`
toolkit, whose families (modulus, LaTeX-to-text, premise reorder) are not the official ones.
