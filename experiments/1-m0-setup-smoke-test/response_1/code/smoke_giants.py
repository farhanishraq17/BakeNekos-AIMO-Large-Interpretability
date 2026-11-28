"""Response 1 §4, §5 and §7–§8: the panel and generator smoke, and which server served every smoke record.

    .venv/bin/python Response_for_experiments/response_1/code/smoke_giants.py

Read-only, CPU, the repository's .venv. Run after `collect.py 1`, which merges the record parts and
writes the graded table this script joins on.

**Sources.**
- `data/records/smoke/<model_key>.jsonl` (panel and generator),
  `Response_for_experiments/response_1/smoke_summary.graded.parquet` (answered, correct) and the
  id sidecars `data/fleet/ids/smoke/<model_key>/*.tsv` (the `max_tokens` each record was run with).
- The giants' log `data/fleet/logs/grn030-2063860-giants.log`: when each `<step>/smoke` unit was
  sent and finished, the `start server` line in force (tp, pp, GPUs), and the other units the same
  server was sent alongside it.
- The vLLM server logs. Each launch writes a `=== <utc> <binary> serve <model> ...` header; the
  lines after it belong to that launch (engine config, attention and MoE backends, and the engine's
  periodic `Running: X reqs, Waiting: Y reqs` lines).
- For the evaluated cells: the per-worker parts `data/fleet/parts/smoke*/<model_key>/<worker>.jsonl`
  and `data/fleet/logs/<worker>.server.log`. A record's send time is its `utc` minus `seconds`; the
  launch in force is the last header before it.

The giants' log and vLLM's own log lines are in local time (America/Denver, MDT in October); the
headers and the records are UTC. Everything is printed in UTC, with MDT where the giants' log is
quoted.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA, LOGS = ROOT / "data", ROOT / "data" / "fleet" / "logs"
GRADED = ROOT / "Response_for_experiments" / "response_1" / "smoke_summary.graded.parquet"
GIANTS_LOG = LOGS / "grn030-2063860-giants.log"
LOCAL, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
YEAR = 2026  # the giants' log and vLLM's lines carry month-day only

# model_key -> (giants step, Hugging Face id, server log)
GIANTS = {"panel-qwen": ("orig-qwen", "Qwen/Qwen3.5-397B-A17B-FP8", "grn030-2063860-giants-panel-qwen.server.log"),
          "panel-deepseek": ("orig-deepseek", "deepseek-ai/DeepSeek-R1-0528", "grn030-2063860-giants-panel-deepseek.server.log"),
          "panel-glm": ("orig-glm", "zai-org/GLM-5.1-FP8", "grn030-2063860-giants-panel-glm.server.log"),
          "generator": ("generation", "moonshotai/Kimi-K2-Instruct-0905", "grn030-2063860-giants-generator.server.log")}

GIANT_LINE = re.compile(r"^\[(\d\d)-(\d\d) (\d\d:\d\d:\d\d)\] (.*)$")
VLLM_TIME = re.compile(r"\b(?:INFO|WARNING|ERROR) (\d\d)-(\d\d) (\d\d:\d\d:\d\d) ")
HEADER = re.compile(r"^=== (\S+) \S+ serve (\S+) (.*)$")
STATS = re.compile(r"Avg generation throughput: ([\d.]+) tokens/s, Running: (\d+) reqs, Waiting: (\d+) reqs, "
                   r"GPU KV cache usage: ([\d.]+)%")


def local(month: str, day: str, hms: str) -> dt.datetime:
    return dt.datetime.fromisoformat(f"{YEAR}-{month}-{day}T{hms}").replace(tzinfo=LOCAL).astimezone(UTC)


def utc(text: str) -> dt.datetime:
    return dt.datetime.fromisoformat(text).astimezone(UTC)


def fmt(t: dt.datetime | None, mdt: bool = False) -> str:
    if t is None:
        return "—"
    s = t.strftime("%d %b %H:%M:%S") + " UTC"
    return s + f" ({t.astimezone(LOCAL).strftime('%d %b %H:%M:%S')} MDT)" if mdt else s


def flag(args: str, name: str) -> str | None:
    m = re.search(rf"--{name} (\S+)", args)
    return m.group(1) if m else None


def launches(log: Path) -> list[dict]:
    """Every `vllm serve` launch in a server log: its UTC start, arguments, backends and engine stats."""
    out = []
    with open(log, encoding="utf-8", errors="replace") as f:
        for line in f:
            if (h := HEADER.match(line)):
                out.append(dict(start=utc(h.group(1)), model=h.group(2), args=h.group(3), attention=Counter(),
                                moe=Counter(), dtype=None, quantization=None, stats=[]))
                continue
            if not out:
                continue
            cur = out[-1]
            if cur["dtype"] is None and "Initializing a V1 LLM engine" in line:
                d, q = re.search(r"\bdtype=([\w.]+)", line), re.search(r"\bquantization=([\w.]+)", line)
                cur["dtype"], cur["quantization"] = d and d.group(1), q and q.group(1)
            elif (a := re.search(r"Using (\w+) attention backend", line)):
                cur["attention"][a.group(1)] += 1
            elif (m := re.search(r"Using '?(\w+)'? (Mxfp4|Fp8) MoE backend", line)):
                cur["moe"][f"{m.group(1)} ({m.group(2)})"] += 1
            elif (s := STATS.search(line)) and (t := VLLM_TIME.search(line)):
                cur["stats"].append((local(*t.groups()), int(s.group(2)), int(s.group(3)), float(s.group(4)), float(s.group(1))))
    return out


def in_force(runs: list[dict], t: dt.datetime) -> dict | None:
    before = [r for r in runs if r["start"] <= t]
    return before[-1] if before else None


def read_records(path: Path) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def md(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def giants_log() -> list[tuple[dt.datetime, str]]:
    out = []
    with open(GIANTS_LOG, encoding="utf-8", errors="replace") as f:
        for line in f:
            if (g := GIANT_LINE.match(line.rstrip("\n"))):
                out.append((local(g.group(1), g.group(2), g.group(3)), g.group(4)))
    return out


def main() -> None:
    graded = pd.read_parquet(GRADED).set_index("request_id")
    log = giants_log()

    # ---- the records ------------------------------------------------------------------------
    print("## Panel and generator smoke records (§5)\n")
    rows, summary = [], []
    for mk in GIANTS:
        recs = read_records(DATA / "records" / "smoke" / f"{mk}.jsonl")
        for r in recs:
            g = graded.loc[r["request_id"]]
            text = r.get("text") or ""
            closed = "yes" if "</think>" in text else "no"
            blocks = len(re.findall(r"<problem>.*?</problem>", text, flags=re.S))
            sent = utc(r["utc"]) - dt.timedelta(seconds=r["seconds"])
            rows.append([mk, r["item_id"], r["finish_reason"], r["completion_tokens"], f"{r['seconds']:.0f}",
                         fmt(sent), fmt(utc(r["utc"])), "—" if mk == "generator" else closed,
                         blocks if mk == "generator" else "—", bool(g.answered),
                         "—" if mk == "generator" else bool(g.correct), r["error"]])
        tok = [r["completion_tokens"] for r in recs]
        sec = [r["seconds"] for r in recs]
        ids = [r["request_id"] for r in recs]
        # the id sidecar (runner.RecordWriter) holds the max_tokens each record was run with
        side = [line.split("\t") for f in sorted((DATA / "fleet" / "ids" / "smoke" / mk).glob("*.tsv"))
                for line in f.read_text().splitlines() if line.strip()]
        max_tokens = Counter(int(c[2]) for c in side if c[0] in ids and c[1] == "1")
        summary.append([mk, len(recs), sum(r["error"] is None for r in recs),
                        ", ".join(f"{k} {v}" for k, v in Counter(r["finish_reason"] for r in recs).items()),
                        int(graded.loc[ids].answered.sum()),
                        "—" if mk == "generator" else int(graded.loc[ids].correct.sum()),
                        f"{statistics.mean(tok):.2f}", f"{min(tok)}–{max(tok)}", f"{min(sec):.0f}–{max(sec):.0f}",
                        ", ".join(f"{k} ×{v}" for k, v in max_tokens.items())])
    print(md(["model_key", "item_id", "finish", "completion_tokens", "seconds", "sent", "written",
              "`</think>`", "`<problem>` blocks", "answered", "correct", "error"], rows))
    print()
    print(md(["model_key", "records", "error-free", "finish reasons", "answered", "correct",
              "mean completion_tokens", "completion_tokens range", "seconds range", "max_tokens (sidecar)"], summary))

    # ---- where and how each giant smoke ran -------------------------------------------------
    print("\n## Where each panel and generator smoke ran (§4, §7)\n")
    for mk, (step, hf, server_log) in GIANTS.items():
        sent_t = next(t for t, m in log if m.startswith(f"{step}/smoke: sending"))
        done_t = next(t for t, m in log if m.startswith(f"{step}/smoke: {{'sent': 4"))
        start = [(t, m) for t, m in log if t <= sent_t and m.startswith(f"start server {hf} ")][-1]
        ready = [(t, m) for t, m in log if t <= sent_t and m.startswith(f"server ready {hf}")][-1]
        restarts = [m for t, m in log if sent_t < t < done_t and m.startswith("start server ")]
        alongside = [f"{fmt(t)}: {m}" for t, m in log if ready[0] <= t <= done_t and m.startswith(f"{step}/")
                     and "sending" in m and "/smoke:" not in m]
        rechecks = [f"{fmt(t)}: {m}" for t, m in log if t > done_t and m.startswith(f"{step}/smoke:") and "{" in m]
        run = in_force(launches(LOGS / server_log), sent_t)
        stats = [s for s in run["stats"] if sent_t <= s[0] <= done_t]
        running, waiting, kv = [s[1] for s in stats], [s[2] for s in stats], [s[3] for s in stats]
        # decode rate per running sequence, from the lines where anything ran
        per_seq = [s[4] / s[1] for s in stats if s[1]]
        print(f"### {mk} (`{hf}`)\n")
        print(f"- smoke sent {fmt(sent_t, mdt=True)}; last record {fmt(done_t, mdt=True)}; "
              f"{(done_t - sent_t).total_seconds():.0f} s")
        print(f"- giants' start line ({fmt(start[0], mdt=True)}): `{start[1].split(' log=')[0]}`; "
              f"server ready {fmt(ready[0], mdt=True)}")
        print(f"- launch in force: header {fmt(run['start'])}; --tensor-parallel-size "
              f"{flag(run['args'], 'tensor-parallel-size')}, --pipeline-parallel-size "
              f"{flag(run['args'], 'pipeline-parallel-size') or '1 (default)'}, --gpu-memory-utilization "
              f"{flag(run['args'], 'gpu-memory-utilization')}, --max-num-seqs {flag(run['args'], 'max-num-seqs')}, "
              f"--max-num-batched-tokens {flag(run['args'], 'max-num-batched-tokens') or 'default'}, "
              f"--max-model-len {flag(run['args'], 'max-model-len')}")
        print(f"- engine: dtype {run['dtype']}, quantization {run['quantization']}; attention "
              f"{dict(run['attention'])}; MoE {dict(run['moe'])}")
        print(f"- other units sent to the same server before the smoke finished: {alongside or 'none'}")
        nxt = next(((t, m) for t, m in log if t >= sent_t and m.startswith(f"{step}/") and "sending" in m
                    and "/smoke:" not in m), None)
        if nxt:
            print(f"- the step's first other unit: {fmt(nxt[0], mdt=True)}: `{nxt[1]}` "
                  f"({'before' if nxt[0] <= done_t else 'after'} the last smoke record)")
        print(f"- server restarts between smoke sent and last record: {len(restarts)}")
        if stats:
            print(f"- engine stats over the smoke window ({len(stats)} lines): Running min/median/max "
                  f"{min(running)}/{statistics.median(running):.0f}/{max(running)}, Waiting max {max(waiting)} "
                  f"(median {statistics.median(waiting):.0f}), GPU KV cache usage max {max(kv):.1f}%, "
                  f"generation throughput per running sequence median {statistics.median(per_seq):.2f} tok/s")
        else:
            print("- engine stats over the smoke window: no stats line falls inside it")
        print(f"- later `{step}/smoke` result lines: {rechecks or 'none'}\n")

    # ---- the evaluated cells: which launch served each smoke and ceiling record -------------
    print("## Evaluated cells: the server launch behind each smoke and ceiling record (§4)\n")
    rows = []
    for phase in ("smoke", "smoke-ceiling"):
        for part in sorted((DATA / "fleet" / "parts" / phase).glob("*/*.jsonl")):
            mk, worker = part.parent.name, part.stem
            if mk in GIANTS:
                continue
            runs = launches(LOGS / f"{worker}.server.log")
            per_run = defaultdict(int)
            for r in read_records(part):
                if r.get("error") is None:
                    run = in_force(runs, utc(r["utc"]) - dt.timedelta(seconds=r["seconds"]))
                    per_run[None if run is None else run["start"]] += 1
            for start, n in sorted(per_run.items(), key=lambda kv: kv[0] or dt.datetime.min.replace(tzinfo=UTC)):
                run = next((x for x in runs if x["start"] == start), None)
                rows.append([phase, mk, worker, n, fmt(start), run and run["model"], run and run["dtype"],
                             run and run["quantization"], run and ", ".join(run["attention"]) or "—",
                             (run and ", ".join(run["moe"])) or "—"])
    print(md(["phase", "model_key", "worker", "error-free records", "launch (header UTC)", "model", "dtype",
              "quantization", "attention backend", "MoE backend"], rows))


if __name__ == "__main__":
    main()
