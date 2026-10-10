# Responses to the experiment instructions

One response per instruction in `../Instructions_for_experiments/`, written by the teammate who
runs it:

- `response_<n>.md`: the report, in the section order its instruction's last section gives.
- `response_<n>/`: the small result files that instruction lists (summaries, graded tables without
  text, labels, metadata, the runner code). Never `data/`, never raw records, never secrets.

Raw records and feature arrays are too large for git. They go to the private Hugging Face dataset
repository `aimo-main-track-artifacts`, one folder per instruction, and each response gives the
repository id, the folder, the commit and every file's sha256.

`response_1/max_tokens.json` is read by every later instruction, so it is the one file that must
land before Instruction 2 starts.
