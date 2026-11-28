"""Response 2 §6.1: why kept base replies have no answer (read-only; reads the full texts).

    .venv/bin/python Response_for_experiments/response_2/code/unanswered.py

**Method.** Runs pipeline.py's own reply_content() and extract_answer() on the kept record of
every request (pipeline.load_records' rule) in data/records/base/*.jsonl. An unanswered reply is
either truncated (finish_reason "length") or finished with one of these:
- no reply section: no "</think>", or no gpt-oss final channel;
- an empty reply section;
- a reply without \\boxed{};
- a last \\boxed{} that is not an integer. Of those, it also counts the ones whose box holds an
  equation whose last "=" side is an integer, e.g. \\boxed{13+85=98}.

It also counts truncated replies that do have an answer: the length limit fell after "</think>", so
the reply section exists and pipeline.py grades it.

**Cross-check.** The per-cell unanswered count is checked against `answered` in
Response_for_experiments/response_2/base_summary.graded.parquet.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import CELLS, DATA, ROOT, md_table  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
import pipeline as P  # noqa: E402

CATS = ["truncated", "finished, no reply section", "finished, empty reply", "finished, reply without \\boxed",
        "finished, \\boxed not an integer", "  of which an equation ending in an integer"]


def last_box(s: str) -> str:
    i = s.rfind("\\boxed{")
    j, depth = i + 7, 1
    while j < len(s) and depth:
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        j += 1
    return s[i + 7: j - 1]


def main() -> None:
    import pandas as pd
    graded = pd.read_parquet(ROOT / "Response_for_experiments" / "response_2" / "base_summary.graded.parquet")
    printed = graded.groupby("model_key").answered.agg(lambda a: int((~a).sum())).to_dict()
    rows, examples = [], defaultdict(list)
    for cell in CELLS:
        k = {}
        with open(DATA / "records" / "base" / f"{cell}.jsonl", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r["request_id"] not in k or not r.get("error"):
                    k[r["request_id"]] = r
        reply_kind = P.MODELS[cell]["reply"]
        c, answered = Counter(), 0
        for r in k.values():
            text = r.get("text") or ""
            reply = P.reply_content(text, reply_kind)
            if P.extract_answer(reply) is not None:
                answered += 1
                c["truncated but answered"] += r["finish_reason"] == "length"   # the limit hit after </think>
                continue
            if r["finish_reason"] == "length":
                c["truncated"] += 1
            elif (reply_kind == "think" and "</think>" not in text) or \
                    (reply_kind == "harmony" and "<|channel|>final<|message|>" not in text):
                c["finished, no reply section"] += 1
            elif not reply.strip():
                c["finished, empty reply"] += 1
            elif "\\boxed" not in reply:
                c["finished, reply without \\boxed"] += 1
            else:
                c["finished, \\boxed not an integer"] += 1
                box = last_box(reply)
                tail = box.split("=")[-1].strip().rstrip(".").strip() if "=" in box else None
                if tail is not None and re.fullmatch(r"-?\d+", tail.replace("\\,", "").replace(",", "")):
                    c["  of which an equation ending in an integer"] += 1
                    if len(examples[cell]) < 2:
                        examples[cell].append(f"{r['problem_id']} sample {r['sample']}: \\boxed{{{box[:40]}}}")
        un = len(k) - answered
        rows.append([cell, un, printed.get(cell)] + [c[x] for x in CATS] + [c["truncated but answered"]])
    print(md_table(["model_key", "unanswered", "unanswered in the graded parquet"] + [x.strip() for x in CATS]
                   + ["truncated but answered (not in unanswered)"], rows))
    print("\nequation-box examples:")
    for cell, ex in examples.items():
        print(f"  {cell}: " + "; ".join(ex))


if __name__ == "__main__":
    main()
