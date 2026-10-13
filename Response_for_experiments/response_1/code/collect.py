"""Assemble a response folder from what the runs produced (CPU, the repository's .venv).

Merges the fleet's per-worker record parts into data/records/<phase>/<model_key>.jsonl, runs the
pipeline.py commands each instruction names, copies the files its "Files" table lists into
Response_for_experiments/response_<n>/, and writes sha256 lists for those files and for every raw
record or feature array that stays on this machine. Prints everything the response pastes.

    python collect.py 1|2|3|4|5|6
"""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA, RESP = ROOT / "data", ROOT / "Response_for_experiments"
PY = str(ROOT / ".venv" / "bin" / "python")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def merge(phase: str) -> None:
    parts = DATA / "fleet" / "parts" / phase
    for mk in sorted(parts.iterdir()) if parts.exists() else []:
        out = DATA / "records" / phase / f"{mk.name}.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".jsonl.collect-tmp")
        with open(tmp, "wb") as dst:
            for part in sorted(mk.glob("*.jsonl")):
                data = part.read_bytes()          # a worker may be appending: whole lines only
                dst.write(data[: data.rfind(b"\n") + 1])
        tmp.replace(out)


def pipeline(*args: str) -> str:
    out = subprocess.run([PY, str(ROOT / "scripts" / "pipeline.py"), *args], cwd=ROOT, capture_output=True, text=True)
    print(out.stdout, out.stderr, sep="", end="")
    out.check_returncode()
    return out.stdout


def file_list(paths: list[Path], title: str) -> str:
    lines = [f"### {title}", "", "| File | Bytes | sha256 |", "| --- | ---: | --- |"]
    lines += [f"| `{p.relative_to(ROOT).as_posix()}` | {p.stat().st_size} | `{sha(p)}` |" for p in sorted(paths)]
    return "\n".join(lines) + "\n"


def records(*phases: str) -> list[Path]:
    return [p for ph in phases for p in sorted((DATA / "records" / ph).glob("*.jsonl"))]


def main() -> None:
    n = int(sys.argv[1])
    out = RESP / f"response_{n}"
    out.mkdir(parents=True, exist_ok=True)
    report = []
    if n == 1:
        merge("smoke"), merge("smoke-ceiling")
        shutil.copy(DATA / "manifest.json", out / "manifest.json")
        report.append(pipeline("summary", "--records", "data/records/smoke/*.jsonl", "--out", "data/derived/smoke_summary.csv"))
        for f in ("smoke_summary.csv", "smoke_summary.graded.parquet"):
            shutil.copy(DATA / "derived" / f, out / f)
        if records("smoke-ceiling"):
            report.append(pipeline("summary", "--records", "data/records/smoke-ceiling/*.jsonl",
                                   "--out", "data/derived/smoke_ceiling_summary.csv"))
            for f in ("smoke_ceiling_summary.csv", "smoke_ceiling_summary.graded.parquet"):
                shutil.copy(DATA / "derived" / f, out / f)
        raw = records("smoke", "smoke-ceiling")
    elif n == 2:
        merge("base")
        report.append(pipeline("summary", "--records", "data/records/base/*.jsonl", "--out", "data/derived/base_summary.csv"))
        for f in ("base_summary.csv", "base_summary.graded.parquet"):
            shutil.copy(DATA / "derived" / f, out / f)
        raw = records("base")
    elif n == 3:
        for ph in ("panel_originals", "generation", "panel_variants"):
            merge(ph)
        report.append(pipeline("summary", "--records", "data/records/panel_originals/*.jsonl",
                               "data/records/generation/*.jsonl", "--out", "data/derived/generation_summary.csv"))
        if records("panel_variants"):
            report.append(pipeline("summary", "--records", "data/records/panel_variants/*.jsonl",
                                   "--out", "data/derived/panel_summary.csv"))
        for f in ("keys.json", "candidates.parquet", "variants.parquet", "g_m1.csv", "human_check.md",
                  "graded_panel_originals.parquet", "graded_panel_variants.parquet", "generation_summary.csv",
                  "panel_summary.csv"):
            if (DATA / "derived" / f).exists():
                shutil.copy(DATA / "derived" / f, out / f)
        raw = records("panel_originals", "generation", "panel_variants")
    elif n == 4:
        merge("variants"), merge("base")
        report.append(pipeline("labels", "--base-records", "data/records/base/*.jsonl",
                               "--variant-records", "data/records/variants/*.jsonl"))
        report.append(pipeline("summary", "--records", "data/records/variants/*.jsonl",
                               "--out", "data/derived/variant_summary.csv"))
        for f in ("labels.parquet", "graded_variant_phase.parquet", "graded_base.parquet", "variant_summary.csv"):
            shutil.copy(DATA / "derived" / f, out / f)
        raw = records("variants")
    elif n == 5:
        raw = []
        expected = {"gptoss-120b": 10080}
        rows = ["| model_key | rows | expected | seconds | load_seconds | packed_params | dtypes | hidden shape | "
                "NaN nll_mean | NaN next_token_entropy | tokenizer_round_trip |", "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |"]
        for d in sorted((DATA / "features").iterdir()):
            m = json.loads((d / "meta.json").read_text())
            idx = [json.loads(line) for line in (d / "index.jsonl").read_text().splitlines() if line.strip()]
            nan = lambda key: sum(1 for r in idx if r.get(key) is None or r[key] != r[key])  # noqa: E731
            rows.append(f"| {d.name} | {m['rows']} | {expected.get(d.name, 3360)} | {m['seconds']:.0f} | "
                        f"{m['load_seconds']:.1f} | {m['packed_params']} | {', '.join(m['dtypes'])} | "
                        f"{tuple([m['rows']] + m['hidden_shape'])} | {nan('nll_mean')} | {nan('next_token_entropy')} | "
                        f"{m.get('tokenizer_round_trip')} |")
        report.append("\n".join(rows))
        for d in sorted((DATA / "features").iterdir()):
            (out / d.name).mkdir(exist_ok=True)
            shutil.copy(d / "meta.json", out / d.name / "meta.json")
            with open(d / "index.jsonl", "rb") as src, gzip.GzipFile(out / d.name / "index.jsonl.gz", "wb", mtime=0) as dst:
                shutil.copyfileobj(src, dst)
            raw += sorted(d.glob("*.npy"))
    elif n == 6:
        # A full audit that times out is split by comp_job.sh into run<k>_small.json and
        # run<k>_gptoss_nosampling.json (run<k>.mode says which); the console logs hold the timed-out
        # full command's lines and the load warnings. Everything is small, so all of it is committed.
        audit = DATA / "audit"
        copied = sorted({p for pat in ("run*.json", "run*.mode", "run*.console.log", "device.txt", "run_local.log")
                         for p in audit.glob(pat)})
        for p in copied:
            shutil.copy(p, out / p.name)
        raw = [p for p in sorted(audit.glob("*")) if p not in copied]
    files = [p for p in out.rglob("*") if p.is_file() and "code" not in p.relative_to(out).parts
             and p.name != "sha256.md"]     # not the previous run's list of itself
    text = file_list(files, f"Files in Response_for_experiments/response_{n}/") + "\n" + \
        file_list(raw, "Kept on this machine (not committed)")
    (out / "sha256.md").write_text(text)
    print("\n".join(report) + "\n" + text)


if __name__ == "__main__":
    main()
