# vendor/small_track

The small track is a separate project in its own repository,
`https://github.com/farhanishraq17/AIMO-Interpretability-Challenge---Team-BakeNekos`. This folder
holds byte-identical copies of the small-track files this repository uses, taken at the split:
commit `9ec200c` of that repository, folder `AIMO - Interpretability - Small Models track/`, at the
same relative paths.

| File | Used by | Why |
| --- | --- | --- |
| `COMPETITION.md` | `COMPETITION.md` | the long-form competition brief, shared by both tracks |
| `datagen/perturb/answers.py` | `scripts/write_results.py` | the `\boxed{}` grader |
| `submission/e27d-familiarity/solution.py` | `submission/make_m11a.py` | the policy M11a edits and ships |
| `datagen/tokenizer_check.py` | `submission/make_m11a.py` | shipped inside the M11a ZIP |

Do not edit these here; they are this repository's own from now on. Changes in the small track do
not flow here unless someone copies them over on purpose, then rebuilds with `make_m11a.py` and
checks with `test_m11a.py`.

**Referenced but not copied:** `PLAN.md` §4 Lane A reuses `datagen/perturb/transforms.py` and the
output schema of `datagen/perturb/label.py`. Take both from commit `9ec200c` and copy them here
when that lane starts:

```bash
git clone https://github.com/farhanishraq17/AIMO-Interpretability-Challenge---Team-BakeNekos small
git -C small checkout 9ec200c
```
