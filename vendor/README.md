# vendor/small_track

Byte-identical copies of the small-track files this repository imports, taken from
`AIMO-Interpretability-Challenge---Team-BakeNekos` at commit `9ec200c`
(`AIMO - Interpretability - Small Models track/`, same relative paths). They were last changed
there in `fdd47c2`.

| File | Used by | Why |
| --- | --- | --- |
| `datagen/perturb/answers.py` | `scripts/write_results.py` | the `\boxed{}` grader |
| `submission/e27d-familiarity/solution.py` | `submission/make_m11a.py` | the policy M11a edits and ships |
| `datagen/tokenizer_check.py` | `submission/make_m11a.py` | shipped inside the M11a ZIP |

Do not edit these here. If the small track changes one, copy it over again and rebuild:
`make_m11a.py` then `test_m11a.py`.
