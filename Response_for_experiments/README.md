# Responses to the experiment instructions

One response per instruction in `../Instructions_for_experiments/`, written by the teammate who
runs it:

- `response_<n>.md`: the report, in the section order its instruction's last section gives.
- `response_<n>/`: the result files that instruction lists (summaries, graded tables, labels,
  metadata, the runner code). Never `data/` itself, never secrets.
- `response_<n>/raw/`: the raw records and feature arrays, gzip-compressed. Everything is kept
  and everything goes to GitHub.

`.gitattributes` sends every `raw/` folder (and `../model_weights/`) to Git LFS automatically; run
`git lfs install` once per clone. LFS takes files up to 2 GB each, so split anything larger with
`split -b 1900m <file> <file>.part-`. Each response lists every file and part with its sha256.

`response_1/max_tokens.json` is read by every later instruction, so it is the one file that must
land before Instruction 2 starts.
