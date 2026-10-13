"""Progress, measured throughput, an ETA per stage, and health checks -> data/fleet/STATUS.md.

Everything is measured from the records, except the sizes of work no record exists for yet
(panel rewrites, variant phase); those use stated assumptions until the pipeline knows them
(candidates.parquet, variant_phase.jsonl), at which point the real counts take over.

    python status.py            once
    python status.py --loop 600 every 10 minutes (the watcher)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fleet  # noqa: E402
from giants import H_SHARE, MAX_SPLIT, REC_CHUNKS  # noqa: E402
from runner import DATA, FLEET, MODELS  # noqa: E402

TOK = re.compile(rb'"completion_tokens": (\d+|null), "error": (null|")')
UTC = re.compile(rb'"utc": "([^"]+)"')
OFFSETS: dict[str, int] = {}
SEEN: dict[str, dict] = defaultdict(dict)        # (phase/model_key) -> request_id -> (tokens, utc)
RID = re.compile(rb'^\{"request_id": "([^"]+)"')
JOBS = {"granite": ["2063860", "2153193", "2156389", "2155457"]}
# Assumptions until measured: share of generated rewrites that pass the mechanical checks and
# whose original the panel solves; mean panel/generator completion length when not yet measured.
PASS_RATE, GEN_TOKENS, PANEL_TOKENS = 0.70, 700, 12000


def scan_parts() -> None:
    """Incrementally read every record part: tokens and time of each error-free completion."""
    for part in (FLEET / "parts").glob("*/*/*.jsonl"):
        key = f"{part.parent.parent.name}/{part.parent.name}"
        off = OFFSETS.get(str(part), 0)
        size = part.stat().st_size
        if size <= off:
            continue
        with open(part, "rb") as f:
            f.seek(off)
            data = f.read(size - off)
        end = data.rfind(b"\n") + 1
        for line in data[:end].splitlines():
            head = line[:4000]
            m, u, r = TOK.search(head), UTC.search(head), RID.match(head)
            if m and r and m.group(2) == b"null" and m.group(1) != b"null":
                SEEN[key][r.group(1).decode()] = (int(m.group(1)), u.group(1).decode() if u else "")
        OFFSETS[str(part)] = off + end


def utc(s: str) -> float:
    return dt.datetime.fromisoformat(s).timestamp()


def rate(keys: list[str], hours: float = 1.0) -> tuple[float, float]:
    """(completions/h, tokens/s) over the last `hours`, across the given phase/model keys."""
    cut = time.time() - hours * 3600
    n = t = 0
    for k in keys:
        for tok, u in SEEN.get(k, {}).values():
            if u and utc(u) >= cut:
                n, t = n + 1, t + tok
    return n / hours, t / (hours * 3600)


def mean_of(*keys: str) -> tuple[float | None, int]:
    vals = [tok for k in keys for tok, _ in SEEN.get(k, {}).values()]
    return (sum(vals) / len(vals) if vals else None), len(vals)


def mean_tokens(model_key: str, base_total: int = 5376) -> float | None:
    """Mean completion length of a cell. Early finishers are the short ones, so until base is half
    done the complete 72-request smoke set (the ceiling re-run where there was one) is the estimate."""
    base, n = mean_of(f"base/{model_key}")
    if base is not None and n > base_total / 2:
        return base
    ceiling, n_c = mean_of(f"smoke-ceiling/{model_key}")
    smoke, _ = mean_of(f"smoke/{model_key}")
    return ceiling if n_c >= 72 else (smoke if smoke is not None else base)


def server_rate(pattern: str, minutes: float = 30) -> float:
    """Generation tok/s summed over servers, averaged over the last `minutes` of vLLM's own log."""
    total = 0.0
    for log in (FLEET / "logs").glob(pattern):
        if time.time() - log.stat().st_mtime > 600:
            continue
        tail = subprocess.run(["tail", "-c", "400000", str(log)], capture_output=True, text=True, errors="replace").stdout
        vals = re.findall(r"(\d\d:\d\d:\d\d) \[loggers.py:\d+\] Engine 000: .*?Avg generation throughput: ([0-9.]+) tokens/s", tail)
        vals = vals[-int(minutes * 6):]                     # one line per 10 s
        if vals:
            total += sum(float(v) for _, v in vals) / len(vals)
    return total


