# Responses to the experiment instructions

One response per instruction in `../Instructions_for_experiments/`, written by the teammate who
runs it:

- `response_<n>.md`: the report, in the section order its instruction's last section gives.
- `response_<n>/`: the small result files that instruction lists (summaries, graded tables without
  text, labels, metadata, the runner code). Never `data/`, never raw records, never secrets.

Raw records and feature arrays are not committed. They stay on the teammate's machine
(`data/records/`, `data/features/`), kept and never deleted, and each response lists every file
with its sha256. The values that matter come from the small files here: the team's
`scripts/write_results.py` reads them into `RESULTS.md`, which is where results are saved.

`response_1/max_tokens.json` is read by every later instruction, so it is the one file that must
land before Instruction 2 starts.
