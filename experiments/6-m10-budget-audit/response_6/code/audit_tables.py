"""Every table and range in Response 6 §1, §3, §4 and §7, from the committed files in response_6/.

  - Per model: the instruction's fields from run<k>_small.json and run<k>_gptoss_nosampling.json.
  - totals_s: as recorded, and recomputed the way forward.py sums them (an error entry adds 0).
  - The four small models' lines that the timed-out full commands printed to run<k>.console.log.
    forward.py cuts each line at 400 characters, so peak_gb is missing there. A model's first line
    in a log belongs to the full command; its second belongs to the split run.
  - The end time of each gpt-oss loading bar (615/615) and the line that followed it.
  - The G-M10 worst cases and the ranges quoted in the summary and observations.

    python audit_tables.py [--dir <folder with the audit files>]   # default: response_6/
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KEYS = ["qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b", "gptoss-120b"]
SMALL = KEYS[:4]
SHAPES = ("bare_1pass_s", "prompt_1pass_s", "bare_5pass_s")
FIELDS = ["load_seconds", "packed_params", "dtypes", "peak_gb_after_load", "peak_gb", *SHAPES, "unload_s",
          "sample_k4_low_s", "sampled_tokens"]


def fmt(v) -> str:
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:.2f}"
    if isinstance(v, list):
        return ", ".join(x.replace("torch.", "") for x in v)
    return str(v)


def totals(models: dict) -> dict:
    """forward.py's own sum: a missing field counts 0, which is why an error entry totals 0."""
    return {s: sum(m.get("load_seconds", 0) + m.get(s, 0) + m.get("unload_s", 0) for m in models.values()) for s in SHAPES}


def console_full(path: Path) -> tuple[dict, list[str]]:
    """The full command's per-model values, and the gpt-oss loading bars' end times with what followed."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()  # tqdm's \r splits too
    full, seen, bars = {}, set(), []
    for ln in lines:
        key = ln.split(" ", 1)[0]
        if key in SMALL and ln.startswith(key + " {") and key not in seen:
            seen.add(key)
            full[key] = {f: float(m.group(1)) for f in ("load_seconds", *SHAPES, "unload_s")
                         if (m := re.search(rf'"{f}": ([0-9.eE+-]+)', ln))}
    for i, ln in enumerate(lines):
        if ends := re.findall(r"615/615 \[(\d\d:\d\d)<", ln):
            bars.append(f"615/615 at {ends[-1]} -> next line: {lines[i + 1][:100] if i + 1 < len(lines) else ''}")
    return full, bars


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", type=Path, default=ROOT / "Response_for_experiments" / "response_6")
    a = p.parse_args().dir
    measurements = {}  # name -> {model: entry}, the four small models only
    print("## §3 per model (audit files)")
    print("| model | file | " + " | ".join(FIELDS) + " |")
    for run in ("run1", "run2"):
        for part in ("small", "gptoss_nosampling"):
            d = json.loads((a / f"{run}_{part}.json").read_text(encoding="utf-8"))
            for k, m in d["models"].items():
                row = f"error ({len(m['error'])} chars): {m['error']}" if "error" in m else \
                    " | ".join(fmt(m.get(f)) for f in FIELDS)
                print(f"| {k} | {run}_{part} | {row} |")
            again = totals(d["models"])
            print(f"   totals_s recorded {json.dumps({s: round(v, 2) for s, v in d['totals_s'].items()})}; "
                  f"recomputed {json.dumps({s: round(v, 2) for s, v in again.items()})}; "
                  f"match {all(abs(again[s] - d['totals_s'][s]) < 1e-9 for s in SHAPES)}")
            if part == "small":
                measurements[f"{run}_small.json"] = d["models"]
    same = (a / "run1_gptoss_nosampling.json").read_bytes() == (a / "run2_gptoss_nosampling.json").read_bytes()
    print(f"   run1/run2 gpt-oss files byte-identical: {same}")

    print("\n## §7 Observation 6: full-command lines in the console logs")
    for run in ("run1", "run2"):
        full, bars = console_full(a / f"{run}.console.log")
        for k, v in full.items():
            print(f"| {k} | {run} full | " + " | ".join(f"{v[f]:.2f}" for f in ("load_seconds", *SHAPES, "unload_s")) + " |")
        measurements[f"{run} full command (console)"] = full
        for b in bars:
            print(f"   {run} gpt-oss {b}")

    print("\n## §4 four-model totals and G-M10 worst case per shape")
    worst = {s: (0.0, "") for s in SHAPES}
    for name, models in measurements.items():
        t = totals(models)
        print(f"   {name}: " + ", ".join(f"{s} {t[s]:.2f}" for s in SHAPES))
        worst = {s: max(worst[s], (t[s], name)) for s in SHAPES}
    for s in SHAPES:
        print(f"   worst {s}: {worst[s][0]:.2f} s ({worst[s][1]}); <= 1800: {worst[s][0] <= 1800}; <= 3600: {worst[s][0] <= 3600}")
    files_only = [totals(m)[s] for n, m in measurements.items() if n.endswith(".json") for s in SHAPES]
    print(f"   audit files only: {min(files_only):.2f}-{max(files_only):.2f} s")

    print("\n## ranges quoted in §1 and §7")
    per_model = [(measurements[n][k]["load_seconds"] + measurements[n][k][s] + measurements[n][k]["unload_s"], k, s, n)
                 for n in measurements if n.endswith(".json") for k in SMALL for s in SHAPES]
    lo, hi = min(per_model), max(per_model)
    print(f"   per model load+shape+unload (audit files): min {lo[0]:.2f} ({lo[1]}, {lo[2]}, {lo[3]}), "
          f"max {hi[0]:.2f} ({hi[1]}, {hi[2]}, {hi[3]})")

    def rng(keys, field):
        xs = [measurements[n][k][field] for n in measurements for k in keys]
        return f"{min(xs):.2f}-{max(xs):.2f}"

    big = SMALL[1:]
    print(f"   load_seconds: qwen35-4b {rng(['qwen35-4b'], 'load_seconds')}; "
          + "; ".join(f"{k} {rng([k], 'load_seconds')}" for k in big))
    print(f"   7-8B single-pass shapes: bare {rng(big, 'bare_1pass_s')}, prompt {rng(big, 'prompt_1pass_s')}; "
          f"five-pass {rng(big, 'bare_5pass_s')}")
    print(f"   qwen35-4b: bare {rng(['qwen35-4b'], 'bare_1pass_s')}, prompt {rng(['qwen35-4b'], 'prompt_1pass_s')}, "
          f"five-pass {rng(['qwen35-4b'], 'bare_5pass_s')}")
    print(f"   unload_s: {rng(SMALL, 'unload_s')}")


if __name__ == "__main__":
    main()