def model_rate(model: str) -> float | None:
    """A panel giant's mean generation tok/s on grn030 over every logged 10 s with requests running,
    across all its steps so far: its rate over whole steps, slow tails included, which the last
    30 min of whichever giant is loaded now does not give (GLM ~0.3k, DeepSeek ~0.25k, Qwen ~1k)."""
    total, n = 0.0, 0
    for log in (FLEET / "logs").glob(f"grn030-*-giants-panel-{model}.server.log"):
        with open(log, "rb") as fh:
            for line in fh:
                hit = RATE.search(line) if b"Avg generation throughput" in line else None
                if hit and int(hit.group(2)) > 0:
                    total, n = total + float(hit.group(1)), n + 1
    return total / n if n else None


RATE = re.compile(rb"Avg generation throughput: ([0-9.]+) tokens/s, Running: (\d+)")


def fmt_h(h: float | None) -> str:
    if h is None:
        return "?"
    return f"{h:.1f} h" if h < 48 else f"{h / 24:.1f} d"


def allocations() -> list[str]:
    out = subprocess.run(["squeue", "-M", "granite", "-h", "-j", ",".join(JOBS["granite"]), "-o", "%i %N %L %T"],
                         capture_output=True, text=True, errors="replace").stdout
    return [line for line in out.splitlines() if line.strip() and not line.startswith("CLUSTER")]


def giants_state() -> dict:
    log = next(iter(sorted((FLEET / "logs").glob("*-giants.log"), key=lambda p: p.stat().st_mtime, reverse=True)), None)
    done = sorted(p.stem for p in (FLEET / "giants").glob("*.done"))
    state = {"done_steps": done, "step": None, "progress": None, "tok_s": None, "log_age_min": None}
    if log:
        lines = log.read_text(errors="replace").splitlines()[-400:]
        state["log_age_min"] = (time.time() - log.stat().st_mtime) / 60
        for line in reversed(lines):
            if state["progress"] is None and re.search(r"\] [a-z-]+/[a-z_]+: \d+/\d+ done", line):
                state["progress"] = line.split("] ", 1)[1][:90]
            if "=== step" in line:
                state["step"] = line.split("=== step ")[1].strip()
                break
    srv = sorted((FLEET / "logs").glob("*-giants-*.server.log"), key=lambda p: p.stat().st_mtime)
    if srv:
        tail = subprocess.run(["tail", "-c", "20000", str(srv[-1])], capture_output=True, text=True, errors="replace").stdout
        m = re.findall(r"Avg generation throughput: ([0-9.]+) tokens/s, Running: (\d+) reqs", tail)
        if m:
            state["tok_s"], state["running"] = float(m[-1][0]), int(m[-1][1])
    return state


def health() -> list[str]:
    issues = []
    for d in (FLEET / "leases").iterdir() if (FLEET / "leases").exists() else []:
        if d.name.startswith("."):
            continue
        try:
            age = (time.time() - (d / "hb").stat().st_mtime) / 60
        except FileNotFoundError:
            continue
        if age > 10:
            issues.append(f"lease {d.name} heartbeat {age:.0f} min old")
    for w in (FLEET / "logs").glob("*.worker.log"):
        age = (time.time() - w.stat().st_mtime) / 60
        last = subprocess.run(["tail", "-n", "1", str(w)], capture_output=True, text=True, errors="replace").stdout
        if 10 < age < 600 and not re.search(r"stopped|stop server|programme finished|code changed", last):
            issues.append(f"worker log {w.name} silent for {age:.0f} min")
    g_log = sorted((FLEET / "logs").glob("*-giants.log"), key=lambda p: p.stat().st_mtime)
    if g_log and not (fleet.FLAGS / "giants_done").exists() and time.time() - g_log[-1].stat().st_mtime > 900:
        issues.append(f"giants log silent for {(time.time() - g_log[-1].stat().st_mtime) / 60:.0f} min")
    for f in (FLEET / "failed").glob("*") if (FLEET / "failed").exists() else []:
        issues.append(f"failed job {f.name}: {f.read_text().strip()[:80]}")
    for line in allocations():
        jid, node, left, st = (line.split() + ["?"] * 4)[:4]
        if st != "RUNNING":
            issues.append(f"allocation {jid} {node} is {st}")
        elif "-" not in left and left.count(":") == 2 and int(left.split(":")[0]) < 6:
            issues.append(f"allocation {jid} {node} has only {left} left")
    return issues


