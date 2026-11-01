# protocols/

A protocol is a **pre-registration**: the population, the procedure, the metric and the pass
threshold, written down *before* the run's output is looked at, and not edited afterwards.

Write one whenever a run's result will decide whether a lane continues. Skip it for plumbing.

Why this folder exists: the small track lost time twice to results that looked real and were
selection effects — a probe layer chosen on the data that scored it (its Finding 11), and a
threshold tuned on the 14 cases it was then evaluated on. A frozen gate is the cheapest defence,
and a gate that fails is a publishable result rather than a setback.

| File | Gate | Status |
| --- | --- | --- |
| `M3_PROTOCOL.md` | **G-M3** — do our own labels reproduce the organizers' 71? | Frozen 27 Sep 2026, amended 11 Oct (before any sample) and 14 Oct (before any label); **run 17 Oct: FAIL** (`scripts/m3_gate.py`, `PROGRESS.md` LF-29) |
| `E66_MAIN_PROTOCOL.md` | **G1, G2** — does Qwen's E64 difficulty, broadcast to gpt-oss, beat K1's constants on the 37 official gpt-oss rows? | Frozen 27 Oct 2026 (`dbfbc1f`), before any cutoff or score was computed; **run 27 Oct: P1, G1 and G2 pass**, G2 by one row (`scripts/e66_gate.py`, `PROGRESS.md` LF-36); **board 27 Oct: 14/21** (submission 1013026, LF-37); **amended 1 Nov: the team names E64-main (1010444) the Main ID, overriding the ship rule** (§8, LF-41) |
| `WHITEBOX_ABLATION_PROTOCOL.md` | none (reported): E64-main and E66-main with the hidden-state read-out, without it (the cell constants) and with a text-length surrogate, on the board and the 71 official rows | Frozen 27 Oct 2026 (`511dc40`), before any text-length number was computed; **run 27 Oct**: official rows (`scripts/whitebox_ablation.py`, `PROGRESS.md` LF-38) and the board's text arm (1013902, 1013913; LF-39) |

Each protocol ends with a table of fields to record before the first sample (hardware, engine
version, checkpoint revisions, seeds). Fill it in then; leaving it blank afterwards is the same as
not having pre-registered.