def report() -> str:
    scan_parts()
    us = fleet.units()
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M %Z")
    out = [f"# AIMO run status — {now}", ""]

    # ---- evaluated cells: smoke/base/variants
    eval_keys = [f"{ph}/{k}" for ph in ("base", "variants", "smoke", "smoke-ceiling") for k in fleet.EVALUATED]
    per_h, done_s = rate(eval_keys, 1.0)
    tok_s = server_rate("*.server.log") - server_rate("*-giants-*.server.log")
    out += ["## Evaluated cells (Instructions 1, 2, 4)", "",
            f"Generation rate, all evaluated-cell servers, last 30 min: **{tok_s:,.0f} tok/s**; finished "
            f"completions in the last hour: {per_h:,.0f} ({done_s:,.0f} tok/s).", "",
            "| phase | model_key | gate | done / requests | mean tokens | remaining tokens |",
            "| --- | --- | --- | ---: | ---: | ---: |"]
    remaining = defaultdict(float)
    for phase in ("base", "variants"):
        for k in fleet.EVALUATED:
            # the units the fleet runs: not the skipped ones (pool variants, fleet.SKIPPED)
            reqs = {r["request_id"] for u in us.values() if u["phase"] == phase and u["model_key"] == k
                    and not fleet.skipped(u) for r in u["reqs"]}
            if not reqs:
                continue
            done = len(reqs & set(SEEN.get(f"{phase}/{k}", {})))
            mt = mean_tokens(k) or 0
            rem = (len(reqs) - done) * mt
            remaining[phase] += rem
            out.append(f"| {phase} | {k} | {fleet.gate_state(k)['status']} | {done:,} / {len(reqs):,} | {mt:,.0f} | {rem / 1e6:,.1f} M |")
    eta_base = remaining["base"] / tok_s / 3600 if tok_s else None
    out += ["", f"**Base phase: {remaining['base'] / 1e6:,.0f} M tokens left -> {fmt_h(eta_base)}** at the last hour's rate.", ""]

    # ---- giants
    g = giants_state()
    out += ["## Generator and panel (Instruction 3, 8xH200 node)", "",
            f"Current step: `{g['step']}` — {g['progress']}; server {g.get('tok_s') or '?'} tok/s, "
            f"{g.get('running', '?')} running; log updated {g['log_age_min'] or 0:.0f} min ago.",
            f"Steps done: {', '.join(g['done_steps']) or 'none'}.", ""]
    panel_rate = server_rate("*-giants-*.server.log") or g.get("tok_s") or 2000.0
    probs = [json.loads(line) for line in (DATA / "inputs" / "problems.jsonl").read_text().splitlines() if line.strip()]
    prio = {p["problem_id"]: p["priority"] for p in probs}
    n_orig = 4 * sum(1 for p in probs if p["priority"] <= MAX_SPLIT)     # 708: the pool is deferred
    cand_file = DATA / "derived" / "candidates.parquet"
    if cand_file.exists():
        import pandas as pd
        c = pd.read_parquet(cand_file)
        ok = c[c.check == "ok"]
        n_cand = {s: int((ok.problem_id.map(prio) == s).sum()) for s in (0, 1, 2)}
        basis = "counted in candidates.parquet"
    else:
        n_cand = {s: sum(1 for p in probs if p["priority"] == s) * 20 * PASS_RATE for s in (0, 1, 2)}
        basis = f"assumed {PASS_RATE:.0%} of 20 rewrites per problem pass"

    def panel_tokens(m: str) -> float:
        orig, n = mean_of(f"panel_originals/panel-{m}")
        if orig is not None and n > n_orig / 2:
            return orig
        smoke, _ = mean_of(f"smoke/panel-{m}")              # 4 complete answers: unbiased, if small
        return smoke or PANEL_TOKENS

    def left(phase: str, mk: str, total: float) -> float:
        return max(total - len(SEEN.get(f"{phase}/{mk}", {})), 0)

    steps = [("orig-qwen", "qwen", left("panel_originals", "panel-qwen", n_orig) * panel_tokens("qwen")),
             ("orig-deepseek", "deepseek", left("panel_originals", "panel-deepseek", n_orig) * panel_tokens("deepseek")),
             ("generation", None, left("generation", "generator", 13440) * GEN_TOKENS),
             ("orig-glm", "glm", left("panel_originals", "panel-glm", n_orig) * panel_tokens("glm"))]
    steps += [(f"pv-cal-{m}", m, n_cand[0] * 4 * panel_tokens(m)) for m in ("glm", "deepseek", "qwen")]
    # the recent split by chunk (giants.py steps version 3), on grn030 alone; the pool is deferred
    share = {"glm": 1.0, "deepseek-h": H_SHARE / 100, "deepseek-r": 1 - H_SHARE / 100, "qwen": 1.0}
    for c in range(1, REC_CHUNKS + 1):
        order = ("qwen", "deepseek-r", "deepseek-h", "glm") if c % 2 else ("glm", "deepseek-h", "deepseek-r", "qwen")
        steps += [(f"pv-rec{c}-{m}", m.split("-")[0],
                   n_cand[1] / REC_CHUNKS * share[m] * 4 * panel_tokens(m.split("-")[0])) for m in order]
    rates = {m: model_rate(m) or panel_rate for m in ("glm", "deepseek", "qwen")}
    rows, total_h = [], 0.0
    for step, model, tokens in steps:
        if step in g["done_steps"]:
            continue
        tok_s_m = rates.get(model, panel_rate)
        hours = tokens / tok_s_m / 3600 + 0.25          # + a server start
        total_h += hours
        rows.append(f"| {step} | {tokens / 1e6:,.0f} M | {tok_s_m:,.0f} | {fmt_h(hours)} | {fmt_h(total_h)} |")
    out += [f"Remaining steps on grn030 alone, each giant at its own mean rate there so far (rewrites passing to the "
            f"panel: {basis}; panel lengths measured where records exist, else {PANEL_TOKENS:,}; {GEN_TOKENS} tokens "
            f"per rewrite; the recent split in {REC_CHUNKS} chunks, the pool deferred):", "",
            "| step | tokens | tok/s | duration | cumulative |", "| --- | ---: | ---: | ---: | ---: |", *rows, ""]

    # ---- variant phase projection
    out += ["## Variant phase (Instruction 4) projection", ""]
    vp = DATA / "requests" / "variant_phase.jsonl"
    if vp.exists():
        out.append(f"variant_phase.jsonl has {sum(1 for _ in open(vp)):,} requests (see the table above).")
    else:
        vol = sum(4704 / 7 * 0.7 * 80 * (mean_tokens(k) or 0) for k in fleet.EVALUATED)
        out.append(f"Not built yet. Upper-bound style estimate: 672 problems x 7 cells x ~70% solved at least once x "
                   f"80 samples x each cell's mean tokens = **{vol / 1e9:,.1f} B tokens**, i.e. "
                   f"{fmt_h(vol / tok_s / 3600) if tok_s else '?'} at the current evaluated-fleet rate.")
    out += ["", "## Allocations", "", *[f"- {line}" for line in allocations()], ""]
    issues = health()
    out += ["## Health", "", *([f"- **{i}**" for i in issues] or ["- no issues"]), ""]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--loop", type=int, default=0)
    args = ap.parse_args()
    while True:
        try:
            text = report()
        except Exception as e:                                     # a bad read must not end the watcher
            if not args.loop:
                raise
            print(f"{dt.datetime.now():%m-%d %H:%M} report failed: {e!r}", flush=True)
            time.sleep(args.loop)
            continue
        tmp = FLEET / "STATUS.md.tmp"
        tmp.write_text(text)
        tmp.replace(FLEET / "STATUS.md")
        bold = re.findall(r"\*\*([^*]+)\*\*", text)
        with open(FLEET / "status_history.tsv", "a") as h:           # one line per run, for trends
            h.write("\t".join([dt.datetime.now().isoformat(timespec="minutes"), *[b.replace("\t", " ") for b in bold[:3]]]) + "\n")
        if not args.loop:
            print(text)
            return
        time.sleep(args.loop)


if __name__ == "__main__":
    main()
